import test from 'node:test';
import assert from 'node:assert/strict';
import {LEVELS,LocalGame,createDeck,calculateScore,validateAlias} from '../src/engine.js';
function setUp(){let time=0;const game=new LocalGame({clock:()=>time,rng:()=>.57});return {game,advance:ms=>time+=ms};}
function findPair(game){const a=game.deck;for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++)if(a[i]===a[j]&&!game.matched.includes(i)&&!game.matched.includes(j))return [i,j];throw Error('No pair available');}
function findMismatch(game){const a=game.deck;for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++)if(a[i]!==a[j])return [i,j];}
test('07: define tres tableros y relojes correctos',()=>{assert.deepEqual(LEVELS.map(l=>[l.rows,l.cols,l.pairs,l.seconds]),[[4,4,8,120],[6,6,18,270],[8,8,32,720]]);});
test('regla: dos cartas idénticas por cada símbolo en 8/18/32 parejas',()=>{for(const n of [8,18,32]){const deck=createDeck(n,()=>.52);assert.equal(deck.length,2*n);for(let v=1;v<=n;v++)assert.equal(deck.filter(x=>x===v).length,2);}});
test('alias: 3-20 caracteres, caracteres permitidos',()=>{assert.equal(validateAlias('Germán_01'),true);for(const v of ['AB','a'.repeat(21),'Mal<script>',''])assert.equal(validateAlias(v),false);});
test('puntuación exacta y mínimo 0',()=>{assert.equal(calculateScore(8,3,40),820);assert.equal(calculateScore(0,90,0),0);assert.equal(calculateScore(58,0,1110),8020);});
test('RF02: primera carta visible, duplicada ignorada',()=>{const {game}=setUp();game.begin('Test_01');const s=game.flip(0);assert.equal(s.event,'first');assert.deepEqual(s.revealed,[{index:0,symbol:game.deck[0]}]);assert.equal(game.flip(0).event,'ignored');assert.equal(game.correct,0);});
test('RF02: pareja correcta permanece descubierta y suma 100',()=>{const {game}=setUp();game.begin('Test_01');const [a,b]=findPair(game);game.flip(a);let s=game.flip(b);assert.equal(s.event,'match');assert.equal(s.score,100);assert.deepEqual(s.matched,[a,b]);assert.equal(game.flip(a).event,'ignored');});
test('RF02: error resta 20 sin puntos negativos; bloqueo de 900 ms',()=>{const {game,advance}=setUp();game.begin('Test_01');const [a,b]=findMismatch(game);game.flip(a);let s=game.flip(b);assert.equal(s.event,'mismatch');assert.equal(s.score,0);assert.equal(s.revealed.length,2);assert.equal(game.flip(2).event,'ignored');advance(899);assert.equal(game.flip(3).event,'ignored');advance(2);assert.equal(game.snapshot().revealed.length,0);});
test('P/Esc: pausa congela el reloj y reanudación conserva estado',()=>{const {game,advance}=setUp();game.begin('Test_01');advance(10000);const before=game.pause();assert.equal(before.seconds_left,110);advance(300000);assert.equal(game.snapshot().seconds_left,110);const after=game.resume();assert.equal(after.seconds_left,110);advance(1000);assert.equal(game.snapshot().seconds_left,109);});
test('victoria: 58 parejas, avanza 1->2->3, conserva puntuación y bonifica segundos enteros',()=>{const {game,advance}=setUp();game.begin('Test_01');let count=0;for(let level=1;level<=3;level++){const total=LEVELS[level-1].pairs;for(let i=0;i<total;i++){const pair=findPair(game);game.flip(pair[0]);const response=game.flip(pair[1]);count++;if(i===total-1){assert.equal(response.event,level===3?'won':'level_complete');}}}assert.equal(count,58);assert.equal(game.snapshot().result,'won');assert.equal(game.snapshot().score,8020);});
test('derrota al llegar a cero sin terminar todas las parejas',()=>{const {game,advance}=setUp();game.begin('Test_01');advance(120000);const s=game.snapshot();assert.equal(s.status,'lost');assert.equal(s.score,0);assert.equal(game.flip(0).event,'ignored');});
test('abandono no se considera victoria o derrota; sin puntaje en ranking',()=>{const {game}=setUp();game.begin('Test_01');assert.equal(game.abandon().result,'abandoned');assert.equal(game.snapshot().finished,true);});
test('reiniciar vuelve a nivel 1 y borra contadores',()=>{const {game}=setUp();game.begin('Test_01');let [a,b]=findPair(game);game.flip(a);game.flip(b);assert.equal(game.correct,1);let s=game.begin('Test_01');assert.equal(s.level,1);assert.equal(s.correct,0);assert.equal(s.mistakes,0);});
test('última pareja con 0.2s restantes añade 0 segundos extra y completa',()=>{const {game,advance}=setUp();game.begin('Test_01');for(let i=0;i<7;i++){let [a,b]=findPair(game);game.flip(a);game.flip(b);}advance(119800);const [a,b]=findPair(game);game.flip(a);const s=game.flip(b);assert.equal(s.event,'level_complete');assert.equal(s.bonus,0);assert.equal(s.level,2);});

test('balance: nivel 3 conserva 8x8, dispone de 720 segundos y revela errores 1.5 s',()=>{
 const {game,advance}=setUp(); game.begin('Test_01');
 for(let level=1;level<=2;level++){
  for(let i=0;i<LEVELS[level-1].pairs;i++){
   const [a,b]=findPair(game);game.flip(a);game.flip(b);
  }
 }
 assert.equal(game.level,3);
 assert.equal(game.snapshot().seconds_left,720);
 const [a,b]=findMismatch(game);
 game.flip(a); const result=game.flip(b);
 assert.equal(result.event,'mismatch');
 advance(1499);
 assert.equal(game.snapshot().revealed.length,2);
 assert.equal(game.flip(1).event,'ignored');
 advance(2);
 assert.equal(game.snapshot().revealed.length,0);
});

test('balance: tabla de puntuaciones admite máximo teórico de 8020',()=>{
 const sum=LEVELS.reduce((n,cfg)=>n+cfg.seconds,0);
 const totalPairs=LEVELS.reduce((n,cfg)=>n+cfg.pairs,0);
 assert.equal(calculateScore(totalPairs,0,sum),8020);
});
