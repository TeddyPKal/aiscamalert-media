"""Render the week's Reel (1080x1920 MP4, captions only), a WhatsApp status card and the contact sheet.
Run after render.py with the same OUT folder. Needs ffmpeg."""
import math, os, subprocess, glob
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BG = (10, 10, 12); PANEL = (24, 24, 28); RED = (231, 58, 48); WHITE = (245, 245, 245)
GREY = (150, 150, 155); GREEN = (52, 199, 89); DIM = (70, 70, 78)
INTER = "/usr/share/fonts/opentype/inter/"
def F(w, s): return ImageFont.truetype(f"{INTER}Inter-{w}.otf", s)
OUT = os.environ.get("OUT", "./out")
SLUG = "1_mon_reel_video_call_not_proof"
HEADLINE = "A VIDEO CALL IS NOT PROOF"
S = 2  # supersample for illustrations
CX, CY = 540, 730  # illustration centre


def ctext(d, xy, t, font, fill):
    w = d.textlength(t, font=font)
    d.text((xy[0] - w / 2, xy[1]), t, font=font, fill=fill)


# ---- illustrations: each draws on a 2x canvas (2160 wide), centred on (CX*S, CY*S)
def person(d, x, y, c, k=1.0):
    d.ellipse([x - 70 * k, y - 170 * k, x + 70 * k, y - 30 * k], fill=c)
    d.pieslice([x - 140 * k, y - 10 * k, x + 140 * k, y + 270 * k], 180, 360, fill=c)

def bubble(d, box, fill, outline=None, tail="l"):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 70, fill=fill, outline=outline, width=8)
    if tail == "l":
        d.polygon([(x0 + 60, y1 - 30), (x0 + 180, y1 - 10), (x0 + 30, y1 + 90)], fill=fill)
    else:
        d.polygon([(x1 - 60, y1 - 30), (x1 - 180, y1 - 10), (x1 - 30, y1 + 90)], fill=fill)

def i_chat(d):
    x, y = CX * S, CY * S
    ctext(d, (x, y - 640), "WEEK 3", F("Bold", 64), GREY)
    bubble(d, [x - 760, y - 520, x + 200, y - 310], PANEL, WHITE, "l")
    d.text((x - 690, y - 475), "Good morning :)", font=F("SemiBold", 96), fill=WHITE)
    bubble(d, [x - 240, y - 170, x + 760, y + 40], RED, None, "r")
    d.text((x - 170, y - 125), "Morning! Miss you", font=F("SemiBold", 96), fill=WHITE)
    bubble(d, [x - 760, y + 180, x + 420, y + 390], PANEL, WHITE, "l")
    d.text((x - 690, y + 228), "Thinking of you all day", font=F("SemiBold", 88), fill=WHITE)

def i_ask(d):
    x, y = CX * S, CY * S
    bubble(d, [x - 700, y - 380, x + 700, y + 60], WHITE, None, "r")
    ctext(d, (x, y - 330), "Can we", F("ExtraBold", 150), BG)
    ctext(d, (x, y - 160), "video call?", F("ExtraBold", 150), BG)
    for k in range(3):
        d.ellipse([x - 620 + k * 130, y + 330, x - 530 + k * 130, y + 420], fill=GREY if k < 2 else DIM)

def i_call(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 360, y - 620, x + 360, y + 620], 80, fill=PANEL, outline=WHITE, width=10)
    d.rounded_rectangle([x - 300, y - 540, x + 300, y + 300], 40, fill=BG)
    person(d, x, y - 40, WHITE, 1.7)
    ctext(d, (x, y - 510), "0:58", F("Bold", 64), GREEN)
    d.ellipse([x - 90, y + 380, x + 90, y + 560], fill=RED)
    d.rounded_rectangle([x - 56, y + 452, x + 56, y + 488], 16, fill=WHITE)

def i_proof(d):
    x, y = CX * S, CY * S - 120
    d.ellipse([x - 400, y - 400, x + 400, y + 400], outline=GREEN, width=44)
    d.line([(x - 200, y + 10), (x - 50, y + 170), (x + 220, y - 170)], fill=GREEN, width=56, joint="curve")
    ctext(d, (x, y + 470), "PROOF?", F("ExtraBold", 230), WHITE)

def i_advisory(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 780, y - 480, x + 780, y + 480], 50, fill=PANEL, outline=GREY, width=8)
    d.rectangle([x - 700, y - 390, x - 680, y - 310], fill=RED)
    d.text((x - 650, y - 398), "GOOGLE TRUST & SAFETY", font=F("Bold", 60), fill=RED)
    d.text((x - 700, y - 250), "Fraud and scams", font=F("ExtraBold", 140), fill=WHITE)
    d.text((x - 700, y - 90), "advisory", font=F("ExtraBold", 140), fill=WHITE)
    d.text((x - 700, y + 130), "Published December 10, 2026", font=F("SemiBold", 68), fill=GREY)
    d.text((x - 700, y + 250), "\"A brief live video call is", font=F("SemiBold", 68), fill=WHITE)
    d.text((x - 700, y + 340), "no longer proof\"", font=F("SemiBold", 68), fill=WHITE)

def i_swap(d):
    x, y = CX * S, CY * S
    person(d, x - 380, y - 120, DIM, 1.8)
    person(d, x + 380, y - 120, WHITE, 1.8)
    d.rounded_rectangle([x + 190, y - 470, x + 570, y - 130], 30, outline=RED, width=14)
    for k in range(4):
        d.line([(x + 190, y - 400 + k * 80), (x + 570, y - 400 + k * 80)], fill=RED, width=5)
    d.line([(x - 120, y - 120), (x + 110, y - 120)], fill=RED, width=22)
    d.polygon([(x + 170, y - 120), (x + 90, y - 180), (x + 90, y - 60)], fill=RED)
    ctext(d, (x - 380, y + 420), "SCAMMER", F("Bold", 60), GREY)
    ctext(d, (x + 380, y + 420), "STOLEN FACE", F("Bold", 60), RED)
    for k, h in enumerate([40, 90, 150, 70, 120, 50, 100, 30]):
        bx = x - 250 + k * 66
        d.rounded_rectangle([bx, y + 560 - h // 2 + 40, bx + 34, y + 560 + h // 2 + 40], 14, fill=WHITE)

def i_robot(d):
    x, y = CX * S + 330, CY * S
    d.line([(x, y - 480), (x, y - 340)], fill=WHITE, width=16); d.ellipse([x - 40, y - 550, x + 40, y - 470], fill=RED)
    d.rounded_rectangle([x - 340, y - 340, x + 340, y + 280], 90, fill=PANEL, outline=WHITE, width=12)
    d.ellipse([x - 220, y - 180, x - 70, y - 30], fill=RED); d.ellipse([x + 70, y - 180, x + 220, y - 30], fill=RED)
    d.rounded_rectangle([x - 180, y + 90, x + 180, y + 150], 30, fill=WHITE)
    for k, t in enumerate(["age", "job", "family", "savings"]):
        py = y - 400 + k * 210
        d.rounded_rectangle([x - 1130, py, x - 620, py + 150], 75, fill=BG, outline=GREY, width=8)
        ctext(d, (x - 875, py + 28), t, F("SemiBold", 80), WHITE)
        d.line([(x - 600, py + 75), (x - 420, py + 75)], fill=RED, width=14)

def i_tell(d):
    x, y = CX * S - 60, CY * S - 60
    d.ellipse([x - 380, y - 380, x + 380, y + 380], fill=PANEL, outline=WHITE, width=40)
    d.line([(x + 280, y + 280), (x + 560, y + 560)], fill=WHITE, width=70)
    ctext(d, (x, y - 190), "!", F("ExtraBold", 380), RED)

def i_three(d):
    x, y = CX * S, CY * S
    for k, t in enumerate(["Move to an encrypted chat app", "Share your screen", "Put money in an \"investment\""]):
        py = y - 480 + k * 340
        d.rounded_rectangle([x - 820, py, x + 820, py + 250], 60, fill=PANEL, outline=GREY, width=6)
        d.ellipse([x - 770, py + 45, x - 610, py + 205], fill=RED)
        ctext(d, (x - 690, py + 62), str(k + 1), F("ExtraBold", 110), WHITE)
        d.text((x - 560, py + 78), t, font=F("SemiBold", 78), fill=WHITE)

def i_stop(d):
    x, y = CX * S, CY * S
    r = 480
    pts = [(x + r * math.cos(math.pi / 8 + k * math.pi / 4), y + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.polygon(pts, fill=RED)
    r = 430
    pts = [(x + r * math.cos(math.pi / 8 + k * math.pi / 4), y + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.line(pts + [pts[0]], fill=WHITE, width=14)
    ctext(d, (x, y - 250), "END", F("ExtraBold", 250), WHITE)
    ctext(d, (x, y + 20), "THE CHAT", F("ExtraBold", 130), WHITE)

def i_talk(d):
    x, y = CX * S, CY * S
    person(d, x - 420, y + 120, WHITE, 1.6)
    person(d, x + 420, y + 120, GREY, 1.6)
    bubble(d, [x - 520, y - 600, x + 120, y - 300], PANEL, WHITE, "l")
    for k in range(3):
        d.ellipse([x - 370 + k * 150, y - 490, x - 290 + k * 150, y - 410], fill=WHITE)

def i_end(d):
    x, y = CX * S, CY * S
    ctext(d, (x, y - 420), "Follow", F("ExtraBold", 220), WHITE)
    ctext(d, (x, y - 130), "@aiscamalert", F("ExtraBold", 200), RED)
    ctext(d, (x, y + 240), "New scam defenses every week.", F("SemiBold", 84), GREY)


# (caption, highlighted word(s), illustration, seconds)
SCENES = [
    ("Picture this. Weeks of chatting with someone online.", ["Weeks"], i_chat, 3.6),
    ("Something feels off, so you ask for a video call.", ["video", "call."], i_ask, 3.2),
    ("They call. A face. A voice. One minute.", ["One", "minute."], i_call, 3.2),
    ("Feels like proof, right?", ["proof,"], i_proof, 2.6),
    ("This month Google warned: it is not.", ["Google"], i_advisory, 3.4),
    ("Scammers now use real-time face swaps and voice cloning on live calls.", ["face", "swaps"], i_swap, 3.8),
    ("AI writes the sweet messages, using your age, job and family.", ["AI"], i_robot, 3.6),
    ("The tell is what comes next.", ["tell"], i_tell, 2.8),
    ("A push to an encrypted chat app, to share your screen, or to invest.", ["invest."], i_three, 4.0),
    ("Pressured like that? Google's advice: end the conversation.", ["end"], i_stop, 3.6),
    ("Our tip: tell someone you trust.", ["trust."], i_talk, 2.8),
    ("Send this to a friend who dates online. Follow @aiscamalert.", ["Follow"], i_end, 3.6),
]


def base(idx, illus):
    big = Image.new("RGB", (W * S, H * S), BG)
    illus(ImageDraw.Draw(big))
    k = 0.62  # illustration scale
    small = big.resize((int(W * S * k), int(H * S * k)), Image.LANCZOS)
    img = Image.new("RGB", (W, H), BG)
    img.paste(small, (int(540 - CX * S * k), int(770 - CY * S * k)))
    d = ImageDraw.Draw(img)
    # headline bar
    d.rounded_rectangle([60, 236, W - 60, 326], 18, fill=RED)
    ctext(d, (W / 2, 254), HEADLINE, F("ExtraBold", 46), WHITE)
    # progress
    n = len(SCENES); seg = (W - 120 - (n - 1) * 8) / n
    for k in range(n):
        x0 = 60 + k * (seg + 8)
        d.rounded_rectangle([x0, 346, x0 + seg, 354], 4, fill=WHITE if k <= idx else DIM)
    ctext(d, (W / 2, 1530), "@aiscamalert", F("Bold", 36), GREY)
    return img


def layout(d, text, font, maxw):
    lines, cur = [], []
    for w in text.split():
        if d.textlength(" ".join(cur + [w]), font=font) <= maxw:
            cur.append(w)
        else:
            lines.append(cur); cur = [w]
    lines.append(cur)
    return lines


def caption(img, text, hl, shown):
    img = img.copy(); d = ImageDraw.Draw(img)
    font = F("ExtraBold", 70); lh = 90
    lines = layout(d, text, font, 920)
    y = 1200 + (3 - len(lines)) * lh // 2
    k = 0; sp = d.textlength(" ", font=font)
    for line in lines:
        lw = d.textlength(" ".join(line), font=font); x = (W - lw) / 2
        for w in line:
            ww = d.textlength(w, font=font)
            if k < shown:
                if w in hl:
                    d.rounded_rectangle([x - 12, y + 2, x + ww + 12, y + lh - 2], 14, fill=RED)
                d.text((x, y), w, font=font, fill=WHITE, stroke_width=0)
            x += ww + sp; k += 1
        y += lh
    return img


def reel():
    fd = os.path.join(OUT, "_frames"); os.makedirs(fd, exist_ok=True)
    lst, keys, n = [], [], 0
    for i, (text, hl, illus, dur) in enumerate(SCENES):
        b = base(i, illus); words = text.split()
        step = min(0.17, (dur * 0.55) / len(words)); t_used = 0.0
        for shown in range(1, len(words) + 1):
            p = f"{fd}/{n:04d}.png"; caption(b, text, hl, shown).save(p); n += 1
            dt = step if shown < len(words) else dur - t_used
            lst.append((p, dt)); t_used += dt
        keys.append(p)
    with open(f"{fd}/list.txt", "w") as f:
        for p, dt in lst:
            f.write(f"file '{os.path.abspath(p)}'\nduration {dt:.3f}\n")
        f.write(f"file '{os.path.abspath(lst[-1][0])}'\n")
    total = sum(s[3] for s in SCENES)
    mp4 = f"{OUT}/{SLUG}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{fd}/list.txt",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{total:.2f}",
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-crf", "18",
                    "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", mp4], check=True)
    Image.open(keys[0]).convert("RGB").save(f"{OUT}/{SLUG}_cover.jpg", quality=92)
    print("reel:", mp4, f"{total:.1f}s")
    return keys


def status_card():
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    m = 110
    d.rectangle([m, 330, m + 12, 372], fill=RED)
    d.text((m + 30, 328), "FOR PARENTS", font=F("Bold", 38), fill=RED)
    y = 520
    for text, col in [("Gifting a kid a phone or tablet?", WHITE), ("Add 3 safety steps.", RED)]:
        f = F("ExtraBold", 104)
        for line in layout(d, text, f, W - 2 * m):
            d.text((m, y), " ".join(line), font=f, fill=col); y += 116
    y += 60
    f = F("SemiBold", 52)
    for line in layout(d, "Set parental controls, talk about scams and set strong passwords before it is unwrapped.", f, W - 2 * m):
        d.text((m, y), " ".join(line), font=f, fill=WHITE); y += 68
    y += 36
    d.text((m, y), "Source: FTC consumer alert, December 7, 2026", font=F("SemiBold", 32), fill=GREY)
    d.text((m, 1480), "Follow @aiscamalert", font=F("ExtraBold", 60), fill=WHITE)
    d.text((m, 1560), "on Instagram", font=F("SemiBold", 40), fill=GREY)
    img.save(f"{OUT}/whatsapp_status_sat.jpg", quality=92)


def sheet(keys):
    import importlib.util, sys
    spec = importlib.util.spec_from_file_location("render", os.path.join(os.path.dirname(__file__), "render.py"))
    r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
    tw, th, pad, lab = 270, 338, 18, 46
    rows = [("1. Mon Dec 14  |  Reel: A video call is not proof (keyframes)", keys, (190, 338))]
    for i, p in enumerate(r.POSTS):
        fs = [f"{OUT}/{p['slug']}_{k}.jpg" for k in range(1, len(p["slides"]) + 1)]
        rows.append((f"{i + 2}. {r.DAYS[i]}  |  {p['series']}", fs, (tw, th)))
    rows.append(("WhatsApp status card (for Sat Dec 19)", [f"{OUT}/whatsapp_status_sat.jpg"], (190, 338)))
    width = pad + 13 * (190 + pad)
    sh = Image.new("RGB", (width, pad + len(rows) * (th + lab + pad)), (40, 40, 44)); d = ImageDraw.Draw(sh)
    for ri, (label, fs, (w, h)) in enumerate(rows):
        y = pad + ri * (th + lab + pad)
        d.text((pad, y + 6), label, font=F("Bold", 26), fill=WHITE)
        for c, f in enumerate(fs):
            sh.paste(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS), (pad + c * (w + pad), y + lab))
    sh.save(f"{OUT}/contact_sheet.jpg", quality=90)
    print("sheet:", sh.size)


if __name__ == "__main__":
    k = reel(); status_card(); sheet(k)
