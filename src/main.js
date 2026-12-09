import {LocalGame,LEVELS,validateAlias} from './engine.js';
import {CloudGame,cloudConfigured} from './cloud.js';
import {AudioManager} from './audio.js';
import {ThreeBoard} from './threeBoard.js';

const $=id=>document.getElementById(id);
const ui={screens:['home','instructions','ranking','game'],game:null,board:null,audio:new AudioManager(),snapshot:null,active:false,busy:false,mode:'local',lastLevel:0,lastRemaining:0,alreadyFinished:false,previousUrgent:11,menuOpen:true,polling:false,toastTimer:null,timer:null, soundReturn:null};
function notify(message){const n=$('notification');n.textContent=String(message);n.classList.remove('hidden');clearTimeout(ui.noticeTimer);ui.noticeTimer=setTimeout(()=>n.classList.add('hidden'),6000);}
function show(id){for(const s of ui.screens)$('screen-'+s).classList.toggle('hidden',s!==id);ui.menuOpen=id!=='game';if(id==='game'&&ui.board)ui.board.resize();}
function modal(name,visible){$('dialog-'+name).classList.toggle('hidden',!visible);}
function hideAllModals(){for(const name of ['pause','result','sound'])modal(name,false)}
function soundUnlock(){ui.audio.unlock();}
function cloudStatus(){const configured=cloudConfigured();const p=$('cloud-pill');p.textContent=configured?'● Nube disponible':'● Modo práctica';p.className='pill '+(configured?'mode-cloud':'mode-local');$('mode-description').textContent=configured?'La nube registra partidas reales. Puedes seleccionar práctica local sin registrar tus resultados.':'Práctica disponible ahora. Para almacenar resultados y mostrar el Top 10, conecta Supabase siguiendo el manual.';}
function beginMainMenu(){ui.active=false;ui.busy=false;ui.snapshot=null;ui.alreadyFinished=false;ui.previousUrgent=11;ui.mode='local';ui.game=null;ui.board?.clear();hideAllModals();show('home');cloudStatus();ui.audio.music('menu');}
function applySnapshot(s){
  ui.snapshot=s;ui.lastRemaining=s.seconds_left;
  if(s.cards_count&&ui.board)ui.board.setState(s);
  const cfg=LEVELS[s.level-1]||LEVELS[0];$('level-heading').innerHTML=`NIVEL ${s.level} <small>${cfg.name.toUpperCase()}</small>`;
  $('hud-level').textContent=`${s.level} / 3`;$('hud-pairs').textContent=`${(s.matched||[]).length/2} / ${s.pairs_total}`;
  $('hud-errors').textContent=String(s.mistakes);$('hud-score').textContent=Number(s.score).toLocaleString('es-MX');
  $('game-mode-indicator').textContent=s.mode==='cloud'?'Nube activa · resultado almacenado al terminar':'Práctica local · sin registro en ranking';
  renderTimer(s.seconds_left);
  if(s.finished&&!ui.alreadyFinished&&s.result!=='abandoned')displayResult(s);
}
function renderTimer(sec){
  sec=Math.max(0,Math.ceil(sec));
  $('hud-time').textContent=`${String(Math.floor(sec/60)).padStart(2,'0')}:${String(sec%60).padStart(2,'0')}`;
  document.querySelector('.stat-time').classList.toggle('urgent',sec<=10);
  if(ui.active&&ui.snapshot?.status==='running'&&sec<=10&&sec>0&&sec!==ui.previousUrgent)ui.audio.effect('ticking');
  ui.previousUrgent=sec;
}
function showToast(message){const el=$('level-toast');el.textContent=message;el.classList.remove('hidden');clearTimeout(ui.toastTimer);ui.toastTimer=setTimeout(()=>el.classList.add('hidden'),2600);}
async function beginGame(overridePractice=null){
 const alias=$('alias').value.trim();if(!validateAlias(alias)){notify('El alias debe tener entre 3 y 20 letras, números, espacios o _.');return;}
 soundUnlock();const local=overridePractice??($('practice-mode').checked||!cloudConfigured());
 $('start-button').disabled=true;
 try{
   ui.game=local?new LocalGame():new CloudGame();ui.mode=local?'local':'cloud';ui.snapshot=null;ui.alreadyFinished=false;ui.previousUrgent=11;ui.active=true;
   const state=await ui.game.start(alias);
   show('game');if(!ui.board)ui.board=new ThreeBoard($('three-stage'),flipCard);
   $('stage-loading').classList.add('hidden');ui.board.resize();applySnapshot(state);ui.audio.music('playing');
   if(local)showToast('Modo práctica: estos puntos NO se guardan en la nube');
 }catch(e){ui.active=false;notify('No se pudo comenzar: '+e.message);show('home');}
 finally{$('start-button').disabled=false;}
}
async function flipCard(index){
 if(!ui.active||ui.busy||ui.snapshot?.status!=='running')return;
 ui.busy=true;
 try{
   const result=await ui.game.flip(index);
   if(result.event==='ignored')return;
   if(result.event==='first'||result.event==='mismatch'||result.event==='match'||result.event==='won'||result.event==='level_complete')ui.audio.effect('flip');
   applySnapshot(result);
   if(result.event==='match') {ui.audio.effect('match');showToast('¡Pareja encontrada! +100 puntos');}
   if(result.event==='mismatch'){ui.audio.effect('mismatch');setTimeout(()=>refreshState(true),result.level===3?1570:970);}
   if(result.event==='level_complete'){ui.audio.effect('level');showToast(`¡Nivel ${result.completed_level} completado! Próximo tablero`);}
   if(result.event==='won')ui.audio.music('won');
 }catch(e){notify('Error al seleccionar carta: '+e.message);}finally{ui.busy=false;}
}
async function refreshState(silent=false){if(!ui.active||!ui.game||ui.busy||ui.polling)return;ui.polling=true;
 try{const s=await ui.game.state();applySnapshot(s);}catch(e){if(!silent)notify('Sin conexión con la partida: '+e.message);}finally{ui.polling=false;}}
function displayResult(s){
 ui.alreadyFinished=true;ui.active=false;modal('pause',false);
 const won=s.result==='won';$('result-symbol').textContent=won?'★':'⌛';
 $('result-title').textContent=won?'¡Lo lograste!':'Tiempo agotado';
 $('result-eyebrow').textContent=won?'¡VICTORIA!':'FIN DE PARTIDA';
 $('result-description').textContent=won?'Has completado los tres niveles de Memory Rush 3D.':'No encontraste todas las parejas antes del límite. ¡Inténtalo otra vez!';
 $('result-score').textContent=Number(s.score).toLocaleString('es-MX');
 $('result-level').textContent=`Nivel alcanzado: ${s.level}`;$('result-errors').textContent=`Errores: ${s.mistakes}`;
 $('result-sync').textContent=s.mode==='cloud'?'Resultado registrado por el servidor en la base de datos (si hay conexión).':'Modo práctica: puntuación NO guardada en la nube.';
 ui.audio.music(won?'won':'lost');modal('result',true);
}
async function setPause(want){
 if(!ui.game||ui.busy||ui.alreadyFinished)return;
 ui.busy=true;
 try{
  const data=want?await ui.game.pause():await ui.game.resume();
  applySnapshot(data);const paused=data.status==='paused';modal('pause',paused);
  if(paused){ui.audio.effect('pause');ui.audio.pauseMusic();}else{ui.audio.resumeMusic();ui.audio.effect('resume');}
 }catch(e){notify('No se pudo cambiar la pausa: '+e.message);}finally{ui.busy=false;}
}
async function abandonAndHome(){
 if(ui.active&&!window.confirm('¿Abandonar la partida? No se guardará una puntuación en el ranking.'))return;
 if(ui.game&&!ui.alreadyFinished){try{await ui.game.abandon();}catch(e){notify('No se pudo confirmar el abandono en nube: '+e.message);return;}}
 beginMainMenu();
}
async function openRanking(){soundUnlock();ui.audio.effect('button');show('ranking');ui.audio.music('menu');await loadRanking();}
async function loadRanking(){const root=$('ranking-content');root.textContent='Consultando clasificación en la nube…';if(!cloudConfigured()){root.innerHTML='<p>El ranking todavía no está conectado. Configura <strong>Supabase</strong> en <code>src/config.js</code> y ejecuta el archivo SQL siguiendo la guía. No se muestran puntuaciones ficticias.</p>';return;}
 try{
   const data=await new CloudGame().leaderboard();
   if(!Array.isArray(data)||data.length===0){root.textContent='La base de datos está conectada, pero aún no hay partidas finalizadas. Termina una partida para aparecer aquí.';return;}
   root.innerHTML='';for(const r of data.slice(0,10)){
      const line=document.createElement('div');line.className='rank-row';
      const p=document.createElement('span');p.className='rank-pos';p.textContent='#'+r.posicion;
      const a=document.createElement('span');a.className='rank-alias';a.textContent=r.alias;
      const sc=document.createElement('span');sc.className='rank-score';sc.textContent=Number(r.puntuacion).toLocaleString('es-MX');
      const m=document.createElement('span');m.className='rank-meta';m.textContent=`Nivel ${r.nivel_alcanzado} · ${r.resultado==='won'?'Victoria':'Derrota'}`;
      line.append(p,a,sc,m);root.append(line);
    }
 }catch(e){root.textContent='No fue posible consultar el ranking: '+e.message+' (puedes volver a intentar).';}
}
function openAudio(){soundUnlock();ui.audio.effect('button');$('music-volume').value=Math.round(ui.audio.musicVolume*100);$('effects-volume').value=Math.round(ui.audio.effectsVolume*100);$('music-value').textContent=Math.round(ui.audio.musicVolume*100)+' %';$('effects-value').textContent=Math.round(ui.audio.effectsVolume*100)+' %';$('mute-checkbox').checked=ui.audio.muted;modal('sound',true);}
async function restoreCloud(){
 if(!cloudConfigured()||!sessionStorage.getItem('memoryRushCloudSession'))return;
 try{
  const game=new CloudGame();const s=await game.restore();if(!s||s.result==='abandoned')return;
  ui.game=game;ui.mode='cloud';ui.active=!s.finished;ui.alreadyFinished=false;
  $('alias').value=s.alias;show('game');if(!ui.board)ui.board=new ThreeBoard($('three-stage'),flipCard);
  $('stage-loading').classList.add('hidden');applySnapshot(s);
  if(s.paused)modal('pause',true);
 }catch(e){notify('No se pudo restaurar la partida: '+e.message);}
}
function events(){
 $('start-form').addEventListener('submit',e=>{e.preventDefault();beginGame();});
 $('open-instructions').onclick=()=>{soundUnlock();ui.audio.effect('button');show('instructions');ui.audio.music('menu');};
 $('open-ranking').onclick=openRanking;$('refresh-ranking').onclick=loadRanking;
 for(const el of document.querySelectorAll('.back-home'))el.onclick=()=>{show('home');ui.audio.music('menu');};
 $('go-home').onclick=()=>{if($('screen-game').classList.contains('hidden'))beginMainMenu();else abandonAndHome();};
 $('pause-button').onclick=()=>setPause(true);$('resume-button').onclick=()=>setPause(false);
 $('abandon-button').onclick=abandonAndHome;
 $('replay-button').onclick=()=>{modal('result',false);show('home');beginGame(ui.mode==='local');};
 $('result-home-button').onclick=beginMainMenu;
 $('result-ranking-button').onclick=()=>{hideAllModals();openRanking();};
 $('sound-open').onclick=openAudio;$('pause-sound-button').onclick=openAudio;$('sound-close').onclick=()=>{modal('sound',false);ui.audio.effect('button');};
 for(const [range,output] of [['music-volume','music-value'],['effects-volume','effects-value']]){
  $(range).addEventListener('input',()=>{$(output).textContent=$(range).value+' %';ui.audio.setVolumes(Number($('music-volume').value)/100,Number($('effects-volume').value)/100);});
 }
 $('mute-checkbox').onchange=()=>{if($('mute-checkbox').checked!==ui.audio.muted)ui.audio.toggleMute();};
 window.addEventListener('keydown',e=>{
  if(document.activeElement?.tagName==='INPUT'&&document.activeElement.type!=='range')return;
  if(e.key.toLowerCase()==='m'){ui.audio.toggleMute();$('mute-checkbox').checked=ui.audio.muted;}
  if((e.key.toLowerCase()==='p'||e.key==='Escape')&&!$('screen-game').classList.contains('hidden')&&$('dialog-result').classList.contains('hidden')&&$('dialog-sound').classList.contains('hidden')){e.preventDefault();setPause(!ui.snapshot?.paused);}
 });
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&ui.active&&ui.snapshot?.status==='running')setPause(true);});
}
function startTimer(){if(ui.timer)clearInterval(ui.timer);let nextCloudPoll=0;ui.timer=setInterval(()=>{
 if(!ui.active||!ui.snapshot)return;
 if(ui.mode==='local') {const snap=ui.game.snapshot();applySnapshot(snap);return;}
 // Display only: the server remains authoritative for seconds and final scores.
 if(ui.snapshot.status==='running'){
   const estimate=Math.max(0,ui.lastRemaining-1);ui.lastRemaining=estimate;renderTimer(estimate);
   if(++nextCloudPoll>=1){nextCloudPoll=0;refreshState(true);}
 }
},1000);}
async function main(){cloudStatus();events();startTimer();await restoreCloud();}
main().catch(e=>notify('Error de inicio: '+e.message));
