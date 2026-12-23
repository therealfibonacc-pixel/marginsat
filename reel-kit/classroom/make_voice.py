#!/usr/bin/env python3
"""Record one line in a character's voice.

  python3 make_voice.py pigeon "Keep your voice down." ../reels/05-four-ways-to-cheat/voice/l_kvd.wav --speed 0.85
  python3 make_voice.py chick  "So, studying?"         ../reels/05-four-ways-to-cheat/voice/l_stu.wav

Needs ./setup.sh voices first. Prints what a speech-to-text model heard, so you can catch
garbled takes ("Wear a disguise" once came back as "Where are the skies?").
"""
import argparse,glob,os,subprocess,tempfile
import numpy as np,soundfile as sf,librosa
from scipy.signal import butter,sosfiltfilt
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models');SR=48000
PIGEON={'am_michael':.6,'bm_fable':.4}   # Kokoro voices, blended: a warm, dry professor
CHICK=1;CHICK_PITCH=1.26                 # Supertonic speaker 1, pitched up

def trim(a,sr,th=.02,pre=.02,post=.09):
  e=np.convolve(np.abs(a),np.ones(int(.01*sr))/int(.01*sr),'same');i=np.where(e>th*e.max())[0];a=a[max(0,i[0]-int(pre*sr)):i[-1]+int(post*sr)].copy();f=int(.012*sr);a[:f]*=np.linspace(0,1,f);a[-3*f:]*=np.linspace(1,0,3*f)**1.5;return a
def warm(a):
  """rumble out, a little chest, a little air. No compression: over-processing is what made the first voice sound cheap."""
  b=lambda o,f,k:sosfiltfilt(butter(o,f,k,fs=SR,output='sos'),a);h=b(2,65,'high');return h+.16*b(1,[110,240],'band')+.12*b(1,[3000,9000],'band')
def pigeon(text,speed):
  from kokoro_onnx import Kokoro
  k=Kokoro(os.path.join(M,'kokoro.onnx'),os.path.join(M,'voices.bin'));a,sr=k.create(text,voice=sum(w*k.get_voice_style(n) for n,w in PIGEON.items()),speed=speed,lang='en-us')
  return warm(librosa.resample(trim(np.asarray(a,float),sr),orig_sr=sr,target_sr=SR,res_type='soxr_vhq'))
def chick(text,speed):
  import sherpa_onnx as s
  d=os.path.join(M,'sherpa-onnx-supertonic-tts-int8-2026-03-06','');m=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(duration_predictor=d+'duration_predictor.int8.onnx',text_encoder=d+'text_encoder.int8.onnx',vector_estimator=d+'vector_estimator.int8.onnx',vocoder=d+'vocoder.int8.onnx',tts_json=d+'tts.json',unicode_indexer=d+'unicode_indexer.bin',voice_style=d+'voice.bin'),num_threads=2)
  t=s.OfflineTts(s.OfflineTtsConfig(model=m));g=s.GenerationConfig();g.sid=CHICK;g.speed=speed;g.num_steps=24;g.extra={'lang':'en'};r=t.generate(text,g);sr=r.sample_rate
  with tempfile.TemporaryDirectory() as q:
    sf.write(q+'/i.wav',trim(np.array(r.samples),sr),sr);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',q+'/i.wav','-af',f'asetrate={int(sr*CHICK_PITCH)},aresample={SR},atempo=0.9',q+'/o.wav'],check=True);return sf.read(q+'/o.wav')[0]
def heard(a):
  import sherpa_onnx as s
  d=glob.glob(os.path.join(M,'sherpa-onnx-whisper*'))[0]+'/';n=glob.glob(d+'*encoder*int8*')[0].split('/')[-1].split('-encoder')[0];r=s.OfflineRecognizer.from_whisper(encoder=d+n+'-encoder.int8.onnx',decoder=d+n+'-decoder.int8.onnx',tokens=d+n+'-tokens.txt',num_threads=2)
  st=r.create_stream();st.accept_waveform(SR,np.concatenate([np.zeros(SR//3),a,np.zeros(SR//2)]).astype(np.float32));r.decode_stream(st);return st.result.text.strip()
if __name__=='__main__':
  p=argparse.ArgumentParser();p.add_argument('who',choices=['pigeon','chick']);p.add_argument('text');p.add_argument('out');p.add_argument('--speed',type=float,default=1.0);q=p.parse_args()
  a=(pigeon if q.who=='pigeon' else chick)(q.text,q.speed);a=a/np.abs(a).max()*.85;sf.write(q.out,a,SR,subtype='PCM_24');print(f'{q.out}  {len(a)/SR:.2f}s  heard: {heard(a)}')
