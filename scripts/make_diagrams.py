from pathlib import Path
from graphviz import Digraph
base=Path(__file__).parents[1]/'docs'/'diagramas';base.mkdir(parents=True,exist_ok=True)

def init(title, direction='LR'):
 d=Digraph(title, format='png');d.attr(rankdir=direction,bgcolor='white',pad='0.27',nodesep='0.45',ranksep='0.7');
 d.attr('node',shape='box',style='rounded,filled',fillcolor='#eaf4fb',color='#3d6580',fontname='Arial',fontsize='12',margin='0.16,0.12');d.attr('edge',color='#60839a',fontname='Arial',fontsize='10',arrowsize='0.75');return d

d=init('arquitectura')
d.node('browser','Navegador web\nThree.js + HTML/CSS + audio Ogg');d.node('api','Supabase API HTTPS\nRPC: start / flip / pause / state / top10');d.node('db','PostgreSQL en nube\nReglas + puntuación del servidor',fillcolor='#d3f8ed');d.node('local','Modo práctica local\nMotor JavaScript, sin ranking',fillcolor='#fff2d7');d.node('sec','Claves públicas y políticas RLS\nTablas no expuestas directamente',fillcolor='#fceae9');d.edge('browser','api',label='HTTPS + clave publicable');d.edge('api','db',label='consultas SQL');d.edge('browser','local',label='sin conexión nube',style='dashed');d.edge('sec','db',style='dotted');d.render(str(base/'arquitectura'),cleanup=True)

d=init('componentes')
for k,v in [('front','Interfaz\nmenú / HUD / pausa / ranking'),('board','Tablero 3D\nThree.js + Raycaster'),('engine','Motor de partida local\nreglas 4×4, 6×6, 8×8'),('audio','Gestor de audio\n4 músicas + 8 efectos'),('cloud','Adaptador HTTPS\nCloudGame (RPC)'),('rpc','Servicio de juego nube\n6 funciones SQL RPC'),('store','DB PostgreSQL\njugadores / sesiones / partidas')]:d.node(k,v)
d.edges([('front','board'),('front','engine'),('front','audio'),('front','cloud'),('cloud','rpc'),('rpc','store')]);d.render(str(base/'componentes'),cleanup=True)

d=init('datos')
d.attr('node',shape='record',style='filled',fontsize='11',fontname='Arial')
d.node('jug','{JUGADORES|id BIGINT PK\lalias VARCHAR(20) UNIQUE\lfecha_registro TIMESTAMPTZ\l}',fillcolor='#e0eefc')
d.node('ses','{SESIONES (estado autoritativo)|id UUID PK\lid_jugador BIGINT FK\lnivel, baraja, emparejadas\lprimera, errores, aciertos, bonificación\lvence_en, pausado_en, estado\l}',fillcolor='#fff2df')
d.node('par','{PARTIDAS|id BIGINT PK\lid_jugador BIGINT FK\lid_sesion UUID UNIQUE\lpuntuacion INT\lnivel_alcanzado INT\lresultado, fecha_partida\l}',fillcolor='#e1f8e7')
d.edge('jug','ses',label='1 : N');d.edge('jug','par',label='1 : N');d.edge('ses','par',label='0..1 resultado final',style='dashed');d.render(str(base/'modelo_er'),cleanup=True)

d=init('flujo',direction='TB');d.attr('node',fontsize='11')
for k,v in [('menu','MENÚ / ALIAS'),('game','TABLERO NIVEL 1 (4×4)'),('flip','Seleccionar dos cartas'),('cmp','¿Coinciden?'),('yes','+100 puntos / pareja descubierta'),('no','−20 puntos / ocultar tras 0.9 s'),('end','¿Todas las parejas?'),('next','Bonificar tiempo / siguiente tablero'),('win','VICTORIA tras nivel 3'),('lose','DERROTA si tiempo = 0'),('record','Guardar resultado en nube\nsi es modo nube'),('rank','Mostrar resultado / ranking')]:d.node(k,v,shape='diamond' if k in ['cmp','end'] else 'box')
d.edges([('menu','game'),('game','flip'),('flip','cmp')]);d.edge('cmp','yes',label='Sí');d.edge('cmp','no',label='No');d.edge('yes','end');d.edge('no','flip');d.edge('end','next',label='Sí, nivel 1-2');d.edge('end','win',label='Sí, nivel 3');d.edge('end','flip',label='No');d.edge('next','flip');d.edge('flip','lose',label='tiempo agotado',style='dashed');d.edge('win','record');d.edge('lose','record');d.edge('record','rank');d.render(str(base/'flujo_partida'),cleanup=True)

d=init('casos_uso')
d.attr('node',shape='ellipse')
d.node('player','Jugador',shape='box',fillcolor='#d2f6ea')
for k,v in [('a','Introducir alias'),('b','Jugar 3 niveles'),('c','Ver instrucciones'),('d','Pausar / reanudar'),('e','Consultar ranking'),('f','Regular audio'),('g','Volver al menú')]:d.node(k,v)
for k in 'abcdefg':d.edge('player',k,dir='none')
d.render(str(base/'casos_uso'),cleanup=True)
print('Diagramas generados: ',*[p.name for p in base.glob('*.png')])
