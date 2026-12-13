from PIL import Image,ImageDraw
from pathlib import Path
import sys
folder=Path('qa')/sys.argv[1]
files=sorted([p for p in folder.iterdir() if p.stem.isnumeric()],key=lambda f:int(f.stem))
cols,rows,width=map(int,sys.argv[2:])
h=width*16//9
for ix in range(0,len(files),cols*rows):
    grid=Image.new('RGB',((width+4)*cols,(h+20)*rows),'#152a38')
    for j,f in enumerate(files[ix:ix+rows*cols]):
        x=j%cols*(width+4);y=j//cols*(h+20)
        grid.paste(Image.open(f).resize((width,h),Image.Resampling.LANCZOS),(x,y))
        ImageDraw.Draw(grid).text((x+10,y+h+1),f.stem,fill='white')
    grid.save(folder/f'grid{ix//(cols*rows)}.jpg',quality=95)
