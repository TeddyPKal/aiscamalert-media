"""Narration plus original synthesized effects (no music, no samples)."""
import numpy as np, soundfile as sf, os
from reel_badge import *
sr=24000; v,_=sf.read("vo.wav"); N=int(TOTAL*sr); o=np.zeros(N); o[:len(v)]=v[:N]; fx=np.zeros(N); R=np.random.default_rng(3)
def add(t,s,g):
    i=int(t*sr); s=s[:max(0,N-i)]; fx[i:i+len(s)]+=s*g
def T(d): return np.arange(int(d*sr))/sr
def whoosh(d=.38):
    t=T(d); n=R.normal(size=len(t)); k=np.ones(9)/9; n=np.convolve(n,k,'same'); return n*np.sin(np.pi*t/d)**2
def thud(): t=T(.4); return np.sin(2*np.pi*(55*t+22*(1-np.exp(-t*22))/22*4))*np.exp(-t*11)
def tick(f=1900): t=T(.04); return np.sin(2*np.pi*f*t)*np.exp(-t*120)
def ding(f): t=T(.6); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*7)
for s in SCENES[1:]: add(s[0]-.05,whoosh(),.22)
add(M[0]["pauses"][0][1]+.42,thud(),.6)
for k in range(6): add(S2b+.1+k*.26,tick(700),.10)
for k in(0,.9,): t=T(.55); add(SCENES[3][0]+.1+k,(np.sin(2*np.pi*440*t)+np.sin(2*np.pi*480*t))*np.minimum(1,np.minimum(t,.55-t)*40),.045)
for l,w,d in((3,"secret",0),(4,"secure",.05),(5,"never",.1),(5,"payment",.15),(5,"safekeeping",.15)): add(wt(l,w)+d,thud(),.5)
add(SCENES[8][0]+.45,thud(),.5)
for k in range(12): add(S7b+k*.11,tick(1500+80*(k%3)),.07)
add(wt(6,"call")+.15,ding(880),.09); add(wt(7,"follow")+.65,ding(1175),.08)
sf.write("premix.wav",np.clip(o+fx,-1,1),sr)
os.system("ffmpeg -y -v error -i premix.wav -af loudnorm=I=-15:TP=-1.5 -ar 44100 mix.wav")
