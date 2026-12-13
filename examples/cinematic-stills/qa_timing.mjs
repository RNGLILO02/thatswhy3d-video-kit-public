import {open} from './browser.mjs';
import {readFileSync} from 'node:fs';
const shots=JSON.parse(readFileSync('edit.json'));
const {browser,page}=await open(process.cwd()+'/film');
try {
const result=await page.evaluate(shots=>{
  const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
  const tl=window.__timelines.cinematic, errors=[];
  const opacity=el=>{let a=1;for(;el;el=el.parentElement)a*=+getComputedStyle(el).opacity;return a};
  const text=all('.step,.heading,.milestone,.result,.chip,#credits>div,footer');
  const bounds=[1080,1920,0,0], check=(yes,...info)=>{if(!yes)errors.push(info)};
  let still=null, first=null;
  check(tl.paused()&&tl.duration()===39,'timeline');
  for(let f=0;f<1170;f++){
    tl.seek(f/30,false);
    const shot=shots.find(s=>s.start<=f&&f<s.start+s.frames),i=+shot.id.slice(1);
    check(all('.shot').filter(el=>opacity(el)>0).map(el=>el.id).join()===shot.id,f,'shot');
    check(opacity(q('#disclosure'))===+(shot.kind==='AI'&&i<16),f,'chip');
    check(opacity(q('footer'))===1,f,'footer');
    check(opacity(q('#healing'))===+(i===7)&&opacity(q('#exam'))===+(i===8),f,'aux');
    if(i===7){
      const milestones=all('.milestone').map(el=>opacity(el)>0);
      check(milestones.every((v,j)=>v===(f-shot.start>=j*15)),f,'milestones',milestones);
    }
    check(opacity(q('#results'))===+(i===16),f,'results');
    check(all('.step').filter(el=>opacity(el)>0).map(el=>el.id).join()===(i===16?'':'t'+i),f,'step');
    for(const el of text){
      if(!opacity(el))continue;
      const r=document.createRange(); r.selectNodeContents(el);
      const b=r.getBoundingClientRect();
      check(b.left>=84&&b.right<=996&&b.top>=170&&b.bottom<=1740,f,el.textContent,b.toJSON());
      bounds[0]=Math.min(bounds[0],b.left); bounds[1]=Math.min(bounds[1],b.top);
      bounds[2]=Math.max(bounds[2],b.right); bounds[3]=Math.max(bounds[3],b.bottom);
    }
    if(f<3){
      const matrix=getComputedStyle(q('#S01 .camera')).transform;
      first??=matrix; check(first===matrix,f,'opening');
    }
    if(f>=1080){
      const content=all('#S16 *,#results *,footer').map(el=>{let c=getComputedStyle(el);return [c.transform,opacity(el),c.filter]}).flat().join();
      still??=content;check(content===still,f,'hold');
    }
  }
  return {bounds,frames:1170,errors:errors.length,examples:errors.slice(0,5)};
},shots);
console.log(JSON.stringify(result,null,2));if(result.errors)process.exitCode=1;
}finally{await browser.close()}
