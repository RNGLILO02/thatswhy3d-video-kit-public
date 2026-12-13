from sources import *
from media import prepare,FILM
from html import escape
import shutil,sys,xml.etree.ElementTree as ET
sys.path.insert(0,str(ROOT/'scripts'))
from photo_credits import load_credit,credit_lines

C=ROOT/'examples'/'treatment-motion'
AI='Illustrative, AI-generated'
NOTE='AI-generated imagery · Nano Banana 3 in Google Flow'
def bitewing():
    svg=ET.fromstring((C/'molar.svg').read_text())
    defs=''.join(ET.tostring(e,encoding='unicode') for e in svg if e.get('id') in ('healthy','nerve','caries','filmFrame','bitewing'))
    return f'<svg class="aux" id="exam" viewBox="0 0 430 302" data-layout-allow-overflow><defs>{defs}</defs><g clip-path="url(#filmFrame)"><use href="#bitewing"/></g></svg>'

def credits(shots):
    block,text=credit_block(shots)
    (HERE/'qa/credits.txt').write_text(text)
    return block

def credit_block(shots):
    """Validate every supplied photo's sidecar and return (html, credits text). Writes nothing."""
    text=['C_cinematic','Two dental treatments',SPEC['disclaimer'],'',NOTE,
        'All illustrated plates are AI-generated. The bitewing is an invented diagram from examples/treatment-motion.',
        'The extraction and restoration are separate illustrative examples.','']
    lines=[]
    for s in shots:
        name=Path(s['source']).name
        if s.get('placeholder'):
            short='Placeholder · reference photograph is not included'
            lines.append(f'<div class="photo">{escape(short)}</div>')
            text.extend([s['id']+' · '+short,''])
        elif s['kind']=='photo':
            # Supplied photographs are credited from their sidecar only (scripts/photo_credits.py).
            src=Path(s['source']) if Path(s['source']).is_absolute() else ROOT/s['source']
            credit=load_credit(src)
            label='Composite dispensers' if s['id']=='S13' else 'LED curing light'
            short=f'{label} · {credit["creator"]} · {credit["license"]}'
            lines.append(f'<div class="photo">{escape(short)}</div>')
            text.extend([s['id']+' · reference photograph · '+name,short,
                 *[line.strip() for line in credit_lines(credit)],
                 'Adapted for this edit with a graded, defocused background, framing, grain, vignette and flare.',
                 'Sleeves and markings obscured.' if s['id']=='S13' else
                 'Markings and surroundings softened. Blue light effect added. Share-alike terms stay with the adapted photograph.',''])
        else:
            note={'S15':'Temporary AI still of articulating paper from the local Flow collection.',
                  'S16':'Temporary polished crown crop of S07 with an animated highlight.'}.get(s['id'],'') if s['fallback'] else 'Supplied AI still.'
            if s['id']=='S07': note+=' Tooth-free right-side crop also used on the left in S16.'
            text.append(f"{s['id']} · {name} · {note}")
    return '<div id="credits"><div>'+NOTE+'</div>'+''.join(lines)+'</div>','\n'.join(text)+'\n'

# Elliptical detail masks, specified on the fitted 1080 x 1920 image.
RACK={2:[18,39,(168,1077,144,133),(740,1040,165,155)],
 5:[25,45,(319,1158,344,142),(716,1027,348,164)],
 6:[33,51,(537,905,109,138),(793,1282,271,140)],
 10:[14,32,(620,713,192,154),(538,978,114,106)],
 12:[26,46,(257,1082,314,133),(737,1106,172,156)],
 15:[32,52,(400,935,228,144),(693,1074,245,203)]}
def art(n,s):
    if n==16:
        polish='<div class="gloss"><div class="shine"></div></div>' if s['fallback'] else ''
        return f'''<div class="shot pair" id="S16"><div class="optics"><div class="window"><div class="view" style="background:center/cover url(S07.jpg)"></div></div>
        <div class="window right"><div class="view"><img src="S16.jpg">{polish}</div></div></div></div>'''
    src=s['id']+'.jpg'
    extra=''
    if n==1: extra='<img class="tray" src="tray.png">'
    if n==14 and s['fallback']: extra='<div id="led"></div>'
    if n in RACK:
        start,end,*masks=RACK[n]
        if n==15 and s['fallback']: masks=[(805,1007,229,199),(285,1131,206,173)]
        s['rack']=[start,end]
        for j,(x,y,w,h) in enumerate(masks):
            extra+=f'<div class="focus f{j}" style="background:center/cover url({src});mask-image:radial-gradient(ellipse {w}px {h}px at {x}px {y}px,black 49%,transparent 100%)"></div>'
    return f'<div class="shot" id="{s["id"]}"><div class="camera"><div class="optics"><img class="plate" src="{src}">{extra}</div></div></div>'

def step(n,s):
    line=escape(s['caption'].splitlines()[0 if n!=1 else 1])
    if n in [6,9,15]:
        split='\n' if n==6 else ' · '
        left,right=escape(s['caption']).rsplit(split,1)
        line=f'<span class="active">{left}</span>'+('' if n==6 else split)+f'<span class="rest">{right}</span>'
    if n==12:
        line='<b>·</b>'.join(f'<span>{w}</span>' for w in line.split(' · '))+'<i id="bar"></i>'
    return f'<div class="step" id="t{n}">{line}</div>'

def check_inputs(shots):
    """Open every selected image and build the credits before any output is touched,
    so a bad photo or sidecar cannot leave a new plate next to an old credit."""
    from PIL import Image
    for s in shots:
        src=Path(s['source']) if Path(s['source']).is_absolute() else ROOT/s['source']
        try:
            with Image.open(src) as im: im.verify()
        except Exception as exc:
            raise SystemExit(f"{s['id']}: cannot read {src} ({exc}).")
    block=credit_block(shots)
    gsap_src=HERE/'node_modules/gsap/dist/gsap.min.js'
    if not gsap_src.is_file():
        raise SystemExit(f'{gsap_src} is missing. Run npm ci in {HERE}.')
    return block

def build():
    shots=resolve()
    report(shots)
    assert all(not s['reason'] or s['fallback'] for s in shots)
    credit_html,credit_txt=check_inputs(shots)
    FILM.mkdir(exist_ok=True)
    (HERE/'qa').mkdir(exist_ok=True)
    prepare(shots)
    shutil.copyfile(C/'film/manrope.woff2', FILM/'manrope.woff2')
    shutil.copyfile(HERE/'look.css', FILM/'look.css')
    gsap_src=HERE/'node_modules/gsap/dist/gsap.min.js'
    shutil.copyfile(gsap_src, FILM/'gsap.min.js')
    photos=''.join(art(i,s) for i,s in enumerate(shots,1))
    ornament=next(r.strip() for r in (C/'build.py').read_text().splitlines() if '<div class="ornament">' in r)
    headings=[shots[0]['caption'].splitlines()[0],'Wisdom tooth extraction','Cavity restoration','Results']
    titles=''.join(f'<div class="heading" id="h{i}">{h}</div>' for i,h in enumerate(headings))
    steps=''.join(step(n,s) for n,s in enumerate(shots[:-1],1))
    heal=''.join(f'<div class="milestone"><strong>{a}</strong> · {b}</div>' for a,b in (m.split(' · ') for m in shots[6]['caption'].splitlines()[1:]))
    labels=''.join(f'<div class="result" style="left:{x}px">{label}</div><div class="chip" style="left:{x+18}px">{AI}</div>' for x,label in zip((84,552),shots[-1]['caption'].splitlines()))
    config=json.dumps(shots,ensure_ascii=False,indent=2)
    (HERE/'edit.json').write_text(config+'\n')
    (FILM/'index.html').write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>C_cinematic</title>
<link rel="icon" href="data:,"><link rel="stylesheet" href="look.css"><script src="gsap.min.js"></script></head><body>
<div id="cinematic" data-layout-allow-safe-zone data-composition-id="cinematic" data-start="0" data-duration="{SPEC['total_duration_s']}" data-width="1080" data-height="1920">
 <div data-layout-allow-overflow>{photos}</div>
 <div class="leak" id="lamp"></div><div class="leak" id="arc"></div><div class="leak" id="blue"></div>
 <div id="veil"></div>
 <div class="scene-content">{ornament}<div class="titles">{titles}</div><div class="steps">{steps}</div></div>
 <div class="aux" id="healing">{heal}</div>{bitewing()}
 <div class="chip" id="disclosure" style="opacity:1">{AI}</div>
 <div id="results">{labels}{credit_html}</div>
 <footer>{SPEC['disclaimer']}</footer>
</div><script>const shots={json.dumps(shots,ensure_ascii=False)};const fps={FPS};
{(HERE/'motion.js').read_text()}</script></body></html>''')
    (HERE/'qa/credits.txt').write_text(credit_txt)
if __name__=='__main__': build()
