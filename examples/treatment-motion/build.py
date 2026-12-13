from pathlib import Path
from html import escape
import json
def read(n):return Path(n).read_text()
def credit_block():
    """On-screen credits written by prepare.py from the insets actually used."""
    f=Path('film/credits.json')
    if not f.is_file():
        raise SystemExit('film/credits.json is missing. Run: python3 prepare.py')
    c=json.loads(f.read_text())
    return f'{escape(c["title"])}<div>{escape(c["line"])}</div><small>{escape(c["small"])}</small>'
def use(n,x=0,y=0,extra=''):
    return f'<use href="#{n}" x="{x}" y="{y}" {extra}/>'
def group(n,content,extra=''):
    return f'<g id="{n}" {extra}>{content}</g>'
def tool(n,content):
    return group(n,content,'class="tool" filter="url(#shade)"')
def photo(n,w,h=266):
    return f'<div class="plate" style="width:{w+20}px;height:{h+20}px"><img src="{n}.png" width="{w}" height="{h}" alt="{n.replace("-"," ")}"></div>'
def inset(no,content,ai=False):
    return f'<div id="im{no}" class="inset">{content}'+('<div class="chip" data-layout-allow-safe-zone>Illustrative, AI-generated</div>' if ai else '')+'</div>'
# The placard in the top-right of the empty room is covered on the display copy.
chair=photo('dental-chair',355).replace('</div>','<i class="placard"></i></div>')
paper=photo('articulating-paper',266).replace('</div>','''<svg class="pointers" width="286" height="286"><g fill="none" stroke="#fff" stroke-width="8"><path d="M-23 119L54 145M312 179L211 161"/></g><path d="M-23 119L54 145M312 179L211 161" stroke="#173951" stroke-width="4"/><g stroke="white" stroke-width="4"><circle cx="54" cy="145" r="9" fill="#144c95"/><circle cx="211" cy="161" r="9" fill="#cb4e47"/></g></svg></div>''')
photos=inset(1,chair)+inset(4,photo('surgical-handpiece',266),True)+inset(5,photo('elevators',490)+photo('forceps',355))+inset(6,photo('sutures',355))+inset(8,photo('explorer',231))+inset(10,photo('high-speed-handpiece',472))+inset(11,photo('detector-dye',266),True)+inset(12,photo('etch-and-bond',266),True)+inset(13,photo('led-curing-light',220))+inset(14,paper,True)
title=['Two dental treatments','Wisdom tooth extraction','Cavity restoration','Healing site · restored tooth']
labels=['General overview · not a treatment plan','Local anesthesia','Incision and gum flap','Sectioning if needed','Elevators loosen · forceps lift','Rinse the socket','Sutures if needed','Healing varies','Exam and X-ray','Local anesthesia · rubber dam','Removing decay with a bur','Optional detector dye','Etch · rinse · bond','Composite · cure each layer','Shape · polish · check bite']
headings=''.join(f'<div class="heading" data-layout-allow-safe-zone id="h{i}">{s}</div>' for i,s in enumerate(title))
sub=''.join(f'<div class="label" id="l{i}">{s}</div>' for i,s in enumerate(labels))
defs='\n'.join(''.join(line.strip() for line in read(n+'.svg').splitlines()) for n in ['palette','molar','wisdom','tools'])
defs+='''
<defs>
 <linearGradient id="topFade" x2="0" y2="1"><stop stop-color="black"/><stop offset=".096" stop-color="white"/></linearGradient>
 <mask id="instrumentZone" maskUnits="userSpaceOnUse" x="30" y="376" width="1020" height="800">
  <rect x="30" y="376" width="1020" height="800" fill="url(#topFade)"/>
 </mask>
 <clipPath id="traceClip"><rect id="traceWindow" x="650" y="557" width="0" height="130"/></clipPath>
 <clipPath id="examArea"><rect x="84" y="388" width="912" height="1072"/></clipPath>
 <clipPath id="scope"><rect x="65" y="378" width="950" height="781" rx="35"/></clipPath>
</defs>'''
def forceps(i):
    return tool('forceps'+i, f'''<g transform="rotate(18) scale(.91)">
    <g id="jaw{i}a">{use('jaw')}</g><g id="jaw{i}b"><use href="#jaw" transform="scale(-1 1)"/></g>
    <circle cy="-160" r="22" fill="url(#steel)" stroke="#385d74" stroke-width="4"/><circle cy="-160" r="7" fill="#3c596c"/></g>''')
wisdom='''
<g id="wisdom" clip-path="url(#scope)">
 <use href="#bed"/>
 <g id="rootPiece"><g clip-path="url(#rootHalf)"><use href="#angled"/></g></g>
 <g id="crownPiece"><g clip-path="url(#topHalf)"><use href="#angled"/></g></g>
 <path id="seam" d="M551 808L794 657" fill="none" stroke="#576877" stroke-width="6" stroke-dasharray="11 11"/>
 <path id="slice" d="M551 808L794 657" fill="none" stroke="#fffef5" stroke-width="9"/>
 <path id="rinse" d="M590 641Q571 769 665 883T737 1036Q764 1039 748 956C727 863 816 891 880 925Q969 948 862 799L802 729" fill="none" stroke="#47bde6" stroke-width="39" opacity=".8"/>
 <g id="closure"><use href="#healedGum" fill="url(#gm)" stroke="#c88480" stroke-width="4"/></g>
 <g id="hinge"><use href="#flap"/></g>
 <path id="trace" clip-path="url(#traceClip)" d="M660 600Q720 574 788 650" stroke="#864858" stroke-width="8" stroke-dasharray="2 16" fill="none"/>
 <g id="stitches" stroke="#24495e" stroke-width="6" fill="none">''' + ''.join(f'<path id="loop{i}" transform="translate({x} {y}) rotate(-14)" d="M-19 -18C-37 33 31 53 24 6Q23 -11 2 -17Q-14 -24 -20 -10Q-21 -1 -6 0L18 -39M-6 0L-32 -36"/>' for i,(x,y) in enumerate([(614,722),(699,738)]))+'''</g>
 <g transform="translate(658 718)"><g id="numb1"><use href="#num"/></g></g>
</g>'''
tools1=tool('syringe',use('inject'))+tool('surgery',use('drill',extra='transform="scale(.68 .83)"'))+tool('elevator',use('lever'))+forceps('A')+forceps('B')+tool('water',use('nozzle'))
healing=''
for i,x in enumerate([99,405,711]):
    healing+=f'''<g transform="translate({x} 599)"><g id="sample{i}">
    <use href="#sample"/><use href="#profile" fill="#f3e8d8" stroke="#c8a481" stroke-width="5"/>'''
    if i==0: healing+='<path id="clot" d="M53 109Q130 81 221 112Q212 157 203 226Q193 304 159 213Q131 139 116 228Q91 299 83 234Z" fill="#af767c"/>'
    if i==1: healing+='<use href="#profile" fill="#e0b5a2"/>'
    if i==2: healing+='<g id="newBone"><use href="#profile" fill="url(#bn)" stroke="#dfc6a9" stroke-width="6"/><use href="#profile" fill="url(#pores)"/></g>'
    healing+='<g fill="url(#gm)" stroke="#c68883" stroke-width="4">'
    if i<2:healing+=f'<g id="sLeft{i}"><use href="#leftGum"/></g><g id="sRight{i}"><use href="#rightGum"/></g>'
    else:healing+='<path d="M-4 60Q-4 37 15 38Q135 52 255 38Q274 37 274 60V81Q274 95 256 92Q135 101 14 92Q-4 95 -4 80Z"/>'
    healing+='</g></g></g>'
healing+='<path id="axis" d="M124 1193H956" stroke="#82b6b5" stroke-width="5"/>'
for i,(x,s,w) in enumerate(zip([234,540,846],['Days','Weeks','Months'],['clot','gum','bone'])):
    healing+=f'<g id="stage{i}" data-layout-allow-safe-zone><path d="M{x} 964V1179" stroke="#75aaa8" stroke-width="3" stroke-dasharray="4 12"/><circle cx="{x}" cy="1193" r="13" fill="#007578" stroke="white" stroke-width="5"/><text x="{x}" y="1281" text-anchor="middle" fill="#18384d" font-size="44" font-weight="760">{s}</text><text x="{x}" y="1340" text-anchor="middle" fill="#00696c" font-size="44">{w}</text></g>'
molar='''
<g id="molar">
 <use href="#foundation"/>
 <g id="damBack"><path d="M99 650Q510 714 981 650L976 717Q590 758 104 717Z" fill="url(#blue)" stroke="#206396" stroke-width="4"/></g>
 <use href="#mainTooth"/>
 <g id="lesion" mask="url(#burMask)"><use href="#stain"/></g>
 <g id="dam">
  <path d="M100 649Q229 701 332 647C355 636 358 710 385 718Q544 769 698 719C726 712 733 635 751 648Q848 694 980 649V755Q777 813 540 791T100 755Z" fill="url(#blue)" stroke="#286fa0" stroke-width="4"/>
  <path d="M114 665Q229 716 333 658Q352 724 383 731Q544 781 702 730Q735 720 753 660Q845 705 966 664" stroke="#c1f3fc" fill="none" stroke-width="7"/>
  <path d="M125 727L320 681L276 709M309 755L364 717M787 725L756 682L931 724" fill="none" stroke="#1674b2" opacity=".6" stroke-width="6"/>
 </g>
 <g transform="translate(540 653)"><g id="numb2"><use href="#num"/></g></g>
 <path id="violet" d="M483 535Q538 568 598 535C587 576 616 626 522 616Q477 614 483 535Z" fill="#8852bc" opacity=".8"/>
 <path id="dyeRinse" d="M458 478Q499 525 506 583Q548 632 580 576L610 508" stroke="#6fcdf1" stroke-width="29" fill="none"/>
 <path id="gel" d="M453 509L481 522L487 553M594 553L604 520L627 507" fill="none" stroke="#138cdb" stroke-width="18"/>
 <path id="gelRinse" d="M440 475L486 533Q538 665 595 534L626 474" fill="none" stroke="#75d9f6" stroke-width="30"/>
 <path id="adhesive" d="M479 522C497 547 469 587 502 610Q523 624 570 612C609 603 586 547 603 523" fill="none" stroke="#d4ab37" stroke-width="9"/>
 <g id="layer1"><use href="#increment" fill="url(#resin)" stroke="#bb9e68" stroke-width="3"/></g>
 <g id="layer2"><use href="#finish" fill="url(#resin)" stroke="#bdab88" stroke-width="3"/>
  <path id="excess" d="M477 518Q531 493 605 519Q542 553 477 518Z" fill="#fcf8ec" stroke="#bfa788" stroke-width="3"/>
 </g>
 <path id="shine" d="M464 520Q540 565 614 519" fill="none" stroke="white" stroke-width="10"/>
 <g id="paper"><path d="M275 476Q562 525 856 473L855 491Q534 542 275 494Z" fill="#2259a9" stroke="#183e85" stroke-width="4"/></g>
 <g id="opponent">
  <path d="M344 429Q557 393 729 429Q756 466 690 487Q656 499 601 473Q569 452 540 483Q515 508 481 479Q432 448 409 472Q349 505 344 429Z" stroke="#778f9b" fill="url(#iv)" stroke-width="5"/>
  <path d="M380 441Q540 415 696 441Q700 467 655 451Q588 427 551 459Q532 474 503 459Q435 426 397 455Q380 466 380 441Z" fill="url(#dn)" stroke="#cf9958" stroke-width="3"/>
 </g>
</g>
<g clip-path="url(#examArea)" data-layout-allow-overflow><g id="xray"><g transform="translate(-215 -151)" clip-path="url(#filmFrame)"><use href="#bitewing"/></g></g></g>'''
tools2=tool('explorer',use('probe'))+tool('fast',use('drill'))+tool('dye',use('brush',extra='color="#6c33b1"'))+tool('etch',use('nozzle',extra='transform="rotate(23) scale(.93)"'))+tool('bond',use('brush',extra='color="#edbd57"'))+''.join(tool('light'+str(i),use('lamp')+f'<path id="beam{i}" d="M-28 1H28L117 196H-117Z" fill="url(#beam)"/>') for i in range(3))+tool('cup',use('drill',extra='transform="scale(.88 .77)"')+'<path d="M-14 -27H14L29 3Q0 14 -29 3Z" fill="url(#teal)" stroke="#164967" stroke-width="3"/>')
art=defs+wisdom+group('chapter1tools',tools1,'mask="url(#instrumentZone)" data-layout-allow-overflow')+group('healing',healing)+group('introMolar',use('foundation')+use('mainTooth')+use('stain'))+molar+group('chapter2tools',tools2,'mask="url(#instrumentZone)" data-layout-allow-overflow')+group('endRidge',use('ridge'))
Path('film/look.css').write_text(read('look.css'))
Path('film/index.html').write_text(f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><title>Two dental treatments</title>
<link rel="icon" href="data:,"><link rel="stylesheet" href="look.css"><script src="gsap.min.js"></script></head><body>
<div id="treatment" data-composition-id="treatment" data-start="0" data-duration="30" data-width="1080" data-height="1920">
 <div id="mist" data-layout-ignore></div>
 <div class="scene-content">
 <div class="ornament"><i></i><svg width="54" height="50" viewBox="0 0 54 50"><g stroke="#08787b" stroke-width="3.3" stroke-linejoin="round" fill="none"><path d="M27 8Q7 -2 6 15Q6 21 10 26Q13 30 14 40Q18 53 23 34Q27 20 31 34Q37 53 40 40Q41 30 44 26Q54 11 42 5Q37 3 27 8Z"/><path d="M17 11Q26 16 32 12" stroke-linecap="round"/></g></svg><i></i></div>
 <div class="titles">{headings}</div><div class="steps">{sub}</div>
 <div class="spacer"></div><div class="photoArea">{photos}<div id="credits" data-layout-allow-safe-zone>{credit_block()}</div></div>
 </div>
 <svg id="art" width="1080" height="1920" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">{art}</svg>
 <footer data-layout-allow-safe-zone>Educational visualization · not medical advice</footer>
</div><script>{read("motion.js")}</script></body></html>''')
