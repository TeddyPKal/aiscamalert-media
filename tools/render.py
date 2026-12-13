"""Render a week of @aiscamalert as 1080x1350 slides (PNG + JPEG). Edit POSTS and run with OUT=<folder>."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
BG = (10, 10, 12)
PANEL = (24, 24, 28)
RED = (231, 58, 48)
WHITE = (245, 245, 245)
GREY = (150, 150, 155)
GREEN = (52, 199, 89)
BUBBLE = (44, 44, 50)
M = 90  # side margin

INTER = "/usr/share/fonts/opentype/inter/"
def F(weight, size):
    return ImageFont.truetype(f"{INTER}Inter-{weight}.otf", size)

OUT = os.environ.get("OUT", "./out")
os.makedirs(OUT, exist_ok=True)


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(d, text, font, fill, y, maxw=W - 2 * M, x=M, center=False, gap=1.22):
    """Draw wrapped text, return y after the block."""
    lh = int(font.size * gap)
    for line in wrap(d, text, font, maxw):
        lx = x + (maxw - d.textlength(line, font=font)) / 2 if center else x
        d.text((lx, y), line, font=font, fill=fill)
        y += lh
    return y


def frame(series, idx, total):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([M, 96, M + 10, 132], fill=RED)
    d.text((M + 26, 94), series.upper(), font=F("Bold", 32), fill=RED)
    if total > 1:
        t = f"{idx}/{total}"
        f = F("SemiBold", 30)
        d.text((W - M - d.textlength(t, font=f), 96), t, font=f, fill=GREY)
    f = F("Bold", 32)
    d.text((M, H - 118), "@aiscamalert", font=f, fill=WHITE)
    if total > 1 and idx < total:
        t = "Swipe  >"
        f2 = F("SemiBold", 30)
        d.text((W - M - d.textlength(t, font=f2), H - 116), t, font=f2, fill=GREY)
    return img, d


def cover(d, s):
    y = 330
    for text, color in s["head"]:
        y = block(d, text, F("ExtraBold", s.get("size", 104)), color, y, gap=1.08)
    y += 50
    if s.get("sub"):
        block(d, s["sub"], F("SemiBold", 46), GREY, y)


def points(d, s):
    y = 220
    y = block(d, s["title"], F("ExtraBold", 66), RED, y, gap=1.12) + 50
    n = F("ExtraBold", 54)
    body = F("SemiBold", s.get("size", 46))
    for i, p in enumerate(s["items"], 1):
        d.text((M, y - 4), str(i), font=n, fill=RED)
        y = block(d, p, body, WHITE, y, maxw=W - 2 * M - 90, x=M + 90) + 44
    if s.get("note"):
        block(d, s["note"], F("SemiBold", 34), GREY, max(y + 10, 1060))


def stat(d, s):
    y = 300
    f = F("ExtraBold", s.get("size", 230))
    for line in s["big"]:
        w = d.textlength(line, font=f)
        d.text(((W - w) / 2, y), line, font=f, fill=RED)
        y += int(f.size * 1.02)
    y += 60
    y = block(d, s["line"], F("SemiBold", 52), WHITE, y, center=True) + 36
    if s.get("sub"):
        y = block(d, s["sub"], F("SemiBold", 42), GREY, y, center=True)
    block(d, s["source"], F("SemiBold", 28), GREY, 1120, center=True)


def sms(d, s):
    y = 200
    y = block(d, s["title"], F("ExtraBold", 64), WHITE, y, gap=1.12) + 40
    # phone panel
    top = y
    _bf = F("Medium", 40)
    _n = sum(len(wrap(d, para, _bf, W - 2 * M - 220)) + 1 for para in s["message"]) - 1
    ph = max(620, _n * 52 + 56 + 160)
    d.rounded_rectangle([M, top, W - M, top + ph], radius=36, fill=PANEL)
    f = F("SemiBold", 32)
    t = s["sender"]
    d.text(((W - d.textlength(t, font=f)) / 2, top + 30), t, font=f, fill=GREY)
    d.line([(M + 40, top + 86), (W - M - 40, top + 86)], fill=(60, 60, 66), width=2)
    bf = F("Medium", 40)
    bx, bw = M + 40, W - 2 * M - 160
    lines = []
    for para in s["message"]:
        lines += wrap(d, para, bf, bw - 60) + [""]
    lines = lines[:-1]
    lh = 52
    bh = len(lines) * lh + 56
    by = top + 120
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=30, fill=BUBBLE)
    ty = by + 28
    for line in lines:
        color = (110, 170, 255) if line.startswith("http") else WHITE
        d.text((bx + 30, ty), line, font=bf, fill=color)
        ty += lh
    block(d, s["ask"], F("ExtraBold", 54), RED, top + ph + 50, center=True)


def cta(d, s):
    y = 380
    for text, color in s["head"]:
        y = block(d, text, F("ExtraBold", 88), color, y, gap=1.1, center=True)
    y += 60
    block(d, s["sub"], F("SemiBold", 44), GREY, y, center=True)


def prompt(d, s):
    y = 210
    y = block(d, s["title"], F("ExtraBold", 60), RED, y, gap=1.12) + 36
    f = F("SemiBold", s.get("size", 46))
    lines = wrap(d, s["text"], f, W - 2 * M - 100)
    lh = int(f.size * 1.3)
    h = len(lines) * lh + 150
    d.rounded_rectangle([M, y, W - M, y + h], radius=36, fill=PANEL)
    d.text((M + 50, y + 34), "COPY THIS PROMPT", font=F("Bold", 26), fill=GREY)
    ty = y + 100
    for line in lines:
        x = M + 50
        for word in line.split():
            col = GREEN if word.startswith("[") or word.endswith("]") or word.endswith("].") or getattr(prompt, "_in", False) else WHITE
            if word.startswith("["):
                prompt._in = True; col = GREEN
            d.text((x, ty), word, font=f, fill=col)
            if "]" in word:
                prompt._in = False
            x += d.textlength(word + " ", font=f)
        ty += lh
    prompt._in = False
    if s.get("note"):
        block(d, s["note"], F("SemiBold", 34), GREY, max(y + h + 40, 1040))


def letter(d, s):
    y = 200
    y = block(d, s["title"], F("ExtraBold", 64), WHITE, y, gap=1.12) + 40
    top = y
    paper = (236, 232, 222)
    ink = (30, 30, 34)
    d.rounded_rectangle([M, top, W - M, top + 640], radius=14, fill=paper)
    d.text((M + 44, top + 36), s["sender"], font=F("Bold", 28), fill=(90, 90, 96))
    d.line([(M + 44, top + 84), (W - M - 44, top + 84)], fill=(170, 165, 150), width=2)
    ty = top + 112
    d.text((M + 44, ty), s["stamp"], font=F("ExtraBold", 54), fill=(190, 30, 30))
    ty += 92
    bf = F("Medium", 36)
    for para in s["message"]:
        for line in wrap(d, para, bf, W - 2 * M - 88):
            d.text((M + 44, ty), line, font=bf, fill=ink)
            ty += 48
        ty += 20
    lab = "ILLUSTRATIVE EXAMPLE"
    lf = F("Bold", 24)
    d.text((W - M - 44 - d.textlength(lab, font=lf), top + 590), lab, font=lf, fill=(120, 116, 104))
    block(d, s["ask"], F("ExtraBold", 54), RED, top + 690, center=True)


KIND = {"cover": cover, "points": points, "stat": stat, "sms": sms, "cta": cta, "prompt": prompt, "letter": letter}

# Week 2026-w51 (Mon Dec 14 to Sun Dec 20). Post 1 is a Reel, built by tools/reel.py.
DAYS = ["Tue Dec 15", "Wed Dec 16", "Thu Dec 17", "Fri Dec 18", "Sat Dec 19", "Sun Dec 20"]
G = "Source: Google, \"Our latest fraud and scams advisory\", December 10, 2026."
POSTS = [
    {
        "slug": "2_tue_fake_support_numbers", "series": "New this week",
        "slides": [
            {"kind": "cover", "head": [("Searching for a helpline?", WHITE), ("The number you find may be fake.", RED)],
             "size": 96, "sub": "Google fraud and scams advisory, December 10, 2026."},
            {"kind": "points", "title": "What Google found", "items": [
                "When flights are cancelled, bank accounts lock or packages run late, people search for a support number.",
                "Fraud rings plant made-up helpline numbers on hijacked pages of real websites and in public forums.",
                "In one tactic Google disrupted, hidden PDF brochures listed fake airline rebooking and bank fraud desk numbers."],
             "size": 42, "note": G},
            {"kind": "points", "title": "Your defense", "items": [
                "Go straight to the company's official website or app for support.",
                "Be cautious with numbers in forum comments, unfamiliar PDFs or unofficial directories.",
                "Hang up if \"support\" asks you to install remote-access software, buy gift cards or share a verification code."],
             "size": 42, "note": "Google: legitimate representatives will never ask for those over the phone."},
            {"kind": "cta", "head": [("Travelling this month?", WHITE), ("Save this before you need a helpline.", RED)],
             "sub": "Follow @aiscamalert for the newest warnings as they are published."},
        ],
    },
    {
        "slug": "3_wed_spot_the_scam", "series": "Spot the scam",
        "slides": [
            {"kind": "sms", "title": "Real job offer, or a scam?", "sender": "Unknown sender  |  ILLUSTRATIVE EXAMPLE",
             "message": ["Hi! A big-name retailer near you is hiring holiday helpers. Start this week.",
                         "Apply here in 2 minutes:",
                         "http://holiday-jobs-apply.example",
                         "Have your Social Security and bank account number ready."],
             "ask": "How many red flags can you find?"},
            {"kind": "points", "title": "The 3 red flags", "items": [
                "It leans on a company you know, but the link goes to a website that is not that company's.",
                "The application asks for your Social Security or bank account number.",
                "Employers do not usually require that level of information before you get an offer."],
             "size": 42,
             "note": "Illustrative example with a made-up sender. Red flags from the FTC consumer alert of December 10, 2026."},
            {"kind": "points", "title": "What to do instead", "items": [
                "Look closely at the website. Is the address really the employer's?",
                "Not sure? Contact the employer on a phone number or email you know is real, not one from the posting.",
                "Talk to someone you trust before you fill anything in."],
             "size": 42, "note": "Source: FTC, \"Looking for seasonal work? Steer clear of job scams\", December 10, 2026."},
            {"kind": "cta", "head": [("How many did you catch?", WHITE), ("Tell us below.", RED)],
             "sub": "New Spot the Scam every week. Follow @aiscamalert so you see the next one."},
        ],
    },
    {
        "slug": "4_thu_fbi_holiday_scams", "series": "FBI warning",
        "slides": [
            {"kind": "cover", "head": [("The FBI's holiday warning:", WHITE), ("fakes that look legitimate.", RED)],
             "size": 96, "sub": "FBI Philadelphia, December 2, 2026."},
            {"kind": "points", "title": "4 scams the FBI names", "items": [
                "Non-delivery: you pay for something online and never receive it.",
                "Non-payment: you ship what you sold and never get paid.",
                "Gift card fraud: a seller asks you to pay with a pre-paid card.",
                "Charity fraud: criminals seek donations for fraudulent charities."],
             "size": 42,
             "note": "The FBI says scammers are creating fake \"communications, websites, and more that appear legitimate\", and links this to \"super intelligence\" tools."},
            {"kind": "points", "title": "The FBI's tips", "items": [
                "Type web addresses yourself instead of clicking links.",
                "Use a credit card online and check your statements.",
                "Always get tracking numbers for what you buy.",
                "Something seems off? Verify using a phone number or website you trust."],
             "size": 42, "note": "Source: FBI Philadelphia, \"FBI Philadelphia Warns Consumers to be Alert for Holiday Scams\", December 2, 2026."},
            {"kind": "cta", "head": [("Still shopping?", WHITE), ("Save this for the last-minute rush.", RED)],
             "sub": "Report fraud at ic3.gov. Follow @aiscamalert for more."},
        ],
    },
    {
        "slug": "5_fri_one_time_code", "series": "New this week",
        "slides": [
            {"kind": "cover", "head": [("Never share a one-time code.", WHITE), ("It can put your card on a scammer's phone.", RED)],
             "size": 92, "sub": "Google fraud and scams advisory, December 10, 2026."},
            {"kind": "points", "title": "How it works", "items": [
                "Fake postal or toll road websites collect your card details and your bank's verification code.",
                "Scammers use that code to secretly add your card to a digital wallet on their own phone.",
                "An accomplice can then tap a phone in a store and buy things with your card in real time."],
             "size": 42, "note": "Google calls the contactless spending \"Ghost Tapping\". " + G},
            {"kind": "points", "title": "Your defense", "items": [
                "Never share a one-time passcode with anyone.",
                "Never enter one into a link from an unexpected text, email or phone call.",
                "Delivery or toll message? Go to the official website yourself instead of tapping the link."],
             "size": 44, "note": "Summarized from the safety tips in the same advisory."},
            {"kind": "cta", "head": [("A code is a key.", WHITE), ("Save this and keep yours to yourself.", RED)],
             "sub": "Follow @aiscamalert for the newest warnings as they are published."},
        ],
    },
    {
        "slug": "6_sat_kids_device_gift", "series": "For parents",
        "slides": [
            {"kind": "cover", "head": [("Gifting a kid a phone or tablet?", WHITE), ("Add 3 safety steps.", RED)],
             "size": 100, "sub": "FTC consumer alert, December 7, 2026."},
            {"kind": "points", "title": "The FTC's 3 steps", "items": [
                "Use parental controls to manage content, who can contact your child, and online purchases.",
                "Talk about scams and privacy. No replying to messages that ask for personal information.",
                "Teach them to use strong passwords, unique for each account and device."],
             "size": 42, "note": "Source: FTC, \"Gifting a device to a kid this holiday season? Make online safety part of the gift\", December 7, 2026."},
            {"kind": "points", "title": "What to tell them", "items": [
                "Not everyone online is who they say they are.",
                "A message from a company you know, or one promising a free prize, can still be a scam.",
                "See something unexpected? Check with me or another trusted adult first."],
             "size": 44, "note": "Summarized from the same FTC alert. More at ftc.gov/KidsOnline."},
            {"kind": "cta", "head": [("Wrapping a device this week?", WHITE), ("Send this to another parent.", RED)],
             "sub": "Follow @aiscamalert for family scam defenses."},
        ],
    },
    {
        "slug": "7_sun_scam_alert_3", "series": "Scam alert 3",
        "slides": [
            {"kind": "cover", "head": [("The urgent text with a QR code", WHITE), ("may not be from your bank.", RED)],
             "size": 96, "sub": "Google fraud and scams advisory, December 10, 2026."},
            {"kind": "points", "title": "How it works", "items": [
                "Scammers use forged paperwork to create fake company profiles on messaging apps.",
                "They send urgent texts about \"bank credits\" or unpaid toll fees, with a QR code attached.",
                "Hidden software can then record what you type, and fake bank pop-ups can steal your login."],
             "size": 42, "note": G},
            {"kind": "points", "title": "Your defense", "items": [
                "Do not scan a QR code from an unexpected message.",
                "Google: legitimate banks or carriers will never ask you to scan one to \"secure\" your account.",
                "Open your bank's app or type its address yourself.",
                "Google also recommends passkeys, which resist phishing."],
             "size": 42, "note": "Summarized from the safety tip in the same advisory."},
            {"kind": "cta", "head": [("New scam alert", WHITE), ("every Sunday.", RED)],
             "sub": "Follow @aiscamalert and send this to someone who scans first and asks later."},
        ],
    },
]


def main():
    rows = []
    for p in POSTS:
        total = len(p["slides"])
        paths = []
        for i, s in enumerate(p["slides"], 1):
            img, d = frame(p["series"], i, total)
            KIND[s["kind"]](d, s)
            path = f"{OUT}/{p['slug']}_{i}.png"
            img.save(path)
            img.save(path[:-4] + ".jpg", quality=92)
            paths.append(path)
        rows.append((p, paths))
    print("slides:", sum(len(r[1]) for r in rows))


if __name__ == "__main__":
    main()
