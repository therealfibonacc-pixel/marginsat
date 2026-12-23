#!/usr/bin/env python3
"""Render a Reel from start to finish.

  python3 render.py 02-noir-lineup                     full video -> out/02-noir-lineup.mp4
  python3 render.py 02-noir-lineup --stills 0,5.2,12   contact sheet of those seconds -> out/02-noir-lineup-stills.jpg
  python3 render.py 02-noir-lineup --sound             rebuild only the sound and put it on the last render
  python3 render.py --list                             show every Reel in the kit
"""
import argparse,json,os,re,subprocess,sys,shutil
KIT=os.path.dirname(os.path.abspath(__file__));REELS=os.path.join(KIT,'reels')
ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('reel',nargs='?');ap.add_argument('--stills');ap.add_argument('--cols',default='6');ap.add_argument('--sound',action='store_true');ap.add_argument('--jobs',type=int,default=os.cpu_count() or 2);ap.add_argument('--list',action='store_true')
a=ap.parse_args();names=sorted(d for d in os.listdir(REELS) if os.path.exists(os.path.join(REELS,d,'reel.json')))
if a.list or not a.reel:print('\n'.join(names));sys.exit()
if a.reel not in names:sys.exit(f'No Reel called {a.reel}. Choose from: '+', '.join(names))
D=os.path.join(REELS,a.reel);B=os.path.join(KIT,'build',a.reel);O=os.path.join(KIT,'out');os.makedirs(B,exist_ok=True);os.makedirs(O,exist_ok=True)
env=dict(os.environ,PYTHONPATH=os.pathsep.join([D,os.path.join(KIT,'engine')]));cfg=json.load(open(os.path.join(D,'reel.json')))
def run(*c,**k):return subprocess.run(list(map(str,c)),check=True,env=env,cwd=D,**k)
if a.stills:
    run(sys.executable,'film.py','s',a.stills,a.cols);shutil.move(os.path.join(D,'st.jpg'),os.path.join(O,a.reel+'-stills.jpg'));print('out/'+a.reel+'-stills.jpg');sys.exit()
silent=os.path.join(B,'silent.mp4')
if not (a.sound and os.path.exists(silent)):
    # share the frames out by how much motion blur each one needs, so every core finishes together
    src=open(os.path.join(D,'film.py')).read();blur=eval(re.search(r'^BLUR=(.*)$',src,re.M).group(1))
    dur=float(run(sys.executable,'-c','import timeline;print(timeline.DUR)',capture_output=True,text=True).stdout);n=round(dur*30);cost=[]
    for i in range(n):
        k=1
        for s,e,q in blur:
            if s<=i/30<e:k=q
        cost.append(k+.35)
    jobs=max(1,min(a.jobs,8));cuts=[0];u=0
    for i,c in enumerate(cost):
        u+=c
        if len(cuts)<jobs and u>=sum(cost)*len(cuts)/jobs and i//30*30>cuts[-1]:cuts.append(i//30*30)
    cuts.append(n);parts=[os.path.join(B,f'part{i}.mp4') for i in range(len(cuts)-1)]
    print(f'Drawing {n} frames on {len(parts)} core(s)...',flush=True)
    ps=[subprocess.Popen([sys.executable,'film.py','r',str(cuts[i]),str(cuts[i+1]),p],env=env,cwd=D) for i,p in enumerate(parts)]
    if any([p.wait() for p in ps]):sys.exit('A part failed to render. The error is above.')
    lst=os.path.join(B,'parts.txt');open(lst,'w').write(''.join(f"file '{p}'\n" for p in parts));run('ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-c','copy',silent)
print('Mixing the sound...',flush=True);run(sys.executable,'mix.py',stdout=subprocess.DEVNULL);wav=os.path.join(B,'mix.wav');shutil.move(os.path.join(D,'mix.wav'),wav)
for x in('stem_v.wav','stem_m.wav'):
    if os.path.exists(os.path.join(D,x)):shutil.move(os.path.join(D,x),os.path.join(B,x))
af=cfg['master']
if af=='loudnorm':   # measure first, then apply one clean gain
    base='loudnorm=I=-14:TP=-1.5:LRA=11';r=subprocess.run(['ffmpeg','-hide_banner','-i',wav,'-af',base+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(r[r.rindex('{'):r.rindex('}')+1])
    af=base+f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:linear=true"
out=os.path.join(O,a.reel+'.mp4');run('ffmpeg','-y','-loglevel','error','-i',silent,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-af',af,'-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',out);print('Done: out/'+a.reel+'.mp4')
