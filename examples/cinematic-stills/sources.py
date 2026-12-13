"""Resolve a fresh edit list without writing anything to the stills directory."""
from pathlib import Path
import json, os, hashlib
from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPEC = json.loads((HERE/'shots.json').read_text())
FPS = SPEC['format']['fps']
TEMP = {
    'S13': ('assets/reference-photos/composite-syringes.jpg','photo'),
    'S14': ('assets/reference-photos/led-curing-light.png','photo'),
    'S15': ('assets/flow/reference/articulating-paper.jpg','AI'),
    'S16': (SPEC['shots'][6]['filename'],'AI'),
}

def placeholder(key):
    dest = HERE/'placeholders'/f'{key}.png'
    dest.parent.mkdir(exist_ok=True)
    if not dest.exists():
        im = Image.new('RGB', (900, 1200), (12, 36, 46))
        draw = ImageDraw.Draw(im)
        draw.rounded_rectangle((80, 280, 820, 980), radius=36, outline=(150, 196, 196), width=8)
        draw.text((120, 560), key, fill=(230, 242, 242))
        draw.text((120, 620), 'reference not included', fill=(170, 200, 200))
        im.save(dest)
    return dest

def duplicate(a,b):
    if not b.exists(): return False
    if a.samefile(b) or hashlib.sha256(a.read_bytes()).digest()==hashlib.sha256(b.read_bytes()).digest():
        return True
    with Image.open(a) as x,Image.open(b) as y:
        return x.size==y.size and not ImageChops.difference(x.convert('RGB'),y.convert('RGB')).getbbox()

def resolve():
    result=[]
    cursor=0
    for s in SPEC['shots']:
        key=s['id']
        p=ROOT/s['filename']
        if os.getenv('STILLS_DIR'):
            p=Path(os.environ['STILLS_DIR']).resolve()/Path(s['filename']).name
        elif not p.resolve().is_relative_to(ROOT):
            raise ValueError(f'{key} outside workspace')
        reason=''
        if not p.is_file() and p.with_suffix('.jpg').is_file():
            reason='jpeg-needs-png'
        elif not p.is_file(): reason='missing'
        else:
            try:
                # Reject copies of reference plates even with a changed extension.
                if key in TEMP and any(duplicate(p,ROOT/path) for path,_ in TEMP.values()):
                    reason='rejected copy of fallback'
                else:
                    with Image.open(p) as im:
                        if im.format!='PNG' or getattr(im,'is_animated',False): reason='rejected format'
                        im.load()
            except (OSError,ValueError): reason='unreadable PNG'
        kind='AI'
        placeholder_plate=False
        if reason=='jpeg-needs-png' and key not in TEMP and not os.getenv('STILLS_DIR'):
            raise RuntimeError(f'{key} is a JPEG at {p.with_suffix(".jpg")}. Expected a 1530x2720 PNG. Run: python3 scripts/upscale-stills.py')
        if reason and key in TEMP:
            path,kind=TEMP[key]
            p=ROOT/path
            if key=='S16' and len(result)>6: p=ROOT/result[6]['source']
            if not Path(p).is_file():
                p=placeholder(key)
                kind='placeholder'
                placeholder_plate=True
                reason='reference not included'
        elif reason and not os.getenv('STILLS_DIR'):
            raise RuntimeError(f'{key} {reason}: {p}')
        length=round(s['duration_s']*FPS)
        assert s['start_frame']==cursor
        cursor+=length
        try:
            source=str(Path(p).resolve().relative_to(ROOT))
        except ValueError:
            source=str(p)
        result.append(dict(id=key,start=s['start_frame'],frames=length,caption=s['caption'],
              transition=s['transition_out'].split(' ')[0],source=source,
              fallback=bool(reason and key in TEMP),kind=kind,reason=reason,placeholder=placeholder_plate))
    assert cursor==SPEC['format']['frames']==1170
    return result

def report(shots):
    for s in shots:
        state=('fallback' if s['fallback'] else 'unavailable')+' ('+s['reason']+')' if s['reason'] else 'real plate'
        print(f"{s['id']}  {state:<28} {s['kind']:<5} {s['source']}")
if __name__=='__main__': report(resolve())
