import * as T from 'three'
export const {PI,sin,cos,pow,exp,abs,sqrt,max,min,hypot}=Math, tau=2*PI
export const clamp=x=>max(0,min(1,x)), lerp=(a,b,t)=>a+(b-a)*t,S=(a,b,x)=>{let t=clamp((x-a)/(b-a));return t*t*(3-2*t)},G=x=>exp(-x*x)
export const V=(...p)=>new T.Vector3(...p)
export function group(parent,x=0,y=0,z=0){let obj=new T.Group;parent.add(obj);obj.position.set(x,y,z);return obj}
export function mesh(parent,g,m,x=0,y=0,z=0){let obj=new T.Mesh(g,m);parent.add(obj);obj.position.set(x,y,z);obj.castShadow=obj.receiveShadow=true;return obj}
export const phys=p=>new T.MeshPhysicalMaterial(p)
export function grid(n,m,fn,wrap=false,flip=false){
 const geo=new T.BufferGeometry(),idx=[],w=n+!wrap
 const p=new Float32Array(w*(m+1)*3),c=new Float32Array(p.length),uv=[]
 for(let j=0;j<=m;j++)for(let i=0;i<w;i++){
  const a=j*w+i,b=j*w+(i+1)%w;uv.push(i/n,j/m)
  if(i<n&&j<m)idx.push(...(flip?[a,b,a+w,b,b+w,a+w]:[a,a+w,b,b,a+w,b+w]))
 }
 geo.setIndex(idx);geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 geo.setAttribute('position',new T.BufferAttribute(p,3));geo.setAttribute('color',new T.BufferAttribute(c,3))
 geo.update=(f=fn)=>{for(let j=0,k=0;j<=m;j++)for(let i=0;i<w;i++,k+=3){
 let [x,y,z,r=1,g=1,b=1]=f(i/n,j/m);p[k]=x;p[k+1]=y;p[k+2]=z;c[k]=r;c[k+1]=g;c[k+2]=b
 }geo.attributes.position.needsUpdate=geo.attributes.color.needsUpdate=true;geo.computeVertexNormals()}
 geo.update();return geo
}
let seed=101
export const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
function bump(n){
 const d=new Uint8Array(n*n)
 for(let i=0;i<d.length;i++)d[i]=rnd()*255
 let tex=new T.DataTexture(d,n,n,T.RedFormat)
 tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipMapLinearFilter;tex.generateMipmaps=true
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.needsUpdate=true;return tex
}
let toothNoise=bump(256)
export const enamel=()=>phys({vertexColors:true,roughness:.27,clearcoat:.65,clearcoatRoughness:.16,transmission:.095,thickness:.48,attenuationColor:0xffddaa,attenuationDistance:1.6,sheen:.14,sheenColor:0xffecd4,ior:1.55,bumpMap:toothNoise,bumpScale:.0033})
const rootMat=phys({vertexColors:true,roughness:.44,clearcoat:.23,clearcoatRoughness:.32,bumpMap:toothNoise,bumpScale:.003})
const contour=(a,r)=>{
 let x=cos(a),z=sin(a)
 let k=r*pow(abs(x)**3.05+abs(z)**3.05,-1/3.05)*(1+.025*sin(3*a+.3)+.014*cos(5*a)-.045*G(x/.127)-.019*G(z/.14))
 return [k*x,k*z*.937]
}
function crown(u,v){
 let a=tau*u,r,y
 if(v<.4){let t=v/.4;r=.685+.318*S(0,1.005,t);y=-.39+1.11*t+.09*sin(t*PI)}
 else {let t=(v-.4)/.6;r=1.003*pow(cos(t*PI/2),1.54);y=.72+.458*sin(t*PI/2)}
 let [x,z]=contour(a,r*(1+.004*sin(18*a+v*5)*sin(11*a-v*4)+.003*cos(33*a+v*8)))
 let ax=x+.055*sin(z*5)+.07*z,az=z-.065*sin(6*x)+.06*x
 let f1=G((az+.03*sin(x*18))/.035)*G(x/.68),f2=G((ax+.025*cos(z*17))/.03)*G(z/.62)
 let pit=G((x-.10)/.28)*G((z-.03)/.24)
 let f3=G((ax-.38*az-.42)/.028)*G(z/.38)+G((ax+.45*az+.46)/.033)*G(z/.43)
 let crevice=(.06*f1+.048*f2+.031*f3+.038*pit)*S(.41,.61,v)
 let peak=0
 for(let [cx,cz,h,w] of [[-.5,.49,.385,.39],[.46,.56,.316,.39],[-.46,-.53,.34,.4],[.53,-.42,.42,.38],[.77,.16,.13,.25]]){
  peak+=h*G((x-cx)/w)*G((z-cz)/.345)
 }
 y+=(peak-.125*G(az/.22)*G(x/.75)-.08*G(ax/.20)*G(z/.68)+.01*sin(x*11+z)*cos(z*13))*S(.39,.60,v)-crevice
 let w=S(-.18,1.26,y),oc=(1-.24*G((y+.16)/.49))*(1-.05*G(ax/.15)-.31*G((abs(x)-1)/.14)*G(z/.56))*(1-3.85*crevice)
 let tint=.008*sin(41*a+7*v)+.028*sin(x*10+z*2)*cos(8*z+3*y)
 return [x+.039*y,y,z+.024*y,oc*(.87+.09*w+tint),oc*(.58+.292*w+tint-1.6*crevice),oc*(.314+.45*w+tint-2*crevice)]
}
export function tooth(parent,hero=false){
 let body=group(parent),mat=enamel(),n=hero?184:88,m=hero?130:56
 let geo=grid(n,m,crown,true);mesh(body,geo,mat)
 // The two branches share the cervical contour. A soft inner saddle opens at the furcation.
 for(let sign of [-1,1]){
 let root=grid(72,52,(u,v)=>{
 let t=1-v,a=tau*u-PI/2
 let [xx,zz]=contour(sign==1?a:a+PI,.685)
 let q=sign*xx
 let x=max(0,q),z=zz
 if(q<0){z=sign*sin(a)*.59;x=.1*q}
 let h=sign==1?2.36:2.55
 let k=S(.0,.38,t),width=(.457-.107*t-.191*t*t)*sqrt(1-t**6)
 let xc=.37+.198*sin(t*2.67)+sign*.10*t*t+.06*t
 let X=lerp(x,xc+width*cos(a)*(1-.075*G(sin(a)/.35)),k)
 let Z=lerp(z,sign*sin(a)*width*(1.51-.47*t)+.07*sin(5*t),k)
 let y=-.38-h*t-.19*(1-k)*max(0,-cos(a))
 let ao=.80+.12*sin(PI*t)-.075*G(t/.16)-.29*G(X/.21)+.026*sin(14*a+4*t)
 return [sign*X-.015,y,Z-.009,ao*.92,ao*(.703+.045*t),ao*(.45+.085*t)]
 },true)
 mesh(body,root,rootMat)
 }
 let original=geo.attributes.position.array.slice(),cols=geo.attributes.color.array.slice(),parts=[]
 for(let i=0;i<original.length;i+=3){
 let [x,y,z]=original.subarray(i,i+3)
 if(y<.83)continue
 let a=Math.atan2(z-.04,x-.08),d=hypot((x-.08)*.80,z-.04)+.022*sin(3*a)+.013*sin(7*a+1)+.008*cos(11*a)
 let fuzz=.5+.25*sin(47*x+sin(28*z))*cos(32*z)+.19*sin(29*x+z*19)
 parts.push([i,d,fuzz])
 }
 function prep(cut,fill,polish){
 let p=geo.attributes.position,c=geo.attributes.color
 for(let [i,d,fuzz] of parts){
  let y=original[i+1],hole=S(.326,.215,d)*cut,decay=S(.31,.185,d+.052*(fuzz-.5))*(1-S(.1,.94,cut))
  let bottom=lerp(y,.57+.014*fuzz,hole)
  p.array[i+1]=lerp(lerp(bottom,.92+.009*fuzz,decay),y+.052*G(d/.26)*(1-polish),S(.22*d,.93+.22*d,fill))
  let darkness=(1-.5*hole*(1-fill)),resin=S(.34,.235,d)*fill*(1-polish)
  for(let j=0;j<3;j++)
   c.array[i+j]=lerp(lerp(cols[i+j]*darkness,[.076,.023,.009][j]*(.33+fuzz),decay),[.97,.91,.8][j],resin)
 }
 p.needsUpdate=c.needsUpdate=true;geo.computeVertexNormals()
 }
 function finish(){
 // Smooth lighting across the enamel equator and change the cervical tint
 // when the tooth is out of the gum for the standalone product turn.
 let no=geo.attributes.normal,co=geo.attributes.color
 const nn=no.array.slice()
 for(let j=0;j<=m;j++)for(let i=0;i<n;i++){
 let k=j*n+i,v=j/m
 if(Math.abs(v-.4)<.18){
 let normal=V()
 for(let q=-11;q<=11;q++)normal.addScaledVector(V().fromArray(nn,3*(k+q*n)),G(q/5))
 normal.normalize();no.setXYZ(k,normal.x,normal.y,normal.z)
 }
 if(v<.36){
 let b=.25*G((v-.09)/.18)
 co.setXYZ(k,cols[k*3]*(1+b),cols[k*3+1]*(1+1.23*b),cols[k*3+2]*(1+1.83*b))
 }
 }
 geo.attributes.normal.needsUpdate=co.needsUpdate=true
 }
 return {body,mat,prep,finish}
}
export function jaw(parent){
 let g=group(parent)
 for(let i of [-2,-1,1,2]){
 let t=tooth(g).body
 t.scale.set(.93,.90+.025*i,.92);t.position.set(i*1.94,.014,-.265*i*i)
 t.rotation.set(-.04*i,i*.235,.057*i)
 }
 let pink=phys({vertexColors:true,bumpMap:bump(512),bumpScale:.019,roughness:.39,clearcoat:.44,clearcoatRoughness:.226,sheen:.16,sheenColor:0xff7c73})
 let closed=0
 function ridge(u,v){
 let x=(u-.5)*11,z=(v-.5)*6.8,d=z+.069*x*x
 let base=.21-.22*d*d-.56*pow(abs(d)/1.52,4)+.034*sin(3*x+d*2)+.021*sin(6*d+x)
 let y=base+.105*cos(x*3.23)*S(.85,1.67,abs(d))+.23*G((abs(x)-.97)/.33)*G(d/.75)*(1-closed*.8)+.20*G((abs(x)-2.91)/.39)*G(d/.75)
 let shade=1
 for(let i=-2;i<=2;i++){
 let r=pow(abs((x-i*1.94)/(i?.91:1))**2.5+abs(d/.886)**2.5,.4),presence=i?1:1-closed
 y+=presence*(.145*G((r-.94)/.19)-.40*G((r-.48)/.38)-.27*G(r/.54))
 shade*=1-presence*(.60*G((r-.56)/.42)+.155*G((r-.99)/.21))
 }
 let l=(1+.023*sin(32*x+sin(d*10))*cos(29*d)+.017*sin(45*x+4*sin(3*d)))*shade*(.80+.078*cos(4*x-1.4*d)+.029*sin(13*x+5*d)+.024*cos(22*d-x))*(.7+.3*S(-2,.28,y))
 return [x,y,z,l*.71,l*.157,l*.164]
 }
 let geo=grid(184,130,ridge);mesh(g,geo,pink)
 let prev=0
 return t=>{if(prev!==t){closed=prev=t;geo.update()}}
}
