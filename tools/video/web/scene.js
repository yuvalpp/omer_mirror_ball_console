import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
const W=1920,H=1080,D2R=Math.PI/180,q=new URLSearchParams(location.search);
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), mix=(a,b,t)=>a+(b-a)*t;
export const ss=(t,a,b)=>{const x=clamp((t-a)/(b-a));return x*x*x*(x*(6*x-15)+10)};
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(W,H);renderer.setPixelRatio(1);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.getElementById('stage').prepend(renderer.domElement);
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(30,W/H,20,12000);
const pm=new THREE.PMREMGenerator(renderer);
// ---- studio environment: soft boxes on warm grey
function softbox(){const s=new THREE.Scene();s.background=new THREE.Color(.62,.61,.59);
 const add=(x,y,z,w,h,i,c=0xffffff)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);s.add(m)};
 add(-6,2,6,5,7,5);add(7,1,3,3,8,3.2,0xfff1dd);add(0,-7,2,9,5,1.6);add(2,3,-8,8,4,2.4,0xdcefff);add(-8,-1,-2,2,6,2);add(0,8,0,12,12,.9);
 add(4,-3,7,1,5,3);return pm.fromScene(s,.015).texture}
const envStudio=softbox();
// ---- model
const world=new THREE.Group();world.rotation.x=-Math.PI/2;scene.add(world);
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const COL={Base:0xdcd8cc,Drum:0xe0a12f,Rotor:0x2f8a92,'Rotor cap':0x3d9ba3,'Pulley frame':0x3f98a0,Pulley:0xf1ede4,Hanger:0x256f77,'Cross pin':0xdc6137,'Motor gear':0xdc5a33,'Cord spool':0xdc6137,'Cord sleeve':0xf1ede4,Shell:0xe6e2d7,'Mirror ball':0xaab2b6,'Gear motor N20 with encoder':0xb9bfc3,'ESP32 board':0x1f6b4a,'Motor driver':0x8d2f3c,'Screw M3':0xb4babd,'Ceiling screw':0xb4babd,'Washer M4':0xc4c9cc};
const METAL=new Set(['Mirror ball','Gear motor N20 with encoder','Screw M3','Ceiling screw','Washer M4']);
const [meta,bin]=await Promise.all([fetch('model.json').then(r=>r.json()),fetch('model.bin').then(r=>r.arrayBuffer())]);
const geo=m=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(bin,m.pos[0],m.pos[1]),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(bin,m.nor[0],m.nor[1]),3));g.setIndex(new THREE.BufferAttribute(new Uint32Array(bin,m.idx[0],m.idx[1]),1));const n=m.pos[1]/3,c=new Float32Array(n*3).fill(1);if(m.ao){const a=new Uint8Array(bin,m.ao[0],n);for(let i=0;i<n;i++){const v=a[i]/255,k=.16+.84*Math.pow(v,1.25);c[3*i]=k;c[3*i+1]=k*(.97+.03*v);c[3*i+2]=k*(.93+.07*v)}}g.setAttribute('color',new THREE.BufferAttribute(c,3));return g};
const matFor=(p,o={})=>new THREE.MeshPhysicalMaterial({vertexColors:true,color:COL[p]??0x888888,roughness:METAL.has(p)?.34:.5,metalness:METAL.has(p)?.95:0,clearcoat:METAL.has(p)?0:.18,clearcoatRoughness:.5,...o});
export const parts=[];const G={};
for(const k of['fixed','turn','drum','travel','ga','gb']){G[k]=new THREE.Group();world.add(G[k])}
const g0a=V(67*Math.cos(-50*D2R),67*Math.sin(-50*D2R),0),g0b=V(67*Math.cos(130*D2R),67*Math.sin(130*D2R),0);G.ga.position.copy(g0a);G.gb.position.copy(g0b);
const groupOf=(p,i)=>{if(['Rotor','Rotor cap','Pulley frame','Pulley','Cord spool'].includes(p))return'turn';if(p=='Drum')return'drum';if(['Hanger','Cross pin','Mirror ball'].includes(p))return'travel';if(p=='Motor gear')return i?'gb':'ga';
 if(p=='Screw M3'){if(i<3||(i>=4&&i<16))return'turn';if(i==3)return'travel'}return'fixed'};
for(const m of meta){const g=groupOf(m.p,m.i),mat=matFor(m.p),h=new THREE.Group(),me=new THREE.Mesh(geo(m),mat);
 if(g=='ga')me.position.copy(g0a).negate();if(g=='gb')me.position.copy(g0b).negate();
 me.castShadow=me.receiveShadow=true;h.add(me);G[g].add(h);const o={p:m.p,i:m.i,h,me,mat,g,base:new THREE.Color(COL[m.p])};
 if(m.cut){const c=new THREE.Mesh(geo(m.cut),mat);c.castShadow=c.receiveShadow=true;c.visible=false;h.add(c);o.cut=c}parts.push(o)}
export const P=(p,i)=>parts.filter(o=>o.p==p&&(i===undefined||(Array.isArray(i)?i.includes(o.i):o.i==i)));
// ---- mirror ball: real tiles
const ball=new THREE.Group();ball.position.z=-152.3;G.travel.add(ball);
const core=new THREE.Mesh(new THREE.SphereGeometry(98.6,96,64),new THREE.MeshStandardMaterial({color:0x3a4044,roughness:.7}));ball.add(core);
export const tiles=[];{const s=9.6,R=99.4;let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647-.5};const n=Math.round(Math.PI*R/s);
 for(let r=0;r<n;r++){const th=(r+.5)*Math.PI/n;if(R*Math.sin(th)<13&&th<1)continue;const c=Math.max(3,Math.floor(2*Math.PI*R*Math.sin(th)/s));for(let k=0;k<c;k++){const a=2*Math.PI*(k+(r%2)*.5)/c;tiles.push({n:V(Math.sin(th)*Math.cos(a),Math.sin(th)*Math.sin(a),Math.cos(th)),j:[rnd()*.035,rnd()*.035]})}}
 tiles.R=R}
const mirrorMat=new THREE.MeshPhysicalMaterial({color:0xf4f8fa,metalness:1,roughness:.045,envMapIntensity:1.15});
const inst=new THREE.InstancedMesh(new THREE.BoxGeometry(9.0,9.0,1.4),mirrorMat,tiles.length);ball.add(inst);
{const M=new THREE.Matrix4(),up=V(0,0,1);tiles.forEach((t,i)=>{const e1=new THREE.Vector3().crossVectors(up,t.n).normalize(),e2=new THREE.Vector3().crossVectors(t.n,e1);const nn=t.n.clone().addScaledVector(e1,t.j[0]).addScaledVector(e2,t.j[1]).normalize();const x=new THREE.Vector3().crossVectors(e2,nn).normalize(),y=new THREE.Vector3().crossVectors(nn,x);M.makeBasis(x,y,nn);M.setPosition(t.n.clone().multiplyScalar(tiles.R));inst.setMatrixAt(i,M);t.nn=nn})}
// ---- lifting lines (rotor frame) and safety cord
const lineMat=new THREE.MeshStandardMaterial({color:0xf26a1b,roughness:.45,emissive:0xf26a1b,emissiveIntensity:.25}),cordMat=new THREE.MeshStandardMaterial({color:0xd3222a,roughness:.55,emissive:0xd3222a,emissiveIntensity:.15});
class Poly extends THREE.Curve{constructor(p){super();this.p=p;this.l=[0];for(let i=1;i<p.length;i++)this.l.push(this.l[i-1]+p[i].distanceTo(p[i-1]))}getPoint(t,o=new THREE.Vector3()){const s=t*this.l.at(-1);let a=0,b=this.l.length-1;while(b-a>1){const m=(a+b)>>1;this.l[m]<=s?a=m:b=m}const d=this.l[b]-this.l[a]||1;return o.lerpVectors(this.p[a],this.p[b],(s-this.l[a])/d)}getPointAt(t,o){return this.getPoint(t,o)}}
const tube=(mat,g)=>{const m=new THREE.Mesh(new THREE.BufferGeometry(),mat);m.castShadow=true;g.add(m);return m};
const lines=[0,1,2].map(()=>tube(lineMat,G.turn)),cord=tube(cordMat,G.turn);export const LR={v:.6};
const drop=L=>L*D2R*40;
function setLines(L){const top=[],n=60,a1=720-L,z=a=>-31.3+4.5*(a-65)/360;for(let i=0;i<=n;i++){const a=65+(a1-65)*i/n,r=a*D2R;top.push(V(40.35*Math.cos(r+L*D2R),40.35*Math.sin(r+L*D2R),z(a)))}
 for(let i=0;i<=8;i++){const a=(90-90*i/8)*D2R;top.push(V(40,26+5.4*Math.cos(a),-30.3+5.4*Math.sin(a)))}top.push(V(40,31.4,-49.6-drop(L)));
 lines.forEach((m,k)=>{m.geometry.dispose();m.geometry=new THREE.TubeGeometry(new Poly(top),220,LR.v,6,false);m.rotation.z=k*2*Math.PI/3})}
function setCord(L){const D=drop(L),h=11+D,N=3,A=Math.sqrt(Math.max(0,226**2-h*h))/(2*Math.PI*N),p=[];
 for(let i=0;i<=24;i++){const a=i/24*2*Math.PI;p.push(V(5.6*Math.cos(a),5.6*Math.sin(a),-4.4))}p.push(V(8.4,1,-6.8),V(9.2,1.5,-9.8));
 const n=150;for(let i=0;i<=n;i++){const u=i/n,e=Math.min(1,u*7,(1-u)*7),r=Math.min(14.4,A)*e+ (1-u)*0;const a=u*N*2*Math.PI;p.push(V(r*Math.cos(a)+(u<.14?(1-u/.14)*8:0),r*Math.sin(a),-11.4-h*u))}
 p.push(V(0,0,-28-D),V(0,0,-34.6-D));cord.geometry.dispose();cord.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p,false,'centripetal'),420,1.05,8,false)}
// ---- wires in the base
const wires=new THREE.Group();G.fixed.add(wires);
const wire=(pts,c,r)=>{const p=[];for(let i=0;i<pts.length-1;i++){const[a,b]=[pts[i],pts[i+1]],n=Math.max(2,Math.ceil(Math.abs(b[1]-a[1])/4));for(let k=0;k<n;k++){const t=k/n,rr=mix(a[0],b[0],t),an=mix(a[1],b[1],t)*D2R;p.push(V(rr*Math.cos(an),rr*Math.sin(an),mix(a[2],b[2],t)))}}const e=pts.at(-1);p.push(V(e[0]*Math.cos(e[1]*D2R),e[0]*Math.sin(e[1]*D2R),e[2]));const m=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p,false,'centripetal'),160,r,8,false),new THREE.MeshStandardMaterial({color:c,roughness:.5}));m.castShadow=true;wires.add(m);return m};
wire([[67,130,-53],[73,138,-50],[75,143,-34],[70,148,-12],[67.2,151,-7],[67.2,191,-7],[68,196,-6.5]],0x6b3fa8,1.7);
wire([[67,-50,-47],[73,-58,-44],[75,-63,-28],[70,-68,-11],[67.2,-71,-7],[67.2,-146,-7],[68,-151,-6.5]],0x1f63c9,1.7);
wire([[112,228,-12],[98,229,-9],[88,238,-7],[83,240,-6],[75,226,-6],[70,212,-6]],0xc62323,1.8);
// ---- ceiling, background, lights
const rad=(stops)=>{const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d'),g=x.createRadialGradient(256,256,0,256,256,256);stops.forEach(([a,b])=>g.addColorStop(a,b));x.fillStyle=g;x.fillRect(0,0,512,512);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t};
const ceil=new THREE.Group();scene.add(ceil);{const g=new THREE.PlaneGeometry(3600,3600),a=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:0xffffff,map:rad([[0,'rgba(250,248,243,1)'],[.35,'rgba(246,243,237,.95)'],[.75,'rgba(238,235,227,.45)'],[1,'rgba(232,229,220,0)']]),transparent:true,depthWrite:false,toneMapped:false})),b=new THREE.Mesh(g,new THREE.ShadowMaterial({opacity:.17,color:0x2a2418}));a.renderOrder=-2;b.renderOrder=-1;b.material.depthWrite=false;b.receiveShadow=true;for(const m of[a,b]){m.rotation.x=Math.PI/2;m.position.y=.3;ceil.add(m)}}
const key=new THREE.DirectionalLight(0xfff4e4,1.75);key.position.set(-420,-640,620);key.target.position.set(0,-120,0);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-420,right:420,top:420,bottom:-420,near:50,far:1900});key.shadow.radius=5;key.shadow.bias=-.0006;key.shadow.normalBias=.6;scene.add(key,key.target);
const fill=new THREE.DirectionalLight(0xdfeeff,.55);fill.position.set(500,-60,300);scene.add(fill);
// ---- party room
const room=new THREE.Group();scene.add(room);const RX=2100,RZ=2100,RY=-2500;
{const wt=(a,b)=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),g=x.createRadialGradient(128,110,10,128,128,190);g.addColorStop(0,a);g.addColorStop(1,b);x.fillStyle=g;x.fillRect(0,0,256,256);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t};const wm=c=>new THREE.MeshBasicMaterial({map:wt(...c),toneMapped:false});const pl=(w,h,c,pos,rot,rough=.95)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),wm(c));m.position.set(...pos);m.rotation.set(...rot);m.receiveShadow=true;room.add(m);return m};
 pl(2*RX,-RY,['#1a1e40','#0b0d20'],[0,RY/2,-RZ],[0,0,0]);pl(2*RZ,-RY,['#171b38','#0a0c1e'],[-RX,RY/2,0],[0,Math.PI/2,0]);pl(2*RZ,-RY,['#171b38','#0a0c1e'],[RX,RY/2,0],[0,-Math.PI/2,0]);pl(2*RX,2*RZ,['#20254a','#0d1026'],[0,0,0],[Math.PI/2,0,0]);pl(2*RX,2*RZ,['#1a1b33','#0b0c1b'],[0,RY,0],[-Math.PI/2,0,0]);
 const am=new THREE.HemisphereLight(0x8f9ae8,0x5a4a86,.9);room.add(am);room.am=am}
const PL=[{c:new THREE.Color(1,.40,.02),pos:V(-1500,-1500,1500)},{c:new THREE.Color(.16,.62,1),pos:V(1550,-1250,1300)}];
const aim=V(0,-355,0);
const glow=rad([[0,'rgba(255,255,255,1)'],[.45,'rgba(255,255,255,.85)'],[.75,'rgba(255,255,255,.28)'],[1,'rgba(255,255,255,0)']]);
const spotsM=new THREE.InstancedMesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:glow,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,toneMapped:false,color:0xffffff}),tiles.length*2);spotsM.frustumCulled=false;room.add(spotsM);
PL.forEach(l=>{const s=new THREE.SpotLight(l.c,1,0,2.75*D2R,.35,0);s.position.copy(l.pos);s.target.position.copy(aim);room.add(s,s.target);l.s=s;const d=l.pos.distanceTo(aim),g=new THREE.CylinderGeometry(118,16,d,48,1,true),m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:2,uniforms:{c:{value:l.c},k:{value:0}},vertexShader:'varying vec2 u;varying vec3 n,v;void main(){u=uv;n=normalMatrix*normal;vec4 p=modelViewMatrix*vec4(position,1.);v=p.xyz;gl_Position=projectionMatrix*p;}',fragmentShader:'varying vec2 u;varying vec3 n,v;uniform vec3 c;uniform float k;void main(){float f=pow(abs(dot(normalize(n),normalize(v))),1.6);gl_FragColor=vec4(c*k*f*mix(1.,.35,u.y),1.);}'}));m.position.copy(l.pos).lerp(aim,.5);m.quaternion.setFromUnitVectors(V(0,1,0),aim.clone().sub(l.pos).normalize());room.add(m);l.beam=m;l.d0=d});
let envParty=null;
function party(k){ // k = light level
 PL.forEach(l=>{l.s.intensity=9*k;l.beam.material.uniforms.k.value=.10*k});
 ball.updateWorldMatrix(true,false);const c=new THREE.Vector3().setFromMatrixPosition(ball.matrixWorld),qn=new THREE.Quaternion();ball.getWorldQuaternion(qn);
 aim.copy(c);PL.forEach(l=>{const d=l.pos.distanceTo(aim);l.s.target.position.copy(aim);l.beam.position.copy(l.pos).lerp(aim,.5);l.beam.scale.y=d/l.d0;l.beam.quaternion.setFromUnitVectors(V(0,1,0),aim.clone().sub(l.pos).normalize())});const n=new THREE.Vector3(),o=new THREE.Vector3(),d=new THREE.Vector3(),r=new THREE.Vector3(),M=new THREE.Matrix4(),col=new THREE.Color();let j=0;
 for(const l of PL)for(const t of tiles){n.copy(t.nn).applyQuaternion(qn);o.copy(t.n).applyQuaternion(qn).multiplyScalar(tiles.R).add(c);d.copy(o).sub(l.pos).normalize();const cs=-d.dot(n);
  if(((t.h??=Math.abs(t.j[0]*9173)%1))>.62)continue;let s=0;if(cs>.02&&o.y<-84){r.copy(d).addScaledVector(n,2*cs);let T=1e9,ax=0;const tx=(Math.sign(r.x)*RX-o.x)/r.x,ty=((r.y>0?0:RY)-o.y)/r.y,tz=(Math.sign(r.z)*RZ-o.z)/r.z;T=tx;ax=0;if(ty<T){T=ty;ax=1}if(tz<T){T=tz;ax=2}
   const x=o.x+r.x*T,y=o.y+r.y*T,z=o.z+r.z*T;if(!(ax==1&&r.y>0&&Math.hypot(x,z)<175)){const inc=[Math.abs(r.x),Math.abs(r.y),Math.abs(r.z)][ax],sz=16+T*.030,st=Math.min(3.2,1/Math.max(.2,inc));
    // tangent frame: long axis along the grazing direction
    const nn=V(ax==0?-Math.sign(r.x):0,ax==1?-Math.sign(r.y):0,ax==2?-Math.sign(r.z):0),e=r.clone().addScaledVector(nn,-r.dot(nn));if(e.lengthSq()<1e-6)e.set(ax==0?0:1,0,ax==0?1:0);e.normalize();const f=new THREE.Vector3().crossVectors(nn,e);
    M.makeBasis(e.multiplyScalar(sz*st),f.multiplyScalar(sz),nn);M.setPosition(x+nn.x*3,y+nn.y*3,z+nn.z*3);s=1;spotsM.setMatrixAt(j,M);col.copy(l.c).multiplyScalar(k*1.45*Math.sqrt(cs)*clamp(1700/T,.45,1.3)/st**.6);spotsM.setColorAt(j,col);j++}}}
 spotsM.count=j;spotsM.instanceMatrix.needsUpdate=true;if(spotsM.instanceColor)spotsM.instanceColor.needsUpdate=true}
function partyEnv(){const s=new THREE.Scene();s.background=new THREE.Color(.13,.14,.30);const B=(p,c,r,i)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(r,24,12),new THREE.MeshBasicMaterial({color:c.clone().multiplyScalar(i)}));m.position.copy(p).multiplyScalar(.004);s.add(m)};
 PL.forEach(l=>B(l.pos.clone().sub(aim),l.c,.85,26));let z=11;const rn=()=>{z=(z*16807)%2147483647;return z/2147483647};for(let i=0;i<70;i++){const a=rn()*6.283,h=rn()*1.7-.85,r=Math.sqrt(1-h*h),v=rn();B(V(2400*r*Math.cos(a),2400*h,2400*r*Math.sin(a)),new THREE.Color(.30+.25*v,.32+.2*v,.62+.3*v),.7+1.2*rn(),.08+.75*rn()**2)}for(let i=0;i<150;i++){const a=rn()*6.283,h=rn()*2-1,r=Math.sqrt(1-h*h);B(V(1900*r*Math.cos(a),1500*h,1900*r*Math.sin(a)),PL[i%2].c,.10+.12*rn(),3.2)}return pm.fromScene(s,0).texture}
// ---- composer with ambient occlusion
const rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4});
const comp=new EffectComposer(renderer,rt);const rp=new RenderPass(scene,cam);comp.addPass(rp);
const ao=new GTAOPass(scene,cam,W/2,H/2);ao.updateGtaoMaterial({radius:14,distanceExponent:1.4,thickness:8,scale:1.25,samples:12});ao.updatePdMaterial({lumaPhi:10,depthPhi:2,normalPhi:3,radius:8,radiusExponent:1.4,rings:2,samples:12});{const f=(ao._overrideVisibility?'_':'')+'overrideVisibility',o=ao[f].bind(ao);ao[f]=()=>{o();const V=ao._visibilityCache??ao._visibilityCache;scene.traverse(x=>{if(x.userData.noAO&&x.visible){ao.__h=(ao.__h||[]);ao.__h.push(x);x.visible=false}})};const g=(ao._restoreVisibility?'_':'')+'restoreVisibility',r=ao[g].bind(ao);ao[g]=()=>{r();(ao.__h||[]).forEach(x=>x.visible=true);ao.__h=[]}}
if(q.get('ao')=='1')comp.addPass(ao);comp.addPass(new OutputPass());
export const S={L:0,turn:0,explode:0};
export function pose(L,turn){S.L=L;S.turn=turn;G.turn.rotation.z=turn*D2R;G.travel.rotation.z=turn*D2R;G.travel.position.z=-drop(L);G.drum.rotation.z=(turn+L)*D2R;G.ga.rotation.z=-turn*114/20*D2R;G.gb.rotation.z=-(turn+L)*114/20*D2R;setLines(L);setCord(L)}
export const show=(o,v)=>o.forEach(x=>x.h.visible=v);
export function op(o,v){o.forEach(x=>{const m=x.mat;m.transparent=v<.999;m.needsUpdate=true;m.opacity=v;m.depthWrite=true;x.me.userData.noAO=v<.6;x.h.visible=v>.004;x.me.castShadow=v>.5;if(x.cut)x.cut.castShadow=v>.5})}
export function tint(o,k,c){o.forEach(x=>{x.mat.color.copy(x.base).lerp(new THREE.Color(c),k)})}
export function glowP(o,k,c){o.forEach(x=>{x.mat.emissive.set(c??x.base);x.mat.emissiveIntensity=k})}
export function off(o,x,y,z){o.forEach(p=>p.h.position.set(x,y,z))}
export function cutaway(v){parts.forEach(o=>{if(o.cut){o.me.visible=!v;o.cut.visible=v}})}
export function mode(m){const p=m=='party';room.visible=p;ceil.visible=m=='studio';key.visible=fill.visible=!p;renderer.toneMapping=p?THREE.ACESFilmicToneMapping:THREE.NeutralToneMapping;renderer.toneMappingExposure=p?1.05:1.06;ao.enabled=q.get('ao')=='1';
 if(p&&!envParty)envParty=partyEnv();scene.environment=p?envParty:envStudio;mirrorMat.envMapIntensity=p?3.6:1.15;scene.environmentIntensity=p?.42:.60;scene.background=p?new THREE.Color(0x05060d):null;renderer.setClearColor(0xe7e3da,1);scene.background=p?new THREE.Color(0x05060d):bg}
const bg=(()=>{const c=document.createElement('canvas');c.width=16;c.height=512;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,'#efece4');g.addColorStop(.55,'#e3dfd5');g.addColorStop(1,'#cfcabd');x.fillStyle=g;x.fillRect(0,0,16,512);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t})();
export function camera(az,el,dist,ty,fov=26,tx=0,tz=0,sx=0,sy=0){cam.fov=fov;cam.position.set(tx+dist*Math.cos(el*D2R)*Math.sin(az*D2R),ty+dist*Math.sin(el*D2R),tz+dist*Math.cos(el*D2R)*Math.cos(az*D2R));cam.up.set(0,1,0);cam.lookAt(tx,ty,tz);cam.setViewOffset(W,H,sx,sy,W,H);cam.updateProjectionMatrix();cam.updateMatrixWorld()}
export function project(x,y,z,g){world.updateMatrixWorld(true);const v=V(x,y,z);(g?G[g]:world).localToWorld(v);v.project(cam);return[(v.x+1)*W/2,(1-v.y)*H/2]}
export function reset(){parts.forEach(o=>{o.h.position.set(0,0,0);o.h.visible=true;o.mat.color.copy(o.base);o.mat.emissiveIntensity=0;if(o.mat.transparent){o.mat.transparent=false;o.mat.needsUpdate=true}o.me.userData.noAO=false;o.mat.opacity=1;o.mat.depthWrite=true;o.me.castShadow=true});cutaway(false);ball.visible=true;ball.position.set(0,0,-152.3);wires.visible=false;cord.visible=false;lines.forEach(l=>l.visible=true);LR.v=.6;lineMat.color.set(0xf26a1b);lineMat.emissiveIntensity=.25}
export const X={ball,wires,cord,lines,lineMat,cordMat,G,scene,cam,ceil,key,party,THREE};
export function render(){if(room.visible)renderer.render(scene,cam);else comp.render()}
