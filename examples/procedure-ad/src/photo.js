import * as T from 'three'
import {S} from './model'
let gl=new T.WebGLRenderer({preserveDrawingBuffer:true})
gl.setSize(1080,1920)
let scene=new T.Scene,cam=new T.OrthographicCamera(-1,1,1,-1,0,1)
let mat=new T.ShaderMaterial({
 uniforms:{im:{value:null},dep:{value:null},move:{value:0},dir:{value:1},scale:{value:1},px:{value:0}},
 vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`
 uniform sampler2D im,dep;
 uniform float move,dir,scale,px;
 varying vec2 v;
 void main(){
  vec2 p=v-.5;
  float roll=(move-.5)*.045*dir;
  p=mat2(cos(roll),.5625*sin(roll),-1.778*sin(roll),cos(roll))*p/scale;
  vec2 uv=p+.5+vec2(px,.014*(move-.5));
  vec2 shift=vec2(.098*dir,-.026)*(move-.5);
  vec2 sampleUV=uv;
  for(int j=0;j<1;j++){
    float z=texture2D(dep,sampleUV).r;
    sampleUV=uv+shift*(z-.275)-.115*(move-.5)*p*z;
  }
  vec3 c=texture2D(im,sampleUV).rgb;
  float beam=exp(-pow(abs((v.x+.48*v.y-2.45*move+.49)*5.),2.));
  c+=vec3(.11,.159,.178)*beam*(.17+c);
  gl_FragColor=vec4(c,1.);
 }`})
scene.add(new T.Mesh(new T.PlaneGeometry(2,2),mat))
let tex={},loader=new T.TextureLoader()
export const loaded=Promise.all([1,5,10,11].flatMap(n=>['d','s'].map(async c=>tex[c+n]=await loader.loadAsync(c+n+(c=='d'?'.png':'.jpg')))))
export function photo(n,x){
 let t=.43*x+.57*S(-.115,1.14,x)
 let u=mat.uniforms;u.im.value=tex['s'+n];u.dep.value=tex['d'+n];u.move.value=t;u.dir.value=n===5||n===10?-1:1
 u.scale.value=({1:1.13,5:1.22,10:1.13,11:1.16}[n])+.17*t
 u.px.value=({1:-.008,5:.063,10:.01,11:.035}[n])+.033*(t-.5)*u.dir.value
 gl.render(scene,cam)
 return gl.domElement
}
