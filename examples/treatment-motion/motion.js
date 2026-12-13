// One seekable 900-frame master. All positions below use source frames.
const tl = gsap.timeline({paused:true}), enter='power2.out', exit='power2.in', glide='sine.inOut';
window.__timelines = window.__timelines || {};
window.__timelines.treatment = tl;
// Apply initial states synchronously, including on a fresh seek to frame zero.
const at=(target,f,v)=>f===0 ? gsap.set(target,v) : tl.set(target,v,f/30);
const move=(target,f,d,v,ease=glide)=>tl.to(target,{...v,duration:d/30,ease},f/30);
const show=(target,f,d=7)=>move(target,f,d,{opacity:1},enter);
const hide=(target,f,d=6)=>move(target,f,d,{opacity:0},exit);
function draw(id,f,d,clear=0){
 const len=document.querySelector(id).getTotalLength();
 // Hide round line caps outside the drawing interval, including inside the decay mask.
 at(id,0,{visibility:'hidden',strokeDasharray:len+' '+(len+100),strokeDashoffset:len});
 at(id,f,{visibility:'visible'});
 if(clear)at(id,f+d+clear,{visibility:'hidden'});
 move(id,f,d,{strokeDashoffset:0});
 if(clear)move(id,f+d,clear,{strokeDashoffset:-len});
}
function tip(id,f,x,y,end,rotation=0){
 at(id,0,{x:x+118,y:y-92,rotation,svgOrigin:'0 0',opacity:0});
 move(id,f,12,{x,y},enter);
 // Let the preceding instrument clear the active site before the new one appears.
 const delay=({'#forcepsA':5,'#bond':8,'#light0':8})[id] || 0;
 show(id,f+delay,12-delay);
 if(end)depart(id,end);
}
function depart(id,f){move(id,f,8,{x:'+=96',y:'-=95',opacity:0},exit)}
function cue(i,f,end){
 const id='#l'+i;
 at(id,0,{y:13}); move(id,f,7,{opacity:1,y:0},enter);
 hide(id,end-5,5);
}
function ring(id,f,end){
 at(id,0,{scale:.42,opacity:0,transformOrigin:'50% 50%'});
 move(id,f,15,{scale:1.04,opacity:1});
 move(id,f+15,9,{scale:1,opacity:.76});
 hide(id,end-8,8);
}
const full={x:0,y:0,scale:1},left={svgOrigin:'540 790',x:-232,y:6,scale:.504},
 right={...left,x:232};
const shots=[0,60,120,165,225,300,375,450,510,570,630,675,735,789,837,900];
shots.slice(0,-1).forEach((f,i)=>tl.addLabel('C'+String(i+1).padStart(2,'0'),f/30));
at('#molar,#healing,#endRidge,#xray,#seam,#trace,#closure,#dam,#damBack,#violet,#layer1,#layer2,#paper,#opponent',0,{opacity:0});
move('#mist',0,450,{x:6});move('#mist',450,450,{x:0});
at('#wisdom',0,left);at('#introMolar',0,right);
at('#im1',0,{y:-20});move('#im1',3,14,{y:0},enter);
move('#wisdom',38,22,full);move('#introMolar',32,10,{x:244,scale:.47,opacity:0},exit);
hide('#im1',42,9);hide('#l0,#h0',53,7);
at('#h1',60,{opacity:1});at('#h1',450,{opacity:0});at('#h2',450,{opacity:1});at('#h2',837,{opacity:0});
[[1,65,120],[2,121,165],[3,170,225],[4,230,300],[5,300,337],[6,337,375],[7,378,450],[8,454,510],[9,513,570],[10,575,630],[11,635,675],[12,680,735],[13,736,789],[14,789,837]].forEach(args=>cue(...args));
for(const i of [4,5,6,8,10,11,12,13,14]){
 show('#im'+i,shots[i-1],5);hide('#im'+i,(i===14?829:shots[i])-5,5)
}
// C02-04. The surgical cut and complementary clip planes share a slope.
tip('#syringe',60,692,563,101,12);ring('#numb1',74,119);
show('#trace',120,5);
move('#traceWindow',120,17,{attr:{width:154}});hide('#trace',137);
move('#hinge',137,19,{svgOrigin:'881 737',rotation:53});
tip('#surgery',165,551,808,0,-18);show('#seam',172);
move('#surgery',177,26,{x:794,y:657});draw('#slice',178,26);
move('#surgery',204,8,{x:803,y:562,opacity:0},exit);hide('#seam,#slice',204,7);
move('#crownPiece',204,12,{x:-10,y:-22});move('#rootPiece',204,12,{x:7,y:9});
// C05. Lift each fragment and the closed jaws together.
tip('#elevator',225,523,773,0,-12);
move('#elevator',237,5,{rotation:0,x:540,y:755});depart('#elevator',242);
move('#crownPiece',238,8,{x:-14,y:-43,svgOrigin:'592 725',rotation:-5});
function lift(id,part,f,x,y,dx,dy){
 tip('#forceps'+id,f,x,y,0);

 ['a','b'].forEach((side,i)=>{
  const jaw='#jaw'+id+side;
  at(jaw,0,{transformOrigin:'50% 50%',rotation:i?-11:11});
  move(jaw,f+10,5,{rotation:i?5:-5});
 });
 const pair='#forceps'+id+',#'+part;
 move(pair,f+15,12,{x:'+='+dx,y:'-='+dy});
 move(pair,f+21,7,{opacity:0},exit);
 move(pair,f+27,4,{x:'+=26',y:'-=40'},exit);
}
lift('A','crownPiece',243,577,630,26,115);
lift('B','rootPiece',270,714,826,-36,279);
// C06. Clear irrigation, replace the flap and close two thread loops.
tip('#water',300,590,641,323);draw('#rinse',311,13,9);
move('#hinge',330,12,{rotation:0});show('#closure',332,10);hide('#socketGap',332,10);
move('#hinge',342,7,{scaleY:.48,y:29,opacity:0},exit);
draw('#loop0',344,12);draw('#loop1',353,12);
// C07. Three independent profiles on one time axis.
move('#wisdom',375,9,{scale:.91,opacity:0},exit);
show('#healing',381,6);draw('#axis',381,38);
for(let i=0;i<3;i++){
 const id='#sample'+i+',#stage'+i;
 at(id,0,{opacity:0,y:12});move(id,382+13*i,10,{opacity:1,y:0},enter)
}
at('#clot,#newBone',0,{scaleY:.02,transformOrigin:'50% 100%',opacity:0});
move('#clot',387,10,{scaleY:1,opacity:1});
move('#sLeft1',400,12,{scaleX:1.48,transformOrigin:'0 50%'});
move('#sRight1',400,12,{scaleX:1.48,transformOrigin:'100% 50%'});
move('#newBone',413,14,{scaleY:1,opacity:1});
at('#healing',450,{opacity:0});
// C08. A separate model and matching, invented radiographic silhouette.
at('#molar',450,{opacity:1});
at('#xray',0,{svgOrigin:'0 0',x:369,y:1315,scale:.88});at('#xray',450,{opacity:1});
move('#xray',451,7,{x:369,y:885,scale:1});
move('#filmWindow',458,8,{attr:{y:62,height:240}});move('#filmWindow',473,8,{attr:{y:0,height:302}});
move('#xray',458,8,{x:540,y:552.54,scale:1/.59,opacity:.82});
move('#xray',473,8,{x:370,y:913,scale:1.24,opacity:.92});
move('#xray',481,8,{x:369,y:1315,scale:.88,opacity:1});hide('#xray',505,5);
tip('#explorer',477,519,530,0,10);move('#explorer',489,11,{x:561,y:527});depart('#explorer',500);
// C09-11. Only the hatch is masked. The undisturbed chamber remains visible.
ring('#numb2',510,542);
at('#dam,#damBack',0,{scaleX:.35,y:56,transformOrigin:'50% 50%'});
move('#dam,#damBack',533,21,{opacity:1,y:0,scaleX:1});
tip('#fast',570,540,505,0,13);
move('#fast',582,7,{y:562});move('#fast',589,8,{x:497,y:591});
move('#fast',597,10,{x:581});move('#fast',607,7,{y:524});depart('#fast',614);
draw('#cutAway',582,33);hide('#lesion',612,5);
tip('#dye',630,499,559,0);move('#dye',642,9,{x:575,y:580});depart('#dye',651);
at('#violet',0,{scaleX:.25,transformOrigin:'0 100%'});move('#violet',642,10,{opacity:.78,scaleX:1});
draw('#dyeRinse',653,7,6);hide('#violet',654,9);
// C12-13. Localized light passes across film and each increment.
tip('#etch',675,462,505,0);
move('#etch',687,8,{x:618,y:505});draw('#gel',687,9);depart('#etch',695);
draw('#gelRinse',695,7,6);hide('#gel',697,7);
tip('#bond',692,481,529,0);
move('#bond',704,5,{x:507,y:605});move('#bond',709,5,{x:576,y:600});move('#bond',714,5,{x:599,y:524});move('#bond',719,8,{x:'+=96',y:'-=95'},exit);hide('#bond',719,6);draw('#adhesive',705,15);
function cure(n,f,end){
 const id='#light'+n;
 tip(id,f,509,478,0);
 const cone='#beam'+n;
 at(cone,0,{opacity:0});show(cone,f+9,5);hide(cone,end+1,5);
 move(id,f+12,end-f-12,{x:573});depart(id,end);
}
cure(0,716,732);
for(let i=1;i<=2;i++){
 const id='#layer'+i,f=735+(i-1)*27;
 at(id,0,{scaleY:.03,transformOrigin:'50% 100%'});
 move(id,f,10,{scaleY:1,opacity:1});cure(i,f+1,f+19);
 move(id+' use',f+15,9,{attr:{stroke:'#bba477','stroke-width':3.5}});
}
hide('#adhesive',771,6);
// C14-15. Reopen after one contact, then return to the original pair.
tip('#cup',789,475,501,0,11);
move('#cup',801,8,{x:606,y:514});move('#excess',801,8,{scaleY:.04,transformOrigin:'50% 100%',opacity:0});
draw('#shine',802,8,5);depart('#cup',809);
move('#dam,#damBack',808,9,{scaleX:1.02,y:38,opacity:0},exit);
at('#paper',0,{x:160});move('#paper',815,8,{x:0,opacity:1},enter);
at('#opponent',0,{y:-24});move('#opponent',818,9,{y:8,opacity:1});
move('#opponent',831,6,{y:-24,opacity:0},exit);move('#paper',832,5,{x:155,opacity:0},exit);
// The inset clears during the bite check. Credits hold at full opacity for 66 frames.
show('#credits',829,5);
move('#molar',837,15,right);at('#endRidge',837,{...left,x:-244,scale:.47});move('#endRidge',849,10,{opacity:1,x:-232,scale:.504},enter);
at('#h3',837,{opacity:1});
tl.addLabel('end',30);
