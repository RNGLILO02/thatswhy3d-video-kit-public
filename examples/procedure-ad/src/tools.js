import * as T from 'three'
import {PI,cos,sin,abs,tau,group,mesh,grid,phys,V,S,lerp,rnd} from './model'
let steel=phys({color:0xacbfc9,metalness:.97,roughness:.172,clearcoat:.22}),satin=phys({color:0x9ea9b1,roughness:.238,metalness:.92}),dark=phys({color:0x314555,metalness:.95,roughness:.25}),gold=phys({color:0xe3aa54,metalness:.88,roughness:.24})
function cylinder(p,m,y,h,r,rt=r,x=0,z=0){return mesh(p,new T.CylinderGeometry(rt,r,h,56),m,x,y,z)}
function ring(p,y,r,d,m=steel){let o=mesh(p,new T.TorusGeometry(r,d,10,64),m,0,y);o.rotation.x=PI/2;return o}
export function forceps(p){
 let hand=group(p),jaws=[]
 for(let sign of [-1,1]){
 let pivot=group(hand,0,2.4,0)
 jaws.push(pivot)
 // broad concave tips flowing into the hinge, crossover to flared handles
 const profile=[
 [.172,.944,.112,.021],[.228,.967,.213,.065],[.56,1.015,.335,.106],[.94,1.032,.326,.124],[1.28,.94,.276,.14],[1.59,.685,.225,.147],[1.87,.34,.211,.157],[2.12,.104,.19,.175],[2.36,0,.175,.192],[2.58,-.028,.168,.184],[2.91,-.29,.165,.141],[3.3,-.48,.204,.155],[3.8,-.60,.247,.155],[5.3,-.78,.254,.175],[7,-.66,.25,.19],[8,-.39,.17,.12]]
 const path=new T.CatmullRomCurve3(profile.map(([y,z,w])=>V(w,y-2.4,z)))
 let geom=grid(40,100,(u,v)=>{
 const a=tau*u,b=path.getPoint(v),ix=v*(profile.length-1),k=Math.min(profile.length-2,Math.floor(ix)),th=lerp(profile[k][3],profile[k+1][3],ix-k)
 let x=cos(a)*b.x,z=sign*(b.z-.091*cos(a)**2*S(-1,-2.14,b.y))+(sin(a))*th
 x+=sign*.146*S(-.84,-.19,b.y)*S(.85,.28,b.y)
 return [x,b.y,z]
 },true)
 mesh(pivot,geom,steel)
 for(let i=0;i<7;i++){
 let o=mesh(pivot,new T.BoxGeometry(.012,.29,.018),satin,(i-3)*.06,-1.936,sign*(.905-.004*(i-3)**2));o.rotation.x=sign*.08
 }
 }
 let bolt=group(hand,0,2.4);bolt.rotation.z=-PI/2
 cylinder(bolt,steel,0,.662,.252);cylinder(bolt,dark,.335,.018,.191);cylinder(bolt,satin,.348,.013,.162);ring(bolt,.356,.14,.012)
 mesh(bolt,new T.BoxGeometry(.242,.012,.026),dark,0,.357)
 return (y,o)=>{hand.position.y=y;jaws[0].rotation.x=o;jaws[1].rotation.x=-o}
}
export function drill(p){
 let tool=group(p),rotor=group(tool)
 let side=group(tool,0,1.873);side.rotation.z=-1.375
 cylinder(side,steel,.73,.96,.19,.252);cylinder(side,satin,1.61,.91,.26,.312)
 for(let i=0;i<23;i++)ring(side,1.19+i*.031,.253+i*.0018,.011)
 cylinder(side,steel,3.8,3.58,.315,.492)
 for(let [y,h,r,rt,m] of [[1.522,.12,.17,.303,steel],[1.863,.58,.301,.342,satin],[2.18,.088,.342,.303,steel],[2.245,.049,.26,.24,dark],[2.3,.063,.24,.21,steel],[1.46,.06,.133,.16,dark]]){
 cylinder(tool,m,y,h,r,rt)
 }
 for(let [y,r] of [[1.56,.294],[1.585,.301],[2.14,.344],[2.23,.29],[1.436,.132]])ring(tool,y,r,.014)
 cylinder(rotor,steel,.99,1.06,.051,.067);cylinder(rotor,gold,.52,.094,.069)
 for(let i=0;i<3;i++)ring(rotor,.885+.045*i,.057,.006,dark)
 let bur=grid(108,43,(u,v)=>{
 let a=u*tau,w=a*8-9*v
 let r=(.128-.03*v)*Math.pow(sin(PI*v),.34)*(.84+.17*cos(w)+.046*sin(2*w))
 return [r*cos(a),v*.51,r*sin(a)]
 },true)
 mesh(rotor,bur,steel)
 let dust=Array.from({length:84},()=>{let flake=mesh(p,new T.IcosahedronGeometry(.011+rnd()*.024,0),phys({color:0xffe6bc,roughness:.7}))
 flake.castShadow=false;return {flake,a:rnd()*tau,v:rnd()+.5,s:10.73+rnd()*.955}})
 return t=>{
 let cut=S(10.73,11.67,t),down=S(10.27,10.81,t),out=S(11.62,12.08,t)
 let x=.09+.158*sin(15*t)+1.08*(1-down)+.74*out,z=.04+.105*cos(12*t)
 tool.position.set(x,1.02+3.26*(1-down)-.43*cut+out*3.35,z);tool.rotation.z=-.29-.062*cos(t*7);tool.rotation.x=-.19
 rotor.rotation.y=t*33
 for(let {flake,a,v,s} of dust){
 let q=(t-s)*3.2;flake.visible=q>0&&q<1
 if(flake.visible){
 flake.position.set(.08+v*q*cos(a),1.04+q*(2.44*v-2*q),.06+q*v*sin(a))
 flake.rotation.set(q*12,a,q*9);flake.scale.setScalar(1-q*q)
 }}
 }
}
export function lamp(p){
 let g=group(p)
 cylinder(g,dark,1.84,2.55,.29,.367);ring(g,.602,.29,.024,steel);cylinder(g,phys({emissive:0x68dfff}),.562,.04,.274)
 let beam=mesh(g,new T.CylinderGeometry(.27,.586,1.08,60,1,true),new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 v;void main(){gl_FragColor=vec4(.04,.31,1.,.08+.39*pow(v.y,3.));}'}),0,.005)
 beam.castShadow=false
 let glow=new T.PointLight(0x125fff,4,3);g.add(glow);glow.position.y=.35
 return (t,i)=>{g.visible=i>0;g.position.set(.04+.48*sin((t-14)*4)+2.8*(1-i),1.68+1.3*(1-i),.06);g.rotation.z=-.97;glow.intensity=11.2*i}
}
