from PIL import Image,ImageDraw
import sys,glob,os
q=sys.argv[1]
w=int(sys.argv[2]);h=int(w*16/9)
k=int(sys.argv[3])
paths=sys.argv[4:] or sorted(glob.glob('frames/*jpg'))
out=Image.new('RGB',(k*w,h*((len(paths)+k-1)//k)))
for i,p in enumerate(paths):
 if p.isdigit():p='frames/%04d.jpg'%int(p)
 f=Image.open(p).resize((w,h),Image.Resampling.LANCZOS)
 ImageDraw.Draw(f).text((5,5),os.path.basename(p),fill='#ffffff')
 out.paste(f,((i%k)*w,(i//k)*h))
out.save('qa/'+q+'.jpg',quality=93)
