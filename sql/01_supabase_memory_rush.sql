-- Memory Rush 3D / Supabase PostgreSQL (ejecutar en SQL Editor)
-- Persistencia real: JUGADORES 1:N PARTIDAS. Las partidas no se insertan desde navegador.
-- Los movimientos se validan en base de datos; el cliente nunca recibe baraja oculta.
create extension if not exists pgcrypto;
create schema if not exists private_memory;
revoke all on schema private_memory from public, anon, authenticated;

create table if not exists public.jugadores (
  id bigint generated always as identity primary key,
  alias varchar(20) not null unique,
  fecha_registro timestamptz not null default now(),
  constraint alias_valido check (char_length(btrim(alias)) between 3 and 20)
);
create table if not exists public.partidas (
  id bigint generated always as identity primary key,
  id_jugador bigint not null references public.jugadores(id) on delete restrict,
  id_sesion uuid not null unique,
  puntuacion integer not null check(puntuacion>=0 and puntuacion<=8020),
  nivel_alcanzado integer not null check(nivel_alcanzado between 1 and 3),
  fecha_partida timestamptz not null default now(),
  resultado varchar(8) not null check(resultado in ('won','lost'))
);
create index if not exists partidas_ranking_idx on public.partidas(puntuacion desc, fecha_partida asc);
create table if not exists public.sesiones (
  id uuid primary key default gen_random_uuid(),
  id_jugador bigint not null references public.jugadores(id),
  alias varchar(20) not null,
  nivel integer not null default 1 check (nivel between 1 and 3),
  baraja integer[] not null,
  emparejadas integer[] not null default '{}'::integer[],
  primera integer not null default -1,
  pendiente_a integer not null default -1,
  pendiente_b integer not null default -1,
  bloqueo_hasta timestamptz,
  estado varchar(12) not null default 'running' check (estado in ('running','paused','won','lost','abandoned')),
  iniciado_en timestamptz not null default now(),
  vence_en timestamptz not null,
  pausado_en timestamptz,
  aciertos integer not null default 0,
  errores integer not null default 0,
  bonificacion_segundos integer not null default 0,
  creado_en timestamptz not null default now()
);
create index if not exists sesiones_creado_idx on public.sesiones(creado_en);

alter table public.jugadores enable row level security;
alter table public.partidas enable row level security;
alter table public.sesiones enable row level security;
revoke all on public.jugadores, public.partidas, public.sesiones from public, anon, authenticated;
revoke all on all sequences in schema public from anon, authenticated;

-- Helpers internos: no son accesibles desde la API pública.
create or replace function private_memory.baraja(p_parejas integer)
returns integer[] language sql volatile security definer set search_path = '' as $$
  select array_agg(simbolo order by random())
    from (
      select n as simbolo from pg_catalog.generate_series(1, p_parejas) n
      union all
      select n as simbolo from pg_catalog.generate_series(1, p_parejas) n
    ) cartas;
$$;

create or replace function private_memory.finalizar(p_id uuid, p_resultado varchar)
returns void language plpgsql security definer set search_path = '' as $$
begin
  update public.sesiones
     set estado = p_resultado, primera = -1, pendiente_a = -1, pendiente_b = -1,
         bloqueo_hasta = null, pausado_en = null
   where id = p_id and estado in ('running','paused');
  if p_resultado in ('won','lost') then
    insert into public.partidas(id_jugador,id_sesion,puntuacion,nivel_alcanzado,resultado)
      select s.id_jugador, s.id,
             greatest(0, 100*s.aciertos - 20*s.errores + 2*s.bonificacion_segundos),
             s.nivel, p_resultado
        from public.sesiones s where s.id = p_id and s.estado=p_resultado
    on conflict(id_sesion) do nothing;
  end if;
end;
$$;

create or replace function private_memory.comprobar_tiempo(p_id uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if exists(select 1 from public.sesiones where id=p_id and estado='running' and vence_en<=clock_timestamp()) then
    perform private_memory.finalizar(p_id,'lost');
  end if;
end;
$$;

create or replace function private_memory.instantanea(s public.sesiones)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare
  indices integer[] := s.emparejadas;
  datos jsonb;
  reloj timestamptz := case when s.estado='paused' then s.pausado_en else clock_timestamp() end;
  segundos numeric;
begin
  if s.primera >= 0 then indices := indices || s.primera; end if;
  if s.bloqueo_hasta is not null and s.bloqueo_hasta > reloj then
    if s.pendiente_a >= 0 then indices := indices || s.pendiente_a; end if;
    if s.pendiente_b >= 0 then indices := indices || s.pendiente_b; end if;
  end if;
  select coalesce(jsonb_agg(jsonb_build_object('index',i,'symbol',s.baraja[i+1])), '[]'::jsonb)
    into datos from (select distinct v as i from pg_catalog.unnest(indices) v) d;
  segundos := greatest(0, extract(epoch from s.vence_en - reloj));
  return jsonb_build_object(
    'mode','cloud','session_id',s.id,'alias',s.alias,'level',s.nivel,
    'pairs_total',case s.nivel when 1 then 8 when 2 then 18 else 32 end,
    'cards_count',pg_catalog.array_length(s.baraja,1),
    'seconds_left',pg_catalog.ceil(segundos)::integer,
    'seconds_exact',round(segundos,2),
    'score',greatest(0,100*s.aciertos-20*s.errores+2*s.bonificacion_segundos),
    'correct',s.aciertos,'mistakes',s.errores,'bonus',s.bonificacion_segundos,
    'matched',pg_catalog.to_jsonb(s.emparejadas),'revealed',datos,
    'first_index',case when s.primera<0 then null else s.primera end,
    'paused',s.estado='paused',
    'finished',s.estado in ('won','lost','abandoned'),
    'result',case when s.estado in ('won','lost','abandoned') then s.estado else null end,
    'status',s.estado);
end;
$$;

-- RF-01: registrar alias y arrancar sesión. No recibe puntuación del cliente.
create or replace function public.memory_start(p_alias text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare j_id bigint; s public.sesiones; limpio text;
begin
  limpio:=pg_catalog.btrim(p_alias);
  if limpio is null or limpio !~ '^[A-Za-z0-9_ÁÉÍÓÚáéíóúÑñ ]{3,20}$' then
    raise exception 'Alias inválido. Introduce entre 3 y 20 caracteres.';
  end if;
  insert into public.jugadores(alias) values(limpio)
  on conflict(alias) do update set alias=excluded.alias returning id into j_id;
  insert into public.sesiones(id_jugador,alias,baraja,vence_en)
    values(j_id,limpio,private_memory.baraja(8),clock_timestamp()+ interval '120 seconds')
    returning * into s;
  return private_memory.instantanea(s);
end;
$$;

-- RF-02/06: estado de una partida recargada; pierde al cumplirse plazo.
create or replace function public.memory_state(p_session uuid)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.sesiones;
begin
  select * into s from public.sesiones where id=p_session for update;
  if not found then raise exception 'Sesión no encontrada.'; end if;
  perform private_memory.comprobar_tiempo(p_session);
  select * into s from public.sesiones where id=p_session;
  return private_memory.instantanea(s);
end;
$$;

-- Núcleo de juego. Evita manipulación de cartas, aciertos y puntuaciones.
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

-- Congela/reanuda tiempo en el servidor, sin aceptar segundos del cliente.
create or replace function public.memory_pause(p_session uuid, p_pause boolean)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.sesiones; duracion interval;
begin
  select * into s from public.sesiones where id=p_session for update;
  if not found then raise exception 'Sesión no encontrada.'; end if;
  perform private_memory.comprobar_tiempo(p_session);
  select * into s from public.sesiones where id=p_session;
  if p_pause and s.estado='running' then
    update public.sesiones set estado='paused',pausado_en=clock_timestamp() where id=p_session;
  elsif not p_pause and s.estado='paused' then
    duracion:=clock_timestamp()-s.pausado_en;
    update public.sesiones set estado='running', pausado_en=null,vence_en=vence_en+duracion,
      bloqueo_hasta=case when bloqueo_hasta is null then null else bloqueo_hasta+duracion end
    where id=p_session;
  end if;
  select * into s from public.sesiones where id=p_session;
  return private_memory.instantanea(s) || jsonb_build_object('event',case when s.estado='paused' then 'paused' else 'resumed' end);
end;
$$;

-- Abandonar cancela partida sin insertarla en el ranking.
create or replace function public.memory_abandon(p_session uuid)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare s public.sesiones;
begin
 select * into s from public.sesiones where id=p_session for update;
 if not found then raise exception 'Sesión no encontrada.'; end if;
 if s.estado in ('running','paused') then
  update public.sesiones set estado='abandoned',primera=-1,pausado_en=null where id=p_session;
 end if;
 select * into s from public.sesiones where id=p_session;
 return private_memory.instantanea(s) || jsonb_build_object('event','abandoned');
end;
$$;

-- RF-05: 10 mejores puntajes reales, sin valores de demostración.
create or replace function public.memory_top10()
returns jsonb language sql stable security definer set search_path = '' as $$
 select coalesce(jsonb_agg(to_jsonb(r)), '[]'::jsonb)
 from (
  select row_number() over (order by p.puntuacion desc,p.fecha_partida asc)::integer as posicion,
         j.alias,p.puntuacion,p.nivel_alcanzado,p.fecha_partida,p.resultado
   from public.partidas p join public.jugadores j on j.id=p.id_jugador
   order by p.puntuacion desc,p.fecha_partida asc limit 10
 ) r;
$$;

-- Cerrar API a todo salvo a los seis endpoints RPC documentados.
revoke all on function private_memory.baraja(integer) from public,anon,authenticated;
revoke all on function private_memory.finalizar(uuid,varchar) from public,anon,authenticated;
revoke all on function private_memory.comprobar_tiempo(uuid) from public,anon,authenticated;
revoke all on function private_memory.instantanea(public.sesiones) from public,anon,authenticated;
revoke all on function public.memory_start(text) from public,anon,authenticated;
revoke all on function public.memory_state(uuid) from public,anon,authenticated;
revoke all on function public.memory_flip(uuid,integer) from public,anon,authenticated;
revoke all on function public.memory_pause(uuid,boolean) from public,anon,authenticated;
revoke all on function public.memory_abandon(uuid) from public,anon,authenticated;
revoke all on function public.memory_top10() from public,anon,authenticated;
grant execute on function public.memory_start(text) to anon,authenticated;
grant execute on function public.memory_state(uuid) to anon,authenticated;
grant execute on function public.memory_flip(uuid,integer) to anon,authenticated;
grant execute on function public.memory_pause(uuid,boolean) to anon,authenticated;
grant execute on function public.memory_abandon(uuid) to anon,authenticated;
grant execute on function public.memory_top10() to anon,authenticated;

-- Para inspección académica desde SQL Editor (no desde el navegador):
-- select j.alias, p.puntuacion, p.nivel_alcanzado, p.fecha_partida, p.resultado
--   from public.partidas p join public.jugadores j on j.id=p.id_jugador
--  order by p.puntuacion desc limit 10;
