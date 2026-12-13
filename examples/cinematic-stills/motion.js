const tl=gsap.timeline({paused:true,defaults:{ease:'sine.inOut',force3D:false}});
window.__timelines=window.__timelines||{};
window.__timelines["cinematic"]=tl;
const sec=f=>f/fps;
// Keep instantaneous cuts inside the sample boundary even with rounded browser clocks.
const cut=f=>sec(Math.max(0,f-.005));
const show=(target,opacity,f)=>tl.set(target,{opacity},cut(f));
const move=(el,from,to,start,frames,ease='sine.inOut')=>
  tl.fromTo(el,from,{...to,ease,duration:sec(frames),immediateRender:false},sec(start));
// Cover-relative zoom, then output-pixel translations. Pivots follow the photographed detail.
const camera=[
  [103,109,700,780], [104,110,553,1037], [108,108,540,960,26,-26],
  [103,111,290,1230], [108,108,540,960,24,-24], [108,108,540,960,0,0,28,-28],
  [110,103,515,977], [103,108,540,960,0,0,-72,-72], [111,103,530,972], [104,111,535,1004],
  [108,108,540,960,-20,20], [109,109,540,960,29,-29], [104,110,554,947],
  [107,107,540,960,0,0,-18,18], [109,109,540,960,27,-27]
];
const headers={2:1,8:2,16:3};
let ai=true;
for (const [i,s] of shots.entries()){
  const n=i+1, f=s.start, end=f+s.frames, id='#'+s.id, t='#t'+n;
  tl.addLabel(s.id,sec(f));
  if(i){
    show('#'+shots[i-1].id,0,f);
    show(id,1,f);
    show('#t'+i,0,f);
    if(headers[n]){
      show('#h'+(headers[n]-1),0,f);
      show('#h'+headers[n],1,f);
    }
    if(n<16) move(t,{y:10,opacity:.88},{y:0,opacity:1},f,8,'power2.out');
  }
  const disclose=s.kind==='AI' && n<16;
  if(disclose!==ai) show('#disclosure',+disclose,f);
  ai=disclose;
  if(n<16){
    const [a,b,px,py,x0=0,x1=0,y0=0,y1=0]=camera[i];
    const start=f+(n===1?2:0), last=n===7?f+71:n===8?f+54:end-1;
    const lens=document.querySelector(id+' .camera');
    lens.style.transformOrigin=px+'px '+py+'px';
    move(lens,{scale:a/100,x:x0,y:y0},{scale:b/100,x:x1,y:y1},start,last-start);
    if(n===1){
      lens.style.transform='scale(1.03)';
      move('.tray',{x:0},{x:-8/1.09},start,last-start);
    }
  }
  if(s.rack){
    const [a,b]=s.rack;
    for(const j of [0,1]){
      const target=id+' .f'+j;
      tl.set(target,{filter:'blur('+(j?4.6:0)+'px)'},cut(f));
      tl.to(target,{filter:'blur('+(j?0:4.6)+'px)',duration:sec(b-a)},sec(f+a));
    }
  }
  if(s.transition==='8-frame'){
    const next=n===15?'#S16 .view':'#'+shots[i+1].id+' .optics';
    move(id+' .optics',{filter:'blur(0px)'},{filter:'blur(5px)'},end-5,4);
    move(next,{filter:'blur(5px)'},{filter:'blur(0px)'},end,4);
  }
  if([1,6,13].includes(n)){
    const leak={1:'#lamp',6:'#arc',13:'#blue'}[n], half=parseInt(s.transition)/2;
    move(leak,{opacity:0},{opacity:.164},end-half-1,half+.5);
    move(leak,{opacity:.164},{opacity:0},end-.5,half+.5);
  }
  if([6,9,15].includes(n)){
    const tick=cut(f+(n===6?42:36));
    tl.set(t+' .active',{color:'#496373',fontWeight:600},tick);
    tl.set(t+' .rest',{color:'#006c70',fontWeight:750},tick);
  }
  if(n===7){
    show('#healing',1,f);
    for(let j=0;j<3;j++)
      move('#healing .milestone:nth-child('+(j+1)+')',{opacity:.8,y:9},{opacity:1,y:0},f+15*j,8,'power2.out');
    show('#healing',0,end);
  }
  if(n===8){show('#exam',1,f);show('#exam',0,end)}
  if(n===12){
    move('#bar',{x:0},{x:148},f+21,3);
    move('#bar',{x:148},{x:296},f+45,3);
  }
  if(n===14 && s.fallback){
    // One soft attack and a sustained reflection, with no cycling.
    move('#led',{opacity:.34,scale:.75},{opacity:.93,scale:1.04},f,15);
    move('#led',{opacity:.93,scale:1.04},{opacity:.66,scale:.94},f+15,25);
  }
  if(n===16){
    show('#veil',0,f);
    show('#results',1,f);
    move('.view',{scale:1.08},{scale:1},f,30);
    if(s.fallback)move('.shine',{x:-160},{x:448},f,29);
    tl.set('#results',{opacity:1},sec(end));
  }
}
