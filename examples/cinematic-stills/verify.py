"""Verify stream and presentation timing, extract midpoints and both sides of each cut."""
import subprocess as sp, json,sys
from pathlib import Path
import numpy as np
from PIL import Image
video=sys.argv[1]
qa=Path('qa')
shots=json.loads(Path('edit.json').read_text())
probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',video]))
(qa/'probe.json').write_text(json.dumps(probe,indent=2))
s,=probe['streams']
for k,v in dict(codec_name='h264',codec_type='video',width=1080,height=1920,pix_fmt='yuv420p',
    sample_aspect_ratio='1:1',r_frame_rate='30/1',avg_frame_rate='30/1',nb_frames='1170').items():
    assert s[k]==v,(k,s.get(k))
assert float(s['duration'])==float(probe['format']['duration'])==39
print('ffprobe verified 1080 × 1920, H.264 yuv420p, SAR 1:1, 30 fps, 1170 frames, 39 seconds, silent.')
pts=np.array([float(x) for x in sp.check_output(['ffprobe','-v','error','-show_entries','packet=pts_time','-of','csv=p=0',video],text=True).splitlines()])
assert np.allclose(np.sort(pts),np.arange(1170)/30,atol=.000001)
frames={0,1,2,70,71,1079,1080,1169,340,422,423,425,437,438,594,790,830,981}
for entry in shots:
    f=entry['start']
    frames.update([f,f+entry['frames']//2])
    if f: frames.add(f-1)
folder=qa/'final'
folder.mkdir(exist_ok=True)
select='+'.join(f'eq(n\\,{n})' for n in sorted(frames))
sp.run(['ffmpeg','-loglevel','error','-y','-i',video,'-vf','select='+select,'-fps_mode','passthrough',
        '-start_number','0',str(folder/'frame%03d.png')],check=True)
for ix,f in enumerate(sorted(frames)):
    (folder/f'frame{ix:03d}.png').replace(folder/f'{f}.png')
sp.run([sys.executable,'grid.py','final','4','2','324'],check=True)
print('Extracted',len(frames),'frames in',folder)
# Measure decoded luma, allowing for H.264 residuals. Use the actual chip text
# area, avoiding the rounded translucent edges and the moving background.
def diff(a,b):
    return float(np.mean(np.abs(a.astype(np.int16)-b)))
def read_luma(bounds,start=0):
    x,y,w,h=bounds
    cmd=['ffmpeg','-v','error','-i',video,'-vf',f'trim=start_frame={start},crop={w}:{h}:{x}:{y},extractplanes=y','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-']
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        for i in range(start,1170):
            buf=proc.stdout.read(w*h)
            assert len(buf)==w*h
            yield np.frombuffer(buf,np.uint8).reshape((h,w))
        assert not proc.stdout.read() and proc.wait()==0
footer=chip=None
stats={'footer':[],'disclosure':[],'pair chips':[],'hold':[]}
for n,band in enumerate(read_luma((80,1518,920,226))):
    if n==0:
        footer=band[158:,:]
        chip=band[:44,276:644]
        assert chip.min()<120 and footer.min()<80
    stats['footer'].append(diff(band[158:,:],footer))
    shot=next(s for s in shots if s['start']<=n<s['start']+s['frames'])
    if shot['id']=='S16':
        for offset in (-234,234):
            stats['pair chips'].append(diff(band[:44,276+offset:644+offset],chip))
    elif shot['kind']=='AI': stats['disclosure'].append(diff(band[:44,276:644],chip))
    else: assert diff(band[:44,276:644],chip)>35,(n,'unexpected AI disclosure')
for n,frame in enumerate(read_luma((0,0,1080,1920),1080)):
    if n==0: lock=frame
    stats['hold'].append(diff(frame,lock))
report={k:dict(samples=len(v),worst_mean_luma_delta=round(max(v),4)) for k,v in stats.items()}
print(report)
(qa/'stability.json').write_text(json.dumps(report,indent=2))
assert max(stats['hold'])<1.6 and all(max(v)<5 for v in stats.values())
