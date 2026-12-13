import {open} from './browser.mjs';
const {browser,page}=await open(process.cwd()+'/film');
page.on('console',m=>console.log(m.text()))
console.log(await page.evaluate(()=>[window.__timelines.treatment.duration(),...Array.from(document.querySelectorAll('.heading,.label'),e=>Math.round(e.getBoundingClientRect().width))]));
for(const f of process.argv.slice(2)){
 await page.evaluate(f=>{window.__timelines.treatment.seek(+f/30,false)},f);
 console.log(f);await page.screenshot({path:'qa/p'+f+'.png',captureBeyondViewport:false,fromSurface:true});
}
await browser.close();
