import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
K=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
L=["He shows you an FBI badge. AI made it.",
"On December 18th, FBI Atlanta warned that scammers are using AI to create fake FBI credentials.",
"They spoof official phone numbers too.",
"Then they may tell you to keep the call secret.",
"And to move your money, into a so-called secure account.",
"Here's the tell. The FBI will never demand payment, or tell you to transfer money for safekeeping.",
"So hang up. Look up your local FBI field office yourself, and call them.",
"Send this to someone who trusts a badge, and follow AI Scam Alert."]
out=[];t=0;m=[]
for i,s in enumerate(L):
    a,sr=K.create(s,voice="am_michael",speed=1.05,lang="en-us")
    e=np.abs(a)>.01; i0,i1=np.argmax(e),len(a)-np.argmax(e[::-1]); a=a[max(0,i0-600):i1+1200]
    gap=.22 if i<7 else 1.0
    # silences inside the line, for caption timing
    w=np.convolve(np.abs(a),np.ones(480)/480,'same')<.006; r=[];st=None
    for k in range(0,len(w),120):
        if w[k] and st is None: st=k
        if not w[k] and st is not None:
            if k-st>.12*sr and st>0: r.append((round(st/sr,2),round(k/sr,2)))
            st=None
    m.append(dict(start=t,speech=len(a)/sr,dur=len(a)/sr+gap,pauses=r)); out+=[a,np.zeros(int(gap*sr))]; t+=len(a)/sr+gap
sf.write("vo.wav",np.concatenate(out),sr); json.dump(m,open("vo.json","w")); [print(x) for x in m]; print(t)
