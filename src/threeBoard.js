import * as THREE from 'three';

const palette=['#51e6c5','#fcbf70','#78aaf2','#df91fa','#ff879b','#93e399','#f8d56d','#8cddd3'];
const geom = new THREE.BoxGeometry(0.98,1.19,0.14);
const SIDE = new THREE.MeshStandardMaterial({color:0x375d7a,roughness:.42,metalness:.12});
const BASE = new THREE.MeshStandardMaterial({color:0x1f3553,roughness:.4,metalness:.15});

function drawingTexture(value,back=false){
  const c=document.createElement('canvas');c.width=256;c.height=312;const x=c.getContext('2d');
  const grd=x.createLinearGradient(0,0,256,312);
  if(back){grd.addColorStop(0,'#2c728a');grd.addColorStop(.6,'#193953');grd.addColorStop(1,'#122946');}
  else{grd.addColorStop(0,'#f6fbff');grd.addColorStop(1,'#cedfeb');}
  x.fillStyle=grd;x.fillRect(0,0,256,312);
  x.strokeStyle=back?'#80dfe0':'#4b657e';x.lineWidth=10;x.strokeRect(16,16,224,280);
  x.strokeStyle=back?'#4388a0':'#c1d1de';x.lineWidth=3;x.strokeRect(29,29,198,254);
  if(back){
    x.translate(128,155);x.rotate(Math.PI/4);x.fillStyle='#78edcd';x.shadowColor='#4cf9d3';x.shadowBlur=30;x.fillRect(-38,-38,76,76);x.shadowBlur=0;
    x.fillStyle='#174461';x.fillRect(-27,-27,54,54);x.rotate(-Math.PI/4);x.fillStyle='#aaf6dd';x.font='bold 60px Arial';x.textAlign='center';x.textBaseline='middle';x.fillText('?',0,4);
  }else{
    const color=palette[(value-1)%palette.length];
    x.fillStyle=color;x.strokeStyle='#375774';x.lineWidth=5;
    const shape=(value-1)%5;
    if(shape===0){x.beginPath();x.arc(128,113,55,0,Math.PI*2);x.fill();x.stroke();}
    if(shape===1){x.beginPath();x.moveTo(128,54);x.lineTo(192,169);x.lineTo(64,169);x.closePath();x.fill();x.stroke();}
    if(shape===2){x.save();x.translate(128,115);x.rotate(Math.PI/4);x.fillRect(-45,-45,90,90);x.strokeRect(-45,-45,90,90);x.restore();}
    if(shape===3){x.beginPath();for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5, r=i%2?26:61;const px=128+Math.cos(a)*r,py=112+Math.sin(a)*r;i?x.lineTo(px,py):x.moveTo(px,py)}x.closePath();x.fill();x.stroke();}
    if(shape===4){x.beginPath();for(let i=0;i<6;i++){const a=-Math.PI/2+i*Math.PI/3;const px=128+Math.cos(a)*59,py=112+Math.sin(a)*59;i?x.lineTo(px,py):x.moveTo(px,py)}x.closePath();x.fill();x.stroke();}
    x.fillStyle='#1e3c5a';x.font='bold 82px Arial';x.textAlign='center';x.textBaseline='middle';x.fillText(String(value).padStart(2,'0'),128,239);
  }
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t;
}

export class ThreeBoard{
  constructor(container,onPick){
    this.container=container;this.onPick=onPick;this.scene=new THREE.Scene();this.scene.background=null;
    this.camera=new THREE.OrthographicCamera(-10,10,10,-10,0.01,100);
    this.camera.position.set(0,1.4,25);this.camera.lookAt(0,0,0);
    this.renderer=new THREE.WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'});
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));this.renderer.outputColorSpace=THREE.SRGBColorSpace;
    this.container.appendChild(this.renderer.domElement);
    const amb=new THREE.AmbientLight(0xe8f9ff,2.0);this.scene.add(amb);
    const key=new THREE.DirectionalLight(0x95f9e6,3.2);key.position.set(-6,12,12);this.scene.add(key);
    const fill=new THREE.DirectionalLight(0x619fff,1.0);fill.position.set(9,-5,12);this.scene.add(fill);
    this.cardGroup=new THREE.Group();this.scene.add(this.cardGroup);
    this.faceMaterials=Array.from({length:32},(_,i)=>new THREE.MeshStandardMaterial({map:drawingTexture(i+1),roughness:.44,metalness:.06}));
    this.backMaterial=new THREE.MeshStandardMaterial({map:drawingTexture(0,true),roughness:.36,metalness:.12});
    this.cardMeshes=[];this.cardCount=0;this.currentLevel=0;
    this.ray=new THREE.Raycaster();this.cursor=new THREE.Vector2();this.hoverIndex=null;
    this.canvas=this.renderer.domElement;
    this.canvas.addEventListener('pointerdown',e=>this.pick(e));this.canvas.addEventListener('pointermove',e=>this.hover(e));
    this.canvas.addEventListener('pointerleave',()=>{this.hoverIndex=null;this.canvas.style.cursor='default'});
    this.resizeObserver=new ResizeObserver(()=>this.resize());this.resizeObserver.observe(container);this.resize();
    this._running=true;this.lastTime=performance.now();this.loop=this.loop.bind(this);requestAnimationFrame(this.loop);
  }
  resize(){
    const w=Math.max(1,this.container.clientWidth),h=Math.max(1,this.container.clientHeight);
    this.renderer.setSize(w,h,false);
    const aspect=w/h;
    const rows=this.currentLevel? [4,6,8][this.currentLevel-1] : 4;
    const cols=rows;
    const neededW=cols*1.18+2,neededH=rows*1.31+1.5;
    const visibleH=Math.max(neededH,neededW/aspect);
    const visibleW=visibleH*aspect;
    this.camera.left=-visibleW/2;this.camera.right=visibleW/2;this.camera.top=visibleH/2;this.camera.bottom=-visibleH/2;
    this.camera.updateProjectionMatrix();
  }
  clear(){for(const mesh of this.cardMeshes)this.cardGroup.remove(mesh);this.cardMeshes=[];this.cardCount=0;this.currentLevel=0;this.resize();}
  build(snapshot){
    const n=snapshot.cards_count;const side=Math.sqrt(n);if(!Number.isInteger(side))throw Error('Tablero no cuadrado');
    for(const mesh of this.cardMeshes)this.cardGroup.remove(mesh);
    this.cardMeshes=[];this.cardCount=n;this.currentLevel=snapshot.level;
    for(let i=0;i<n;i++){
      // Back is face +Z; when rotated to PI, face -Z becomes visible.
      const face=this.faceMaterials[(i%32)];
      const mesh=new THREE.Mesh(geom,[SIDE,SIDE,SIDE,SIDE,this.backMaterial,face]);
      const col=i%side,row=Math.floor(i/side);
      mesh.position.set((col-(side-1)/2)*1.17,((side-1)/2-row)*1.32,0);
      mesh.userData={index:i,target:0,isMatched:false,symbol:null};
      this.cardGroup.add(mesh);this.cardMeshes.push(mesh);
    }
    this.resize();
  }
  setState(snapshot){
    if(this.cardCount!==snapshot.cards_count||this.currentLevel!==snapshot.level)this.build(snapshot);
    const revealed=new Map((snapshot.revealed||[]).map(obj=>[obj.index,obj.symbol]));
    const matched=new Set(snapshot.matched||[]);
    for(const mesh of this.cardMeshes){
      const index=mesh.userData.index;const symbol=revealed.get(index);
      if(symbol!==undefined){mesh.material[5]=this.faceMaterials[symbol-1];mesh.userData.symbol=symbol;}
      mesh.userData.target=revealed.has(index)?Math.PI:0;
      mesh.userData.isMatched=matched.has(index);
      mesh.material[2]=mesh.userData.isMatched ? this.faceMaterials[0] : SIDE;
    }
  }
  _hit(event){
    const rect=this.canvas.getBoundingClientRect();if(rect.width===0||rect.height===0)return null;
    this.cursor.x=((event.clientX-rect.left)/rect.width)*2-1;
    this.cursor.y=-((event.clientY-rect.top)/rect.height)*2+1;
    this.ray.setFromCamera(this.cursor,this.camera);
    return this.ray.intersectObjects(this.cardMeshes,false)[0]?.object||null;
  }
  pick(event){const hit=this._hit(event);if(hit&&!hit.userData.isMatched)this.onPick(hit.userData.index);}
  hover(event){const hit=this._hit(event);this.hoverIndex=hit&&!hit.userData.isMatched?hit.userData.index:null;this.canvas.style.cursor=this.hoverIndex===null?'default':'pointer';}
  loop(time){if(!this._running)return;const dt=Math.min(.06,(time-this.lastTime)/1000);this.lastTime=time;
    for(const mesh of this.cardMeshes){
      // Set a unique target for either state; choose the shortest smooth rotation.
      const target=mesh.userData.target;
      const diff=target-mesh.rotation.y;
      mesh.rotation.y+=diff*Math.min(1,dt*13);
      const hover=this.hoverIndex===mesh.userData.index&&!mesh.userData.isMatched;
      mesh.position.z+=( (hover?.18:0)-(mesh.position.z))*Math.min(1,dt*12);
      const s=mesh.userData.isMatched?1.01:1;
      mesh.scale.setScalar(s);
    }
    this.renderer.render(this.scene,this.camera);requestAnimationFrame(this.loop);
  }
  dispose(){this._running=false;this.resizeObserver.disconnect();this.renderer.dispose();this.container.removeChild(this.canvas);}
}
