"""Cut long gaps in the supplied Gemini TTS narration (voice Bodi) and write vo.wav + vo.json. Times are from ffmpeg silencedetect."""
import soundfile as sf, numpy as np, json
a,sr=sf.read("/mnt/user-data/uploads/357b03d2-Generated_Audio_December_28__2026_-_6_48AM.wav")
S=[(1.828,2.456),(3.269,3.967),(4.537,4.934),(6.115,6.914),(9.768,10.094),(13.552,14.336),(15.699,16.058),(17.125,17.940),(20.318,20.910),(22.245,22.498),(24.418,25.253),(25.959,26.544),(28.843,29.114),(31.501,32.471),(33.079,33.861),(35.811,36.104),(36.560,37.604),(39.612,40.238)]
ENDS={6.115,13.552,17.125,20.318,24.418,31.501,36.560}
nz=np.where(np.abs(a)>.012)[0]; pos=max(0,nz[0]/sr-.04); end=min(len(a)/sr,nz[-1]/sr+.12)
out=[];t=0;M=[];cur=dict(start=0,pauses=[])
def seg(x,y):
    s=a[int(x*sr):int(y*sr)].copy(); n=int(.008*sr); s[:n]*=np.linspace(0,1,n); s[-n:]*=np.linspace(1,0,n); return s
for x,y in S:
    s=seg(pos,x+.06); out.append(s); t+=len(s)/sr; L=x in ENDS; g=min(y-x,.42 if L else .36)-.10; out.append(np.zeros(int(g*sr))); 
    if L: cur["speech"]=t-.06-cur["start"]; t+=g; cur["dur"]=t+.04-cur["start"]; M.append(cur); cur=dict(start=t+.04,pauses=[])
    else: p0=t-.06-cur["start"]; t+=g; cur["pauses"].append((p0,t+.04-cur["start"]))
    pos=y-.04
s=seg(pos,end); out+=[s,np.zeros(sr)]; t+=len(s)/sr; cur["speech"]=t-.1-cur["start"]; cur["dur"]=t+.9-cur["start"]; M.append(cur)
sf.write("vo.wav",np.concatenate(out),sr); json.dump(M,open("vo.json","w")); print(round(t,2)); [print({k:(round(v,2) if not isinstance(v,list) else [(round(p,2),round(q,2)) for p,q in v]) for k,v in m.items()}) for m in M]
