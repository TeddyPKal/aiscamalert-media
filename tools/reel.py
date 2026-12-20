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
SLUG = "1_wed_reel_shoebox_call"
HEADLINE = "THE SHOEBOX CALL IS A SCAM"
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

def tag(d, y=None):
    ctext(d, (CX * S, (CY * S + 640) if y is None else y), "ILLUSTRATIVE EXAMPLE", F("SemiBold", 48), GREY)

def box(d, x, y, k=1.0, cash=True):
    # open shoebox with banknotes
    if cash:
        for j, dx in enumerate([-230, -60, 110]):
            d.rounded_rectangle([x + dx * k, y - (330 - j * 40) * k, x + (dx + 250) * k, y - 20 * k], 16, fill=GREEN, outline=BG, width=8)
            ctext(d, (x + (dx + 125) * k, y - (300 - j * 40) * k), "$", F("ExtraBold", int(130 * k)), BG)
    d.polygon([(x - 470 * k, y - 60 * k), (x - 330 * k, y - 230 * k), (x - 250 * k, y - 60 * k)], fill=DIM)
    d.rounded_rectangle([x - 420 * k, y - 60 * k, x + 420 * k, y + 330 * k], 24, fill=PANEL, outline=WHITE, width=12)
    d.rounded_rectangle([x - 470 * k, y - 110 * k, x + 470 * k, y - 20 * k], 20, fill=WHITE)

def i_hook(d):
    x, y = CX * S, CY * S
    bubble(d, [x - 800, y - 660, x + 800, y - 130], WHITE, None, "l")
    ctext(d, (x, y - 630), "\"Put your money", F("ExtraBold", 132), BG)
    ctext(d, (x, y - 480), "in a shoebox and", F("ExtraBold", 132), BG)
    ctext(d, (x, y - 330), "mail it to me.\"", F("ExtraBold", 132), RED)
    box(d, x, y + 250, 0.82)
    tag(d, y + 590)

def i_advisory(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 780, y - 480, x + 780, y + 480], 50, fill=PANEL, outline=GREY, width=8)
    d.rectangle([x - 700, y - 390, x - 680, y - 310], fill=RED)
    d.text((x - 650, y - 398), "FTC CONSUMER ALERT", font=F("Bold", 60), fill=RED)
    d.text((x - 700, y - 270), "Scammers are still", font=F("ExtraBold", 104), fill=WHITE)
    d.text((x - 700, y - 150), "pretending to be Chairman", font=F("ExtraBold", 104), fill=WHITE)
    d.text((x - 700, y - 30), "Andrew Ferguson", font=F("ExtraBold", 104), fill=WHITE)
    d.text((x - 700, y + 150), "Published December 17, 2026", font=F("SemiBold", 68), fill=GREY)
    d.text((x - 700, y + 290), "\"That's a lie.\"", font=F("SemiBold", 84), fill=WHITE)

def i_text(d):
    x, y = CX * S, CY * S
    ctext(d, (x, y - 620), "Unknown number", F("Bold", 64), GREY)
    bubble(d, [x - 760, y - 480, x + 560, y + 120], PANEL, WHITE, "l")
    d.text((x - 690, y - 430), "ALERT: fraudulent", font=F("SemiBold", 100), fill=WHITE)
    d.text((x - 690, y - 300), "charge on your", font=F("SemiBold", 100), fill=WHITE)
    d.text((x - 690, y - 170), "account. Call now:", font=F("SemiBold", 100), fill=WHITE)
    d.text((x - 690, y - 40), "555-0100", font=F("ExtraBold", 100), fill=RED)
    tag(d, y + 420)

def i_popup(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 780, y - 520, x + 780, y + 380], 40, fill=PANEL, outline=WHITE, width=10)
    d.rounded_rectangle([x - 780, y - 520, x + 780, y - 400], 40, fill=DIM)
    for k, c in enumerate([RED, GREY, GREY]):
        d.ellipse([x - 720 + k * 90, y - 490, x - 660 + k * 90, y - 430], fill=c)
    d.polygon([(x, y - 340), (x - 170, y - 60), (x + 170, y - 60)], fill=RED)
    ctext(d, (x, y - 290), "!", F("ExtraBold", 200), WHITE)
    ctext(d, (x, y - 10), "Something is wrong.", F("ExtraBold", 110), WHITE)
    ctext(d, (x, y + 150), "Call 555-0100", F("ExtraBold", 130), RED)
    tag(d, y + 470)

def i_caller(d):
    x, y = CX * S, CY * S
    d.ellipse([x - 480, y - 620, x + 480, y + 340], fill=PANEL, outline=DIM, width=10)
    person(d, x, y - 160, WHITE, 1.9)
    d.rounded_rectangle([x - 640, y + 260, x + 640, y + 520], 50, fill=RED)
    ctext(d, (x, y + 300), "\"FTC CHAIRMAN\"", F("ExtraBold", 140), WHITE)
    d.ellipse([x + 330, y - 640, x + 590, y - 380], fill=WHITE)
    ctext(d, (x + 460, y - 640), "?", F("ExtraBold", 210), RED)

def i_promise(d):
    x, y = CX * S, CY * S
    for k, (t, c) in enumerate([("\"You are in trouble.\"", RED), ("\"I can clear your name.\"", WHITE), ("\"I can secure your money.\"", WHITE)]):
        py = y - 520 + k * 360
        d.rounded_rectangle([x - 820, py, x + 820, py + 270], 70, fill=PANEL, outline=c, width=8)
        ctext(d, (x, py + 78), t, F("ExtraBold", 104), c)
    tag(d, y + 540)

def i_send(d):
    x, y = CX * S, CY * S
    box(d, x - 360, y + 60, 0.72)
    d.line([(x + 60, y + 120), (x + 420, y + 120)], fill=RED, width=36)
    d.polygon([(x + 540, y + 120), (x + 400, y + 20), (x + 400, y + 220)], fill=RED)
    person(d, x + 700, y + 40, DIM, 1.0)
    ctext(d, (x, y - 560), "IF...", F("ExtraBold", 260), WHITE)

def i_lie(d):
    x, y = CX * S, CY * S
    box(d, x, y + 260, 0.8, cash=False)
    d.rounded_rectangle([x - 620, y - 620, x + 620, y - 220], 50, outline=RED, width=40)
    ctext(d, (x, y - 610), "A LIE", F("ExtraBold", 330), RED)
    ctext(d, (x, y + 300), "EMPTY", F("ExtraBold", 150), GREY)

def i_never(d):
    x, y = CX * S, CY * S
    ctext(d, (x, y - 610), "THE FTC WILL NEVER SAY", F("Bold", 76), GREY)
    for k, t in enumerate(["Withdraw your money", "Mail it", "Give it to a courier"]):
        py = y - 470 + k * 335
        d.rounded_rectangle([x - 820, py, x + 820, py + 270], 60, fill=PANEL, outline=GREY, width=6)
        d.ellipse([x - 760, py + 45, x - 580, py + 225], fill=RED)
        d.line([(x - 715, py + 90), (x - 625, py + 180)], fill=WHITE, width=30)
        d.line([(x - 625, py + 90), (x - 715, py + 180)], fill=WHITE, width=30)
        d.text((x - 520, py + 80), t, font=F("ExtraBold", 96), fill=WHITE)

def i_stop(d):
    x, y = CX * S, CY * S
    r = 480
    pts = [(x + r * math.cos(math.pi / 8 + k * math.pi / 4), y + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.polygon(pts, fill=RED)
    r = 430
    pts = [(x + r * math.cos(math.pi / 8 + k * math.pi / 4), y + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.line(pts + [pts[0]], fill=WHITE, width=14)
    ctext(d, (x, y - 260), "HANG", F("ExtraBold", 250), WHITE)
    ctext(d, (x, y + 10), "UP", F("ExtraBold", 250), WHITE)

def i_gov(d):
    x, y = CX * S, CY * S
    d.rounded_rectangle([x - 800, y - 330, x + 800, y + 90], 210, fill=WHITE)
    d.ellipse([x - 720, y - 250, x - 460, y + 10], outline=BG, width=30)
    d.line([(x - 500, y - 30), (x - 420, y + 50)], fill=BG, width=34)
    d.text((x - 360, y - 290), ".gov", font=F("ExtraBold", 330), fill=RED)
    ctext(d, (x, y + 220), "Find the number yourself.", F("ExtraBold", 110), WHITE)
    ctext(d, (x, y + 390), "Not from the caller.", F("SemiBold", 96), GREY)

def i_end(d):
    x, y = CX * S, CY * S
    ctext(d, (x, y - 420), "Follow", F("ExtraBold", 220), WHITE)
    ctext(d, (x, y - 130), "@aiscamalert", F("ExtraBold", 200), RED)
    ctext(d, (x, y + 240), "New scam defenses every week.", F("SemiBold", 84), GREY)


# (caption, highlighted word(s), illustration, seconds)
SCENES = [
    ("A caller says: put your money in a shoebox and mail it.", ["shoebox"], i_hook, 3.4),
    ("A real scam. The FTC warned about it on December 17.", ["FTC"], i_advisory, 3.6),
    ("It starts with a call or text about a fraudulent charge.", ["fraudulent"], i_text, 3.6),
    ("Or a pop-up on your computer with a number to call.", ["pop-up"], i_popup, 3.4),
    ("Either way, you end up on the phone with \"the chairman of the FTC\".", ["chairman"], i_caller, 4.0),
    ("He says you are in trouble. But he can clear your name and secure your money.", ["trouble."], i_promise, 4.2),
    ("If you put it all in a shoebox and send it to him.", ["If"], i_send, 3.4),
    ("The FTC says that is a lie. The scammers will steal your money.", ["lie."], i_lie, 3.8),
    ("The tell: the FTC will never tell you to withdraw money, mail it, or give it to a courier.", ["never"], i_never, 4.6),
    ("A strange call from \"the government\"? Hang up.", ["Hang", "up."], i_stop, 3.2),
    ("Check the official .gov website for contact information.", [".gov"], i_gov, 3.6),
    ("Send this to someone who always picks up. Follow @aiscamalert.", ["Follow"], i_end, 3.6),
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
    d.text((m + 30, 328), "FTC WARNING", font=F("Bold", 38), fill=RED)
    y = 500
    for text, col in [("Asked to mail your money in a shoebox?", WHITE), ("That call is a scam.", RED)]:
        f = F("ExtraBold", 100)
        for line in layout(d, text, f, W - 2 * m):
            d.text((m, y), " ".join(line), font=f, fill=col); y += 112
    y += 60
    f = F("SemiBold", 52)
    for line in layout(d, "A strange call from \"the government\"? Hang up and check the official .gov website for contact information.", f, W - 2 * m):
        d.text((m, y), " ".join(line), font=f, fill=WHITE); y += 68
    y += 36
    d.text((m, y), "Source: FTC consumer alert, December 17, 2026", font=F("SemiBold", 32), fill=GREY)
    d.text((m, 1480), "Follow @aiscamalert", font=F("ExtraBold", 60), fill=WHITE)
    d.text((m, 1560), "on Instagram", font=F("SemiBold", 40), fill=GREY)
    img.save(f"{OUT}/whatsapp_status_wed.jpg", quality=92)


def sheet(keys):
    import importlib.util, sys
    spec = importlib.util.spec_from_file_location("render", os.path.join(os.path.dirname(__file__), "render.py"))
    r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
    tw, th, pad, lab = 270, 338, 18, 46
    rows = [("1. Wed Dec 23  |  Reel: The shoebox call is a scam (keyframes)", keys, (190, 338))]
    for i, p in enumerate(r.POSTS):
        fs = [f"{OUT}/{p['slug']}_{k}.jpg" for k in range(1, len(p["slides"]) + 1)]
        rows.append((f"{i + 2}. {r.DAYS[i]}  |  {p['series']}", fs, (tw, th)))
    rows.append(("WhatsApp status card (for Wed Dec 23)", [f"{OUT}/whatsapp_status_wed.jpg"], (190, 338)))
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
