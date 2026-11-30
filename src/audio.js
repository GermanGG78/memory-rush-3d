const audioList={
 menu:'musica/menu_loop.ogg',playing:'musica/partida_loop.ogg',won:'musica/victoria.ogg',lost:'musica/derrota.ogg',
 button:'efectos/boton.ogg',flip:'efectos/carta_voltear.ogg',match:'efectos/pareja_correcta.ogg',mismatch:'efectos/pareja_incorrecta.ogg',
 ticking:'efectos/cronometro_urgente.ogg',level:'efectos/nivel_completado.ogg',pause:'efectos/pausa.ogg',resume:'efectos/reanudar.ogg'
};
export class AudioManager{
 constructor(){
  let saved={};try{saved=JSON.parse(localStorage.getItem('memoryRushAudio')||'{}')}catch{}
  this.musicVolume=saved.musicVolume??0.28;this.effectsVolume=saved.effectsVolume??0.58;this.muted=!!saved.muted;
  this.tracks={};this.current=null;this.unlocked=false;
  for(const [key,path] of Object.entries(audioList)){
    const a=new Audio(`./assets/audio/${path}`);a.preload='none';a.loop=key==='menu'||key==='playing';this.tracks[key]=a;
  }this.syncVolume();
 }
 unlock(){this.unlocked=true;}
 save(){try{localStorage.setItem('memoryRushAudio',JSON.stringify({musicVolume:this.musicVolume,effectsVolume:this.effectsVolume,muted:this.muted}))}catch{}}
 syncVolume(){for(const [key,a] of Object.entries(this.tracks))a.volume=this.muted?0:(['menu','playing','won','lost'].includes(key)?this.musicVolume:this.effectsVolume);this.save();}
 setVolumes(music,effects){this.musicVolume=Math.max(0,Math.min(1,music));this.effectsVolume=Math.max(0,Math.min(1,effects));this.syncVolume();}
 toggleMute(){this.muted=!this.muted;this.syncVolume();return this.muted;}
 stopMusic(){for(const key of ['menu','playing','won','lost']){const a=this.tracks[key];a.pause();if(key!==this.current)try{a.currentTime=0}catch{}}this.current=null;}
 music(key){if(!this.unlocked)return; if(this.current===key&&!this.tracks[key].paused)return;this.stopMusic();const a=this.tracks[key];if(!a)return;this.current=key;try{a.currentTime=0}catch{}a.play().catch(()=>{});}
 effect(key){if(!this.unlocked)return;const original=this.tracks[key];if(!original)return;try{original.pause();original.currentTime=0;original.play().catch(()=>{});}catch{}}
 pauseMusic(){if(this.current)this.tracks[this.current].pause();}
 resumeMusic(){if(this.current&&this.unlocked)this.tracks[this.current].play().catch(()=>{});}
}
