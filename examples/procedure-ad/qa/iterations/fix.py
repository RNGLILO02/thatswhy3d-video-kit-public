exec(open('modify.py').read().split("edit('src/model")[0])
edit('src/show.js',[
("let y=1547,cy=1360","let y=1571,cy=1383"),
("ctx.imageSmoothingQuality='high';ctx.drawImage(source,0,0,W,H)","""ctx.imageSmoothingQuality='high'
 let lift=182*S(4.19,5.19,t)*(1-S(5.65,6.32,t))
 ctx.drawImage(source,0,-lift,W,H)
 if(lift>0)ctx.drawImage(source,0,H-8,W,8,0,H-lift-1,W,lift+1)"""),
("9.5,'Decay'","9.5,'Inspect'")])
edit('src/photo.js',[('for(int j=0;j<3;j++)','for(int j=0;j<1;j++)'),('vec2(.115*dir,-.031)','vec2(.098*dir,-.026)')])
edit('depth.py',[('GaussianBlur(2.6)','GaussianBlur(7.5 if i==11 else 5.8)')])
