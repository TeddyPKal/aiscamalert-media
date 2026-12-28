"""Scam alert 5 Reel: AI-made FBI credentials (FBI Atlanta release, December 18, 2026). Uses motion.py.
Mock credential is generic (no seal, no agency name, no real agent) and labelled as an illustrative example."""
from motion import *
import sys
P=os.environ.get("MAPS",".")
E_=Earth(P+"/x_three-globe-2.45.7.tgz/package/example/img/earth-night.jpg",P+"/x_three-globe-2.45.7.tgz/package/example/img/earth-blue-marble.jpg",P+"/x_us-atlas-3.0.1.tgz/package/states-10m.json")
M=json.load(open("vo.json"))
LINES=["This guy shows you his FBI badge. | Looks *real, right? | *It’s *fake. | Somebody made it with *AI.",
"FBI Atlanta put out a warning on December 18. | Scammers are using *AI to make *fake FBI credentials.",
"They can even *fake the phone number, | so it looks official.",
"Then they might tell you, keep this call a *secret.",
"And they’ll push you to move your money, | into a so-called *“secure” account.",
"But here’s how you know. | The real FBI will *never demand payment, | and they’ll *never tell you to transfer money to keep it safe.",
"So just *hang *up. | Look up your local FBI office yourself, | and call them.",
"Send this to somebody who’d trust that badge. | And follow @aiscamalert."]
WD=words(LINES,M); CH=[c for i,r in enumerate(WD) for c in chunks(r,40 if i==0 else 17)]
def wt(l,w,n=0): return [x[1] for x in WD[l] if x[0].strip("*.,“”?").lower()==w.lower()][n]
_m=cv2.cvtColor(cv2.imread(P+"/man.png"),cv2.COLOR_BGR2BGRA); _m[...,3]=255; MANH,MANW=_m.shape[:2]; MAN=cairo.ImageSurface(cairo.FORMAT_ARGB32,MANW,MANH,data=memoryview(np.ascontiguousarray(_m).reshape(-1)),stride=MANW*4)
def man(g,x,y,w,h,z,fy,r=0):
    """the AI-generated still, cropped to a box; z = zoom over cover width, fy = photo row placed at the box centre"""
    c=g.c; c.save(); g.rr(x,y,w,h,r); c.clip(); k=w/MANW*z; c.translate(x+w/2,y+h/2); c.scale(k,k); c.set_source_surface(MAN,-MANW/2,-fy); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
def star(g,x,y,r,f,st=None): g.poly([(x+(r if i%2==0 else r*.45)*math.sin(i*math.pi/5),y-(r if i%2==0 else r*.45)*math.cos(i*math.pi/5)) for i in range(10)],f=f,st=st)
def shield(g,x,y,k,wire=0):
    g.push(x,y,k); c=g.c
    def pth(s):
        c.new_path(); c.move_to(0,-150*s); c.curve_to(40*s,-120*s,85*s,-118*s,118*s,-128*s); c.curve_to(130*s,-20*s,120*s,90*s,0,160*s); c.curve_to(-120*s,90*s,-130*s,-20*s,-118*s,-128*s); c.curve_to(-85*s,-118*s,-40*s,-120*s,0,-150*s); c.close_path()
    if wire: pth(1); g.col(RED); c.set_line_width(5); c.stroke(); pth(.8); c.stroke(); star(g,0,-5,62,None,RED)
    else:
        pth(1); L=cairo.LinearGradient(-120,-150,120,160); L.add_color_stop_rgb(0,1,.88,.52); L.add_color_stop_rgb(.5,.86,.62,.2); L.add_color_stop_rgb(1,.6,.4,.1); c.set_source(L); c.fill(); pth(.86); g.col((.45,.29,.07)); c.set_line_width(6); c.stroke(); star(g,0,-5,62,(.36,.23,.06))
    g.pop()
def cred(g,x,y,k,rot=0,wire=0,hue=0,kx=None,photo=1):
    """generic open credential wallet, 620 x 760"""
    g.c.save(); g.c.translate(x,y); g.c.rotate(rot); g.c.scale(k*(kx if kx is not None else 1),k)
    if not wire: g.shadow(-310,-380,620,760,34)
    g.box(-310,-380,620,760,34,f=(.13,.09,.08) if not wire else (.05,.06,.12),st=(.30,.21,.17) if not wire else RED,lw=6)
    g.c.set_dash([14,10]); g.box(-290,-360,580,720,24,st=(.42,.30,.24) if not wire else (.5,.15,.15),lw=3); g.c.set_dash([])
    shield(g,0,-190,1.02,wire)
    g.box(-262,10,524,330,18,f=(.93,.94,.90) if not wire else None,st=None if not wire else RED,lw=5)
    if wire:
        for i in range(1,8): g.poly([(-262+i*65,10),(-262+i*65,340)],st=(.6,.18,.16),lw=2,close=False)
        for i in range(1,5): g.poly([(-262,10+i*66),(262,10+i*66)],st=(.6,.18,.16),lw=2,close=False)
        g.poly([(-190,120),(-150,80),(-110,120),(-125,180),(-150,205),(-175,180)],st=RED,lw=5); g.poly([(-190,120),(-110,120),(-150,205)],st=RED,lw=3); g.poly([(-150,80),(-175,180),(-110,120)],st=RED,lw=3)
    else:
        sk=[SKIN,(.55,.38,.28),(.90,.72,.60),(.68,.48,.35)][hue%4]
        if photo: man(g,-238,38,176,220,1.75,690,10)
        else:
            g.box(-238,38,176,220,10,f=(.62,.70,.80)); g.c.save(); g.rr(-238,38,176,220,10); g.c.clip(); g.circ(-150,130,44,f=sk); g.c.arc(-150,275,78,math.pi,0); g.col((.12,.15,.25)); g.c.fill(); g.poly([(-168,197),(-132,197),(-150,240)],f=WHITE); g.c.new_path(); g.c.arc(-150,118,47,math.pi*1.02,-.05); g.col([(.12,.09,.08),(.05,.04,.04),(.45,.30,.15),(.3,.3,.32)][hue%4]); g.c.fill(); g.c.restore()
        g.text("SPECIAL",-34,88,46,(.10,.16,.34),al="l"); g.text("AGENT",-34,138,46,(.10,.16,.34),al="l")
        for i,w in enumerate((250,200,230)): g.box(-34,170+i*32,w,14,7,f=(.60,.63,.68))
        g.c.new_path(); g.c.move_to(-230,305); [g.c.line_to(-230+i*9,300+14*math.sin(i*1.3+hue)*math.cos(i*.37)) for i in range(24)]; g.col((.12,.2,.5)); g.c.set_line_width(4); g.c.stroke()
    g.c.restore()
def tag(g,a=1,t="ILLUSTRATIVE EXAMPLE",w=410): g.box(W/2-w/2,238,w,52,26,f=(0,0,0),a=.55*a); g.text(t,W/2,274,28,(.88,.91,.97),"SemiBold",a=a)
PT="ILLUSTRATIVE, AI-GENERATED MAN"
def agent(g,x,y,k,T):
    g.push(x,y+5*math.sin(T*2.2),k); g.c.arc(0,430,310,math.pi,0); g.col((.10,.13,.22)); g.c.fill(); g.poly([(-70,135),(70,135),(0,360)],f=WHITE); g.poly([(-22,165),(22,165),(30,330),(0,375),(-30,330)],f=(.62,.13,.13)); g.poly([(-70,130),(-150,190),(-20,400)],f=(.14,.18,.30)); g.poly([(70,130),(150,190),(20,400)],f=(.14,.18,.30))
    g.box(-48,60,96,110,30,f=(.70,.51,.39)); g.box(-110,-150,220,270,100,f=SKIN); g.c.arc(0,-60,116,math.pi,0); g.col((.13,.10,.09)); g.c.fill(); g.box(-116,-75,232,34,8,f=(.13,.10,.09)); g.box(-100,-42,88,58,20,f=(.03,.03,.05)); g.box(12,-42,88,58,20,f=(.03,.03,.05)); g.box(-20,-30,40,10,3,f=(.03,.03,.05)); op=8+7*abs(math.sin(T*9)); g.box(-34,66-op/2,68,op,6,f=(.42,.18,.16)); g.pop()
def phone(g,x,y,w,h): g.shadow(x-w/2,y-h/2,w,h,80); g.box(x-w/2,y-h/2,w,h,80,f=(.02,.02,.035),st=(.38,.43,.56),lw=8)
def s1(g,t,d,b):
    tr=wt(0,"looks"); ta=wt(0,"it’s"); tA=wt(0,"ai"); g.push(W/2,740,1+.03*t/d); g.c.translate(-W/2,-740)
    phone(g,W/2,740,740,1130); man(g,W/2-346,199,692,1082,1.02+.07*ease(t/d),790,58); g.pop()
    u=back(at(t,tr-.18,.45),1.1); k=lerp(lerp(.56,.62,out((t+.3)/1.2)),1.06,u); y=lerp(lerp(1160,1085,out((t+.3)/1.2)),890,u); r=.05*math.sin(t*2.3)-.03; q=t-ta
    if q<0:
        cred(g,W/2,y,k,r); v=(t-tr-.05)/.7
        if 0<v<1: g.c.save(); g.c.translate(W/2,y); g.c.rotate(r); g.c.scale(k,k); g.rr(-310,-380,620,760,34); g.c.clip(); x=lerp(-700,700,v); g.poly([(x-60,-400),(x+60,-400),(x-140,400),(x-260,400)],f=WHITE,a=.38); g.c.restore()
    else:
        D=max(.5,tA-ta-.15); sh=1-ease(q/D); g.c.save(); fr=y-420*k+840*k*ease(q/D); g.c.rectangle(0,0,W,fr); g.c.clip(); cred(g,W/2,y,k,r,wire=1); g.c.restore()
        g.c.save(); g.c.rectangle(0,fr,W,H); g.c.clip(); cred(g,W/2+math.sin(q*70)*12*sh,y,k,r); g.c.restore()
        if q<D: g.box(0,fr-5,W,10,0,f=RED); g.glow(W/2,fr,420,RED,.35)
        p=at(t,tA-.05,.16)
        if p>0: g.push(W/2,y+10,lerp(2.4,1,out(p)),-.13); g.box(-330,-90,660,180,24,f=RED); g.text("MADE WITH AI",0,33,88); g.pop()
    tag(g,t=PT,w=560)
ATL=(-84.39,33.75)
def s2(g,t,d,b):
    if b is None: b=np.zeros((H,W,4),np.uint8)+BG*0; own=True
    else: own=False
    z=ease(t/2.0); lon=lerp(-38,ATL[0],ease(t/1.35)); lat=lerp(12,ATL[1],ease(t/1.35)); R=400*(3300/400)**z*(1+.03*max(0,t-2.0)); cy=760
    tgt=BG.copy() if own else b; E_.draw(tgt,lon,lat,R,cy)
    if own:
        if not tgt.flags["C_CONTIGUOUS"]: tgt=np.ascontiguousarray(tgt)
        im=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H,data=memoryview(tgt.reshape(-1)),stride=W*4); g.c.set_source_surface(im,0,0); g.c.paint()
    else: g.c.get_target().mark_dirty()
    E_.lines(g,lon,lat,R,cy,.55*ease((t-.5)/1),"Georgia",at(t,1.15,.5))
    x,y,_=E_.proj(np.array([ATL]),lon,lat,R,cy); x,y=x[0],y[0]; p=at(t,1.4,.35)
    if p>0:
        for k in range(3): q=((t-2)*.7+k/3)%1; g.circ(x,y,30+190*q,st=WHITE,lw=6,a=(1-q)*.8*p)
        yy=lerp(y-700,y,back(p,1.2)); g.poly([(x-34,yy-78),(x+34,yy-78),(x,yy)],f=RED); g.circ(x,yy-105,54,f=RED); g.circ(x,yy-105,22,f=WHITE)
        g.text("ATLANTA",x,y+92,72,edge=14,a=at(t,1.6,.25))
    p=out(at(t,.25,.35)); g.push(W/2,lerp(100,330,p)); g.shadow(-370,-70,740,140,24); g.box(-370,-70,740,140,24,f=WHITE); g.box(-370,-70,16,140,8,f=RED); g.text("FBI ATLANTA, PUBLIC WARNING",-326,-10,38,(.08,.10,.18),al="l"); g.text("December 18, 2026",-326,42,38,(.35,.38,.46),"SemiBold",al="l"); g.pop()
def s2b(g,t,d,b):
    n=int(t/.26)+1  # credentials keep coming out of the machine
    for i in range(max(0,n-9),n):
        q=t-i*.26; a=random.Random(i*7+3); tx,ty=W/2+(a.random()-.5)*780,560+(a.random()-.5)*560; p=out(q/.55); cred(g,lerp(W/2,tx,p),lerp(1080,ty,p)-0*q,lerp(.18,.50,p)*(1+.05*q),(a.random()-.5)*.7*p+.05*math.sin(q*2),hue=i,photo=0)
    j=8*math.sin(t*40)*(1-(t%.26)/.26); g.push(W/2,1140+j*.6); g.shadow(-330,-90,660,230,40); g.box(-330,-90,660,230,40,f=PANEL,st=LINE,lw=6); g.box(-250,-70,500,26,13,f=(0,0,0)); g.box(-250,-62,500,10,5,f=RED,a=.6+.4*math.sin(t*30)); g.text("AI",0,85,130); 
    for s in(-1,1): g.circ(s*250,40,20+4*math.sin(t*18),f=GREEN if s*math.sin(t*14)>0 else LINE)
    g.pop(); tag(g)
def s3(g,t,d,b):
    sh=math.sin(t*62)*.022*(1 if (t%.9)<.6 else .1); X,Y=W/2,740
    for k in range(4): q=(t*1.1+k/4)%1; g.circ(X,Y,380+420*q,st=RED,lw=9,a=.6*(1-q))
    g.push(X,Y,1+.05*t/d,sh); phone(g,0,0,640,1080); g.text("Incoming call",0,-390,46,GREY,"SemiBold"); sp=wt(2,"fake")-M[2]["start"]; p=at(t,sp+.05,.55)
    g.circ(0,-215,105,f=LINE if p<1 else BLUE)
    if p<1: g.text("?",0,-172,120,WHITE)
    else: g.push(0,-222,1.15*back(at(t,sp+.6,.25))); shield(g,0,0,.46); g.pop()
    tg="555-0100"; r=random.Random(int(t*24)); g.push(0,0); x=-218
    for i,c in enumerate(tg):
        lock=p>=(i+1)/len(tg); ch=c if (lock or c=="-") else str(r.randrange(10)); w=50 if c!="-" else 34; g.text(ch,x+w/2+8,30+(0 if lock else r.randrange(-8,9)),84,WHITE if lock else (1,.55,.5)); x+=w+10
    g.pop(); g.text("Unknown caller" if p<1 else "Official number",0,115,50,GREY if p<1 else GREEN,"Bold")
    if p>=1: q=back(at(t,wt(2,"official")-M[2]["start"]+.12,.25)); g.push(0,215,q,-.05); g.box(-190,-52,380,92,18,f=RED); g.text("SPOOFED",0,18,64); g.pop()
    for s,c in((-1,RED),(1,GREEN)): g.circ(s*150,390,70*(1+.06*math.sin(t*12)*(s>0)),f=c); g.push(s*150,390,1,2.35 if s<0 else 0); g.c.arc(0,34,52,math.pi*1.18,math.pi*1.82); g.col(WHITE); g.c.set_line_width(20); g.c.stroke(); g.pop()
    g.pop(); tag(g)
def s4(g,t,d,b):
    ts=wt(3,"secret")-M[3]["start"]; X,Y=W/2,740; q=at(t,ts-.35,.5); names=["Mom","Son","Bank","Friend"]; pos=[(-340,-330),(340,-330),(-340,300),(340,300)]
    for k,(a,c) in enumerate(zip(pos,names)):
        o=out(at(q,k*.12,.6)); px,py=X+a[0]*(1+.5*o),Y+a[1]*(1+.35*o); al=1-.8*o
        if o<.4:
            u=(t*1.6+k*.25)%1; g.poly([(X+a[0]*.25,Y+a[1]*.25),(X+a[0]*.78,Y+a[1]*.78)],st=GREEN,lw=8,close=False,a=.9); g.circ(X+a[0]*lerp(.25,.78,u),Y+a[1]*lerp(.25,.78,u),13,f=WHITE)
        else:
            for s in(.36,.62): g.poly([(X+a[0]*s,Y+a[1]*s+140*o*o),(X+a[0]*(s+.13),Y+a[1]*(s+.13)+180*o*o)],st=RED,lw=8,close=False,a=1-o)
        g.person(px,py,1.25,(.55,.70,.95),al); g.text(c,px,py+165,44,WHITE,"Bold",a=al)
    g.glow(X,Y,330,RED,.4*q); r=lerp(560,215,out(q)); g.circ(X,Y,r,st=RED,lw=lerp(4,20,q),a=q); g.person(X,Y,1.7,WHITE)
    if q>0: p=back(at(t,ts-.02,.3)); g.push(X+150,Y+140,p); g.box(-62,-20,124,104,20,f=RED); g.c.arc(0,-20,40,math.pi,0); g.col(RED); g.c.set_line_width(20); g.c.stroke(); g.circ(0,24,14,f=WHITE); g.pop()
def bank(g,x,y,k,c=(.72,.80,.93)):
    g.push(x,y,k); g.poly([(-150,-60),(0,-150),(150,-60)],f=c); [g.box(-120+i*68,-45,36,130,4,f=c) for i in range(4)]; g.box(-150,95,300,30,4,f=c); g.pop()
def safe(g,x,y,k,T,hole=0):
    g.push(x,y,k); g.shadow(-190,-190,380,380,34); g.box(-190,-190,380,380,34,f=(.30,.35,.48),st=(.55,.62,.78),lw=8)
    if hole<1:
        g.box(-150,-150,300,300,20,f=(.22,.27,.39),st=(.45,.52,.68),lw=5); g.circ(0,0,72,f=(.5,.57,.72)); [g.poly([(0,0),(98*math.cos(T*1.6+i*math.pi/3),98*math.sin(T*1.6+i*math.pi/3))],st=(.8,.85,.95),lw=14,close=False) for i in range(6)]; g.circ(0,0,26,f=(.3,.35,.48))
    if hole>0: 
        g.c.save(); g.rr(-150,-150,300,300*hole,20); g.c.clip(); g.box(-150,-150,300,300,20,f=(.03,.01,.02)); [g.circ(0,20,(150*(1-((T*.9+i/5)%1))),st=RED,lw=7,a=.8*((T*.9+i/5)%1)) for i in range(5)]; g.c.restore()
    g.pop()
def stream(g,t,a,b,h,n=16,rate=.13,dur=.75,stop=None,t0=0):
    for i in range(n):
        q=(t-t0-i*rate)/dur
        if 0<q<1 and (stop is None or q<stop): u=ease(q); g.note(lerp(a[0],b[0],u),lerp(a[1],b[1],u)-h*4*u*(1-u),lerp(1.15,.45,u*u),q*3+i,1)
def s5(g,t,d,b):
    X=W/2; ts=wt(4,"secure")-M[4]["start"]; ho=ease(at(t,ts,.3)); g.person(X-290,1040,1.45,WHITE); g.text("You",X-290,1235,48,WHITE,"Bold")
    k=1+.04*math.sin(t*14); safe(g,X+230,625,1.25*k,t,ho); stream(g,t,(X-250,930),(X+230,625),170,n=40,rate=.11)
    s=math.cos(math.pi*cl((t-ts)/.3)) if t>ts else 1; g.push(X+230,940,1,ky=max(abs(s),.02)); f=t>ts+.15; g.box(-235,-56,470,112,22,f=RED if f else GREEN); g.text("NOT SECURE" if f else "SECURE",0,25,68,WHITE if f else INK); g.pop()
    p=at(t,.1,.3); g.text("“Move it here to protect it”",X,350,56,GREY,"SemiBold",a=p); tag(g)
def s6a(g,t,d,b):
    p=back(at(t,0,.3)); X,Y=W/2,740; a=t*2.4; g.c.save(); cred(g,X,Y,1.0,.02*math.sin(t*3)); g.c.restore(); mx,my=X+170*math.cos(a+2.4),Y-60+190*math.sin(a+2.4); g.glow(mx,my,260,GOLD,.35); g.push(mx,my,p); g.circ(0,0,150,f=(1,1,1),a=.12); g.circ(0,0,150,st=WHITE,lw=22); g.poly([(112,112),(235,235)],st=WHITE,lw=42,close=False); g.pop(); tag(g)
def s6(g,t,d,b):
    X=W/2; t0=S6; n=wt(5,"never")-t0; p1=wt(5,"demand")-t0; p2=wt(5,"transfer")-t0; e1=wt(5,"payment")-t0; e2=wt(5,"safe")-t0
    u=ease(at(t,n-.14,.2)); g.push(X,lerp(720,285,u),lerp(1.62*(1+.05*t),1,u)); g.text("THE REAL FBI WILL",0,0,58,WHITE,"ExtraBold",a=at(t,.02,.15)); g.pop(); p=at(t,n,.16)
    if p>0: s=6*math.sin((t-n)*70)*max(0,1-(t-n)*4); g.push(X+s,500,lerp(2.6,1,out(p))*(1+.02*math.sin(t*5))); g.text("NEVER",0,0,232,RED,"Black",a=p); g.pop()
    for q,e,y,lab in((p1,e1,720,"demand payment"),(p2,e2,1060,"transfer_money to_keep_it_safe")):
        a=out(at(t,q-.08,.25))
        if a<=0: continue
        hit=at(t,e+.12,.3); g.push(X+W*(1-a),y); g.box(-460,-130,920,270,40,f=PANEL,st=RED if hit>0 else LINE,lw=7)
        if y<800:
            sl=out(at(t,q,.4)); g.push(-280,lerp(120,0,sl)+6*math.sin(t*9),1,-.08); g.box(-95,-105,190,210,10,f=WHITE); g.text("BILL",0,-52,44,(.1,.12,.2)); [g.box(-70,-28+i*26,140-30*(i%2),10,5,f=(.65,.68,.74)) for i in range(3)]; g.text("$$$",0,88,48,RED); g.pop()
        else:
            bank(g,-370,10,.36,WHITE); safe(g,-170,0,.34,t); stream(g,t,(-370,0),(-170,0),60,n=30,rate=.2,dur=.6,t0=q) 
        g.text(lab.split(" ")[0].replace("_"," "),-40,-10,56,WHITE,al="l"); g.text(lab.split(" ")[1].replace("_"," "),-40,62,56,WHITE,al="l"); g.x(-270,5,108,hit,lw=30); g.pop()
def s7(g,t,d,b):
    X=W/2; h=at(t,.30,.14); f=max(0,t-.50); g.push(X+f*60,740+2600*f*f,1,f*1.3); phone(g,0,0,640,1080); man(g,-296,-516,592,1032,1.05+.03*t,790,56)
    k=1-.22*math.sin(math.pi*h); g.circ(0,370,105*k,f=RED); g.push(0,370,k,0); g.c.arc(0,52,78,math.pi*1.2,math.pi*1.8); g.col(WHITE); g.c.set_line_width(32); g.c.stroke(); g.pop()
    if h>0 and t<1: g.circ(0,370,105+190*out(at(t,.36,.4)),st=RED,lw=10,a=1-at(t,.36,.4))
    g.pop(); tag(g,1-at(t,.5,.2),PT,560) 
def s7b(g,t,d,b):
    X=W/2; q="fbi.gov field offices"; n=int(cl(t/1.35)*len(q)); g.shadow(X-470,330,940,150,75); g.box(X-470,330,940,150,75,f=WHITE); g.circ(X-395,398,26,st=(.3,.34,.45),lw=9); g.poly([(X-376,417),(X-355,440)],st=(.3,.34,.45),lw=10,close=False); g.text(q[:n],X-320,424,64,(.07,.09,.16),"Bold",al="l"); cx=X-314+g.tw(q[:n],64,"Bold")
    if t%.5<.3: g.box(cx,365,6,78,3,f=RED)
    p=out(at(t,.6,.45)); tc=wt(6,"call")-S7b
    if p>0:
        y=lerp(1500,1040,p); g.person(X-320,y+7*math.sin(t*5),1.4,WHITE,p); g.text("You",X-320,y+185,48,WHITE,"Bold",a=p); bank(g,X+290,y-20,1.15*(1+.03*math.sin(t*5+1)),(.55,.70,.95)); g.text("Real office",X+290,y+185,48,WHITE,"Bold",a=p)
        tc0=wt(6,"yourself")-S7b; c=at(t,tc0,max(.5,tc-tc0+.1))
        if c>0:
            pts=[(lerp(X-250,X+290,u/40),y-120-300*4*(u/40)*(1-u/40)*1) for u in range(int(40*ease(c))+1)]; g.poly(pts,st=GREEN,lw=16,close=False)
            for k in range(3): u=((t*1.3+k/3)%1)*ease(c); g.circ(lerp(X-250,X+290,u),y-120-1200*u*(1-u),17,f=WHITE)
        c=at(t,tc+.12,.4)
        if c>0: g.check(X-40,y-10,88,c)
def s8(g,t,d,b):
    X=W/2; tf=wt(7,"follow")-M[7]["start"]; q=ease(at(t,tf-.12,.35)); g.push(0,-1500*q)
    cred(g,X-250,800,.55,-.12+.03*math.sin(t*3)); pos=[(300,430),(360,760),(280,1080)]
    for k,(x,y) in enumerate(pos):
        g.person(X+x,y,1.05,(.55,.70,.95)); u=cl((t-.25-k*.22)/.5)
        if 0<u<1: e=ease(u); px,py=lerp(X-150,X+x,e),lerp(780,y-20,e)-160*e*(1-e)*2; g.push(px,py,1,-.3); g.poly([(-60,-45),(75,0),(-60,45),(-30,0)],f=RED); g.pop()
        if u>=1: g.check(X+x+75,y-95,40,at(t,.75+k*.22,.3))
    tag(g); g.pop()
    if q>0:
        g.push(0,900*(1-q)); g.glow(X,740,520,RED,.28+.06*math.sin(t*6)); g.push(X,610,1.25*(1+.02*math.sin(t*4))); shield(g,0,0,1.0,1); g.x(0,0,120,at(t,tf+.25,.35),lw=26,c=WHITE); g.pop(); g.text("@aiscamalert",X,955,132); tp=tf+.75; k=1-.1*math.sin(math.pi*at(t,tp,.2)); dn=t>tp+.1; g.push(X,1085,k); g.box(-210,-62,420,124,62,f=RED if not dn else (.25,.30,.42)); g.text("Follow" if not dn else "Following",0,22,62); g.pop(); g.text("New scam alert every Sunday",X,1230,44,GREY,"SemiBold"); g.pop()
S2b=wt(1,"scammers")-.12; S6=M[5]["start"]+M[5]["pauses"][0][1]-.16; S7b=M[6]["start"]+M[6]["pauses"][0][1]-.15; TOTAL=M[7]["start"]+M[7]["dur"]+.2
st=lambda i:M[i]["start"]-.1
SCENES=[(0,s1,(0,0)),(st(1),s2,(0,1)),(S2b,s2b,(1,0)),(st(2),s3,(0,1)),(st(3),s4,(1,0)),(st(4),s5,(0,1)),(st(5),s6a,(-1,0)),(S6,s6,(0,1)),(st(6),s7,(1,0)),(S7b,s7b,(0,-1)),(st(7),s8,(1,0))]
def extra(g,T): # source line on the factual scenes
    if S2b<=T<S7b: g.text("Source: FBI Atlanta, December 18, 2026",W/2,1480,30,(.62,.67,.78),"SemiBold",edge=6)
if __name__=="__main__":
    if sys.argv[1]=="stills":
        ts=[float(x) for x in sys.argv[2:]] or [0,2.35,2.9,4.2,6.2,S2b+1.4,st(3)-.5,st(3)+.9,st(4)-.3,st(4)+1.5,st(5)-.3,S6-.5,S6+1.2,st(6)-.4,S7b-.55,S7b+1,st(7)-.4,st(7)+1.2,st(7)+2.8,TOTAL-.3]
        I=[cv2.resize(i,(360,640),interpolation=cv2.INTER_AREA) for i in render(SCENES,CH,TOTAL,None,extra=extra,only=ts)]; I+=[I[0]*0]*(-len(I)%5); cv2.imwrite("out/stills.jpg",cv2.cvtColor(np.vstack([np.hstack(I[k:k+5]) for k in range(0,len(I),5)]),cv2.COLOR_RGB2BGR))
    else: render(SCENES,CH,TOTAL,"out/reel.mp4",wav="mix.wav",extra=extra)
