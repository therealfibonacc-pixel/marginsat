# lay the counter, hook and captions over the rendered frames and encode with sound
import cv2,numpy as np,json,sys,math,subprocess,os
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;T0,TB,FEND=1.9,17.1,555;cnt=np.load('cnt.npy');vt=json.load(open('vt.json'))
AN='fonts/Anton-Regular.ttf';IB='fonts/InterDisplay-Black.otf'
FC={}
def font(p,s):
    k=(p,s)
    if k not in FC:FC[k]=ImageFont.truetype(p,s)
    return FC[k]
TC={}
def text(s,p,size,fill,st=0,stc=(16,17,24),ls=0):
    k=(s,p,size,fill,st,stc,ls)
    if k in TC:return TC[k]
    f=font(p,size);x0,y0,x1,y1=f.getbbox(s,stroke_width=st);w=int(f.getlength(s))+2*st+60;h=int(size*1.55)+2*st
    sh=Image.new('L',(w,h),0);ImageDraw.Draw(sh).text((30+st,st+8),s,font=f,fill=255,stroke_width=st,stroke_fill=255)
    a=np.asarray(sh);bl=cv2.GaussianBlur(np.roll(a,10,0),(0,0),9).astype('f4')/255*.55
    im=Image.new('RGBA',(w,h),(0,0,0,0));ImageDraw.Draw(im).text((30+st,st+8),s,font=f,fill=(*fill,255),stroke_width=st,stroke_fill=(*stc,255))
    r=np.asarray(im).astype('f4')/255;al=r[...,3];A=al+bl*(1-al);C=(r[...,:3]*al[...,None])/np.maximum(A,1e-4)[...,None]
    o=np.dstack([C,A]).astype('f4');ys,xs=np.where(A>.004);cb=f.getbbox('H');mid=st+8+(cb[1]+cb[3])//2;m=min(mid,max(mid-ys.min(),ys.max()+1-mid));o=np.pad(o,((max(0,m-mid),max(0,mid+m-h)),(0,0),(0,0)));mid+=max(0,m-mid);o=o[mid-m:mid+m,xs.min():xs.max()+1];TC[k]=o;return o
def paste(fr,o,cx,cy,sc=1,rot=0,al=1):
    if sc<=0 or al<=0:return
    h,w=o.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc);R=int(math.hypot(w,h)*sc/2)+4 if rot else None
    bw,bh=(2*R,2*R) if rot else (int(w*sc)+4,int(h*sc)+4);M[0,2]+=bw/2-w/2+(cx-bw/2)%1;M[1,2]+=bh/2-h/2+(cy-bh/2)%1
    pm=o.copy();pm[...,:3]*=pm[...,3:];t=cv2.warpAffine(pm,M,(bw,bh),flags=cv2.INTER_AREA if sc<.7 else cv2.INTER_LINEAR)
    x,y=int(math.floor(cx-bw/2)),int(math.floor(cy-bh/2));X0,Y0,X1,Y1=max(0,x),max(0,y),min(W,x+bw),min(H,y+bh)
    if X0>=X1 or Y0>=Y1:return
    t=t[Y0-y:Y1-y,X0-x:X1-x]*al;d=fr[Y0:Y1,X0:X1];fr[Y0:Y1,X0:X1]=np.clip(d*(1-t[...,3:])+t[...,:3]*255+.5,0,255).astype('u1')
def pop(u,o=.28):  # overshoot scale
    if u<0:return 0
    return 1-math.exp(-u*16)*math.cos(u*24)
WH=(255,255,255);YE=(255,214,64);RD=(255,64,56)
def line(fr,words,t,y,size,st=9,gap=.30,hold=None,col=None):
    # words: (text,start) appear one by one, last spoken one highlighted
    f=font(IB,size);sp=f.getlength(' ')*1.02;ws=[f.getlength(w) for w,_ in words];tot=sum(ws)+sp*(len(ws)-1);x=W/2-tot/2
    for i,(w,s) in enumerate(words):
        if t>=s-.03:
            on=(i==len(words)-1 or t<words[i+1][1]-.03);c=(col or YE) if on else WH;u=t-s+.03;paste(fr,text(w,IB,size,c,st),x+ws[i]/2,y,.86+.14*min(1.12,pop(u)))
        x+=ws[i]+sp
def words(k,parts,wt):
    a,b=vt[k];tot=sum(wt);t=a;o=[]
    for p,w in zip(parts,wt):o.append((p,t));t+=(b-a-.06)*w/tot
    return o
vA=words('a',['THIS','PIGEON','DOUBLES','EVERY','SECOND'],[.8,1.6,1.7,1.1,1.6]);vB=words('b',['the','room','holds','eight','thousand.'],[.5,1,1.3,1,2]);vC=words('c1',['three','percent','full.'],[1,1.7,1.2]);vC2=words('c2',['four','seconds','left.'],[1,1.8,1.2]);vD=words('d',['one','second','ago,','it','was','half','empty.'],[1,1.7,1.5,.5,.8,1.4,1.9])
ce=[1];
def hud(fr,f):
    t=f/30
    # hook: on screen from the very first frame, words light up as he says them
    if t<T0-.001:
        k=1
        cur=max([i for i,(w,s) in enumerate(vA) if t>=s-.03],default=-1)
        def row(ix,y,size):
            f_=font(AN,size);sp=f_.getlength(' ')*1.1;ws=[f_.getlength(vA[i][0]) for i in ix];x=W/2-(sum(ws)+sp*(len(ws)-1))/2
            for i,w in zip(ix,ws):paste(fr,text(vA[i][0],AN,size,YE if i==cur else WH,11),x+w/2,y,(1.0+.07*(pop(t-vA[i][1])*(1 if i==cur else 0)))*k);x+=w+sp
        row([0,1],284,136);row([2],428,158);row([3,4],562,112)
        return
    if t<TB+.05:
        n=int(cnt[f]);kb=max(0,int((t-T0)+1e-6));u=(t-T0)-kb
        pct=n/8192*100;heat=np.interp(kb,[7,10,12],[0,.6,1]);c=tuple(int(a+(b-a)*min(1,heat*2)) if heat<.5 else int(b+(d-b)*(heat*2-1)) for a,b,d in zip(WH,YE,RD))
        if t>14.4:c=RD;u=9;kb=12
        sh=(1.0+.24*math.exp(-u*11)*math.cos(u*22)) if u<.6 else 1;am=np.interp(t,[9,13.9,14.4,14.45],[0,7,9,0]);jx,jy=am*math.sin(t*97),am*math.cos(t*83)
        e=min(1,max(0,(t-4.82)/.3));e=e*e*(3-2*e);cy=632+(352-632)*e;paste(fr,text(f'{n:,}',AN,216,c,13),W/2+jx,cy+jy,sh*(.88+.12*e))
        lab=f"{pct:.0f}% FULL" if n>=48 else f"{'PIGEONS'}"
        if n>=48:
            y=520;w=430;x0=int(W/2-w/2);ov=fr[y-27:y+27,x0-6:x0+w+6].astype('f4');fr[y-27:y+27,x0-6:x0+w+6]=0
            m=Image.new('L',((w+12)*2,54*2),0);d=ImageDraw.Draw(m);d.rounded_rectangle((0,0,(w+12)*2-1,107),54,fill=255);A=np.asarray(m.resize((w+12,54),Image.LANCZOS)).astype('f4')[...,None]/255
            m2=Image.new('L',((w+12)*2,54*2),0);d=ImageDraw.Draw(m2);d.rounded_rectangle((12,12,12+max(0,int(w*2*min(1,pct/100)))+0,95),42,fill=255) if pct>4 else d.rounded_rectangle((12,12,12+84*pct/4,95),min(42,int(42*pct/4)),fill=255);B=np.asarray(m2.resize((w+12,54),Image.LANCZOS)).astype('f4')[...,None]/255
            o=ov*(1-A)+np.array([16,17,24])*A;o=o*(1-B)+np.array([226,38,52])*B;fr[y-27:y+27,x0-6:x0+w+6]=o.clip(0,255).astype('u1')
            paste(fr,text(lab,IB,36,WH,0),W/2,y+1)
    if t<TB:
        if vt['b'][0]-.05<t<vt['b'][1]+.35:line(fr,vB,t,1404,68)
        if vt['c1'][0]-.05<t<vt['c1'][1]+.02:line(fr,vC,t,1404,84)
        if vt['c2'][0]-.05<t<vt['c2'][1]+.45:line(fr,vC2,t,1404,84,col=RD)
        if vt['d'][0]-.05<t<vt['d'][1]+.28:
            if t<vD[3][1]-.03:line(fr,vD[:3],t,690,88)
            else:line(fr,vD[3:],t,690,88,col=RD)
yy,xx=np.mgrid[0:H,0:W].astype('f4');vg=1-.20*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.1)*2.2,0,1)**1.4;vg=vg[...,None]
def frame(f,src='fin'):
    fr=cv2.imread(f'{src}/{f:04d}.jpg')[:,:,::-1]
    if fr.shape[0]!=H:fr=cv2.resize(fr,(W,H),interpolation=cv2.INTER_CUBIC)
    t=f/30;k=float(np.interp(t,[0,12.9,14.3,17.0,17.5,18.5],[.16,.20,.46,.46,.40,.36]));sa=float(np.interp(t,[0,12.9,14.3,18.5],[1.05,1.06,1.16,1.14]))
    x=np.arange(256)/255.;lut=((x-k*np.sin(2*np.pi*x)/(2*np.pi))*255).clip(0,255).astype('u1');fr=cv2.LUT(np.ascontiguousarray(fr),lut)
    l=cv2.cvtColor(fr,cv2.COLOR_RGB2GRAY);fr=cv2.addWeighted(fr,sa,cv2.merge([l,l,l]),1-sa,0)
    fr=np.clip(fr*vg+.5,0,255).astype('u1').copy();hud(fr,f);return fr
r_=subprocess.run('ffmpeg -i mix.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr;I_=float(r_.split('I:')[-1].split('LUFS')[0]);AF=f'volume={-13.6-I_:.2f}dB,aresample=176400,alimiter=limit=0.74:attack=1:release=60:level=disabled,aresample=44100'
if __name__=='__main__':
    print(AF)
    if sys.argv[1]=='s':
        fs=[int(round(float(x)*30)) for x in sys.argv[2].split(',')]
        for f in fs:cv2.imwrite(f'h_{f:04d}.jpg',frame(f,sys.argv[3] if len(sys.argv)>3 else 'fin')[:,:,::-1],[1,92])
    else:
        src,out=sys.argv[2],sys.argv[3]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','17','-maxrate','24M','-bufsize','32M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-af',AF,'-c:a','aac','-b:a','256k','-ar','44100','-t','18.5','-movflags','+faststart','tmp_out.mp4'],stdin=subprocess.PIPE)
        for f in range(FEND):p.stdin.write(frame(f,src).tobytes())
        p.stdin.close();assert p.wait()==0;import shutil;shutil.copyfile('tmp_out.mp4',out)
