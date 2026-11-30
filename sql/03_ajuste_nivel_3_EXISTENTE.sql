-- SC-01: migración incremental de nivel 3 para base ya instalada.
-- Esta migración conserva jugadores y partidas previas; no reinicia tablas.
-- Nivel 3: 720 s, errores visibles 1500 ms, puntuación máxima 8020.
BEGIN;
ALTER TABLE public.partidas DROP CONSTRAINT IF EXISTS partidas_puntuacion_check;
ALTER TABLE public.partidas ADD CONSTRAINT partidas_puntuacion_check CHECK (puntuacion >= 0 AND puntuacion <= 8020);
create or replace function public.memory_flip(p_session uuid, p_index integer)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
 s public.sesiones; anterior integer; carta integer; parejas integer; siguiente integer;
 restante integer; evento text; completado integer;
begin
 select * into s from public.sesiones where id=p_session for update;
 if not found then raise exception 'Sesión no encontrada.'; end if;
 perform private_memory.comprobar_tiempo(p_session);
 select * into s from public.sesiones where id=p_session;
 if s.estado='lost' then return private_memory.instantanea(s) || jsonb_build_object('event','lost'); end if;
 if s.estado <> 'running' or (s.bloqueo_hasta is not null and s.bloqueo_hasta>clock_timestamp()) then
   return private_memory.instantanea(s) || jsonb_build_object('event','ignored');
 end if;
 if p_index is null or p_index<0 or p_index>=array_length(s.baraja,1) then
   raise exception 'Índice de carta inválido.';
 end if;
 if p_index=any(s.emparejadas) or p_index=s.primera then
   return private_memory.instantanea(s) || jsonb_build_object('event','ignored');
 end if;
 carta:=s.baraja[p_index+1];
 if s.primera<0 then
   update public.sesiones set primera=p_index,pendiente_a=-1,pendiente_b=-1,
     bloqueo_hasta=null where id=p_session;
   select * into s from public.sesiones where id=p_session;
   return private_memory.instantanea(s) || jsonb_build_object('event','first', 'card_index',p_index, 'card_symbol',carta);
 end if;
 anterior:=s.primera;
 if s.baraja[anterior+1]=carta then
   update public.sesiones set primera=-1, emparejadas = emparejadas || ARRAY[anterior,p_index],
    aciertos=aciertos+1, pendiente_a=-1,pendiente_b=-1,bloqueo_hasta=null where id=p_session;
   select * into s from public.sesiones where id=p_session;
   if cardinality(s.emparejadas)=array_length(s.baraja,1) then
     restante:=greatest(0,floor(extract(epoch from s.vence_en-clock_timestamp()))::integer);
     update public.sesiones set bonificacion_segundos=bonificacion_segundos+restante where id=p_session;
     if s.nivel=3 then
       perform private_memory.finalizar(p_session,'won');
       select * into s from public.sesiones where id=p_session;
       return private_memory.instantanea(s) || jsonb_build_object('event','won', 'card_index',p_index,'card_symbol',carta,'other_index',anterior,'other_symbol',carta);
     else
       completado:=s.nivel; siguiente:=completado+1;
       parejas:=case siguiente when 2 then 18 else 32 end;
       update public.sesiones set nivel=siguiente, baraja=private_memory.baraja(parejas),
          emparejadas='{}'::integer[], primera=-1,pendiente_a=-1,pendiente_b=-1,bloqueo_hasta=null,
          iniciado_en=clock_timestamp(), vence_en=clock_timestamp()+
          (case when siguiente=3 then interval '720 seconds' else interval '270 seconds' end)
        where id=p_session;
       select * into s from public.sesiones where id=p_session;
       return private_memory.instantanea(s) || jsonb_build_object('event','level_complete','completed_level',completado);
     end if;
   end if;
   return private_memory.instantanea(s) || jsonb_build_object('event','match','card_index',p_index,'card_symbol',carta,'other_index',anterior,'other_symbol',carta);
 else
   update public.sesiones set primera=-1, errores=errores+1,
      pendiente_a=anterior,pendiente_b=p_index, bloqueo_hasta=clock_timestamp()+
      (case when s.nivel=3 then interval '1500 milliseconds' else interval '900 milliseconds' end)
   where id=p_session;
   select * into s from public.sesiones where id=p_session;
   return private_memory.instantanea(s) || jsonb_build_object('event','mismatch','card_index',p_index,'card_symbol',carta,'other_index',anterior,'other_symbol',s.baraja[anterior+1]);
 end if;
end;
$$;

COMMIT;

-- Después de migrar, iniciar una PARTIDA NUEVA para probar el modo nube.
-- Prueba de restricción (solo lectura):
-- SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint
-- WHERE conrelid = 'public.partidas'::regclass AND conname = 'partidas_puntuacion_check';
