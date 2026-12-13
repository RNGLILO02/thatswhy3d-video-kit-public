from pathlib import Path
import subprocess as sp,numpy as np,sys,json,re
from PIL import Image,ImageDraw
q=Path('qa');q.mkdir(exist_ok=True)
vid=sys.argv[1]
def run(*cmd):return sp.check_output(cmd,text=True)
probe=run('ffprobe','-v','error','-show_format','-show_streams','-of','json',vid)
(q/'probe.json').write_text(probe)
r=json.loads(probe)
v,a=r['streams']
assert (v['width'],v['height'],v['r_frame_rate'],v['codec_name'],v['pix_fmt'],v['nb_frames'])==(1080,1920,'30/1','h264','yuv420p','555')
assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
assert abs(float(r['format']['duration'])-18.5)<.02
print(r['format']['duration'],r['format']['size'])
aud=sp.run(['ffmpeg','-hide_banner','-nostats','-i',vid,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True).stderr
(q/'loudness.txt').write_text(aud)
summary=aud[aud.rindex('Summary:'):]
print(summary)
assert float(re.search('Peak:\\s+([-0-9.]+)',summary)[1])<=-1
assert abs(float(re.search('I:\\s+([-0-9.]+)',summary)[1])+14)<1
# Compare the high-contrast lettering in the disclosure region on every decoded frame.
raw=sp.check_output(['ffmpeg','-v','error','-i',vid,'-vf','crop=840:50:120:1684,format=gray','-f','rawvideo','-'])
x=np.frombuffer(raw,np.uint8).reshape((555,50,840))
mask=x[0]>184
counts=np.mean(x[:,mask]>150,axis=1)
assert mask.sum()>2800 and min(counts)>.94,(mask.sum(),min(counts))
print('Persistent disclosure verified on',len(x),'frames. Lowest bright pixel retention',min(counts))
sheets=[[0,21,34,53,70,94,113,114,142,156,157,166,182,193,206,222],
 [230,250,258,281,300,318,332,333,343,355,366,378,387,391,403,412],
 [415,418,425,430,440,450,453,461,468,483,496,497,511,525,539,554]]
samples=sum(sheets,[])
where='+'.join('eq(n\\,%d)'%i for i in samples)
sp.run(['ffmpeg','-v','error','-y','-i',vid,'-vf','select='+where,'-fps_mode','passthrough','-start_number','0','-compression_level','2','qa/decoded-%02d.png'],check=True)
for j,items in enumerate(sheets):
 w,h=306,544
 grid=Image.new('RGB',(w*4,h*4))
 for i,f in enumerate(items):
  p=q/('decoded-%02d.png'%samples.index(f))
  im=Image.open(p).resize((w,h),Image.Resampling.LANCZOS)
  arr=np.array(im)[110:395].astype(float)
  assert arr.std()>12,f
  if i and items[i-1]+1==f:
   diff=np.mean(abs(arr-prev))
   print('Mean absolute pixel change',f-1,f,round(diff,3))
   assert diff>.8
  prev=arr
  draw=ImageDraw.Draw(im);draw.text((7,6),str(f),fill='white',stroke_width=1,stroke_fill='black')
  grid.paste(im,(i%4*w,i//4*h))
 grid.save(q/('review%d.jpg'%j),quality=94)
