"""Records the narrator. The finished lines are already in voice/, so you only need this to change one.
Needs the kit's voice engines:  bash ../../setup.sh --voices

Pocket TTS copies the tone of voice/reference.wav, which is an excited read pushed higher and wider in pitch.
Change a line, run this, then update its word start times in voice/words.json (seconds from the start of the line)."""
import os,sys,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','voices'))
import engines as G
#   line: (text, seed, temperature, speed)
LINES=dict(a=("This pigeon doubles every second!",3,.7,1.0),b=("The room holds eight thousand!",41,.75,1.0),c=("Three percent full! Four seconds left!",160,.95,1.0),d=("One second ago, it was half empty!",120,.8,1.08))
def edge(a,sr):  # gentle trim: keep the quiet consonants at both ends
    w=int(.01*sr);e=np.convolve(np.abs(a),np.ones(w)/w,'same');i=np.where(e>.006*e.max())[0];a=a[max(0,i[0]-int(.05*sr)):i[-1]+int(.09*sr)].copy();n=int(.02*sr);a[:n]*=np.linspace(0,1,n);a[-3*n:]*=np.linspace(1,0,3*n);return a
def say(text,seed,temp):
    import sherpa_onnx as s
    a,sr=sf.read('voice/reference.wav');g=s.GenerationConfig();g.reference_audio=a.astype(np.float32).tolist();g.reference_sample_rate=int(sr);g.speed=1.;g.num_steps=10;g.extra={'seed':str(seed),'temperature':str(temp),'max_reference_audio_len':'12'};o=G._p().generate(text,g);return edge(np.array(o.samples),o.sample_rate),o.sample_rate
for k in sys.argv[1:] or LINES:
    t,seed,temp,speed=LINES[k];x,sr=say(t,seed,temp);sf.write('_t.wav',x,sr);os.system(f'ffmpeg -y -loglevel error -i _t.wav -af "atempo={speed}" -ar 48000 voice/v_{k}.wav');os.remove('_t.wav');a,sr=sf.read(f'voice/v_{k}.wav');print(k,round(len(a)/sr,2),'s, heard:',G.hear(a,sr),'| pitch, movement:',G.pitch(a,sr))
