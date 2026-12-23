#!/usr/bin/env python3
"""Checks a finished Reel: what a transcriber hears for each line, how loud each line is, and the overall level.
  python3 tools/check.py 02-noir-lineup          (needs: bash setup.sh --voices)"""
import os,re,subprocess,sys,tempfile
KIT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));r=sys.argv[1];sys.path[:0]=[os.path.join(KIT,'reels',r),os.path.join(KIT,'voices')]
from timeline import S,E
from engines import hear,sf
v=os.path.join(KIT,'out',r+'.mp4');w=os.path.join(tempfile.mkdtemp(),'a.wav');subprocess.run(['ffmpeg','-y','-loglevel','error','-i',v,'-vn',w],check=True);a,sr=sf.read(w);a=a.mean(1)
def lufs(*c):return subprocess.run(['ffmpeg','-hide_banner',*c,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
for k in sorted(S,key=S.get):
    m=max([float(x) for x in re.findall(r'M:\s*(-?[\d.]+)',lufs('-ss',str(S[k]),'-t',str(max(.45,E[k]-S[k])),'-i',v))]+[-70]);print(f'{k:4s}{S[k]:6.2f}s {m:6.1f} LUFS  {hear(a[int(max(0,S[k]-.1)*sr):int((E[k]+.12)*sr)],sr)}')
t=lufs('-i',v);print('Whole Reel:',re.findall(r'I:\s*(-?[\d.]+) LUFS',t)[-1],'LUFS, peak',re.findall(r'Peak:\s*(-?[\d.]+) dBFS',t)[-1],'dBFS')
