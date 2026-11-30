/** Memory Rush 3D - pure local practice engine, mirrors cloud rules. */
export const LEVELS = Object.freeze([
  Object.freeze({level:1, name:'Fácil', rows:4, cols:4, pairs:8, seconds:120}),
  Object.freeze({level:2, name:'Medio', rows:6, cols:6, pairs:18, seconds:270}),
  Object.freeze({level:3, name:'Difícil', rows:8, cols:8, pairs:32, seconds:720})
]);
export function calculateScore(correct, mistakes, bonusSeconds) {
  return Math.max(0, 100 * correct - 20 * mistakes + 2 * bonusSeconds);
}
export function createDeck(pairs, rng = Math.random) {
  if (!Number.isInteger(pairs) || pairs < 1 || pairs > 32) throw Error('Número de parejas inválido');
  const values = Array.from({length:pairs * 2}, (_, i) => Math.floor(i / 2) + 1);
  for(let i=values.length-1;i>0;i--) {
    const j=Math.floor(rng()*(i+1));
    [values[i],values[j]]=[values[j],values[i]];
  }
  return values;
}
export function validateAlias(value) {
  return typeof value === 'string' && /^[a-zA-ZáéíóúÁÉÍÓÚñÑ0-9_ ]{3,20}$/.test(value.trim());
}
export class LocalGame {
  constructor({clock=()=>Date.now(), rng=Math.random}={}) {
    this.clock=clock; this.rng=rng; this.mode='local'; this.session_id=null;
    this.reset();
  }
  reset() {
    this.level=1; this.correct=0; this.mistakes=0; this.bonus=0;
    this.status='menu'; this.deck=[]; this.matched=[]; this.first=-1;
    this.lockUntil=0; this.mismatch=[]; this.pauseAt=null;
    this.deadline=0; this.result=null;
  }
  begin(alias='Invitado') {
    if (!validateAlias(alias)) throw Error('Usa un alias de 3 a 20 caracteres (letras, números, espacio o _).');
    this.reset(); this.alias=alias.trim(); this.status='running'; this._loadLevel(1);
    return this.snapshot();
  }
  _loadLevel(level) {
    const cfg=LEVELS[level-1]; this.level=level; this.deck=createDeck(cfg.pairs,this.rng);
    this.matched=[]; this.first=-1; this.lockUntil=0; this.mismatch=[];
    this.deadline=this.clock()+cfg.seconds*1000;
  }
  _clockTime() {return this.status==='paused' ? this.pauseAt : this.clock();}
  _leftMs() {return Math.max(0, this.deadline-this._clockTime());}
  _expire() {
    if(this.status==='running' && this._leftMs()<=0) {
      this.status='lost';this.result='lost';this.first=-1;this.mismatch=[];
    }
  }
  snapshot() {
    this._expire();
    const now=this._clockTime();
    if(now>=this.lockUntil) this.mismatch=[];
    const shown=[...this.matched];
    if(this.first>=0)shown.push(this.first);
    if(this.mismatch.length)shown.push(...this.mismatch);
    const revealed=[...new Set(shown)].map(index=>({index,symbol:this.deck[index]}));
    return {
      mode:'local',session_id:null,alias:this.alias||'',level:this.level,
      pairs_total:LEVELS[this.level-1].pairs,cards_count:this.deck.length,
      seconds_left:Math.ceil(this._leftMs()/1000),
      seconds_exact:this._leftMs()/1000,
      score:calculateScore(this.correct,this.mistakes,this.bonus),correct:this.correct,
      mistakes:this.mistakes,bonus:this.bonus,matched:[...this.matched],revealed,
      first_index:this.first>=0?this.first:null,
      paused:this.status==='paused',finished:['won','lost','abandoned'].includes(this.status),
      result:this.result,status:this.status
    };
  }
  flip(index) {
    this._expire(); const now=this.clock();
    if(this.status!=='running' || now<this.lockUntil || !Number.isInteger(index) || index<0 || index>=this.deck.length || this.matched.includes(index) || this.first===index) {
      return {...this.snapshot(),event:'ignored'};
    }
    if(this.first<0) {
      this.first=index;
      return {...this.snapshot(),event:'first',card_index:index,card_symbol:this.deck[index]};
    }
    const prev=this.first; this.first=-1;
    const same=this.deck[prev]===this.deck[index];
    if(same) {
      this.matched.push(prev,index);this.correct++;
      if(this.matched.length===this.deck.length) {
        this.bonus+=Math.floor(this._leftMs()/1000);
        if(this.level===3) {
          this.status='won';this.result='won';
          return {...this.snapshot(),event:'won',card_index:index,card_symbol:this.deck[index],other_index:prev,other_symbol:this.deck[prev]};
        }
        const prevLevel=this.level; this._loadLevel(this.level+1);
        return {...this.snapshot(),event:'level_complete',completed_level:prevLevel};
      }
      return {...this.snapshot(),event:'match',card_index:index,card_symbol:this.deck[index],other_index:prev,other_symbol:this.deck[prev]};
    }
    this.mistakes++; this.lockUntil=now+(this.level===3?1500:900);this.mismatch=[prev,index];
    return {...this.snapshot(),event:'mismatch',card_index:index,card_symbol:this.deck[index],other_index:prev,other_symbol:this.deck[prev]};
  }
  pause() {
    this._expire();
    if(this.status==='running') {this.pauseAt=this.clock();this.status='paused';}
    return {...this.snapshot(),event:'paused'};
  }
  resume() {
    if(this.status==='paused') {
      const diff=this.clock()-this.pauseAt;
      this.deadline+=diff;
      if(this.lockUntil>this.pauseAt)this.lockUntil+=diff;
      this.pauseAt=null;this.status='running';
    }
    return {...this.snapshot(),event:'resumed'};
  }
  abandon() {this.status='abandoned';this.result='abandoned';return {...this.snapshot(),event:'abandoned'};}
  async state() {return this.snapshot();}
  async start(alias) {return this.begin(alias);}
  async leaderboard() {throw Error('El ranking requiere conexión real a Supabase.');}
}
