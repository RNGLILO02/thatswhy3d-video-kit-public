def edit(path,r):
 s=open(path).read()
 for a,b in r:
  assert a in s,a
  s=s.replace(a,b)
 open(path,'w').write(s)
edit('src/model.js',[
('r=1.003*cos(t*PI/2);','r=1.003*pow(cos(t*PI/2),1.46);'),
('y=.72+.458*sin(t*PI/2)','y=.72+.458*sin(t*PI/2)'),
('let w=S(-.24,.93,y),oc=(1-.48*G((y+.22)/.36))','let w=S(-.18,1.26,y),oc=(1-.24*G((y+.16)/.49))'),
('1-2.8*crevice','1-3.85*crevice'),('-.12*G(ax/.15)','-.05*G(ax/.15)'),('.65+.25*w','.58+.292*w'),('.41+.38*w','.314+.45*w'),
('let ao=.82+.13*sin(PI*t)-.19*G(t/.16)','let ao=.80+.12*sin(PI*t)-.075*G(t/.16)'),
('let k=S(.0,.33,t)','let k=S(.0,.38,t)'),('.35+.26*sin(t*2.35)','.37+.198*sin(t*2.67)'),('.449-.15*t-.145*t*t','.457-.107*t-.191*t*t'),('1-.18*G(sin(a)/.24)','1-.075*G(sin(a)/.35)'),
('.024*sin(3*a)+.02*sin(7*a+1)+.012*cos(11*a)','.022*sin(3*a)+.013*sin(7*a+1)+.008*cos(11*a)'),
('.5+.24*sin(116*x)*cos(72*z)+.20*sin(39*x+z*21)','.5+.25*sin(47*x+sin(28*z))*cos(32*z)+.19*sin(29*x+z*19)'),
('S(.305,.14,d+.09*(fuzz-.5))','S(.31,.185,d+.052*(fuzz-.5))'),('.90+.052*fuzz','.92+.009*fuzz'),('.149,.058,.018','.076,.023,.009'),('.55+.036*fuzz','.57+.014*fuzz'),
('bumpScale:.008','bumpScale:.019'),('.78,l*.205,l*.185','.70,l*.15,l*.147'),
('let y=base+.23','let y=base+.105*cos(x*3.23)*S(.85,1.67,abs(d))+.23'),
('bumpScale:.0013','bumpScale:.0033')])
edit('src/tools.js', [('0xbcc9ce','0xacbfc9'),('roughness:.207','roughness:.172'),('roughness:.315','roughness:.238'),
('.228,.97,.135,.021','.172,.944,.112,.021'),('.277,.982,.244,.065','.228,.967,.213,.065'),
('-.97;glow.intensity=4.2','-.97;glow.intensity=11.2')])
edit('src/studio.js',[
('gl.shadowMap.type=T.PCFSoftShadowMap','gl.shadowMap.type=T.PCFShadowMap'),('key.shadow.normalBias=.019','key.shadow.radius=4;key.shadow.normalBias=.015'),
('Intensity=.46','Intensity=.327'),('0xffefd7,2.1','0xfff3e5,1.52'),('0x7edfff,2.64','0x8de4ff,2.23'),
('c*=.93;', '''float ao=0.;
  for(int i=1;i<=12;i++){
   vec2 of=vec2(1.,.5625)*(.022+.006*float(i))*d;
   float z1=10.8/(36.-texture2D(depth,v+of).x*35.7);
   float z2=10.8/(36.-texture2D(depth,v-of).x*35.7);
   vec2 dz=vec2(z-z1,z-z2);
   ao+=dot(clamp(dz*10.,-1.,1.),1.-smoothstep(vec2(.26),vec2(.82),abs(dz)));
   d=mat2(-.73737,.67549,-.67549,-.73737)*d;
  }
  c*=.81*exp(-max(0.,ao)*.048);'''),
('vec2 offset=stepv*sqrt(t)*d+mv*(fract(t*7.)-.5);','vec2 offset=stepv*sqrt(t)*d+mv*(fract(t*7.)-.5);if(z>35.)offset*=.12;'),
('.018*coc','.014*coc'),('center.y=-1.05+.19*s;distance=10.75+1.43*s','center.y=-1.49+.025*s;distance=12.4+1.25*s'),
('6.9-1.6','7.38-1.47'),('.77\n }else','.70\n }else'),('distance-.72+.64*up','distance-.72+.55*up'),('blur=.42','blur=.52'),
('3.43*up+4.4*out','3.65*up+4.6*out'),('1.50*up','1.76*up'),('end?14:7+12','end?18:6+14')])
