"""Week 2027-w53 Reel: look-alike passport websites (FTC consumer alert, December 22, 2026).
Built in stages like reel_free_training.py. Narration is a stock synthetic voice (Kokoro); no real voice is used or cloned.
Run from the output folder:
  python3 tools/reel_passport.py stills   contact strip of the scenes
  python3 tools/reel_passport.py card     WhatsApp status card
  python3 tools/reel_passport.py sheet    contact sheet (after render.py wrote its slides to the same folder)
  KOKORO_DIR=<folder> python3 tools/reel_passport.py build   voiced MP4 and cover"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel
from reel import *
reel = sys.modules["reel"]  # the star import brings in a function also named reel

reel.HEADLINE = "U.S. PASSPORT? CHECK THE SITE"
SLUG = "1_tue_reel_passport_sites_voice"
X, Y = CX * S, CY * S


def tag(d): ctext(d, (X, Y + 560), "ILLUSTRATIVE EXAMPLE", F("SemiBold", 44), GREY)


def card(d, y0, y1, ad=True, hot=False):
    d.rounded_rectangle([X - 780, y0, X + 780, y1], 44, fill=PANEL, outline=RED if hot else DIM, width=10)
    if ad:
        d.rounded_rectangle([X - 720, y0 + 44, X - 560, y0 + 124], 20, fill=RED if hot else GREY)
        ctext(d, (X - 640, y0 + 48), "Ad", F("ExtraBold", 60), BG)


def i_hook(d, st):
    d.rounded_rectangle([X - 780, Y - 640, X + 780, Y - 480], 80, fill=WHITE)
    d.ellipse([X - 720, Y - 600, X - 650, Y - 530], outline=BG, width=12)
    d.line([X - 662, Y - 542, X - 630, Y - 510], fill=BG, width=14)
    d.text((X - 590, Y - 612), "renew passport online", font=F("SemiBold", 88), fill=BG)
    card(d, Y - 400, Y + 20, hot=bool(st))
    d.text((X - 720, Y - 250), "Fast Passport Renewal", font=F("ExtraBold", 104), fill=WHITE)
    d.text((X - 720, Y - 110), "passport-fast.example", font=F("SemiBold", 76), fill=GREY)
    card(d, Y + 80, Y + 440, ad=False)
    for k, w in enumerate([1100, 1300, 800]):
        d.rounded_rectangle([X - 720, Y + 150 + k * 90, X - 720 + w, Y + 190 + k * 90], 20, fill=DIM)
    tag(d)


def i_alert(d, st):
    d.rounded_rectangle([X - 780, Y - 480, X + 780, Y + 420], 50, fill=PANEL, outline=GREY, width=8)
    d.rectangle([X - 700, Y - 390, X - 680, Y - 310], fill=RED)
    d.text((X - 650, Y - 398), "FTC CONSUMER ALERT", font=F("Bold", 60), fill=RED)
    for k, t in enumerate(["Take a pass on", "scammy passport", "websites"]):
        d.text((X - 700, Y - 270 + k * 130), t, font=F("ExtraBold", 116), fill=WHITE)
    d.text((X - 700, Y + 200), "Published December 22, 2026", font=F("SemiBold", 68), fill=GREY)


def i_site(d, st):
    d.rounded_rectangle([X - 780, Y - 600, X + 780, Y + 380], 40, fill=PANEL, outline=WHITE, width=10)
    d.rounded_rectangle([X - 780, Y - 600, X + 780, Y - 480], 40, fill=DIM)
    for k, c in enumerate([RED, GREY, GREY]):
        d.ellipse([X - 720 + k * 90, Y - 570, X - 660 + k * 90, Y - 510], fill=c)
    d.rounded_rectangle([X - 170, Y - 400, X + 170, Y + 20], 30, fill=(40, 60, 110))
    d.ellipse([X - 80, Y - 280, X + 80, Y - 120], outline=WHITE, width=12)
    ctext(d, (X, Y + 80), "PASSPORT SERVICES", F("ExtraBold", 110), WHITE)
    if st:
        d.rounded_rectangle([X - 700, Y - 300, X + 700, Y - 80], 30, fill=RED)
        ctext(d, (X, Y - 252), "NOT THE GOVERNMENT", F("Black", 100), WHITE)
    tag(d)


def i_three(d, st):
    rows = [("$", "Extra fees"), ("i", "Your information"), ("0", "Nothing back")]
    for k, (ic, t) in enumerate(rows[:1 + st]):
        py = Y - 520 + k * 340
        hot = k == 2
        d.rounded_rectangle([X - 760, py, X + 760, py + 270], 50, fill=RED if hot else PANEL, outline=RED if hot else GREY, width=8)
        d.ellipse([X - 700, py + 45, X - 520, py + 225], fill=WHITE)
        ctext(d, (X - 610, py + 62), ic, F("Black", 120), BG)
        d.text((X - 460, py + 66), t, font=F("ExtraBold", 116), fill=WHITE)


def i_scroll(d, st):
    for k in range(2):
        y0 = Y - 620 + k * 300
        card(d, y0, y0 + 250, hot=True)
        for j, w in enumerate([900, 600]):
            d.rounded_rectangle([X - 500, y0 + 60 + j * 80, X - 500 + w, y0 + 100 + j * 80], 20, fill=DIM)
        if st:
            d.line([X - 760, y0 + 230, X + 760, y0 + 20], fill=RED, width=22)
    d.polygon([(X - 110, Y + 20), (X + 110, Y + 20), (X, Y + 150)], fill=WHITE)
    d.rounded_rectangle([X - 780, Y + 200, X + 780, Y + 480], 44, fill=PANEL, outline=GREEN, width=12)
    ctext(d, (X, Y + 270), "Travel.State.gov", F("ExtraBold", 124), GREEN)
    tag(d)


def i_type(d, st):
    ctext(d, (X, Y - 520), "TYPE IT YOURSELF", F("ExtraBold", 110), GREY)
    d.rounded_rectangle([X - 800, Y - 300, X + 800, Y - 40], 130, fill=WHITE)
    t = "Travel.State.gov" if st else "Travel."
    d.text((X - 700, Y - 248), t, font=F("ExtraBold", 132), fill=BG)
    cx = X - 700 + d.textlength(t, font=F("ExtraBold", 132)) + 14
    d.rectangle([cx, Y - 250, cx + 12, Y - 90], fill=RED)
    if st:
        d.ellipse([X - 150, Y + 100, X + 150, Y + 400], fill=GREEN)
        d.line([X - 80, Y + 250, X - 20, Y + 320, X + 90, Y + 180], fill=BG, width=36, joint="curve")


def i_only(d, st):
    d.rounded_rectangle([X - 800, Y - 460, X + 800, Y + 300], 50, fill=PANEL, outline=GREEN, width=12)
    ctext(d, (X, Y - 380), "RENEW ONLINE", F("ExtraBold", 96), GREY)
    ctext(d, (X, Y - 200), "opr.travel.state.gov", F("ExtraBold", 136), GREEN)
    if st:
        ctext(d, (X, Y + 40), "the only place", F("ExtraBold", 130), WHITE)


def i_free(d, st):
    rows = [("Passport", "has a fee", WHITE), ("Forms", "free", GREEN), ("Appointments", "free", GREEN)]
    for k, (a, b, c) in enumerate(rows[:1 + st]):
        py = Y - 500 + k * 320
        d.rounded_rectangle([X - 780, py, X + 780, py + 250], 50, fill=PANEL, outline=GREY, width=8)
        d.text((X - 700, py + 58), a, font=F("ExtraBold", 108), fill=WHITE)
        f = F("Black", 108)
        d.text((X + 700 - d.textlength(b, font=f), py + 58), b, font=f, fill=c)
    if st >= 2:
        ctext(d, (X, Y + 480), "at State Department passport agencies and centers", F("SemiBold", 56), GREY)


def i_end(d, st):
    ctext(d, (X, Y - 560), "Start here:", F("ExtraBold", 110), GREY)
    ctext(d, (X, Y - 400), "Travel.State.gov", F("ExtraBold", 170), GREEN)
    ctext(d, (X, Y + 60), "Follow", F("ExtraBold", 130), WHITE)
    ctext(d, (X, Y + 210), "@aiscamalert", F("ExtraBold", 190), RED)


# caption, highlights, illustration, word index at which each stage starts, spoken
SC = [
    ("Renewing a U.S. passport? The top search result could be a trap.", ["trap."], i_hook, [6],
     "Renewing a U S passport? The top search result could be a trap."),
    ("The FTC warned about scammy passport websites on December 22.", ["FTC"], i_alert, [],
     "The FTC warned about scammy passport websites on December 22nd."),
    ("They only pretend to be tied to the State Department.", ["pretend"], i_site, [2],
     "They only pretend to be tied to the State Department."),
    ("They may charge extra, take your information and give you nothing.", ["nothing."], i_three, [4, 8],
     "They may charge extra fees, take your information, and give you nothing."),
    ("The FTC's advice: if you search, scroll past the paid ads.", ["past"], i_scroll, [6],
     "The FTC's advice: if you search, scroll past the paid ads."),
    ("Better: type Travel.State.gov into your browser yourself.", ["Travel.State.gov"], i_type, [2],
     "Better: type Travel dot State dot gov into your browser yourself."),
    ("Renewing online? The FTC says opr.travel.state.gov is the only place.", ["only"], i_only, [6],
     "Renewing online? The FTC says o p r dot travel dot state dot gov is the only place."),
    ("A passport has a fee. Forms and agency appointments do not.", ["not."], i_free, [5, 7],
     "A passport has a fee. Forms and passport agency appointments do not."),
    ("Send this to someone planning a trip. Follow @aiscamalert.", ["Send"], i_end, [],
     "Send this to someone planning a trip, and follow AI Scam Alert."),
]
reel.SCENES = SC


def stage(sc, shown): return sum(1 for w in sc[3] if shown > w)


def bases(i):
    c = {}
    def g(st):
        if st not in c: c[st] = reel.base(i, lambda d: SC[i][2](d, st))
        return c[st]
    return g


def finals():
    out = []
    for i, sc in enumerate(SC):
        n = len(sc[0].split()); out.append(reel.caption(bases(i)(stage(sc, n)), sc[0], sc[1], n))
    return out


def status_card():
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img); m = 110
    d.rectangle([m, 330, m + 12, 372], fill=RED)
    d.text((m + 30, 328), "FTC WARNING", font=F("Bold", 38), fill=RED)
    y = 500
    for text, col in [("Renewing a U.S. passport?", WHITE), ("The top search result may not be the government.", RED)]:
        f = F("ExtraBold", 96)
        for line in layout(d, text, f, W - 2 * m):
            d.text((m, y), " ".join(line), font=f, fill=col); y += 108
    y += 60
    f = F("SemiBold", 52)
    for line in layout(d, "Type Travel.State.gov into your browser yourself. If you search, scroll past the paid ads.", f, W - 2 * m):
        d.text((m, y), " ".join(line), font=f, fill=WHITE); y += 68
    y += 36
    d.text((m, y), "Source: FTC consumer alert, December 22, 2026", font=F("SemiBold", 32), fill=GREY)
    d.text((m, 1480), "Follow @aiscamalert", font=F("ExtraBold", 60), fill=WHITE)
    d.text((m, 1560), "on Instagram", font=F("SemiBold", 40), fill=GREY)
    img.save("whatsapp_status_tue.jpg", quality=92)


def sheet():
    import importlib.util
    spec = importlib.util.spec_from_file_location("render", os.path.join(os.path.dirname(os.path.abspath(__file__)), "render.py"))
    r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
    tw, th, pad, lab = 270, 338, 18, 46
    for k, im in enumerate(finals()): im.save(f"_key{k}.png")
    rows = [("1. Tue Dec 29  |  Reel: U.S. passport? Check the site (keyframes)", [f"_key{k}.png" for k in range(len(SC))], (190, 338))]
    for i, p in enumerate(r.POSTS):
        rows.append((f"{i + 2}. {r.DAYS[i]}  |  {p['series']}", [f"{p['slug']}_{k}.jpg" for k in range(1, len(p["slides"]) + 1)], (tw, th)))
    rows.append(("WhatsApp status card (for Tue Dec 29)", ["whatsapp_status_tue.jpg"], (190, 338)))
    width = pad + max(9 * (190 + pad), 7 * (tw + pad))
    sh = Image.new("RGB", (width, pad + len(rows) * (th + lab + pad)), (40, 40, 44)); d = ImageDraw.Draw(sh)
    for ri, (label, fs, (w, h)) in enumerate(rows):
        y = pad + ri * (th + lab + pad)
        d.text((pad, y + 6), label, font=F("Bold", 26), fill=WHITE)
        for c, f in enumerate(fs):
            sh.paste(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS), (pad + c * (w + pad), y + lab))
    sh.save("contact_sheet.jpg", quality=90)
    for k in range(len(SC)): os.remove(f"_key{k}.png")


def build():
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    kd = os.environ.get("KOKORO_DIR", ".")
    K = Kokoro(os.path.join(kd, "kokoro-v1.0.onnx"), os.path.join(kd, "voices-v1.0.bin")); SR = 24000
    os.makedirs("f", exist_ok=True); au = []; lst = []; n = 0
    for i, sc in enumerate(SC):
        a, _ = K.create(sc[4], voice="am_michael", speed=1.05, lang="en-us")
        tail = 1.2 if i == len(SC) - 1 else .22
        a = np.concatenate([np.zeros(int(.06 * SR), a.dtype), a, np.zeros(int(tail * SR), a.dtype)]); dur = len(a) / SR; au.append(a)
        ws = sc[0].split(); g = bases(i); step = (dur - tail - .3) / len(ws); used = 0
        for s in range(1, len(ws) + 1):
            sh = len(ws) if i == 0 else s  # opening frame shows the whole hook so it works as a still
            p = f"f/{n:04d}.png"; reel.caption(g(stage(sc, sh)), sc[0], sc[1], sh).save(p, compress_level=1); n += 1
            dt = step if s < len(ws) else dur - used; lst.append((p, dt)); used += dt
        if i == 0: Image.open(p).save(SLUG + "_cover.jpg", quality=92)
        print(i, round(dur, 2))
    x = np.concatenate(au); sf.write("vo.wav", x, SR); T = len(x) / SR
    open("l.txt", "w").write("".join(f"file '{p}'\nduration {t:.3f}\n" for p, t in lst) + f"file '{lst[-1][0]}'\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "l.txt", "-i", "vo.wav", "-t", f"{T:.2f}",
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-crf", "18", "-preset", "veryfast",
                    "-af", "loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart", SLUG + ".mp4"], check=True)
    print("total", T)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "stills":
        ims = [m.resize((432, 768)) for m in finals()]
        sh = Image.new("RGB", (432 * 5, 768 * 2), BG)
        for k, m in enumerate(ims): sh.paste(m, (k % 5 * 432, k // 5 * 768))
        sh.save("stills.jpg", quality=90)
    elif cmd == "card": status_card()
    elif cmd == "sheet": sheet()
    elif cmd == "build": build()
