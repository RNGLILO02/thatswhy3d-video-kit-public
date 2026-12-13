"""Original 120 BPM cue. All oscillators, transients, sweeps and reflections synthesized at 48 kHz."""
import numpy as np, wave, subprocess as sp,json
rng=np.random.default_rng(1284)
sr=48000
N=int(sr*18.5)
bus=np.zeros((N,2))
pi=np.pi
sin,exp=np.sin,np.exp
hz=lambda m:440*2**((m-69)/12)
T=lambda s:np.arange(int(sr*s))/sr
def hit(start,wav,gain=1,pan=0):
 a=round(start*sr);x=max(0,-a);a=max(0,a)
 if a>=N:return
 w=wav[x:x+N-a]*gain
 p=np.asarray(pan)
 if p.ndim:p=p[x:x+len(w)]
 bus[a:a+len(w),0]+=w*np.sqrt(1-p)
 bus[a:a+len(w),1]+=w*np.sqrt(1+p)
def noise(t,h,l):
 n=rng.normal(size=len(t))
 f=np.fft.rfftfreq(len(n),1/sr)
 a=np.fft.irfft(np.fft.rfft(n)*exp(-(f/l)**4)*(1-exp(-(f/h)**2)),n=len(n))
 return a/np.std(a)
def env(t,atk,dec):return (1-exp(-t/atk))*exp(-t/dec)
def kick(a,g):
 t=T(.44)
 wave=sin(2*pi*(48*t+2.6*(1-exp(-t*48))+.18*(1-exp(-t*440))))
 hit(a,np.tanh(1.43*wave)*env(t,.0009,.121)+.26*noise(t,2200,8000)*exp(-t*340),g)
def clap(a,g):
 t=T(.26)
 for j in range(3):
  hit(a-.011+j*.011,noise(t,800,5400)*env(t,.00045,[.008,.009,.047][j]),g*.21,[-.3,.3,0][j])
 hit(a,sin(2*pi*(186*t+.7*(1-exp(-t*55))))*env(t,.001,.038),.235*g)
def hat(a,g,p,d):
 t=T(.195)
 hit(a,noise(t,6600,15000)*env(t,.0008,d),g,p)
def bass(a,m,hold,g=.42):
 t=T(hold+.12)
 p=2*pi*hz(m)*t+.19*(1-exp(-75*t))
 x=np.tanh(1.14*sin(p)+.42*sin(2*p)+.20*sin(3*p)*exp(-t*4)+.09*sin(4*p))
 hit(a,x*env(t,.005,.54)*exp(-np.maximum(t-hold,0)*45),g)
def note(a,m,g,p,d=.19,echo=True):
 t=T(min(2.5,d*9))
 ph=2*pi*hz(m)*t
 pluck=(sin(ph+1.4*exp(-t*27)*sin(ph*2.001))+.32*sin(2.003*ph)*exp(-t*9)+.15*sin(3.005*ph)*exp(-t*12)+.18*sin(ph*.996))
 w=pluck*env(t,.0022,d)
 hit(a,w,g,p)
 if echo:
  hit(a+.375,w,g*.235,-p*.85)
  hit(a+.75,w,g*.095,p-.08)
def swish(a,d,g,pan):
 t=T(2*d)
 env=exp(-((t-d)/(.41*d))**2)
 w=noise(t,250,1380)*.62+noise(t,1700,8100)*.24+noise(t,84,310)*.34
 hit(a-d,w*env,g,pan*(t/d-1))
# Two four-bar phrases, then the resolution
prog=[(38,[57,61,64,66]),(33,[57,59,61,64]),(40,[56,59,62,66]),(35,[54,57,61,62])]
for beat in range(36):
 a=beat/2
 if beat not in (15,30,35):
  kick(a,.88 if beat%4==0 else .78)
 if beat%2 and beat<34:clap(a,.86)
 if beat<34:
  hat(a+.25,.107,.26,.034 if beat%2==0 else .053)
  hat(a+.131,.048,-.33,.012)
  if beat%4 in [1,3]:hat(a+.389,.061,-.19,.018)
 if beat in [7,14,23,29]:kick(a+.375,.43)
for bar in range(9):
 a=bar*2
 root,ch=prog[bar%4]
 if bar<8:
  for offset,shift,length in [(0,0,.25),(3,12,.089),(5,0,.217),(8,0,.24),(10,7,.14),(12,12,.082),(13,0,.21)]:
   if bar in [3,7] and offset>=12:continue
   bass(a+offset*.125+.038,root+shift,length)
 else:bass(a+.04,root,.94)
 for j,m in enumerate(ch):
  t=T(2.32)
  ph=2*pi*t*hz(m)
  sidechain=1-.6*exp(-(t%.5)*11)
  hit(a,(sin(ph*.996)+sin(ph*1.004)+.27*sin(2*ph))*env(t,.046,2.24)*sidechain*np.clip(5*(2.26-t),0,1),.033,(-1)**j*.57)
  for off in ([0,6,11] if bar%2==0 else [0,3,10]):
   if bar>=8 and off:continue
   note(a+off*.125+.005*j,m,.068,(-1)**j*.4,.116)
 motifs=[[(0,78),(3,76),(6,73),(10,69),(13,73)],[(0,76),(6,73),(9,71),(12,69)],[(0,71),(3,76),(5,78),(10,80),(14,76)],[(0,78),(4,73),(7,71),(12,69),(14,73)]]
 for j,(step,m) in enumerate(motifs[bar%4]):
  if bar>=8:continue
  note(a+.125*step,m if bar!=5 or j!=0 else 81,.137 if j==0 else .112,.21*sin(bar+j),.185)
for j,a in enumerate([0,1,2,3.5,4.5,6,7.5,8.5,9.5,10.5,12,13.5,14.5,15.5]):
 big=a in [1,2,7.5,9.5,15.5]
 if a:swish(a-.018,.305 if big else .176,.119 if big else .064,(-1)**j)
 t=T(.31)
 hit(a,sin(2*pi*(64*t+3.1*(1-exp(-31*t))))*env(t,.001,.07),.38 if big else .206)
 hit(a+.033,noise(t,1800,8000)*env(t,.00045,.009),.116)
for a in [3.23,11.86]:
 for k in range(2):note(a+k*.031,95-k*7,.037,.31,.033,False)
# Soft rotary texture, then a short glassy sweep and sonic signature
t=T(1.47)
hit(10.49,(noise(t,2800,5700)*.53+sin(2*pi*(518*t+32*t**2)))*np.sin(pi*t/1.47)**2,.039,.18)
for a in [13.5,14.89,16.3,17.86]:
 for k,m in enumerate([85,88,93]):note(a+.046*k,m,.037,-.42+.4*k,.21)
for k,m in enumerate([69,73,76,78,81]):
 note(15.5+k*.125,m,.144,.31*np.cos(k),.5)
note(17,78,.134,0,.51);note(17.25,76,.084,-.3,.33)
# Subtle stereo room returns, saturation and tail
dry=bus.copy()
for i in range(22):
 delay=int((.027+i*.0133)*sr)
 bus[delay:]+=dry[:-delay,::-1 if i%2 else 1]*.047*exp(-i/9)
bus=np.tanh(bus*1.12)*.88
bus[-25600:]*=np.cos(np.linspace(0,pi/2,25600)[:,None])**2
with wave.open('music.wav','wb') as out:
 out.setparams((2,2,sr,0,'NONE',''))
 out.writeframes(np.int16(32767*bus).tobytes())
cmd=['ffmpeg','-hide_banner','-y','-i','music.wav','-af']
af='loudnorm=I=-14:TP=-1.85:LRA=7:print_format=json'
measured=sp.run(cmd+[af,'-f','null','-'],capture_output=True,text=True).stderr
r=json.loads(measured[measured.rindex('{'):measured.rindex('}')+1])
print(r)
filt=af+':measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true'.format(**r)
sp.run(cmd+[filt,'-ar','48000','-c:a','pcm_s24le','mix.wav'],check=True)
