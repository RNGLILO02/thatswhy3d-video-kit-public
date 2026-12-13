import {loaded,photo} from './photo'
import {G,S,PI,min,max,cos,sin,lerp,rnd,clamp} from './model'
import {render3d,flareOrigin} from './studio'
const can=document.querySelector('#output'),ctx=can.getContext('2d',{alpha:false})
const W=1080,H=1920,white='#fffaf1',aqua='#85ffe0',night='#061721'
let beats=[
 [0,'Up close','DENTAL PROCEDURES',1],
 [1,'Extraction','01 / 02',5],
 [2,'Grip','01   EXTRACTION'],
 [3.5,'Loosen','01   EXTRACTION'],
 [4.5,'Lift','01   EXTRACTION'],
 [6,'Heal','01   EXTRACTION'],
 [7.5,'Filling','02 / 02',10],
 [8.5,'Detect','02   FILLING',11],
 [9.5,'Inspect','02   FILLING'],
 [10.5,'Remove decay','02   FILLING'],
 [12,'Fill','02   FILLING'],
 [13.5,'Cure','02   FILLING'],
 [14.5,'Polish','02   FILLING'],
 [15.5,'Two procedures','One smile']
]
const q={t:0}
const tl=window.adTimeline=gsap.timeline({paused:true})
tl.to(q,{t:18.5,duration:18.5,ease:'none'},0)
for(let b of beats){
 let [start,title]=b
 let enter=b.anim={title:1,accent:1,kicker:1}
 tl.from(enter,{title:0,duration:.266,ease:'expo.out'},start+.02)
 tl.from(enter,{accent:0,duration:.28,ease:'back.out(1.6)'},start+.116)
 tl.from(enter,{kicker:0,duration:.22,ease:'power2.out'},start+.055)
}
let grain=document.createElement('canvas');grain.width=grain.height=512
let ng=grain.getContext('2d'),noise=ng.createImageData(512,512)
for(let i=0;i<noise.data.length;i+=4){let k=(rnd()+rnd())*127.5;noise.data.set([k,k,k,255],i)}
ng.putImageData(noise,0,0)
const pattern=ctx.createPattern(grain,'repeat')
function rect(color,x=0,y=0,w=W,h=H){ctx.fillStyle=color;ctx.fillRect(x,y,w,h)}
function glow(x,y,w,h,rgb,opacity){
 if(opacity<.002)return
 ctx.save();ctx.globalCompositeOperation='screen';ctx.translate(x,y);ctx.scale(w,h)
 let grd=ctx.createRadialGradient(0,0,0,0,0,1)
 for(let [p,v] of [[0,1],[.22,.64],[.63,.127],[1,0]])grd.addColorStop(p,'rgba('+rgb+','+opacity*v+')')
 rect(grd,-1,-1,2,2);ctx.restore()
}
function glint(x,y,i,sz=1){
 if(i<.002)return
 glow(x,y,390*sz,3.8*sz,'146,232,255',i*.66)
 glow(x,y,125*sz,98*sz,'184,240,255',i*.88)
 ctx.save();ctx.translate(x,y);ctx.rotate(.23);ctx.scale(sz,sz)
 ctx.globalAlpha=clamp(i);ctx.fillStyle='#fff'
 for(let k=0;k<4;k++){
 ctx.beginPath();ctx.moveTo(-2,0);ctx.lineTo(0,61*i);ctx.lineTo(2,0);ctx.fill();ctx.rotate(PI/2)}
 ctx.restore()
}
function grade(t,n,x,f){
 ctx.save()
 ctx.globalCompositeOperation='soft-light';rect('rgba(5,34,41,.34)')
 ctx.globalCompositeOperation='source-over'
 let vig=ctx.createRadialGradient(540,860,280,540,860,1140)
 vig.addColorStop(0,'rgba(2,10,19,0)');vig.addColorStop(.63,'rgba(1,11,21,.11)');vig.addColorStop(1,'rgba(0,8,15,.62)');rect(vig)
 if(n){
 let pos=({1:[568,451],5:[335,1015],10:[614,636],11:[443,1087]})[n],i=.48*G((x-.51)/.22)
 glow(pos[0],pos[1],880,9,'255,192,114',i)
 glow(pos[0],pos[1],250,138,'255,169,73',i*.69)
 }else{
 glow(5,646+321*sin(2*t),380,394,'0,167,197',.14)
 glow(1077,732+282*cos(1.86*t),330,430,'252,154,68',.145)
 }
 if(t>=13.3&&t<14.64){
 let s=S(13.33,13.74,t)*(1-S(14.265,14.61,t))
 let [lx,ly]=flareOrigin(t)
 let ax=lx-255,ay=ly+168
 ctx.save();ctx.translate(lx,ly);ctx.rotate(2.57);ctx.globalCompositeOperation='screen'
 let falloff=ctx.createLinearGradient(0,0,415,0)
 falloff.addColorStop(0,'rgba(61,205,255,.82)');falloff.addColorStop(.59,'rgba(2,106,255,.44)');falloff.addColorStop(1,'rgba(0,32,255,0)')
 ctx.globalAlpha=.72*s;ctx.filter='blur(8px)'
 ctx.fillStyle=falloff;ctx.beginPath();ctx.moveTo(-2,-102);ctx.lineTo(415,-212);ctx.lineTo(415,212);ctx.lineTo(-2,102);ctx.closePath();ctx.fill()
 ctx.restore()
 glow(ax,ay,583,552,'0,68,255',s*.98)
 glow(ax,ay,312,247,'0,157,255',s*.9)
 glow(lx,ly,184,158,'72,184,255',s)
 glow(lx,ly,75,77,'137,255,255',s)
 glow(lx,ly,900,13,'80,184,255',s*.65)
 }
 if(t>14.62&&t<15.5){
 let u=S(14.62,15.46,t)
 glint(225+610*u,1000-101*sin(u*PI),G((u-.59)/.32),1.6)
 }
 if(t>=15.5){
 glint(368+92*cos(t*3),362+52*sin(t*4),G((t-16.32)/.14),1.22)
 glint(741+37*sin(t*3),426+89*sin(t*4),G((t-17.89)/.18),1.5)
 }
 for(let cut of [1,2,7.5,8.5,9.5,15.5]){
  let d=t-cut+.01667,i=G(d/.074)
  if(i<.001)continue
  let color=cut===7.5||cut===15.5?'255,186,109':'116,229,255'
  glow(520+5600*d,780,1320,1160,color,i*.62)
  glow(540+4200*d,780+1890*d,1460,31,color,i*.57)
 }
 let bed=ctx.createLinearGradient(0,1095,0,1900)
 bed.addColorStop(0,'rgba(2,14,24,0)');bed.addColorStop(.34,'rgba(2,14,24,.36)');bed.addColorStop(.69,'rgba(2,13,22,.80)');bed.addColorStop(1,'rgba(1,12,22,.77)')
 rect(bed,0,1095,1080,825)
 ctx.globalAlpha=.054;ctx.translate(-(73*f%512),-(53*f%512));rect(pattern,0,0,1680,2520)
 ctx.restore()
}
function font(size,weight=800,spacing=-.05,family='Manrope'){
 ctx.font=weight+' '+size+'px '+family;ctx.letterSpacing=(size*spacing)+'px'
}
function label(str,x,y,color=white,align='left'){
 ctx.fillStyle=color;ctx.textAlign=align;ctx.fillText(str,x,y)
}
function headline(str,y,size,k,i,center=false,color=white){
 ctx.save();ctx.beginPath();ctx.rect(64,y-199,952,245);ctx.clip()
 font(size)
 let width=ctx.measureText(str).width
 if(width>874){size*=874/width;font(size);width=ctx.measureText(str).width}
 let left=center?(W-width-size*.23)/2:79
 let baseline=y+(1-k)*182
 ctx.globalAlpha=clamp(k*2)
 label(str,left,baseline,color)
 ctx.beginPath();ctx.arc(left+width+size*.137,baseline-size*.077,size*.075*max(0,i),0,2*PI)
 ctx.fillStyle=aqua;ctx.fill();ctx.restore()
}
function typography(b,t){
 let [start,title,cue,n]=b,{title:k,kicker:r,accent:i}=b.anim
 if(n){
 ctx.fillStyle='rgba(2,17,27,.84)';ctx.beginPath();ctx.roundRect(80,182,373,63,31.5);ctx.fill()
 font(26,600,0);label('Illustrative, AI-generated',266.5,223,'#f8fffc','center')
 }
 if(t<15.5){
 let size=title.length>10?131:title.length>7?174:194
 let y=1571,cy=1383
 let progress=start>=2&&start<7.5?(t-2)/5.5:start>=8.5?(t-8.5)/7:1
 let accent=start>=7.5?'#ffbf7e':aqua
 ctx.save();ctx.globalAlpha=r
 rect('#ffffff65',86,cy-15,91,5)
 rect(accent,86,cy-15,91*r*(.18+.82*progress),5)
 font(30,500,.088,'Plex');label(cue,203+30*(1-r),cy,white);ctx.restore()
 headline(title,y,size,k,i)
 }else{
 ctx.save();ctx.globalAlpha=r
 font(34,800,-.038);label('ThatsWhy 3D',80,201+(1-r)*26,white,'left')
 ctx.restore()
 headline(title,1413,111,k,i,true)
 headline(cue,1543,138,clamp(i),r,true,aqua)
 font(30,550,0)
 ctx.globalAlpha=r;label('AI stills: Nano Banana 3 (Google Flow) · 3D: Three.js ·',540,1647,'#e1e9e9','center');ctx.globalAlpha=1
 }
 font(31,550,.002)
 label('Educational visualization · not medical advice',540,1721,'#eaf3f3','center')
}
let cached=null
function draw(f){
 let t=f/30,b=beats.findLast(b=>b[0]<=t),n=b[3],x=t-b[0]
 let source=n?photo(n,x):cached||render3d(t)
 ctx.save()
 ctx.imageSmoothingQuality='high'
 let lift=182*S(4.19,5.19,t)*(1-S(5.65,6.32,t))
 ctx.drawImage(source,0,-lift,W,H)
 if(lift>0)ctx.drawImage(source,0,H-8,W,8,0,H-lift-1,W,lift+1)
 grade(t,n,x,f);typography(b,t)
 ctx.restore()
}
window.ready=Promise.all([document.fonts.load('800 185px Manrope'),document.fonts.load('500 30px Plex'),loaded]).then(()=>draw(0))
tl.eventCallback('onUpdate',()=>draw(Math.round(q.t*30)))
window.frame=async f=>{
 if((f>=60&&f<225)||f>=285){
  cached=new Image();cached.src='../frames/'+String(f).padStart(4,'0')+'.jpg';await cached.decode()
 }
 tl.seek(f/30,true);draw(f);cached=null
 return can.toDataURL('image/jpeg',.973)
}
