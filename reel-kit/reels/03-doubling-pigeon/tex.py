from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,glob
rng=np.random.default_rng(3)
# chalkboard
W,H=1600,1100
im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
f=lambda n,s:ImageFont.truetype(n,s)
d.text((W/2,170),"SAT TODAY",font=f('fonts/GochiHand-Regular.ttf',250),fill=235,anchor='mm')
d.line([(330,300),(1270,288)],fill=220,width=9)
d.text((W/2,450),"NO TALKING",font=f('fonts/GochiHand-Regular.ttf',170),fill=225,anchor='mm')
d.text((W/2,640),"NO PHONES",font=f('fonts/GochiHand-Regular.ttf',170),fill=225,anchor='mm')
d.text((W/2,850),"NO PIGEONS",font=f('fonts/GochiHand-Regular.ttf',190),fill=245,anchor='mm')
d.line([(430,935),(1190,922)],fill=235,width=10);d.line([(450,958),(1175,946)],fill=225,width=8)
a=np.asarray(im,float)/255;n=np.asarray(Image.fromarray((rng.random((H//3,W//3))*255).astype('u1')).resize((W,H),3),float)/255
a=a*np.clip(.45+.9*n,0,1);sm=np.asarray(Image.fromarray((rng.random((12,16))*255).astype('u1')).resize((W,H),3),float)/255
base=np.array([26,62,52.])[None,None]+(sm[...,None]*26)+(n[...,None]-.5)*6
o=base*(1-a[...,None])+np.array([240,240,228.])*a[...,None];Image.fromarray(o.clip(0,255).astype('u1')).save('board.png')
# paper sign on the glass
W,H=1100,760;im=Image.new('RGB',(W,H),(250,248,241));d=ImageDraw.Draw(im)
d.rectangle((0,0,W,190),fill=(150,18,36))
d.text((W/2,98),"SAT IN PROGRESS",font=f('fonts/Anton-Regular.ttf',124),fill=(255,255,255),anchor='mm')
A='fonts/Anton-Regular.ttf'
d.text((W/2,365),"QUIET",font=f(A,240),fill=(24,24,28),anchor='mm');d.text((W/2,615),"PLEASE",font=f(A,200),fill=(24,24,28),anchor='mm')
im.save('sign.png')
# laptop screen: margin
W,H=1200,760;im=Image.new('RGB',(W,H),(250,248,244));d=ImageDraw.Draw(im);d.rectangle((0,0,W,110),fill=(122,16,34));d.text((50,55),"margin",font=f(A,64),fill=(255,255,255),anchor='lm')
d.text((W/2,300),"Question 1 of 98",font=f(A,84),fill=(30,28,32),anchor='mm')
for i in range(4):
    d.rounded_rectangle((150,400+i*82,1050,466+i*82),18,outline=(150,140,140),width=5);d.ellipse((172,412+i*82,214,454+i*82),outline=(60,50,55),width=5)
im.save('screen.png')
# floor planks
W=1200;H=1600;o=np.zeros((H,W,3));pw=100
for i in range(W//pw):
    y0=int(rng.integers(0,500))-500
    while y0<H:
        L=int(rng.integers(420,760));c=np.array([176,118,70.])*(0.86+.26*rng.random());a_,b_=max(0,y0),min(H,y0+L)
        if b_>a_:
            g=np.asarray(Image.fromarray((rng.random((6,60))*255).astype('u1')).resize((b_-a_,pw),3).rotate(0),float).T/255
            g2=np.asarray(Image.fromarray((rng.random((max(2,(b_-a_)//160),34))*255).astype('u1')).resize((pw,b_-a_),3),float)/255
            blk=c[None,None]*(.80+.36*g2[...,None]);blk[:3]*=.45;blk[:,:3]*=.45;o[a_:b_,i*pw:(i+1)*pw]=blk
        y0+=L
Image.fromarray(o.clip(0,255).astype('u1')).save('floor.png')
