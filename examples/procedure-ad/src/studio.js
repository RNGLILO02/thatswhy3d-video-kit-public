import * as T from 'three'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
import {group,tooth,jaw,V,S,G,PI,sin,cos,min,max,lerp} from './model'
import {forceps,drill,lamp} from './tools'
const w=Number(new URLSearchParams(location.search).get('w'))||720,h=w*16/9
const gl=new T.WebGLRenderer({preserveDrawingBuffer:true,powerPreference:'high-performance'})
gl.setSize(w,h);gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFShadowMap;gl.transmissionResolutionScale=.28
let scene=new T.Scene,camera=new T.PerspectiveCamera(33,w/h,.3,36)
const room=new RoomEnvironment()
for(let [x,y,z,sx,sy,sz,color,intensity] of [[-1.6,.6,3,.43,3.8,.06,0xffeee0,5.6],[2,.4,2.1,.19,3.4,.09,0xb5eaff,8],[.9,-1,-1.34,.22,.11,2.1,0x84e7ff,5.3],[-1.85,-.7,.1,.17,.22,2.3,0xffedcd,3.2]]){
 const card=new T.Mesh(new T.BoxGeometry(sx,sy,sz),new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(intensity)}))
 card.position.set(x,y,z);room.add(card)
}
scene.environment=new T.PMREMGenerator(gl).fromScene(room,.014).texture
scene.environmentIntensity=.293
scene.background=new T.Color(0x06222c)
let key=new T.DirectionalLight(0xfff3e5,1.52);key.position.set(-4,7,3);scene.add(key)
key.castShadow=true;key.shadow.mapSize.set(1024,1024)
Object.assign(key.shadow.camera,{left:-4,right:4,bottom:-4,top:4,near:1,far:22});key.shadow.radius=4;key.shadow.normalBias=.015;key.shadow.bias=-.0006
let rim=new T.DirectionalLight(0x8de4ff,2.23);scene.add(rim);rim.position.set(1,2,-4)
let bounce=new T.DirectionalLight(0xfffaf0,0);bounce.position.set(1.3,-.4,4);scene.add(bounce)
let strip=new T.PointLight(0xffdaae,10);scene.add(strip)
let fixed=group(scene),action=group(scene)
let heal=jaw(fixed),main=tooth(action,true),pliers=group(action),hand=forceps(pliers)
let instruments=group(scene),burr=drill(instruments),light=lamp(scene)
let target=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthTexture:new T.DepthTexture(w,h)})
let vel=new T.WebGLRenderTarget(w/2,h/2)
const previous=new T.Matrix4(),velocity=new T.ShaderMaterial({
 uniforms:{old:{value:new T.Matrix4()}},vertexShader:`
 uniform mat4 old;varying vec2 speed;
 void main(){vec4 v=projectionMatrix*modelViewMatrix*vec4(position,1.);vec4 o=old*vec4(position,1.);gl_Position=v;speed=(v.xy/v.w-o.xy/o.w)*.5;}`,
 fragmentShader:'varying vec2 speed;void main(){gl_FragColor=vec4(.5+speed*5.,0.,1.);}'})
scene.traverse(o=>{if(o.isMesh){o.userData.old=new T.Matrix4();o.onBeforeRender=(renderer,s,c,g,m)=>{if(m===velocity){m.uniforms.old.value.copy(o.userData.old);m.uniformsNeedUpdate=true}}}})
const post=new T.Scene,cam=new T.OrthographicCamera(-1,1,1,-1,0,1)
let uni={img:{value:target.texture},depth:{value:target.depthTexture},speed:{value:vel.texture},focus:{value:10},blur:{value:1},time:{value:0}}
const vertexShader='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}'
post.add(new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:uni,vertexShader,fragmentShader:`
 varying vec2 v;uniform sampler2D img,depth,speed;uniform float focus,blur,time;
 float noise(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
 vec3 sampleAt(vec2 uv){
  vec3 c=texture2D(img,uv).rgb;
  if(texture2D(depth,uv).x>.99999){
   vec2 q=uv-vec2(.28+.26*sin(.68*time),.57);
   c=vec3(.001,.004,.009)+vec3(.011,.119,.145)*exp(-dot(q,q)*7.5)
    +vec3(.14,.059,.015)*exp(-22.*pow(length(uv-vec2(1.02,.58+.21*cos(.9*time))),2.));
  }
  return c;
 }
 void main(){
  float z=10.8/(36.-texture2D(depth,v).x*35.7);
  float coc=min(1.,pow(max(0.,abs(z-focus)-.22)*blur,1.52));
  vec2 stepv=vec2(1.,.5625)*(.00056+.014*coc);
  vec2 mv=(texture2D(speed,v).xy-vec2(128./255.))*.2;
  float angle=noise(gl_FragCoord.xy)*6.283;
  vec2 d=vec2(cos(angle),sin(angle));
  vec3 c=vec3(0.);
  for(int i=0;i<16;i++){
   float t=(float(i)+.5)/16.;
   vec2 offset=stepv*sqrt(t)*d+mv*(fract(t*7.)-.5);if(z>35.)offset*=.12;
   c+=sampleAt(v+offset);
   d=mat2(-.73737,.67549,-.67549,-.73737)*d;
  }
  c/=16.;
  float ao=0.;
  for(int i=1;i<=12;i++){
   vec2 of=vec2(1.,.5625)*(.022+.006*float(i))*d;
   float z1=10.8/(36.-texture2D(depth,v+of).x*35.7);
   float z2=10.8/(36.-texture2D(depth,v-of).x*35.7);
   vec2 dz=vec2(z-z1,z-z2);
   ao+=dot(clamp(dz*10.,-1.,1.),1.-smoothstep(vec2(.26),vec2(.82),abs(dz)));
   d=mat2(-.73737,.67549,-.67549,-.73737)*d;
  }
  c*=.81*exp(-max(0.,ao)*.048);
  c=clamp((c*(2.14*c+.036))/(c*(2.32*c+.64)+.143),0.,1.);
  c=pow(c,vec3(.455));
  gl_FragColor=vec4(c,1.);
 }`})))
let focus,blur
function pose(t,prev=false){
 let a=t<7.5,b=t>=9.5&&t<15.5,end=t>=15.5
 fixed.visible=!end;pliers.visible=a;instruments.visible=b&&t>10.23&&t<12.15
 let up=S(4.44,5.51,t),out=S(5.58,6.18,t),close=S(6.11,7.36,t),rock=sin((t-3.1)*8.86)*S(3,3.54,t)*(1-S(4.46,4.95,t))
 let center=V(),distance,alt,yaw,roll
 action.position.set(0,0,0);action.rotation.set(0,0,0)
 let shine=S(14.43,15.29,t),on=S(13.316,13.74,t)*(1-S(14.265,14.61,t))
 if(a){
 action.position.set(.03*rock+.17*up,3.65*up+4.6*out-.066*G((t-4.39)/.14),.089*rock+.20*up)
 action.rotation.set(.144*rock-.134*up,.17*up,.047*rock-.06*up)
 hand(3.43*(1-S(1.93,2.99,t)),.192*(1-S(2.84,3.39,t)))
 if(!prev)heal(close)
 center.y=.83+1.76*up-2.1*S(5.63,6.34,t)
 yaw=.55-.34*S(1.81,4.58,t)+.45*S(4.58,6.04,t)-.87*S(6,7.9,t)
 alt=.21+.15*S(1.7,3.66,t)-.264*S(4.32,5.36,t)+.76*S(5.58,7.67,t)
 distance=10.4-2.27*S(1.96,3.75,t)+4.90*S(4.04,5.42,t)-5.50*S(5.54,7.69,t)
 roll=-.13+.21*S(2,4.82,t)-.17*S(5.95,7.71,t)
 focus=distance-.72+.55*up;blur=.52
 }else if(b){
 if(!prev){heal(0);main.prep(S(10.73,11.67,t),S(12.12,13.32,t),shine)}
 burr(t)
 let drillin=S(10.17,11.22,t)
 center.set(.03,1.19+.23*drillin-.27*S(11.57,12.41,t),0)
 distance=7.38-1.47*S(9.43,10.58,t)+1.55*drillin-1.63*S(11.48,12.68,t)+1.31*S(12.99,13.8,t)+.43*shine
 yaw=-.48+.85*S(9.17,11.81,t)-.63*S(11.81,13.62,t)+.94*S(13.62,15.89,t)
 alt=1.07+.24*S(9.1,10.44,t)-.67*drillin+.67*S(11.49,12.46,t)-.61*S(12.78,14.03,t)-.31*shine
 roll=-.28+.31*S(9.35,12.6,t)+.21*S(12.95,15.69,t)
 focus=distance-.065-.59*shine;blur=.70
 }else{
 let s=S(15.15,18.96,t)
 action.rotation.set(.03+.16*s,-1.23+2.55*s,-.22+.41*s)
 center.y=-1.49+.025*s;distance=12.4+1.25*s;alt=.41-.23*s;yaw=.24-.19*s;roll=0
 focus=distance-.4;blur=.29
 if(!prev){main.prep(1,1,1);main.finish()}
 }
 light(t,on)
 camera.position.copy(center).add(V(sin(yaw)*cos(alt),sin(alt),cos(yaw)*cos(alt)).multiplyScalar(distance))
 camera.lookAt(center);camera.rotateZ(roll);camera.updateMatrixWorld()
 main.mat.roughness=b?.32-.175*shine:.206;main.mat.clearcoatRoughness=b?.22-.138*shine:.123
 strip.position.set(end?4*cos(t*2.35):3.6*sin(t*2.4),end?2:3.26,2.12)
 strip.intensity=end?24:6+14*G((t-15)/.23)
 scene.environmentRotation.y=.5*t;rim.intensity=end?4.7:2.05;bounce.intensity=end?.62:0;key.intensity=end?1.98:1.52
}
export function render3d(t){
 pose(t-.019,true)
 scene.updateMatrixWorld(true)
 previous.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
 scene.traverse(o=>{if(o.isMesh)o.userData.old.multiplyMatrices(previous,o.matrixWorld)})
 pose(t)
 gl.setRenderTarget(vel);scene.overrideMaterial=velocity;scene.background.set(0xBCBC00);gl.shadowMap.enabled=false;gl.render(scene,camera)
 scene.overrideMaterial=null;gl.shadowMap.enabled=true;scene.background.set(0x06222c)
 gl.setRenderTarget(target);gl.render(scene,camera)
 uni.focus.value=focus;uni.blur.value=blur;uni.time.value=t
 gl.setRenderTarget(null);gl.render(post,cam)
 return gl.domElement
}
// Project the curing lamp face for the lens bloom in the finishing pass.
export function flareOrigin(t){
 const s=S(13.316,13.74,t)*(1-S(14.265,14.61,t))
 pose(t,true)
 const spot=V(.04+.48*sin((t-14)*4)+2.8*(1-s)+.562*sin(.97),1.68+1.3*(1-s)+.562*cos(.97),.06).project(camera)
 return [540*(1+spot.x),960*(1-spot.y)]
}
