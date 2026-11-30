-- CONSULTAS DE VERIFICACIÓN PARA USAR EN SUPABASE SQL EDITOR
-- No insertan, borran ni falsifican puntuaciones.

-- 1. El esquema contiene jugadores, sesiones y partidas.
select table_name
from information_schema.tables
where table_schema='public' and table_name in ('jugadores','sesiones','partidas')
order by table_name;

-- 2. Consultar los puntajes reales registrados por las funciones RPC.
select p.id, j.alias, p.puntuacion, p.nivel_alcanzado, p.fecha_partida, p.resultado
from public.partidas p
join public.jugadores j on j.id=p.id_jugador
order by p.puntuacion desc, p.fecha_partida asc
limit 10;

-- 3. Verificar que cada partida se asocia a un jugador y solo aparece una vez.
select count(*) as partidas_totales,
       count(distinct id_sesion) as sesiones_unicas,
       count(distinct id_jugador) as jugadores_distintos
from public.partidas;

-- 4. Comprobar que RLS está activado en las tres tablas.
select relname as tabla, relrowsecurity as rls_habilitado
from pg_class c
join pg_namespace n on n.oid=c.relnamespace
where n.nspname='public' and relname in ('jugadores','sesiones','partidas')
order by relname;

-- 5. Consultar el mismo Top 10 expuesto por RPC (datos reales únicamente).
select public.memory_top10();
