# narrator: Kokoro "am_onyx", low and bored. Needs the two model files that setup.sh downloads.
import numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
K=Kokoro('models/kokoro-v1.0.onnx','models/voices-v1.0.bin')
LINES=[('a',"This pigeon doubles every second.",1.14),('b',"The room holds eight thousand.",1.06),('c1',"Three percent full.",1.08),('c2',"Four seconds left.",1.0),('d',"One second ago, it was half empty.",1.05)]
for k,t,s in LINES:
    x,sr=K.create(t,voice='am_onyx',speed=s,lang='en-us');e=np.convolve(abs(x),np.ones(240)/240,'same');i=np.where(e>.012)[0]
    x=x[max(0,i[0]-200):i[-1]+900];sf.write(f'voice/v_{k}.wav',x,sr);print(k,round(len(x)/sr,2),'s')
