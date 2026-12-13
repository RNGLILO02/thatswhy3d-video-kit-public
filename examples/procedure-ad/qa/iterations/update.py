exec(open('modify.py').read().split("edit('src/model")[0])
edit('src/studio.js',[
('scene.environment=new T.PMREMGenerator(gl).fromScene(new RoomEnvironment(),.025).texture','''const room=new RoomEnvironment()
for(let [x,y,z,sx,sy,sz,color,intensity] of [[-1.6,.6,3,.43,3.8,.06,0xffeee0,5.6],[2,.4,2.1,.19,3.4,.09,0xb5eaff,8],[.9,-1,-1.34,.22,.11,2.1,0x84e7ff,5.3],[-1.85,-.7,.1,.17,.22,2.3,0xffedcd,3.2]]){
 const card=new T.Mesh(new T.BoxGeometry(sx,sy,sz),new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(intensity)}))
 card.position.set(x,y,z);room.add(card)
}
scene.environment=new T.PMREMGenerator(gl).fromScene(room,.014).texture'''),
('Intensity=.327','Intensity=.293'),
('scene.environmentRotation.y=.5*t','scene.environmentRotation.y=.5*t;rim.intensity=end?3.8:2.05'),
('end?18:6','end?24:6'),('S(12,13.39,t)','S(12.12,13.32,t)'),
('main.mat.roughness=b?.39-.245*shine:.2','main.mat.roughness=b?.32-.175*shine:.206'),
('b?.32-.238*shine:.126','b?.22-.138*shine:.123'),
('4.36*S(4.04','4.90*S(4.04'),('4.96*S(5.54','5.50*S(5.54')])
edit('src/model.js',[
('r=.685+.318*S(0,.84,t)','r=.685+.318*S(0,1.005,t)'),('1.003*pow(cos(t*PI/2),1.46)','1.003*pow(cos(t*PI/2),1.54)'),
('let [x,z]=contour(a,r)','let [x,z]=contour(a,r*(1+.004*sin(18*a+v*5)*sin(11*a-v*4)+.003*cos(33*a+v*8)))'),
('let tint=.022','let tint=.008*sin(41*a+7*v)+.028'),
('lerp(lerp(bottom,.92+.009*fuzz,decay),y+.028*G(d/.26)*(1-polish),fill)','lerp(lerp(bottom,.92+.009*fuzz,decay),y+.052*G(d/.26)*(1-polish),S(.22*d,.93+.22*d,fill))'),
('l*.70,l*.15,l*.147','l*.71,l*.157,l*.164'),
('let l=shade*','let l=(1+.023*sin(32*x+sin(d*10))*cos(29*d)+.017*sin(45*x+4*sin(3*d)))*shade*'),
('y=-.39+1.11*t','y=-.39+1.11*t+.09*sin(t*PI)')])
edit('src/tools.js',[('.112-.031*v','.128-.03*v'),('rotor.rotation.y=t*40','rotor.rotation.y=t*33'),('new T.IcosahedronGeometry(.009+rnd()*.021','new T.IcosahedronGeometry(.011+rnd()*.024')])
