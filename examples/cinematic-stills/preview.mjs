import {open} from './browser.mjs';
import {readFileSync} from 'node:fs';
const shots=JSON.parse(readFileSync('edit.json'));
const {browser,page}=await open(process.cwd()+'/film');
try {
  const frames=process.argv.slice(2).map(Number);
  if(!frames.length)frames.push(...shots.map(s=>s.start+Math.floor(s.frames/2)),0,509,510,1080,1169);
  for(const f of frames){
    await page.evaluate(f=>{window.__timelines.cinematic.seek(f/30,false)},f);
    await page.screenshot({path:'qa/proof/'+f+'.jpg',quality:94});
  }
}finally{await browser.close()}
