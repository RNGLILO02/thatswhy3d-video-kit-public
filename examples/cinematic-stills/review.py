"""Generate compact contact sheets of the latest export ordered by cut."""
from pathlib import Path
from PIL import Image,ImageDraw
import json
folder=Path('qa/final')
shots=json.loads(Path('edit.json').read_text())
for ix in range(0,16,8):
    result=Image.new('RGB',(8*220,3*410),'#122f49')
    draw=ImageDraw.Draw(result)
    for col,s in enumerate(shots[ix:ix+8]):
        for row,offset in enumerate([0,s['frames']//2,s['frames']-1]):
            n=s['start']+offset
            x=col*220;y=row*410
            result.paste(Image.open(folder/f'{n}.png').resize((216,384),Image.Resampling.LANCZOS),(x,y))
            draw.text((x+4,y+387),f"{s['id']}  {n}",fill='white')
    result.save(folder/f'review{ix//8}.jpg',quality=97)
strip=Image.new('RGB',(1080,6*250))
for i,n in enumerate([408,422,423,437,438,459]):
    strip.paste(Image.open(folder/f'{n}.png').crop((0,1175,1080,1425)),(0,250*i))
strip.resize((810,1125)).save(folder/'milestones.jpg',quality=96)
