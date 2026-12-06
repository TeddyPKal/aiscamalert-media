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
SLUG = "1_mon_reel_ai_money_pitch"
HEADLINE = "HOW TO READ AN AI MONEY PITCH"
S = 2  # supersample for illustrations
CX, CY = 540, 730  # illustration centre


def ctext(d, xy, t, font, fill):
    w = d.textlength(t, font=font)
    d.text((xy[0] - w / 2, xy[1]), t, font=font, fill=fill)


# ---- illustrations: each draws on a 2x canvas (2160 wide), centred on (CX*S, CY*S)
def i_phone(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 330, y - 600, x + 330, y + 600], 80, fill=PANEL, outline=WHITE, width=10)
    d.rounded_rectangle([x - 90, y - 570, x + 90, y - 540], 15, fill=DIM)
    d.ellipse([x - 270, y - 470, x - 170, y - 370], fill=DIM)
    d.rounded_rectangle([x - 140, y - 450, x + 120, y - 420], 12, fill=DIM)
    d.rounded_rectangle([x - 140, y - 400, x + 30, y - 376], 12, fill=(50, 50, 56))
    d.rounded_rectangle([x - 270, y - 320, x + 270, y + 260], 40, fill=BG)
    ctext(d, (x, y - 270), "THIS AI GUIDE", F("Bold", 56), GREY)
    ctext(d, (x, y - 190), "MADE ME", F("Bold", 56), GREY)
    ctext(d, (x, y - 90), "$10K", F("ExtraBold", 190), RED)
    ctext(d, (x, y + 130), "A MONTH", F("ExtraBold", 80), WHITE)
    ctext(d, (x, y + 320), "ILLUSTRATIVE EXAMPLE", F("Bold", 36), GREY)
    for k, c in enumerate([RED, DIM, DIM]):
        d.ellipse([x - 250 + k * 110, y + 430, x - 180 + k * 110, y + 500], outline=c if k else RED, width=10)

def i_comment(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 640, y - 420, x + 440, y - 20], 70, fill=PANEL, outline=WHITE, width=10)
    d.polygon([(x - 480, y - 24), (x - 360, y - 24), (x - 520, y + 110)], fill=PANEL, outline=WHITE)
    d.line([(x - 480, y - 20), (x - 362, y - 20)], fill=PANEL, width=16)
    d.line([(x - 482, y - 22), (x - 520, y + 110), (x - 360, y - 22)], fill=WHITE, width=10)
    ctext(d, (x - 100, y - 370), "Comment", F("SemiBold", 84), GREY)
    ctext(d, (x - 100, y - 250), '"GUIDE"', F("ExtraBold", 150), WHITE)
    # price tag
    d.polygon([(x + 120, y + 180), (x + 300, y + 60), (x + 660, y + 60), (x + 660, y + 400), (x + 300, y + 400)], fill=RED)
    d.ellipse([x + 210, y + 205, x + 260, y + 255], fill=BG)
    ctext(d, (x + 470, y + 150), "$29", F("ExtraBold", 150), WHITE)

def i_pause(d):
    x, y = CX * S, CY * S
    d.ellipse([x - 420, y - 420, x + 420, y + 420], outline=RED, width=44)
    d.rounded_rectangle([x - 170, y - 210, x - 50, y + 210], 24, fill=WHITE)
    d.rounded_rectangle([x + 50, y - 210, x + 170, y + 210], 24, fill=WHITE)

def i_chart(d):
    x, y = CX * S, CY * S
    base = y + 420
    d.line([(x - 620, base), (x + 620, base)], fill=GREY, width=10)
    for k, h in enumerate([120, 200, 330, 520, 800]):
        bx = x - 560 + k * 200
        d.rounded_rectangle([bx, base - h, bx + 130, base - 6], 16, fill=RED if k == 4 else DIM)
    d.line([(x - 520, base - 230), (x - 120, base - 480), (x + 300, base - 900)], fill=WHITE, width=16, joint="curve")
    d.polygon([(x + 330, base - 940), (x + 210, base - 900), (x + 300, base - 810)], fill=WHITE)
    d.ellipse([x + 330, y - 520, x + 690, y - 160], fill=BG, outline=WHITE, width=12)
    ctext(d, (x + 510, y - 500), "?", F("ExtraBold", 270), WHITE)

def person(d, x, y, c):
    d.ellipse([x - 70, y - 170, x + 70, y - 30], fill=c)
    d.pieslice([x - 140, y - 10, x + 140, y + 270], 180, 360, fill=c)

def i_loop(d):
    x, y = CX * S, CY * S
    pts = [(x, y - 400), (x + 460, y + 330), (x - 460, y + 330)]
    for (px, py) in pts:
        person(d, px, py, WHITE)
    # arrows between people
    def arrow(a, b):
        ax, ay = a; bx, by = b
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
        s = (ax + ux * 230, ay + uy * 230 + 40); e = (bx - ux * 230, by - uy * 230 + 40)
        d.line([s, e], fill=RED, width=18)
        nx, ny = -uy, ux
        d.polygon([e, (e[0] - ux * 70 + nx * 45, e[1] - uy * 70 + ny * 45), (e[0] - ux * 70 - nx * 45, e[1] - uy * 70 - ny * 45)], fill=RED)
    arrow(pts[0], pts[1]); arrow(pts[1], pts[2]); arrow(pts[2], pts[0])
    d.rounded_rectangle([x - 110, y + 20, x + 110, y + 300], 18, fill=PANEL, outline=GREY, width=8)
    ctext(d, (x, y + 60), "PDF", F("ExtraBold", 76), GREY)
    for k in range(3):
        d.line([(x - 70, y + 180 + k * 36), (x + 70, y + 180 + k * 36)], fill=DIM, width=10)

def i_funnel(d):
    x, y = CX * S, CY * S - 130
    for k, (dx, dy) in enumerate([(-420, -420), (-200, -450), (30, -410), (260, -455), (440, -405), (-90, -400), (170, -398)]):
        d.ellipse([x + dx - 45, y + dy - 45, x + dx + 45, y + dy + 45], fill=WHITE if k % 2 else GREY)
    d.polygon([(x - 600, y - 340), (x + 600, y - 340), (x + 150, y + 160), (x + 150, y + 430), (x - 150, y + 430), (x - 150, y + 160)], fill=RED)
    ctext(d, (x, y - 300), "SALES FUNNEL", F("ExtraBold", 96), WHITE)
    d.ellipse([x - 120, y + 470, x + 120, y + 710], fill=PANEL, outline=WHITE, width=10)
    ctext(d, (x, y + 495), "$", F("ExtraBold", 160), WHITE)

def i_robot(d):
    x, y = CX * S - 120, CY * S
    d.line([(x, y - 520), (x, y - 380)], fill=WHITE, width=16); d.ellipse([x - 40, y - 590, x + 40, y - 510], fill=RED)
    d.rounded_rectangle([x - 380, y - 380, x + 380, y + 300], 90, fill=PANEL, outline=WHITE, width=12)
    d.ellipse([x - 240, y - 200, x - 80, y - 40], fill=RED); d.ellipse([x + 80, y - 200, x + 240, y - 40], fill=RED)
    d.rounded_rectangle([x - 200, y + 90, x + 200, y + 150], 30, fill=WHITE)
    for k in range(4):
        cx2, cy2 = x + 560, y + 420 - k * 150
        d.ellipse([cx2 - 150, cy2 - 60, cx2 + 150, cy2 + 60], fill=(214, 170, 60), outline=BG, width=10)
        ctext(d, (cx2, cy2 - 52), "$", F("ExtraBold", 84), BG)

def i_tell(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 400, y - 540, x + 400, y + 540], 30, fill=(236, 232, 222))
    ctext(d, (x, y - 470), "THE GUIDE", F("ExtraBold", 110), (30, 30, 34))
    d.line([(x - 320, y - 320), (x + 320, y - 320)], fill=(150, 146, 136), width=8)
    ctext(d, (x, y - 250), "Chapter 1", F("SemiBold", 64), (90, 90, 96))
    ctext(d, (x, y - 120), "HOW TO", F("ExtraBold", 120), RED)
    ctext(d, (x, y + 20), "SELL THIS", F("ExtraBold", 120), RED)
    ctext(d, (x, y + 160), "GUIDE", F("ExtraBold", 120), RED)
    for k in range(3):
        d.line([(x - 320, y + 360 + k * 50), (x + 320 - k * 120, y + 360 + k * 50)], fill=(170, 165, 150), width=12)

def i_ftc(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 760, y - 460, x + 760, y + 460], 50, fill=PANEL, outline=GREY, width=8)
    d.rectangle([x - 680, y - 370, x - 660, y - 290], fill=RED)
    d.text((x - 630, y - 378), "U.S. FEDERAL TRADE COMMISSION", font=F("Bold", 60), fill=RED)
    d.text((x - 680, y - 230), "Operation", font=F("ExtraBold", 150), fill=WHITE)
    d.text((x - 680, y - 60), "AI Comply", font=F("ExtraBold", 150), fill=WHITE)
    d.text((x - 680, y + 170), "Announced September 25, 2024", font=F("SemiBold", 68), fill=GREY)
    d.text((x - 680, y + 280), "5 law enforcement actions", font=F("SemiBold", 68), fill=GREY)

def i_money(d):
    x, y = CX * S, CY * S
    ctext(d, (x, y - 520), "THE FTC ALLEGED", F("Bold", 72), GREY)
    ctext(d, (x, y - 420), "$25", F("ExtraBold", 560), RED)
    ctext(d, (x, y + 190), "MILLION", F("ExtraBold", 230), RED)
    ctext(d, (x, y + 470), "at least, lost by consumers in one case", F("SemiBold", 64), WHITE)
    ctext(d, (x, y + 580), "Source: FTC press release, Sept 25, 2024", F("SemiBold", 48), GREY)

def i_search(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 820, y - 330, x + 820, y - 90], 120, fill=WHITE)
    d.ellipse([x - 740, y - 270, x - 640, y - 170], outline=BG, width=18); d.line([(x - 655, y - 185), (x - 600, y - 130)], fill=BG, width=20)
    d.text((x - 540, y - 268), 'company name + "scam"', font=F("SemiBold", 96), fill=BG)
    for k, t in enumerate(['+ "review"', '+ "complaint"']):
        d.rounded_rectangle([x - 820 + k * 720, y + 10, x - 200 + k * 800, y + 170], 80, fill=PANEL, outline=GREY, width=6)
        d.text((x - 760 + k * 720, y + 40), t, font=F("SemiBold", 80), fill=WHITE)
    ctext(d, (x, y + 300), "Then ask: what would I be selling,", F("SemiBold", 76), GREY)
    ctext(d, (x, y + 400), "and when would I profit?", F("SemiBold", 76), GREY)

def i_clock(d):
    x, y = CX * S, CY * S
    d.ellipse([x - 440, y - 440, x + 440, y + 440], fill=PANEL, outline=WHITE, width=28)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(x + 360 * math.sin(a), y - 360 * math.cos(a)), (x + 400 * math.sin(a), y - 400 * math.cos(a))], fill=GREY, width=14)
    d.line([(x, y), (x, y - 290)], fill=WHITE, width=28); d.line([(x, y), (x + 190, y + 110)], fill=RED, width=28)
    d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=RED)

def i_end(d):
    x, y = CX * S, CY * S
    ctext(d, (x, y - 420), "Follow", F("ExtraBold", 220), WHITE)
    ctext(d, (x, y - 130), "@aiscamalert", F("ExtraBold", 200), RED)
    ctext(d, (x, y + 240), "A new scam defense every day.", F("SemiBold", 84), GREY)


# (caption, highlighted word(s), illustration, seconds)
SCENES = [
    ("You are scrolling. A post says an AI guide made someone $10K a month.", ["$10K"], i_phone, 3.6),
    ("Comment one word and they will send it. Only a few dollars.", ["Comment"], i_comment, 3.2),
    ("Pause. Here is how to read a pitch like this.", ["Pause."], i_pause, 2.8),
    ("Flag 1: big earnings, but no proof.", ["proof."], i_chart, 3.0),
    ("Flag 2: \"Resell it and keep 100%.\" So who is the real customer?", ["customer?"], i_loop, 3.8),
    ("Flag 3: \"Comment a keyword.\" That is a sales funnel, not evidence.", ["funnel,"], i_funnel, 3.6),
    ("Flag 4: AI sold as a shortcut to passive income.", ["shortcut"], i_robot, 3.2),
    ("The tell: the thing being sold is the pitch itself.", ["tell:"], i_tell, 3.2),
    ("In 2024 the FTC announced five actions over deceptive AI claims.", ["FTC"], i_ftc, 3.6),
    ("In one case it alleged people lost at least $25 million.", ["$25", "million."], i_money, 3.6),
    ("Before you pay: search the name with \"scam\" or \"complaint\".", ["search"], i_search, 3.6),
    ("Take your time. Pressure to buy now is a warning sign.", ["time."], i_clock, 3.2),
    ("Save this, and send it to a friend with a side hustle dream.", ["Save"], i_end, 3.4),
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
    d.text((m + 30, 328), "FOR FAMILIES", font=F("Bold", 38), fill=RED)
    y = 520
    for text, col in [("\"Grandpa, I need your help.\"", WHITE), ("It may be a cloned voice.", RED)]:
        f = F("ExtraBold", 104)
        for line in layout(d, text, f, W - 2 * m):
            d.text((m, y), " ".join(line), font=f, fill=col); y += 116
    y += 60
    f = F("SemiBold", 52)
    for line in layout(d, "Hang up. Call another family member to check the story before you send anything.", f, W - 2 * m):
        d.text((m, y), " ".join(line), font=f, fill=WHITE); y += 68
    y += 36
    d.text((m, y), "Source: FTC consumer alert, November 18, 2026", font=F("SemiBold", 32), fill=GREY)
    d.text((m, 1480), "Follow @aiscamalert", font=F("ExtraBold", 60), fill=WHITE)
    d.text((m, 1560), "on Instagram", font=F("SemiBold", 40), fill=GREY)
    img.save(f"{OUT}/whatsapp_status_sat.jpg", quality=92)


def sheet(keys):
    import importlib.util, sys
    spec = importlib.util.spec_from_file_location("render", os.path.join(os.path.dirname(__file__), "render.py"))
    r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
    tw, th, pad, lab = 270, 338, 18, 46
    rows = [("1. Mon Dec 7  |  Reel: How to read an AI money pitch (keyframes)", keys, (190, 338))]
    for i, p in enumerate(r.POSTS):
        fs = [f"{OUT}/{p['slug']}_{k}.jpg" for k in range(1, len(p["slides"]) + 1)]
        rows.append((f"{i + 2}. {r.DAYS[i]}  |  {p['series']}", fs, (tw, th)))
    rows.append(("WhatsApp status card (for Sat Dec 12)", [f"{OUT}/whatsapp_status_sat.jpg"], (190, 338)))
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
