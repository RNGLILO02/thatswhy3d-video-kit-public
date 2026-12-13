import {render3d} from './studio'
const can=document.querySelector('canvas'),ctx=can.getContext('2d',{alpha:false})
const state={t:0}
window.__timelines={main:gsap.timeline({paused:true}).to(state,{t:18.5,duration:18.5,ease:'none',onUpdate(){ctx.drawImage(render3d(state.t),0,0,1080,1920)}})}
window.frame=f=>{window.__timelines.main.seek(f/30,false);return can.toDataURL('image/jpeg',.98)}
