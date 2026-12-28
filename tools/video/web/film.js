import * as A from './scene.js';
const {ss,mix,clamp,P,X}=A,ov=document.getElementById('ov'),sv=document.getElementById('sv'),stage=document.getElementById('stage'),veil=document.getElementById('veil');
let html='',svg='';
const cap=(h,p,o,st='')=>{if(o>.003)html+=`<div class="cap" style="opacity:${o};transform:translateY(${(1-o)*14}px);${st}"><h1>${h}</h1>${p?`<p>${p}</p>`:''}</div>`};
const env=(t,a,b,f=.55)=>ss(t,a,a+f)*(1-ss(t,b-f*.8,b));
const lab=(pt,tx,ty,txt,o,side='r',c='#1d2a2d')=>{if(o<.003)return;const w=side=='r'?tx-14:tx+14;svg+=`<g opacity="${o}"><polyline points="${pt[0]},${pt[1]} ${w+(side=='r'?-34:34)},${ty} ${w},${ty}" fill="none" stroke="${c}" stroke-width="2.4"/><circle cx="${pt[0]}" cy="${pt[1]}" r="6" fill="${c}"/></g>`;html+=`<div class="lab" style="top:${ty}px;${side=='r'?`left:${tx}px`:`right:${1920-tx}px`};opacity:${o};color:${c}">${txt}</div>`};
const W0=['Screw M3','Ceiling screw','Washer M4'];
const boards=()=>[...P('ESP32 board'),...P('Motor driver')];
const topHW=()=>[...P('Ceiling screw'),...P('Washer M4')];
const spinAt=(t,t0,w=24,acc=1.2)=>{const x=Math.max(0,t-t0);return x<acc?w*x*x/(2*acc):w*(x-acc/2)};
const TEAL='#17767f',CORAL='#c2431f',GOLD='#a86a00',RED='#c01922',INK='#1d2a2d';
export const SC={
 party1:{d:8.4,f(t){A.mode('party');A.show(topHW(),false);A.show(boards(),false);X.lines.forEach(l=>l.visible=true);A.LR.v=.35;X.lineMat.color.set(0xcfd6e6);X.lineMat.emissiveIntensity=0;
   const L=290*ss(t,1.3,6.3),turn=spinAt(t,3.4,26,2.4);A.pose(L,turn+12);const u=ss(t,0,8.4);A.camera(mix(24,8,u),mix(-13,-9,u),mix(1420,1120,u),mix(-240,-300,u),44,0,0,250,20);X.party(ss(t,.3,1.6));
   stage.className='dark';cap('Orbit 3.1','כדור מראות שיורד מהתקרה, מסתובב, וחוזר למקומו',env(t,1.0,7.6));veil.style.opacity=1-ss(t,0,.7)}},
 lift:{d:8.2,f(t){A.mode('studio');A.show(topHW(),false);A.LR.v=.45;X.lineMat.color.set(0x6d777a);X.lineMat.emissiveIntensity=0;
   const L=290*(ss(t,.9,5.0)),turn=spinAt(t,4.6,24)+8;A.pose(L,turn);const u=ss(t,0,8.2);A.camera(mix(-26,-14,u),mix(-7,-5,u),1760,-228,23,0,0,250,-20);
   const y=-(252.4+202.5*L/290),a=A.project(128,0,0),b=A.project(128,0,y),x=a[0]+22,o=env(t,.7,7.9);
   svg+=`<g opacity="${o}" stroke="${TEAL}" stroke-width="3" fill="none"><path d="M${a[0]-6},${a[1]} H${x+12} M${b[0]-6},${b[1]} H${x+12} M${x},${a[1]+3} V${b[1]-3}"/><path fill="${TEAL}" stroke="none" d="M${x},${a[1]} l-7,18 h14z M${x},${b[1]} l-7,-18 h14z"/></g>`;
   html+=`<div class="lab" dir="rtl" style="left:${x+24}px;top:${(a[1]+b[1])/2}px;font-size:44px;color:${TEAL};opacity:${o}">${(-y/10).toFixed(0)} ס״מ</div>`;
   cap('ירידה של 20 ס״מ','סגור הוא תופס 25 ס״מ מהתקרה, ופתוח 45 ס״מ',env(t,.7,7.9))}},
 explode:{d:13.6,f(t){A.mode('studio');X.ceil.visible=false;A.show(topHW(),false);A.show(P('Screw M3'),false);A.show(P('Cord sleeve'),false);A.show(P('Cord spool'),false);X.lines.forEach(l=>l.visible=false);
   const e=ss(t,.7,3.6)*(1-ss(t,11.4,13.4)),u=ss(t,0,13.6);A.pose(0,0);
   A.off([...P('Base'),...boards(),...P('Gear motor N20 with encoder')],0,0,170*e);A.off(P('Gear motor N20 with encoder'),0,0,118*e);A.off(boards(),-40*e,-10*e,132*e);
   A.off(P('Rotor cap'),0,0,120*e);A.off(P('Motor gear'),0,0,84*e);A.off(P('Rotor'),0,0,52*e);A.off(P('Drum'),0,0,0);A.off([...P('Pulley frame'),...P('Pulley')],0,0,-44*e);A.off([...P('Hanger'),...P('Cross pin')],0,0,-92*e);A.off(P('Shell'),0,0,-150*e);A.off(P('Mirror ball'),0,0,-235*e);X.ball.position.z=-152.3-235*e;
   const sp=mix(-32,-20,u);A.camera(sp,mix(-2,10,ss(t,.5,3.6)),mix(1500,2080,e),mix(-120,-148,e),23,0,0,60,0);
   const z=(q,d=.55)=>env(t,q,11.4,d);const pr=(x,y,zz)=>A.project(x,y,zz);
   lab(pr(-80,-52,166),430,150,'בסיס, מוברג לתקרה',z(3.3),'l');lab(pr(-112,-52,112),430,268,'ESP32 ודרייבר',z(4.3),'l','#17583c');lab(pr(-50,-28,41),430,420,'רוטור',z(5.3),'l',TEAL);lab(pr(-52,-18,-74),430,560,'מסגרת עם 3 גלגלות',z(6.3),'l',TEAL);
   lab(pr(47,-55,84),1290,232,'שני מנועי N20',z(3.8));lab(pr(54,-20,-16),1290,378,'תוף לחוטים',z(5.8),'r',GOLD);lab(pr(26,-34,-138),1290,508,'מתלה',z(6.8),'r',TEAL);lab(pr(90,-30,-190),1290,628,'מעטפת',z(7.3));
   cap('15 חלקים מודפסים','כולם ב־PETG או ABS, על מדפסת ביתית',z(8.0),'width:560px;right:90px')}},
 spin:{d:10.4,f(t){A.mode('studio');mech();A.show(P('Mirror ball'),false);X.ball.visible=false;
   const w=26,turn=spinAt(t,.9,w,1);A.pose(0,turn);A.op([...P('Base')],.16);const u=ss(t,0,10.4);A.camera(mix(-46,-30,u),mix(-17,-11,u),500,-34,23,4,0,150,-10);
   const a=env(t,1.4,9.9),b=env(t,2.8,9.9);A.glowP([...P('Rotor')],.28*a);A.glowP(P('Drum'),.22*b);
   lab(A.project(38,-59,-40),1230,800,'מנוע א׳ מסובב את הרוטור',a,'r',TEAL);lab(A.project(-49,38,-46),430,850,'מנוע ב׳ מסובב את התוף',b,'l',GOLD);
   cap('שניהם באותה מהירות: סיבוב','הרוטור והתוף מסתובבים יחד, והכדור מסתובב במקום',env(t,4.2,10.0),'bottom:auto;top:84px')}},
 lower:{d:13.2,f(t){A.mode('studio');mech();
   const L=290*ss(t,1.4,6.8)-290*ss(t,8.6,12.4);A.pose(L,0);A.op([...P('Base')],mix(.16,.3,ss(t,2,5)));const u=ss(t,1.8,6.2)*(1-ss(t,9.4,12.9)*.75);A.camera(mix(-44,-32,ss(t,0,13)),mix(-17,-5,u),mix(500,1500,u),mix(-34,-205,u),23,6*(1-u),0,mix(200,260,u),0);
   A.LR.v=mix(.6,1.15,ss(t,.6,1.6));A.glowP(P('Drum'),.24*env(t,.3,12.9));
   const o=env(t,.9,5.0);lab(A.project(7.2,-50.3,-41.8),1190,640,'החוט נפרק מהתוף',env(t,.8,3.0),'r',CORAL);
   cap('רק מנוע ב׳: ירידה','התוף משחרר שלושה חוטים, והכדור יורד ישר',env(t,2.9,8.4));cap('ובכיוון ההפוך: עלייה','התוף אוסף את החוטים, עד מעצור מכני',env(t,8.8,13.0))}},
 cord:{d:11.2,f(t){A.mode('studio');A.show(P('Screw M3'),false);A.show(boards(),false);A.show(P('Gear motor N20 with encoder'),false);A.show(P('Motor gear'),false);A.show(P('Pulley'),false);A.show([P('Ceiling screw',0)[0],P('Ceiling screw',1)[0],P('Ceiling screw',2)[0],P('Washer M4',0)[0],P('Washer M4',1)[0],P('Washer M4',2)[0]],false);X.lines.forEach(l=>l.visible=false);X.ceil.visible=false;
   A.cutaway(true);X.cord.visible=true;const L=290*ss(t,3.2,8.2);A.pose(L,0);X.G.drum.rotation.z=0;const u=ss(t,3.4,8.0);A.camera(mix(-7,-3,ss(t,0,11)),mix(3,2,u),mix(470,1500,u),mix(-16,-205,u),23,0,0,mix(150,260,u),0);
   const c=A.project(-420,30,0.5),d=A.project(420,30,.5),e=A.project(0,30,46);svg+=`<g opacity=".9"><path d="M0,0H1920V${d[1]}L0,${c[1]}Z" fill="#b9b3a5" opacity=".5"/><line x1="0" x2="1920" y1="${c[1]}" y2="${d[1]}" stroke="${INK}" stroke-width="3"/></g>`;
   lab(A.project(2,0,14),1180,120,'בורג תקרה נפרד',env(t,1.0,4.3),'r',INK);lab(A.project(12.5,-3,-17),1400,600,'כבל ניילון, מקופל בסל',env(t,1.8,4.3),'r',RED);
   cap('כבל אבטחה נפרד','תלוי בבורג משלו ונקשר ישר לעין הכדור. נועד לתפוס אותו אם חוט או חלק מודפס נכשל',env(t,4.4,11.0))}},
 brain:{d:7.8,f(t){A.mode('studio');X.wires.visible=true;A.show(P('Shell'),false);A.show(topHW(),false);A.show([...P('Hanger'),...P('Mirror ball'),...P('Cross pin'),...P('Cord spool'),...P('Cord sleeve')],false);A.show(P('Screw M3',3),false);X.ball.visible=false;X.lines.forEach(l=>l.visible=false);
   A.pose(0,spinAt(t,1,24));const u=ss(t,0,7.8);A.camera(mix(-62,-44,u),mix(-52,-46,u),690,-14,23,0,0,170,0);
   lab(A.project(-80,-28,-30),380,330,'בקר ESP32',env(t,1.0,7.4),'l','#17583c');lab(A.project(-68,-72,-9),1010,130,'רק 5V נכנס למכשיר',env(t,2.0,7.4),'r',RED);
   cap('נשלט מהטלפון','ESP32 מחשב את שני המנועים, והחוטים יושבים בתפסנים מודפסים',env(t,2.4,7.6),'width:620px')}},
 party2:{d:8.2,f(t){A.mode('party');A.show(topHW(),false);A.show(boards(),false);A.LR.v=.35;X.lineMat.color.set(0xcfd6e6);X.lineMat.emissiveIntensity=0;A.pose(290,150+24*t);const u=ss(t,0,8.2);A.camera(mix(-34,-20,u),mix(-6,-10,u),mix(760,1250,u),mix(-330,-300,u),mix(40,46,u),0,0,mix(200,250,u),0);X.party(ss(t,0,.5));
   stage.className='dark';cap('Orbit 3.1','הדמיה ממוחשבת לפי מודל התכנון. אב הטיפוס עוד לא נבנה',env(t,1.0,9.5),'width:900px');veil.style.opacity=ss(t,7.3,8.15)}},
};
function mech(){A.show(P('Shell'),false);A.show(topHW(),false);A.show(P('Screw M3',[16,17,18,19,20,21,22,23,24]),false);A.show(boards(),false)}
{const c=document.createElement('canvas');c.width=1920;c.height=1080;const x=c.getContext('2d'),d=x.createImageData(1920,1080);let z=5;for(let i=0;i<d.data.length;i+=4){z=(z*1103515245+12345)&0x7fffffff;const v=(z>>16)&1?255:0;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=(z>>8)%6}x.putImageData(d,0,0);c.style.cssText='position:absolute;inset:0';stage.insertBefore(c,sv)}
const FPS=30;
window.scenes=Object.fromEntries(Object.entries(SC).map(([k,v])=>[k,Math.round(v.d*FPS)]));
window.draw=(k,t)=>{html=svg='';stage.className='';veil.style.opacity=0;A.reset();SC[k].f(t);A.render();ov.innerHTML=html;sv.innerHTML=svg};
await document.fonts.load('700 40px H','א A');await document.fonts.load('400 40px H','א A');
window.ready=true;
