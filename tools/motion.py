"""Motion engine for @aiscamalert Reels: every frame is drawn, nothing is a held slide.
Shapes: cairo. Maps: NASA Earth imagery and U.S. Census boundaries (both public domain).
A Reel module defines LINES (caption text per spoken line) and SCENES, then calls render()."""
import cairocffi as cairo, numpy as np, cv2, math, json, os, random, subprocess
W,H,FPS=1080,1920,30
RED=(.93,.24,.20);WHITE=(.97,.97,.98);GREY=(.60,.64,.72);GREEN=(.22,.80,.42);INK=(.035,.05,.10);PANEL=(.09,.12,.21);LINE=(.22,.28,.42);GOLD=(.93,.72,.28);BLUE=(.30,.58,1.0);SKIN=(.80,.60,.46)
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def out(x): x=cl(x); return 1-(1-x)**3
def back(x,s=1.9): x=cl(x); return 1+(s+1)*(x-1)**3+s*(x-1)**2
def lerp(a,b,x): return a+(b-a)*x
def at(t,a,d=.35): return cl((t-a)/d)
class C:
    """thin drawing helper around a cairo context"""
    def __init__(s,surf): s.c=cairo.Context(surf); s.c.set_line_cap(1); s.c.set_line_join(1)
    def col(s,c,a=1): s.c.set_source_rgba(*c,a)
    def rr(s,x,y,w,h,r):
        c=s.c;r=min(r,w/2,h/2);c.new_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
    def box(s,x,y,w,h,r,f=None,st=None,lw=4,a=1):
        s.rr(x,y,w,h,r)
        if f: s.col(f,a); s.c.fill_preserve()
        if st: s.col(st,a); s.c.set_line_width(lw); s.c.stroke_preserve()
        s.c.new_path()
    def circ(s,x,y,r,f=None,st=None,lw=4,a=1):
        s.c.new_path(); s.c.arc(x,y,max(r,.01),0,2*math.pi)
        if f: s.col(f,a); s.c.fill_preserve()
        if st: s.col(st,a); s.c.set_line_width(lw); s.c.stroke_preserve()
        s.c.new_path()
    def poly(s,p,f=None,st=None,lw=4,a=1,close=True):
        s.c.new_path(); [s.c.line_to(*q) for q in p]
        if close: s.c.close_path()
        if f: s.col(f,a); s.c.fill_preserve()
        if st: s.col(st,a); s.c.set_line_width(lw); s.c.stroke_preserve()
        s.c.new_path()
    def font(s,size,w="ExtraBold"): s.c.select_font_face("Inter "+w); s.c.set_font_size(size)
    def tw(s,t,size,w="ExtraBold"): s.font(size,w); return s.c.text_extents(t)[4]
    def text(s,t,x,y,size,f=WHITE,w="ExtraBold",al="c",a=1,edge=0):
        s.font(size,w); tw=s.c.text_extents(t)[4]; x-={"c":tw/2,"l":0,"r":tw}[al]
        if edge: s.c.move_to(x,y); s.c.text_path(t); s.col((0,0,0),.75*a); s.c.set_line_width(edge); s.c.stroke()
        s.c.move_to(x,y); s.col(f,a); s.c.show_text(t); s.c.new_path()
    def push(s,x,y,k=1,rot=0,ky=None): s.c.save(); s.c.translate(x,y); s.c.rotate(rot); s.c.scale(max(k,.001),max(ky if ky is not None else k,.001))
    def pop(s): s.c.restore()
    def shadow(s,x,y,w,h,r):
        for k in range(5): s.box(x-6*k,y+18-4*k,w+12*k,h+12*k,r+6*k,f=(0,0,0),a=.13)
    def glow(s,x,y,r,c,a):
        g=cairo.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,*c,a); g.add_color_stop_rgba(1,*c,0); s.c.set_source(g); s.c.arc(x,y,r,0,7); s.c.fill()
    def x(s,x,y,r,p=1,lw=26,c=RED):
        s.col(c); s.c.set_line_width(lw)
        for k,(a,b) in enumerate([((-1,-1),(1,1)),((1,-1),(-1,1))]):
            q=cl(p*2-k)
            if q>0: s.c.move_to(x+a[0]*r,y+a[1]*r); s.c.line_to(x+lerp(a[0],b[0],q)*r,y+lerp(a[1],b[1],q)*r); s.c.stroke()
    def check(s,x,y,r,p=1):
        s.circ(x,y,r*back(p),f=GREEN); q=cl(p*2-1); P=[(-.42,.02),(-.1,.36),(.48,-.32)]
        if q>0:
            s.col(INK); s.c.set_line_width(r*.2); s.c.move_to(x+P[0][0]*r,y+P[0][1]*r); s.c.line_to(x+P[1][0]*r,y+P[1][1]*r); s.c.line_to(x+lerp(P[1][0],P[2][0],q)*r,y+lerp(P[1][1],P[2][1],q)*r); s.c.stroke()
    def person(s,x,y,k,c,a=1):
        s.c.push_group(); s.push(x,y,k); s.circ(0,-62,46,f=c); s.c.arc(0,86,88,math.pi,0); s.c.close_path(); s.col(c); s.c.fill(); s.pop(); s.c.pop_group_to_source(); s.c.paint_with_alpha(a)
    def note(s,x,y,k,rot,a=1):
        s.push(x,y,k,rot); s.box(-75,-42,150,84,10,f=(.16,.62,.34),st=(.75,.95,.80),lw=5,a=a); s.circ(0,0,26,f=(.75,.95,.80),a=a); s.text("$",0,15,42,(.10,.42,.22),a=a); s.pop()
def bg_make():
    y,x=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot((x-W/2)/900,(y-760)/1250); v=np.clip(1-d,0,1)[...,None]
    im=np.array([26,13,9],np.float32)+v*np.array([62,34,20],np.float32); im+=np.random.default_rng(1).normal(0,1.2,(H,W,1)); im=np.dstack([np.clip(im,0,255),np.full((H,W,1),255)]).astype(np.uint8); return im
BG=bg_make(); DOTS=[(random.Random(i).random()*W,random.Random(i+99).random()*H,random.Random(i+7).random()) for i in range(46)]
def drift(g,T):
    for x,y,z in DOTS: g.circ((x+T*14*(z-.5)*3)%W,(y-T*(20+70*z))%H,1.5+3*z,f=BLUE,a=.10+.22*z)
# ---- map
class Earth:
    def __init__(s,night,day,states):
        n=cv2.imread(night).astype(np.float32); d=cv2.imread(day).astype(np.float32); s.tex=np.clip(n*1.25+d*.42+np.array([14,6,0]),0,255).astype(np.uint8); s.tex=cv2.copyMakeBorder(s.tex,0,0,0,2,cv2.BORDER_WRAP)
        J=json.load(open(states)); sc,tr=J["transform"]["scale"],J["transform"]["translate"]; s.arcs=[]
        for a in J["arcs"]: s.arcs.append(np.cumsum(np.array(a,float),0)*sc+tr)
        s.geo={}
        for g in J["objects"]["states"]["geometries"]:
            s.geo[g["properties"]["name"]]=[r for p in (g["arcs"] if g["type"]=="MultiPolygon" else [g["arcs"]]) for r in p]
        yy,xx=np.mgrid[0:H//2,0:W//2].astype(np.float32); s.xx,s.yy=xx*2-W/2,yy*2
    def ring(s,r): return np.vstack([s.arcs[i] if i>=0 else s.arcs[~i][::-1] for i in r])
    def proj(s,ll,lon,lat,R,cy):
        o,a=np.radians(ll[:,0]-lon),np.radians(ll[:,1]); f=math.radians(lat)
        x=np.cos(a)*np.sin(o); y=math.cos(f)*np.sin(a)-math.sin(f)*np.cos(a)*np.cos(o); z=math.sin(f)*np.sin(a)+math.cos(f)*np.cos(a)*np.cos(o); return W/2+x*R,cy-y*R,z
    def draw(s,buf,lon,lat,R,cy):
        X=s.xx/R;Y=(cy-s.yy)/R; r2=X*X+Y*Y; m=r2<1; z=np.sqrt(np.where(m,1-r2,0)); f=math.radians(lat)
        la=np.arcsin(np.clip(z*math.sin(f)+Y*math.cos(f),-1,1)); lo=math.radians(lon)+np.arctan2(X,z*math.cos(f)-Y*math.sin(f))
        u=(((np.degrees(lo)+180)%360)/360*4096).astype(np.float32); v=((90-np.degrees(la))/180*2048).astype(np.float32)
        im=cv2.remap(s.tex,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); im*=(.35+.65*z)[...,None]
        r=np.sqrt(r2); rim=np.exp(-np.clip(r-1,0,9)*14)*(~m)*.8+np.exp(-(1-np.clip(r,0,1))*16)*m*.55
        b=cv2.resize(buf[...,:3],(W//2,H//2)).astype(np.float32); al=np.clip((1-r)*R/2+.5,0,1)[...,None]
        o=b*(1-al)+im*al+rim[...,None]*np.array([235,140,60],np.float32); buf[...,:3]=cv2.resize(np.clip(o,0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC)
    def lines(s,g,lon,lat,R,cy,a,hot=None,ha=0):
        def path(ll,close):
            x,y,z=s.proj(ll,lon,lat,R,cy); st=max(1,int(900/R)); on=False
            for i in range(0,len(x),st):
                if z[i]<.05: on=False; continue
                (g.c.line_to if on else g.c.move_to)(x[i],y[i]); on=True
        g.c.new_path(); [path(q,0) for q in s.arcs]; g.col((.75,.86,1),a); g.c.set_line_width(2.6); g.c.stroke()
        if hot and ha>0:
            g.c.new_path(); [path(s.ring(r),1) for r in s.geo[hot]]; g.col(RED,.42*ha); g.c.fill_preserve(); g.col((1,.55,.5),ha); g.c.set_line_width(6); g.c.stroke()
# ---- captions
def words(lines,meta):
    """time every word from the pauses in the narration; '|' in a line marks a spoken pause"""
    o=[]
    for L,m in zip(lines,meta):
        ps=[p for p in m["pauses"] if p[1]-p[0]>=.25]; parts=L.split("|"); assert len(parts)==len(ps)+1,(L,ps)
        e=[0]+[v for p in ps for v in p]+[m["speech"]-.05]; row=[]
        for k,p in enumerate(parts):
            a,b=e[2*k],e[2*k+1]; ws=p.split(); n=[len(w.strip(".,*"))+2 for w in ws]; tot=sum(n); q=0
            for w,c in zip(ws,n): row.append([w,m["start"]+a+(b-a)*q/tot]); q+=c
            row[-1].append(1)
        o.append(row)
    return o
def chunks(row,mx=17):
    out=[];cur=[]
    for w in row:
        if cur and (len(" ".join(x[0] for x in cur+[w]))>mx): out.append(cur);cur=[]
        cur.append(w)
        if len(w)>2: out.append(cur);cur=[]
    if cur: out.append(cur)
    return out
def caption(g,T,CH,y=1395,size=88):
    c=[k for k in CH if k[0][1]<=T+.03]
    if not c: return
    c=c[-1]; p=out((T-c[0][1])/.12); ws=[w[0].strip("*") for w in c]; sp=size*.28; tot=sum(g.tw(w,size) for w in ws)+sp*(len(ws)-1); k=min(1,960/tot)*lerp(.86,1,p)
    g.push(W/2,y,k); x=-tot/2
    for w in c:
        t=w[0].strip("*"); on=T>=w[1]-.03; g.text(t,x,0,size,(RED if w[0].startswith("*") else WHITE) if on else (.52,.56,.66),al="l",edge=16); x+=g.tw(t,size)+sp
    g.pop()
def render(scenes,CH,total,mp4,wav=None,extra=None,only=None):
    """scenes: [(start, fn(g,t,d,buf), direction)]"""
    p=None
    if only is None: p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-"]+(["-i",wav] if wav else [])+["-c:v","libx264","-profile:v","high","-crf","18","-preset","veryfast","-pix_fmt","yuv420p"]+(["-c:a","aac","-b:a","160k","-ar","44100"] if wav else [])+["-movflags","+faststart",mp4],stdin=subprocess.PIPE)
    buf=np.zeros((H,W,4),np.uint8); surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H,data=memoryview(buf.reshape(-1)),stride=W*4); g=C(surf); st=[s[0] for s in scenes]+[total]; ims=[]
    for f in (range(int(total*FPS)) if only is None else [int(x*FPS) for x in only]):
        T=f/FPS; np.copyto(buf,BG); drift(g,T); i=max(k for k in range(len(scenes)) if st[k]<=T+1e-6); t=T-st[i]; q=out(t/.30) if i else 1
        if q<1:
            dx,dy=scenes[i][2]; g.push(-dx*W*q,-dy*H*q); scenes[i-1][1](g,T-st[i-1],st[i]-st[i-1],None); g.pop(); g.push(dx*W*(1-q),dy*H*(1-q))
        scenes[i][1](g,t,st[i+1]-st[i],buf if q>=1 else None)
        if q<1: g.pop()
        if extra: extra(g,T)
        caption(g,T,CH); surf.flush(); im=cv2.cvtColor(buf,cv2.COLOR_BGRA2RGB)
        if p: p.stdin.write(im.tobytes())
        else: ims.append(im.copy())
    if p: p.stdin.close(); assert p.wait()==0
    return ims
