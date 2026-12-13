import {open} from './browser.mjs';
const {browser,page} = await open(process.cwd()+'/film');
try {
const result = await page.evaluate(()=>{
 const timeline=window.__timelines.treatment, footer=document.querySelector('footer');
 const items=[...document.querySelectorAll('.heading,.label,.chip,#credits,#healing text,footer')];
 const frames={},errors=[],bounds=[1080,1920,0,0];
 for(let f=0;f<900;f++){
  timeline.seek(f/30,false);
  for(const el of items){
   let a=1;
   for(let p=el;p&&a>0;p=p.parentElement)a*=+getComputedStyle(p).opacity;
   if(a<.999 && el===footer)errors.push([f,'footer']);
   if(!a)continue;
   const range=document.createRange();range.selectNodeContents(el);
   const {left,top,right,bottom}=range.getBoundingClientRect();
   const k=el.id||el.textContent;
   if(left<84 || top<150 || right>996 || bottom>(el===footer?1740:1670))errors.push([f,k,left,top,right,bottom]);
   if(el!==footer){bounds[0]=Math.min(left,bounds[0]);bounds[1]=Math.min(top,bounds[1]);bounds[2]=Math.max(right,bounds[2]);bounds[3]=Math.max(bottom,bounds[3])}
   if(a===1){const stats=frames[k]??={first:f,count:0};stats.last=f;stats.count++}
  }
 }
 return {bounds,frames,errorCount:errors.length,examples:errors.slice(0,5)}
});
console.log(JSON.stringify(result,null,2));if(result.errorCount)process.exitCode=1;
} finally {await browser.close()}
