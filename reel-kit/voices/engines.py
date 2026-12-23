"""Three free text-to-speech engines behind one small interface, plus tools for picking the best take.

kokoro(text, voice, speed, semitones)   quick, clear, good for testing
pocket(text, reference, seed, temp)     natural acting; copies the tone of a short reference clip
supertonic(text, voice 0-9, speed)      44.1 kHz, the deep detective is voice 7
Every function returns (samples, sample_rate). Run `bash setup.sh --voices` first.
"""
import os,re,glob,functools,warnings,numpy as np,soundfile as sf
from scipy.signal import resample
warnings.filterwarnings('ignore')
M=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'models')
P=os.path.join(M,'sherpa-onnx-pocket-tts-2026-01-26','');U=os.path.join(M,'sherpa-onnx-supertonic-tts-int8-2026-03-06','');W=os.path.join(M,'sherpa-onnx-whisper-base.en','')
one=functools.lru_cache(None)
def _f(d,n):return sorted(glob.glob(d+n+'*.onnx'),key=lambda x:'int8' in x)[0]
@one
def _k():
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(M,'kokoro-v1.0.onnx'),os.path.join(M,'voices-v1.0.bin'))
@one
def _p():
    import sherpa_onnx as s
    return s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(pocket=s.OfflineTtsPocketModelConfig(lm_flow=_f(P,'lm_flow'),lm_main=_f(P,'lm_main'),encoder=_f(P,'encoder'),decoder=_f(P,'decoder'),text_conditioner=_f(P,'text_conditioner'),vocab_json=P+'vocab.json',token_scores_json=P+'token_scores.json'),num_threads=2)))
@one
def _s():
    import sherpa_onnx as s
    return s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(duration_predictor=_f(U,'duration_predictor'),text_encoder=_f(U,'text_encoder'),vector_estimator=_f(U,'vector_estimator'),vocoder=_f(U,'vocoder'),tts_json=U+'tts.json',unicode_indexer=U+'unicode_indexer.bin',voice_style=U+'voice.bin'),num_threads=2)))
def trim(a,sr):
    w=int(.01*sr);e=np.convolve(np.abs(a),np.ones(w)/w,'same');i=np.where(e>.03*e.max())[0];a=a[max(0,i[0]-int(.02*sr)):i[-1]+int(.06*sr)].copy();n=int(.008*sr);a[:n]*=np.linspace(0,1,n);n=int(.03*sr);a[-n:]*=np.linspace(1,0,n);return a
def small(a,semitones):
    """raise pitch and size together, so a character sounds physically small. Past about 3 it starts to sound processed."""
    return resample(a,int(round(len(a)/2**(semitones/12)))) if semitones else a
def kokoro(text,voice,speed=1.,semitones=0.):
    f=2**(semitones/12);a,sr=_k().create(text,voice=voice,speed=max(.5,min(2,speed/f)),lang='en-gb' if voice[0]=='b' else 'en-us');return trim(small(np.asarray(a,float).squeeze(),semitones),sr),sr
def pocket(text,ref,seed=1,temp=.7,steps=8):
    """ref: 'loona' or 'bria' (clips that come with the model), or a Kokoro voice name such as 'am_fenrir'"""
    import sherpa_onnx as s
    a,sr=_ref(ref);g=s.GenerationConfig();g.reference_audio=a.astype(np.float32).tolist();g.reference_sample_rate=int(sr);g.speed=1.;g.num_steps=steps;g.extra={'seed':str(seed),'temperature':str(temp),'max_reference_audio_len':'12'};o=_p().generate(text,g);return trim(np.array(o.samples),o.sample_rate),o.sample_rate
@one
def _ref(n):
    f=P+f'test_wavs/{n}.wav'
    if os.path.exists(f):a,sr=sf.read(f);return (a if a.ndim==1 else a.mean(1)),sr
    a,sr=_k().create("The rain came down hard that night. I had four suspects, one question, and a cold cup of coffee. Something about the first one bothered me. He was too sure of himself.",voice=n,speed=.95,lang='en-us');return np.asarray(a,float).squeeze(),sr
def supertonic(text,voice,speed=1.,steps=16):
    import sherpa_onnx as s
    g=s.GenerationConfig();g.sid=voice;g.speed=speed;g.num_steps=steps;g.extra={'lang':'en'};o=_s().generate(text,g);return trim(np.array(o.samples),o.sample_rate),o.sample_rate
# ---------- judging takes ----------
@one
def _w():
    import sherpa_onnx as s
    return s.OfflineRecognizer.from_whisper(encoder=W+'base.en-encoder.int8.onnx',decoder=W+'base.en-decoder.int8.onnx',tokens=W+'base.en-tokens.txt',num_threads=2)
def hear(a,sr):
    """what a transcriber hears"""
    r=_w();s=r.create_stream();s.accept_waveform(sr,np.concatenate([np.zeros(sr//4),a,np.zeros(sr//2)]).astype(np.float32));r.decode_stream(s);return s.result.text.strip()
def same(a,b):
    n=lambda x:re.sub('[^a-z0-9]','',x.lower().replace('thirty four','34').replace('three','3').replace('four','4').replace('two','2').replace('one','1').replace('plus',''));return n(a)==n(b)
def quality(a,sr):
    """DNSMOS signal score, 1 to 5"""
    from speechmos import dnsmos
    a=np.r_[np.zeros(sr//4),a,np.zeros(sr//4)];x=resample(a,int(len(a)*16000/sr));x=np.clip(x/max(1e-6,np.abs(x).max())*.7,-1,1);return float(dnsmos.run(x,sr=16000)['sig_mos'])
def pitch(a,sr):
    """(median Hz, movement in semitones). Movement under about 4 tends to sound flat."""
    n=int(.04*sr);h=int(.01*sr);o=[];lag=np.arange(int(sr/480),int(sr/65),max(1,sr//24000))
    for i in range(0,len(a)-n*2,h):
        x=a[i:i+n]
        if np.sqrt((x**2).mean())<.06*np.abs(a).max():continue
        y=a[i:i+2*n];c=np.array([np.dot(x,y[l:l+n])/np.sqrt((x@x)*(y[l:l+n]@y[l:l+n])+1e-9) for l in lag]);k=c.argmax()
        if c[k]>.75:o.append(sr/lag[k])
    o=np.array(o) if o else np.array([1.]);return round(float(np.median(o))),round(float(12*np.log2(np.percentile(o,90)/np.percentile(o,10))),1)
def score(a,sr,text,limit):
    q=quality(a,sr);p,r=pitch(a,sr);h=hear(a,sr);ok=same(h,text);return q+.035*min(r,14)+1.2*ok-2.5*max(0,len(a)/sr-limit),dict(heard=h,ok=ok,quality=round(q,2),hz=p,movement=r,seconds=round(len(a)/sr,2))
