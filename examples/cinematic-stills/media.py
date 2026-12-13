"""Non-destructive grading, crop preparation and anonymization for the supplied media."""
from PIL import Image,ImageFilter,ImageOps,ImageEnhance,ImageDraw
import numpy as np
from sources import ROOT,HERE
FILM=HERE/'film'
FIT=Image.Resampling.LANCZOS
ridge=(716,730,1517,2154)
crown=(116,690,764,1843)

def crop(a,box):
    return a.crop(tuple(round(v*a.size[i%2]/(1530,2720)[i%2]) for i,v in enumerate(box)))

def image(a):
    return Image.fromarray(np.uint8(np.clip(a,0,255)))

def mask(size,polygon,blur):
    m=Image.new('L',size)
    ImageDraw.Draw(m).polygon(polygon,fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur))

def clean_dispensers(a):
    # Work in the reference image's 900x600 coordinate system. Rebuild the
    # paper sleeves with cylindrical shading. Preserve rims, grip and threads.
    scale=a.width/900
    y,x=np.ogrid[:a.height,:a.width]
    y=y.astype('f')/scale; x=x.astype('f')/scale
    for polygon,ink in [
        ([(347,184),(524,169),(528,216),(350,229)],(222,171,66)),
        ([(342,253),(524,256),(522,302),(341,300)],(194,213,204)),
        ([(289,347),(473,352),(472,397),(284,394)],(189,63,45)),
        ([(207,423),(391,434),(387,481),(203,470)],(222,192,87))]:
        (l,t),(r,u),_,_=polygon
        v=(y-t-(x-l)*(u-t)/(r-l))/46
        texture=(.76+.30*np.exp(-((v-.32)/.34)**2)+.07*np.exp(-((v-.83)/.11)**2))
        shade=image(texture[:,:,None]*np.array(ink,dtype='f'))
        a.paste(shade,mask=mask(a.size,[(round(i*scale),round(j*scale)) for i,j in polygon],2.6))
    for cx,cy in [(804,172),(740,284),(690,376),(627,461)]:
        cx,cy=int(cx*scale),int(cy*scale)
        w,h=(20,25) if cx>790*scale else (15,23)
        b=(int(cx-w*scale),int(cy-h*scale),int(cx+w*scale),int(cy+h*scale))
        patch=a.crop(b)
        arr=np.array(patch)
        patch=Image.new('RGB',patch.size,(31,27,25))
        if cx>int(790*scale):
            k=mask(a.size,[(round(i*scale),round(j*scale)) for i,j in [(787,149),(807,149),(815,193),(793,198)]],2)
            a.paste(patch,b,k.crop(b))
        else: a.paste(patch,b)
    return a

def prepare_fallback(a,n):
    if n==13:
        a=clean_dispensers(a)
        a=ImageEnhance.Color(a).enhance(.66)
    if n==14:
        # Keep the instrument in focus, soften the printed display, base and surrounding packaging.
        m=mask(a.size,[(131,60),(163,57),(197,118),(242,213),(293,323),(357,547),
             (416,606),(338,630),(254,626),(198,510),(215,445),(233,418),(186,237),(154,124)],6)
        a=Image.composite(a,a.filter(ImageFilter.GaussianBlur(14)),m)
        for box in [(247,285,279,328),(261,345,300,396),(332,586,431,637),(248,452,285,511)]:
            k=Image.new('L',a.size); ImageDraw.Draw(k).ellipse(box,fill=255)
            a=Image.composite(a.filter(ImageFilter.GaussianBlur(9)),a,k.filter(ImageFilter.GaussianBlur(3)))
        a=ImageEnhance.Color(a).enhance(.24)
    if n==15: a=ImageEnhance.Color(a).enhance(.8)
    # Defocused full-bleed copy beneath each proportionally fitted plate.
    bg=ImageOps.fit(a,(270,480),FIT).filter(ImageFilter.GaussianBlur(25))
    bg=ImageEnhance.Color(bg).enhance(.36)
    bg=Image.blend(bg,Image.new('RGB',bg.size,'#082537'),.84 if n!=15 else .48).resize((1080,1920),FIT)
    width={13:904,14:600,15:1080}[n]
    im=a.resize((width,round(a.height*width/a.width)),FIT)
    x=(1080-width)//2; y=940-im.height//2
    k=Image.new('L',im.size)
    if n==15:
        k=Image.fromarray(np.uint8(np.minimum(1,np.minimum(np.arange(width),np.arange(width)[::-1])/134)*255)[:,None]).resize(im.size)
    else:
        ImageDraw.Draw(k).rounded_rectangle((0,0,width-1,im.height-1),radius=28,fill=255)
        shadow=Image.new('L',bg.size);shadow.paste(k,(x,y+20))
        bg=Image.composite(Image.new('RGB',bg.size,'#091c24'),bg,shadow.filter(ImageFilter.GaussianBlur(38)))
    bg.paste(im,(x,y),k)
    return grade(bg,n)

def grade(a,n):
    raw=np.array(a,dtype='f')
    h,w=raw.shape[:2]
    y,x=np.ogrid[-1:1:complex(h),-1:1:complex(w)]
    lum=raw.mean(2)/255.
    deep=(1-lum)**2
    raw+=deep[:,:,None]*np.array([-4,10,14],dtype='f')
    raw+=(lum**2)[:,:,None]*np.array([6,1,-6],dtype='f')
    raw*=1-(.11*(x*x+y*y))[:,:,None]
    if n==16: raw+=np.exp(-((x+.05)**2/.42+(y+.02)**2/.09))[:,:,None]*np.array([7,13,19])
    # Off-axis streak and fixed, fine grain.
    streak=np.exp(-((y+(.46 if n==16 else .30))/.005)**2-((x+.98)/.55)**2)
    raw+=streak[:,:,None]*np.array([12,20,24])
    raw+=np.random.default_rng(42+n).normal(0,1.65,(h,w,1))
    return image(raw)

def prepare(shots):
    for i,shot in enumerate(shots,1):
        a=Image.open(ROOT/shot['source']).convert('RGB')
        if i==7: a=crop(a,ridge)
        if shot['fallback']:
            if i==16: a=grade(crop(a,crown),i)
            else: a=prepare_fallback(a,i)
        if i!=16 and a.width>1350:
            a=ImageOps.fit(a,(1350,2400),FIT)
        if i==1:
            # Feather the near tray outline on a transparent layer.
            tray=a.resize((1080,1920),FIT)
            tray.putalpha(mask(tray.size,[(607,1442),(613,1423),(633,1405),(666,1392),(995,1300),
                (1020,1296),(1080,1302),(1080,1610),(1010,1600),(670,1486),(622,1460)],5))
            tray.crop((570,1260,1080,1640)).save(FILM/'tray.png')
        a.save(FILM/(shot['id']+'.jpg'),quality=97,subsampling=0)
