import sys, os, subprocess, numpy as np
sys.path.insert(0,''+__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'')
import reel
from reel import *
import reel as _x; reel=sys.modules["reel"]
reel.HEADLINE="BEFORE THE FREE TRAINING"
SLUG="reel_free_training_3_checks"
X,Y=CX*S,CY*S
def tag(d): ctext(d,(X,Y+560),"ILLUSTRATIVE EXAMPLE",F("SemiBold",44),GREY)
def i_hook(d,st):
    ctext(d,(X,Y-560),"FREE",F("Black",520),WHITE)
    ctext(d,(X,Y+20),"TRAINING",F("Black",250),WHITE)
    if st: 
        d.rounded_rectangle([X-560,Y+360,X+560,Y+590],50,fill=RED); ctext(d,(X,Y+388),"THEN WHAT?",F("ExtraBold",150),WHITE)
def i_claim(d,st):
    d.rounded_rectangle([X-700,Y-480,X+700,Y+430],60,fill=PANEL,outline=WHITE,width=8)
    ctext(d,(X,Y-400),"\"My students make\"",F("SemiBold",100),GREY)
    ctext(d,(X,Y-250),"$$$$",F("Black",380),WHITE)
    if not st: ctext(d,(X,Y+230),"\"every month\"",F("SemiBold",100),GREY)
    tag(d)
    if st:
        d.rounded_rectangle([X-470,Y+200,X+470,Y+460],40,fill=RED); ctext(d,(X,Y+222),"PROOF?",F("Black",180),WHITE)
def i_stories(d,st):
    for k in range(3):
        py=Y-520+k*350
        d.rounded_rectangle([X-780,py,X+780,py+280],60,fill=PANEL,outline=GREY,width=6)
        person(d,X-600,py+170,WHITE,.6)
        for j in range(5):
            cx,cy=X-340+j*120,py+95
            p=[(cx+(50 if a%2==0 else 21)*math.sin(a*math.pi/5),cy-(50 if a%2==0 else 21)*math.cos(a*math.pi/5)) for a in range(10)]
            d.polygon(p,fill=(214,170,60))
        d.rounded_rectangle([X-390,py+180,X+(300 if k%2 else 180),py+210],15,fill=DIM)
        if st>k:
            d.ellipse([X+480,py+50,X+660,py+230],fill=RED); ctext(d,(X+570,py+62),"?",F("Black",130),WHITE)
def i_print(d,st):
    ctext(d,(X,Y-640),"THE PLAN",F("ExtraBold",110),GREY)
    for k,t in enumerate(["1. Join","2. ???","3. Get paid"]):
        py=Y-460+k*320; hot=(k==1 and st)
        d.rounded_rectangle([X-660,py,X+660,py+260],50,fill=RED if hot else PANEL,outline=RED if hot else GREY,width=8)
        ctext(d,(X,py+52),"2. Sell what?" if hot else t,F("ExtraBold",130),WHITE)
    tag(d)
def i_steps(d,st):
    lab=["FREE","$","$$","$$$$"]
    for k in range(min(4,1+st)):
        x0=X-800+k*400; top=Y+250-k*230
        d.rounded_rectangle([x0,top,x0+380,Y+500],24,fill=RED if k==3 else PANEL,outline=WHITE if k!=3 else RED,width=8)
        ctext(d,(x0+190,top+50),lab[k],F("Black",130 if k==0 else 112 if k==3 else 160),WHITE)
def i_pause(d,st):
    d.ellipse([X-480,Y-540,X+480,Y+420],outline=RED,width=44)
    for sx in(-1,1): d.rounded_rectangle([X+sx*130-75,Y-300,X+sx*130+75,Y+180],30,fill=WHITE)
    if st: ctext(d,(X,Y+470),"ask someone you trust",F("ExtraBold",110),WHITE)
def i_end2(d,st):
    for k,t in enumerate(["Proof of the income claim","What you would be selling","The price after \"free\""]):
        py=Y-600+k*230
        d.ellipse([X-780,py,X-620,py+160],fill=RED); ctext(d,(X-700,py+12),str(k+1),F("ExtraBold",110),WHITE)
        d.text((X-560,py+28),t,font=F("Bold",90),fill=WHITE)
    ctext(d,(X,Y+200),"Follow",F("ExtraBold",130),WHITE); ctext(d,(X,Y+350),"@aiscamalert",F("ExtraBold",190),RED)
# caption, highlights, illustration, word index at which each stage starts, spoken
SC=[
("The training is free. What comes after might not be.",["after"],i_hook,[4],"The training is free. What comes after might not be."),
("Check 1: the income claim. Where is the proof?",["proof?"],i_claim,[5],"Check one: the income claim. Where's the proof?"),
("The FTC warns success stories can be fake.",["fake."],i_stories,[3,5,7],"The FTC warns that success stories can be fake."),
("Check 2: the plan. What exactly would you be selling?",["selling?"],i_print,[4],"Check two: the plan. What exactly would you be selling?"),
("Check 3: the price after free.",["after"],i_steps,[3,4],"Check three: the price, after free."),
("The FTC says it can climb to tens of thousands.",["tens","of","thousands."],i_steps,[0,0,6],"The FTC says it can climb to tens of thousands of dollars."),
("Being rushed? Stop. Talk to someone you trust first.",["Stop."],i_pause,[3],"Being rushed? Stop. Talk to someone you trust first."),
("Send this to someone chasing side income. Follow @aiscamalert.",["Send"],i_end2,[],"Send this to someone chasing side income, and follow AI Scam Alert."),
]
reel.SCENES=SC
def stage(sc,shown): return sum(1 for w in sc[3] if shown>w)
def bases(i):
    c={}
    def g(st):
        if st not in c: c[st]=reel.base(i,lambda d:SC[i][2](d,st))
        return c[st]
    return g
if __name__=="__main__":
    if sys.argv[1]=="stills":
        ims=[]
        for i,sc in enumerate(SC):
            n=len(sc[0].split()); ims.append(reel.caption(bases(i)(stage(sc,n)),sc[0],sc[1],n).resize((432,768)))
        sh=Image.new("RGB",(432*4,768*2))
        for k,m in enumerate(ims): sh.paste(m,(k%4*432,k//4*768))
        sh.save("stills.jpg",quality=90); sys.exit()
    import soundfile as sf
    from kokoro_onnx import Kokoro
    K=Kokoro("/home/claude/kokoro/kokoro-v1.0.onnx","/home/claude/kokoro/voices-v1.0.bin"); SR=24000
    os.makedirs("f",exist_ok=True); au=[];lst=[];n=0
    for i,sc in enumerate(SC):
        a,_=K.create(sc[4],voice="am_michael",speed=1.05,lang="en-us")
        tail=1.2 if i==len(SC)-1 else .22
        a=np.concatenate([np.zeros(int(.06*SR),a.dtype),a,np.zeros(int(tail*SR),a.dtype)]); dur=len(a)/SR; au.append(a)
        W_=sc[0].split(); g=bases(i); step=(dur-tail-.3)/len(W_); used=0
        for s in range(1,len(W_)+1):
            # opening frame shows the whole hook so it works as a still
            sh=len(W_) if i==0 else s
            p=f"f/{n:04d}.png"; reel.caption(g(stage(sc,s)),sc[0],sc[1],sh).save(p,compress_level=1); n+=1
            dt=step if s<len(W_) else dur-used; lst.append((p,dt)); used+=dt
        if i==0: Image.open(p).save(SLUG+"_cover.jpg",quality=92)
        print(i,round(dur,2))
    x=np.concatenate(au); sf.write("vo.wav",x,SR); T=len(x)/SR
    open("l.txt","w").write("".join(f"file '{p}'\nduration {t:.3f}\n" for p,t in lst)+f"file '{lst[-1][0]}'\n")
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i","l.txt","-i","vo.wav","-t",f"{T:.2f}","-vf","fps=30,format=yuv420p","-c:v","libx264","-crf","18","-preset","veryfast","-af","loudnorm=I=-16:TP=-1.5","-c:a","aac","-b:a","128k","-ar","44100","-movflags","+faststart",SLUG+".mp4"],check=True); print("total",T)
