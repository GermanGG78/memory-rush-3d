from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_BREAK
from docx.enum.style import WD_STYLE_TYPE

root=Path(__file__).parents[1];source=root/'docs'/'original'/'GDD_Puntos_1_al_6.docx'

def heading(d,text,level=1):
 p=d.add_heading(text,level=level);p.paragraph_format.space_before=Pt(10 if level==2 else 18);p.paragraph_format.space_after=Pt(6)
 for run in p.runs:run.font.color.rgb=RGBColor(18,70,103)
 return p

def para(d,text='',boldlead=None):
 p=d.add_paragraph(style=None)
 p.paragraph_format.space_after=Pt(6)
 if boldlead and text.startswith(boldlead):p.add_run(boldlead).bold=True;p.add_run(text[len(boldlead):]);
 else:p.add_run(text)
 for r in p.runs:r.font.size=Pt(10)
 return p

def bullet(d,*items):
 for s in items:
  p=d.add_paragraph('•  '+s);p.paragraph_format.space_after=Pt(2)
  for r in p.runs:r.font.size=Pt(9.6)

def grid(d,heads,rows,ratios=None):
 t=d.add_table(rows=1, cols=len(heads));t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER
 for i,h in enumerate(heads):
  cell=t.rows[0].cells[i];cell.text=str(h)
  for r in cell.paragraphs[0].runs:r.font.bold=True;r.font.size=Pt(9)
 for row in rows:
  cells=t.add_row().cells
  for i,v in enumerate(row):
   cells[i].text=str(v);cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   for p in cells[i].paragraphs:
    p.paragraph_format.space_after=Pt(0)
    for run in p.runs:run.font.size=Pt(8.5)
 for row in t.rows:
  trPr=row._tr.get_or_add_trPr()
  el=OxmlElement('w:cantSplit');trPr.append(el)
 return t

def picture(d,name,caption,width=6.2):
 p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 p.add_run().add_picture(str(root/'docs/diagramas'/f'{name}.png'),width=Inches(width))
 c=d.add_paragraph(caption);c.alignment=WD_ALIGN_PARAGRAPH.CENTER
 for r in c.runs:r.italic=True;r.font.size=Pt(8.3);r.font.color.rgb=RGBColor(84,110,128)

def build(d,full=True):
 if full:d.add_page_break()
 heading(d,'7. TECNOLOGÍA Y ARQUITECTURA')
 para(d,'Entregable académico (11-NOV-2026): lista de tecnologías, versiones, responsabilidades y diagrama de arquitectura. Este apartado describe la implementación preparada y diferencia explícitamente la integración en nube pendiente de una prueba real.')
 heading(d,'7.1 Motor y versión',2)
 para(d,'El motor de renderizado es Three.js r0.187.0, con WebGL para representar y animar objetos tridimensionales. Las cartas son mallas BoxGeometry y sus imágenes frontales se crean como texturas CanvasTexture originales. Se seleccionan mediante Raycaster; no se utiliza Godot o Unity. Three.js se importa de un CDN con versión fijada en index.html; por ello el navegador necesita acceso a internet para cargar el motor.')
 heading(d,'7.2 Lenguaje, librerías y dependencias',2)
 grid(d,['Componente / versión','Responsabilidad / justificación'],[
 ('JavaScript ECMAScript Modules (ES2022+)','Implementa eventos, reglas, comunicación de nube, control y escenas.'),
 ('Three.js r0.187.0 (MIT)','WebGL, cámara ortográfica, mallas 3D, iluminación y Raycaster.'),
 ('HTML5 / CSS3 / Arial o sans-serif','Pantallas, HUD responsive y formularios de alias/audio.'),
 ('Supabase Data REST API / PostgreSQL administrado','Persistencia real; llamadas HTTPS a funciones RPC y modelo relacional.'),
 ('PostgreSQL + PL/pgSQL','Calcula el puntaje con reglas y reloj del servidor; genera emparejamientos.'),
 ('Ogg Vorbis (.ogg)','12 recursos originales: 4 musicales y 8 efectos.'),
 ('Node.js 22.16.0 (para pruebas en esta entrega)','Ejecuta node --test; mínimo recomendado para pruebas Node 18.'),
 ('Python 3 o VS Code Live Server (desarrollo)','Sirve los archivos mediante HTTP; no debe usarse file://.')])
 heading(d,'7.3 Plataforma objetivo y requisitos',2)
 para(d,'La plataforma objetivo establecida en el GDD es una computadora con Windows, macOS o Linux, un navegador moderno con WebGL habilitado y acceso a internet para obtener Three.js y usar la API en nube. El juego es web y se ejecuta en el navegador: el usuario final no instala MySQL ni un motor de juego. La interfaz adapta varias pantallas a tamaños menores, aunque las pruebas de usabilidad en tabletas y teléfonos no sustituyen la validación obligatoria en PC.')
 heading(d,'7.4 Organización por módulos',2)
 grid(d,['Archivo','Responsabilidad'],[
 ('index.html + styles/main.css','Menús, instrucciones, HUD, pausa, resultados, ranking, configuración y diseño responsive.'),
 ('src/threeBoard.js','Tablero, figuras, cartas 3D, luces, animaciones y selección raycasting.'),
 ('src/main.js','Coordinador: navegación, eventos, sincronización, mensajes, estado de la interfaz.'),
 ('src/engine.js','Motor local puro, niveles, fórmula, mezcla, bloqueo de 0.9 s, reloj y pausa.'),
 ('src/cloud.js + src/config.js','Cliente HTTPS a seis RPC y configuración pública Supabase.'),
 ('src/audio.js + assets/audio/','Reproducción, silencio y volúmenes de 12 archivos .ogg.'),
 ('sql/01_supabase_memory_rush.sql','Modelo, permisos, RLS, funciones SQL, ranking y puntuación del servidor.'),
 ('tests/engine.test.mjs','13 pruebas unitarias automatizadas de las reglas.')])
 heading(d,'7.5 Arquitectura de conexión remota',2)
 para(d,'Navegador (videojuego HTML/CSS/Three.js) → HTTPS (Supabase Data API, funciones RPC) → PostgreSQL administrado en nube. No es indispensable un servidor PHP propio: el servicio administrado permitido por la rúbrica expone la API de datos bajo HTTPS. Los eventos de partidas se envían como índices de cartas, no como puntuaciones elegidas libremente por el usuario. El servidor conserva el orden de la baraja, el reloj, las parejas, la puntuación y el nivel; al terminar por victoria o tiempo agotado crea automáticamente un registro en PARTIDAS. El ranking lee únicamente los diez mejores registros reales.')
 picture(d,'arquitectura','Figura 7.1. Arquitectura de navegador, API HTTPS y PostgreSQL remoto. El modo local no almacena rankings.',6.6)
 heading(d,'7.6 Entornos y protección de secretos',2)
 bullet(d,
 'Desarrollo: práctica local desde localhost con motor JS; no guarda datos remotos. Producción/entrega remota: HTTPS Supabase con Project URL y Publishable key.',
 'src/config.js contiene únicamente Project URL y clave publicable sb_publishable_…; no se incluye ni debe incluirse una clave sb_secret_/service_role, credenciales PostgreSQL ni contraseñas.',
 'El SQL habilita seguridad por filas (RLS) y revoca permisos directos en JUGADORES, SESIONES y PARTIDAS a clientes web; habilita solo las funciones RPC necesarias.',
 'El UUID de sesión se guarda en sessionStorage y funciona como token de posesión; debe tratarse como dato privado. No se considera equivalente a una cuenta con autenticación.',
 'Los efectos y volumen se conservan en localStorage; no se guardan contraseñas allí. Se utiliza HTTPS y consultas/operaciones validadas del servidor.',
 'Limitación documentada: alias es identificador libre, no prueba identidad personal. Para una publicación competitiva completa se recomienda Supabase Auth y limitación de frecuencia de sesiones.')
 heading(d,'7.7 Componentes y comunicación remota',2)
 picture(d,'componentes','Figura 7.2. Módulos de ejecución y rutas al servicio de nube.',6.5)
 para(d,'Interfaz: llama al tablero, motor local, audio y adaptador de nube. El adaptador consulta memory_start, memory_state, memory_flip, memory_pause, memory_abandon y memory_top10. El backend en PostgreSQL consulta tablas privadas mediante funciones con permisos restringidos. Cualquier fallo HTTP se comunica en pantalla y no se sustituye por registros ficticios.')

 heading(d,'8. PLAN DE DESARROLLO')
 para(d,'Entregable académico (11-NOV-2026): cronograma, responsables y evidencias por hito. Se incluye una matriz honesta: las fechas las fijó la rúbrica y los estados se refieren al código y documentos preparados, no a la aprobación oficial ni a un despliegue inexistente.')
 heading(d,'8.1 Integrantes, roles y responsabilidades verificables',2)
 para(d,'El documento acumulativo anterior identifica como integrantes a Jorge Germán García Guillén y José Antonio Higuera Pérez. No se atribuye a ninguno una función o commit concreto que no haya sido confirmado por el equipo. Los responsables efectivos deberán acordarse y registrarse con commits verificables en GitHub antes de entregar.')
 grid(d,['Miembro identificado','Rol / evidencia pendiente'],[
 ('Jorge Germán García Guillén','Asignación específica por confirmar; anexar commits o tareas cerradas reales.'),
 ('José Antonio Higuera Pérez','Asignación específica por confirmar; anexar commits o tareas cerradas reales.')])
 para(d,'Responsabilidades propuestas para asignar: (a) frontend 3D/UX/audio; (b) lógica de juego, pruebas y backend Supabase; (c) documentación, evidencias y revisión cruzada. Los dos integrantes deberán señalar en GitHub qué partes ejecutaron efectivamente.')
 heading(d,'8.2 Cronograma con fechas acordadas con el docente',2)
 grid(d,['Entrega','Fecha del docente','Estado al preparar esta versión'],[
 ('1 Concepto','14/10/2026','Documentado previamente'),('2 Mecánicas + 3 Personajes','21/10/2026','Documentado previamente'),
 ('4 Mundo + 5 Arte','28/10/2026','Documento y bocetos preparados'),('6 Sonido','04/11/2026','12 audios Ogg preparados'),
 ('7 Tecnología + 8 Plan','11/11/2026','Sección y diagramas preparados; entrega/evaluación sin confirmar'),
 ('9 Persistencia','18/11/2026','SQL + RPC preparados, falta Supabase y evidencias reales'),
 ('10 Calidad','25/11/2026','13 pruebas automáticas; integración y regresión pendientes'),
 ('11 GitHub','02/12/2026','Carpeta lista para subir; URL y commits reales pendientes'),
 ('12 Demostración','09/12/2026','Guion listo; demostración y solicitud docente pendientes')])
 heading(d,'8.3 Hitos H1–H5 y evidencias',2)
 grid(d,['Hito','Definición / estado verificable'],[
 ('H1 — GDD aprobado y prototipo','GDD acumulativo 1–12 redactado, prototipo preparado; aprobación docente pendiente.'),
 ('H2 — Mecánicas y puntuación','Código de 3 niveles y 13 pruebas unitarias aprobadas en entorno de creación; validar en navegador.'),
 ('H3 — Integración con nube','SQL/RPC y cliente entregados; ejecución real en Supabase y evidencia aún pendientes.'),
 ('H4 — Ranking, pruebas y corrección','Top 10 real implementado en código y casos de prueba; datos reales y correcciones de campo pendientes.'),
 ('H5 — Entrega final','ZIP, README, Word y diagramas preparados; publicación y presentación reales pendientes.')])
 heading(d,'8.4 Riesgos técnicos y mitigación',2)
 grid(d,['Riesgo','Medida preventiva / contingencia'],[
 ('Sin CDN o internet','Comprobar conectividad; mostrar aviso y documentar que Three.js es recurso CDN; no atribuir nube falsa.'),
 ('Errores de RLS/SQL','Aplicar esquema en SQL Editor, verificar funciones y permisos, leer errores HTTP sin exponer secretos.'),
 ('Intermitencia Supabase','Mostrar aviso de red, permitir práctica local independiente sin enviar puntajes ficticios.'),
 ('Tarjeta gráfica/WebGL no disponible','Usar navegador actualizado y GPU/WebGL activo; probar equipo del aula antes de exposición.'),
 ('Autoplay bloqueado','Iniciar música tras interacción del usuario; el juego funciona en silencio.'),
 ('Manipulación de puntajes','Calcular puntuación y tiempo en servidor; revocar escrituras directas; limitar abuso cuando sea público.'),
 ('Retrasos y pruebas insuficientes','Probar por hitos, guardar capturas y ejecutar regresión antes de cada entrega.')])
 heading(d,'8.5 Criterios de terminado por hito',2)
 para(d,'H1: GDD y prototipo revisados por el docente. H2: tres tableros funcionales y 13 pruebas aprobadas; comprobar pausa, pérdida y victoria en navegador. H3: dos partidas insertadas realmente en PostgreSQL desde HTTPS, con marca temporal y alias. H4: ranking Top 10 y mensajes de error reales, sin datos ficticios, con regresión. H5: URL pública de GitHub, README reproducible, GDD actualizado, capturas reales y demostración completa (incluido cambio del docente). Ningún hito que dependa de acciones externas se marcará terminado antes de ejecutarlas.')

 heading(d,'9. PERSISTENCIA DE DATOS EN LA NUBE — OBLIGATORIO')
 para(d,'Entregable académico (18-NOV-2026): modelo de datos, implementación de nube, pruebas y evidencias. Se entrega código SQL y cliente funcionales para conectar; la prueba real de Supabase queda pendiente de que el alumno configure su proyecto, según la guía.')
 heading(d,'9.1 Información mínima a persistir',2)
 bullet(d,'Identificador del jugador BIGINT y alias elegido, registrados en JUGADORES.',
 'Identificador de partida, puntuación entera entre 0 y 7540, fecha/hora de registro en zona UTC.',
 'Nivel alcanzado (1, 2 o 3) y resultado (victoria o derrota).',
 'SESIONES guarda internamente baraja, índices descubiertos, tiempo, estado y UUID para cálculo autoritativo; partidas abandonadas no se insertan en PARTIDAS.')
 heading(d,'9.2 Modelo de datos de nube',2)
 para(d,'Relación: JUGADORES (1) → (N) PARTIDAS mediante `partidas.id_jugador`. JUGADORES contiene id, alias y fecha_registro. PARTIDAS contiene id, id_jugador, id_sesion, puntuacion, nivel_alcanzado, resultado y fecha_partida. La tabla complementaria SESIONES lleva el estado de juego administrado por el servidor; un resultado terminado se asocia a una sesión única para impedir registros duplicados.')
 picture(d,'modelo_er','Figura 9.1. Entidades JUGADORES, SESIONES y PARTIDAS con cardinalidades y claves.',6.6)
 heading(d,'9.3 Requisitos funcionales de nube RF01–RF08',2)
 grid(d,['Código','Implementación y verificación esperada'],[
 ('RF-01','memory_start(p_alias) valida y registra/reutiliza alias, crea sesión de juego.'),
 ('RF-02','private_memory.finalizar calcula resultado y puntuación en PostgreSQL al ganar o agotar tiempo.'),
 ('RF-03','Cliente envía intentos por HTTPS; el servicio guarda los puntos calculados, sin confiar en cifra enviada por JS.'),
 ('RF-04','PARTIDAS almacena alias vinculado, nivel, puntuación, fecha y resultado.'),
 ('RF-05','memory_top10 devuelve máximo diez mejores registros verdaderos.'),
 ('RF-06','Consultas persisten después de cerrar/reabrir navegador; estado de partida en curso restaurable al recargar la misma pestaña si persiste UUID.'),
 ('RF-07','Errores de red/servidor se muestran comprensiblemente y no bloquean la práctica local.'),
 ('RF-08','Validaciones de alias, tipos/índices, tiempo, puntaje y restricciones de BD; cierre de tabla al cliente.')])
 heading(d,'9.4 Servicio tecnológico permitido',2)
 para(d,'Se adopta alternativa A: Supabase/PostgreSQL con RLS y RPC sobre HTTPS, modalidad autorizada de servicio administrado. La aplicación no usa localStorage ni SQLite como persistencia de ranking. El navegador mantiene ajustes de audio solamente; los resultados provienen de PostgreSQL. En una futura versión podría usarse una API REST propia en PHP/Python, pero no es requisito desarrollar dos backend a la vez.')
 heading(d,'9.5 Seguridad, calidad de datos y límites',2)
 bullet(d,'La clave publicable del navegador solo permite funciones SQL RPC autorizadas; las tablas tienen RLS activado y revocación de privilegios anon/authenticated.',
 'El servidor genera la baraja, registra jugadas y tiempos, valida rangos, calcula aciertos y penalizaciones y evita insertar dos veces la misma sesión.',
 'La API responde de forma legible al fallo de red; no se borra la puntuación local ni se inventa un registro remoto guardado.',
 'Limitación real: sin Supabase Auth cualquier usuario puede elegir un alias; el UUID de sesión funciona como token y no debe compartirse. Se requiere rate limiting/antibots y cuentas autenticadas si se utiliza fuera del ámbito académico.',
 'Datos mínimos: un alias no debe contener contraseñas ni nombres completos; el ranking muestra identificador público y puntuación. Gestionar retención y consentimiento si se publica.')
 heading(d,'9.6 Evidencias obligatorias de nube',2)
 grid(d,['Prueba real a aportar','Evidencia exigida / situación actual'],[
 ('1. Primera ejecución','Captura de una sesión terminada y una fila en PARTIDAS; pendiente.'),
 ('2. Segunda ejecución','Otro alias o partida con diferente resultado; captura de dos filas; pendiente.'),
 ('3. Ranking en pantalla','Top 10 real que coincide con SELECT SQL; pendiente.'),
 ('4. Cerrar y abrir aplicación','Recuperar ranking desde BD tras reiniciar navegador; pendiente.'),
 ('5. Desconexión','Mensaje claro sin simulación de éxito y recuperación posterior; pendiente.')])
 para(d,'Instrucciones detalladas de configuración y evidencia en `docs/GUIA_PASO_A_PASO.md`. Nunca se adjuntan capturas de nube inventadas.')

 heading(d,'10. INGENIERÍA Y CALIDAD DEL SOFTWARE')
 para(d,'Entregable académico (25-NOV-2026): requisitos, diagramas, casos de prueba y resultados. Se ejecutaron pruebas de lógica local automatizadas. Pruebas de navegador y nube quedan registradas como pendientes hasta obtener evidencia de ejecución real.')
 heading(d,'10.1 Requisitos funcionales enumerados',2)
 grid(d,['ID','Descripción'],[(f'RF-{i:02}',x) for i,x in enumerate([
 'Mostrar menú e instrucciones y validar un alias de 3–20 caracteres.',
 'Generar y mostrar cartas 3D en 4×4, 6×6 y 8×8, con parejas válidas.',
 'Permitir seleccionar dos cartas distintas con raycasting y resolver acierto/error.',
 'Aplicar +100, −20 y +2 por segundo entero, con mínimo de cero puntos.',
 'Iniciar cronómetro por nivel, permitir pausa P/Esc y pausa automática al ocultar pestaña.',
 'Avanzar de nivel al completar parejas, mostrar victoria/derrota y permitir reinicio.',
 'Controlar doce sonidos y volúmenes separados, silencio y persistencia de preferencias.',
 'Registrar alias y puntajes reales terminados en base de datos de nube vía HTTPS.',
 'Consultar y mostrar únicamente las diez mejores puntuaciones registradas.',
 'Informar errores de red y no afirmar guardados inexistentes.',
 'Abandonar una partida sin crear registro de resultado.'
],1)])
 heading(d,'10.2 Requisitos no funcionales RNF01–RNF05',2)
 grid(d,['Código','Criterio evaluable'],[
 ('RNF01','Interfaz y valores legibles en PC; tablero de 64 cartas visible en un viewport moderno.'),
 ('RNF02','El juego no se cierra ante fallas de red; ofrece aviso y mantiene disponible el modo práctica.'),
 ('RNF03','Toda comunicación remota debe usar HTTPS; no se exponen credenciales privadas.'),
 ('RNF04','Módulos separados, README reproducible y código legible para pruebas y cambios.'),
 ('RNF05','Las puntuaciones remotas tienen restricciones, fuente verificable y nunca se simulan para el ranking.')])
 heading(d,'10.3 Casos de uso principales',2)
 picture(d,'casos_uso','Figura 10.1. Actor principal y casos de uso del videojuego.',3.45)
 heading(d,'10.4 Componentes y entidad-relación',2)
 para(d,'El diagrama 7.2 muestra módulos internos; la figura 9.1 contiene el modelo entidad–relación. Los recursos de front-end están separados de la persistencia y del motor de reglas. Las funciones RPC son los únicos puntos de acceso a operaciones de datos remotas.')
 heading(d,'10.5 Pruebas unitarias',2)
 para(d,'Se incluyen 13 pruebas JavaScript en `tests/engine.test.mjs`, ejecutadas con `npm test` sobre Node.js 22.16.0 en el entorno de preparación. El resultado observado fue 13 aprobadas, 0 fallidas. Cubren niveles, barajas, alias, fórmula, primera carta, acierto, error y bloqueo, pausa, victoria tras 58 parejas, derrota, abandono, reinicio y bono entero cuando quedan menos de 1 s. Son pruebas del motor local, no equivalen a haber probado el SQL en Supabase.')
 heading(d,'10.6 Pruebas de integración y funcionales',2)
 grid(d,['Caso','Pasos mínimos','Resultado esperado / estado'],[
 ('INT-01','Abrir juego servido por HTTP, entrar en nivel 1.','Malla 4×4 renderizada; navegador real pendiente.'),
 ('INT-02','Seleccionar pareja y error.','Volteos correctos, 0.9 s, cambios de puntuación; navegador pendiente.'),
 ('INT-03','Pausar y reanudar, cambiar de pestaña.','No hay descenso de tiempo durante pausa; navegador y nube pendientes.'),
 ('INT-04','Conectar Supabase, iniciar y terminar partida.','Nueva fila real PARTIDAS; pendiente.'),
 ('INT-05','Reabrir ranking y comparar SQL.','Top 10 coherente, sin ficticios; pendiente.'),
 ('INT-06','Cortar conexión.','Error comprensible y recuperación al reconectar; pendiente.'),
 ('INT-07','Probar audio y cambio de volumen.','Sonidos y controles se comportan bien; pendiente navegador.')])
 heading(d,'10.7 Registro de defectos y pruebas de regresión',2)
 para(d,'Se añade `evidencias/REGISTRO_PRUEBAS.md` para registrar fallos reales con fecha, pasos, comportamiento observado, corregido/no corregido y captura. Tras cualquier ajuste ejecutar `npm test`, comprobar inicio de juego, las tres transiciones, ranking, audio y pausa. No se atribuyen fallos ni correcciones que no se hayan observado.')
 heading(d,'10.8 Solicitud de cambio y GitHub',2)
 para(d,'El profesor podrá solicitar una modificación acotada. La solicitud concreta todavía se desconoce; no es honesto atribuir una prueba de regresión que aún no ocurrió. Se entrega la plantilla en `docs/CAMBIO_DOCENTE.md` para documentar fecha, requisitos afectados, rama, diff del código, commit real y regresión posterior.')

 heading(d,'11. CONTROL DE VERSIONES Y DOCUMENTACIÓN')
 para(d,'Entregable académico (02-DIC-2026): URL real de GitHub, README y evidencias de colaboración. Los archivos están preparados; publicar el repositorio requiere acceso a una cuenta GitHub autorizada y no se declara realizado.')
 heading(d,'11.1 Repositorio GitHub',2)
 para(d,'Crear repositorio `memory-rush-3d` desde la cuenta del equipo y compartir una URL real, accesible para revisión del docente. URL: [PENDIENTE DE PUBLICACIÓN DEL ALUMNO]. No se falsificará una URL.')
 heading(d,'11.2 README obligatorio',2)
 para(d,'El README incluye propósito, dependencias, versiones, requisitos, instrucciones para localhost, pasos Supabase, seguridad, pruebas, rutas y descripción de carpetas, además de errores y limitaciones. Archivo: `README.md` de la raíz del proyecto.')
 heading(d,'11.3 Commits descriptivos',2)
 para(d,'Propuesta de secuencia: feat: motor memorama, feat: interfaz 3d, feat: integración nube, test: casos automatizados, docs: GDD final, fix: cambio docente. Los mensajes son un plan, no una historia de commits real; el alumno debe crearlos y subirlos desde Git.')
 heading(d,'11.4 Ramas / colaboración',2)
 para(d,'Se sugiere rama main para estado entregable y ramas feature/<tarea> para cambios. Si se trabaja en equipo, cada colaborador hará commits desde su propia cuenta real, con evidencia de revisión. No se inventan colaboraciones.')
 heading(d,'11.5 Seguimiento de tareas e incidencias',2)
 para(d,'La matriz `docs/MATRIZ_TRAZABILIDAD.md` recoge cada apartado y estado; GitHub Issues/Projects puede utilizarse para asignar responsables y relacionar commits e incidencias. Cada incidencia debe tener resultado verificable.')
 heading(d,'11.6 Archivo de cambios',2)
 para(d,'Se entrega `docs/CAMBIO_DOCENTE.md` con plantilla para cambios solicitados y la verificación de regresión. Cualquier cambio de reglas que afecte la fórmula exige actualizar motor local, SQL, documentación y pruebas a la vez.')
 heading(d,'11.7 Registro de cambios en entrega final',2)
 para(d,'Al publicar, registrar hash de commit, fecha y versión 2.0, incluyendo modificaciones del profesor. El paquete se proporciona listo para subir, pero no reemplaza la evidencia de GitHub.')

 heading(d,'12. ENTREGA FINAL Y DEMOSTRACIÓN')
 para(d,'Fecha de la rúbrica: 09-DIC-2026. Este apartado presenta checklist y guion, diferenciando los materiales preparados de lo que requiere ejecución presencial o acceso a servicios externos.')
 heading(d,'12.1 Entrega: materiales',2)
 bullet(d,'Juego web con Three.js r0.187.0, 3 niveles, 12 audios, controles, menú, instrucciones, ranking y resultado.',
 'Código SQL, funciones RPC, diagrama de arquitectura, entidad–relación, componentes, flujo y casos de uso.',
 'GDD acumulativo v2.0 con los puntos 1–12, anexos y referencias al diseño previo.',
 'README, guía Supabase, archivo .gitignore, tests automáticos y registro de evidencias.',
 'Pendiente para calificar como final: URL real GitHub, backend Supabase configurado y pruebas/capturas reales del equipo.')
 heading(d,'12.2 Demostración obligatoria ante el docente',2)
 grid(d,['Paso','Acción y criterio observable'],[
 ('PASO 1','Abrir juego, registrar alias y mostrar primera partida. Identificar tablero y cronómetro.'),
 ('PASO 2','Jugar una partida y producir puntuación; comparar acierto/error con la fórmula.'),
 ('PASO 3','Mostrar fila registrada de esa partida en PostgreSQL (Table Editor/SQL).'),
 ('PASO 4','Abrir ranking, actualizar y comprobar que contiene el resultado registrado.'),
 ('PASO 5','Demostrar fallo de red y recuperación: mensaje de error en el juego.'),
 ('PASO 6','Mostrar la modificación que solicite el docente y una prueba de regresión realizada.')])
 heading(d,'12.3 Cambio del docente',2)
 para(d,'La modificación concreta será definida por el profesor. Se entregan las instrucciones en `docs/CAMBIO_DOCENTE.md` para crear rama/commit, aplicar cambio, documentarlo y ejecutar pruebas. No se presenta un cambio imaginario como si hubiera sido solicitado.')
 picture(d,'flujo_partida','Figura 12.1. Recorrido funcional desde el menú hasta la puntuación final registrada.',5.25)
 heading(d,'RÚBRICA Y ESTADO DE ENTREGA',1)
 grid(d,['Categoría','Puntos','Qué verifica el docente'],[
 ('Jugabilidad y mecánicas','25','Tableros, reglas, tiempo, puntuación, audio, navegación y resultados.'),
 ('Integración/persistencia real nube','25','Dos ejecuciones reales, SQL y ranking, recuperación y error.'),
 ('Arquitectura/diseño de software','15','Tecnología, módulos, diagramas, SQL seguro y justificación.'),
 ('Calidad y validación','15','RF/RNF, casos de prueba, regresión y defectos.'),
 ('GitHub, README y documentación','10','Repositorio accesible, commits y colaboración verificables.'),
 ('Presentación/demostración final','10','PASO 1–6 y cambio docente confirmado.')])
 para(d,'Estado de cierre del paquete (12-NOV-2026): el proyecto, los documentos, los archivos SQL, los cinco diagramas y las 13 pruebas lógicas están preparados. Falta configurar Supabase, publicar GitHub, realizar pruebas de navegador y base de datos en una instancia real, completar las evidencias y atender la futura solicitud del docente. Esas acciones son obligatorias para aspirar a una entrega íntegra; no se consideran realizadas en este documento.')
 para(d,'Material complementario: README.md; docs/GUIA_PASO_A_PASO.md; docs/MATRIZ_TRAZABILIDAD.md; docs/GITHUB_Y_ENTREGA.md; docs/CAMBIO_DOCENTE.md; evidencias/REGISTRO_PRUEBAS.md; sql/01_supabase_memory_rush.sql; tests/engine.test.mjs.')
 heading(d,'Referencias técnicas adicionales',2)
 bullet(d,'Three.js r0.187.0 (licencia MIT): https://threejs.org/ y https://github.com/mrdoob/three.js/blob/master/LICENSE',
 'Supabase Data REST API: https://supabase.com/docs/guides/api',
 'Supabase Row Level Security: https://supabase.com/docs/guides/database/postgres/row-level-security',
 'Supabase API keys: https://supabase.com/docs/guides/getting-started/api-keys',
 'GitHub Docs: https://docs.github.com/')

# Full cumulative document
base=Document(source)
# Update only the cover metadata. Existing sections 1-6 retain original design and definitions.
for pp in base.paragraphs[:12]:
    if pp.text.startswith('Nombre de la tarea:'):
        pp.text='Nombre de la tarea: GDD COMPLETO — MEMORY RUSH 3D (PUNTOS 1 AL 12)'
    elif pp.text.startswith('Fecha de actualización:'):
        pp.text='Fecha de actualización: 12/11/2026 · versión de implementación 2.0'
base.core_properties.title='Memory Rush 3D — GDD completo puntos 1 al 12'
base.core_properties.subject='Game Design Document; implementación académica v2.0'
build(base,True)
full=root/'docs'/'GDD_Memory_Rush_3D_Puntos_1_al_12.docx';base.save(full)
# Standalone annex
annex=Document()
sec=annex.sections[0];sec.top_margin=Inches(.7);sec.bottom_margin=Inches(.7)
for st in ('Normal','Heading 1','Heading 2'):
 if st in annex.styles:annex.styles[st].font.name='Arial'
annex.add_heading('MEMORY RUSH 3D',0)
para(annex,'Game Design Document (GDD) · Anexo de los puntos 7–12 · Revisión 12 de noviembre de 2026')
para(annex,'El anexo corresponde al videojuego 3D de memoria definido en los puntos 1–6. Preparación académica: se incluyen implementaciones, diagramas, evidencias locales y pendientes externos identificados.')
build(annex,False)
short=root/'docs'/'GDD_Puntos_7_al_12_Anexo.docx';annex.save(short)
print('ARCHIVOS:',full,full.stat().st_size,short,short.stat().st_size)
