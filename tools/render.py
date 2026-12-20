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

# Week 2026-w52 (Mon Dec 21 to Sun Dec 27). Mon and Tue were already scheduled. Post 1 is a Reel, built by tools/reel.py.
DAYS = ["Thu Dec 24", "Fri Dec 25", "Sat Dec 26", "Sun Dec 27"]
G = "Source: Google, \"Our latest fraud and scams advisory\", December 10, 2026."
POSTS = [
    {
        "slug": "2_thu_spot_the_scam", "series": "Spot the scam",
        "slides": [
            {"kind": "sms", "title": "Dream remote job, or a scam?", "sender": "Unknown sender  |  ILLUSTRATIVE EXAMPLE",
             "message": ["Hi! We saw your profile. Remote data entry, flexible hours, high pay.",
                         "We will mail you a check for your equipment.",
                         "Deposit it, then send part of the money on to our vendor.",
                         "Reply YES to start today."],
             "ask": "How many red flags can you find?"},
            {"kind": "points", "title": "The 3 red flags", "items": [
                "An unexpected text about a job. The FTC says real employers will never contact you that way.",
                "They send you a check to deposit, then tell you to send on part of the money. The FTC: \"That's always a scam.\"",
                "The check is fake. When it bounces, the bank wants the full amount back from you."],
             "size": 42,
             "note": "Illustrative example with a made-up sender. Red flags from the FTC consumer alert of December 14, 2026."},
            {"kind": "points", "title": "What to do instead", "items": [
                "Research the company. Search its name with words like \"complaint\", \"review\" or \"scam\".",
                "Never bank on a \"cleared\" check.",
                "Talk to someone you trust about the opportunity before you accept."],
             "size": 44, "note": "Source: FTC, \"Avoiding work-from-home scams this holiday season\", December 14, 2026."},
            {"kind": "cta", "head": [("How many did you catch?", WHITE), ("Tell us below.", RED)],
             "sub": "New Spot the Scam every week. Follow @aiscamalert so you see the next one."},
        ],
    },
    {
        "slug": "3_fri_scam_check_prompts", "series": "Scam check prompts",
        "slides": [
            {"kind": "cover", "head": [("4 prompts to sanity-check", WHITE), ("a call, pop-up, job offer or check.", RED)],
             "size": 92, "sub": "Our prompts. The scams they cover are described in FTC consumer alerts this month."},
            {"kind": "prompt", "title": "1. A call from \"the government\"",
             "text": "A caller said they are from a government agency and that I must send or move my money. Here is what they said: [what they said]. What are the signs this is a scam, and how do I find the agency's real contact details myself?",
             "size": 44},
            {"kind": "prompt", "title": "2. A pop-up with a number to call",
             "text": "A warning popped up on my computer telling me to call a phone number. It says: [the warning]. Could this be a scam, and what is the safe thing to do without calling that number?",
             "size": 44},
            {"kind": "prompt", "title": "3. A job offer by text",
             "text": "I got this job offer out of the blue: [the message]. Which parts are warning signs, and how can I check the company is real before I reply?",
             "size": 46},
            {"kind": "prompt", "title": "4. A check from a stranger",
             "text": "Someone sent me a check and asked me to deposit it and send part of the money to someone else: [the details]. Explain how fake check scams work and which warning signs to look for.",
             "size": 44},
            {"kind": "points", "title": "Our tips: read before you rely on it", "items": [
                "The AI's answer is a second opinion, not proof.",
                "The real check is contacting the company or agency through a channel you already trust.",
                "Never paste passwords, card numbers or ID numbers into a chat."],
             "size": 44, "note": "The prompts and tips are ours. The scams are described in FTC consumer alerts of December 14 and December 17, 2026 (consumer.ftc.gov)."},
            {"kind": "cta", "head": [("Save these 4 prompts.", WHITE), ("Share them at the family table.", RED)],
             "sub": "Follow @aiscamalert for the newest warnings as they are published."},
        ],
    },
    {
        "slug": "4_sat_tax_season_scams", "series": "New this month",
        "slides": [
            {"kind": "cover", "head": [("Next on the scam calendar:", WHITE), ("fake tax agency messages.", RED)],
             "size": 96, "sub": "Google fraud and scams advisory, December 10, 2026."},
            {"kind": "points", "title": "What Google says", "items": [
                "Seasonal scams run through the holiday shopping season and into the new year.",
                "Scammers pose as tax agencies or payroll providers to steal logins and tax refunds.",
                "They also misuse AI to quickly create convincing copycat online shops."],
             "size": 44, "note": G},
            {"kind": "points", "title": "Your defense", "items": [
                "Go directly to official retailer, carrier and government websites. Skip the links in unexpected texts and urgent emails.",
                "Never send tax documents or Social Security numbers in reply to an unsolicited email or message.",
                "Donating at year end? Verify the organization through trusted charity evaluators first."],
             "size": 42, "note": "Summarized from the safety tip in the same advisory."},
            {"kind": "cta", "head": [("Filing taxes in the new year?", WHITE), ("Save this first.", RED)],
             "sub": "Follow @aiscamalert for the newest warnings as they are published."},
        ],
    },
    {
        "slug": "5_sun_scam_alert_4", "series": "Scam alert 4",
        "slides": [
            {"kind": "cover", "head": [("\"Your bank\" calls.", WHITE), ("Then it transfers you to the \"FBI\".", RED)],
             "size": 96, "sub": "FBI San Diego, December 2, 2026."},
            {"kind": "points", "title": "How it works", "items": [
                "A caller claims to be from your bank or card company and says you are a suspect or person of interest in a larger criminal case.",
                "You are transferred to a fake FBI agent, who may give a badge number and threaten arrest or frozen assets.",
                "They demand fees or a transfer to a \"secure account\", and push you to act fast and tell no one."],
             "size": 42,
             "note": "The FBI says scammers increasingly use new technologies to create realistic video or audio of officials."},
            {"kind": "stat", "big": ["32,424"], "size": 250,
             "line": "victims of government impersonation scams nationwide, with losses of nearly $800 million.",
             "sub": "Figures from the 2025 IC3 Annual Report.",
             "source": "Source: FBI San Diego, \"FBI San Diego Warns of Ongoing FBI Agent Impersonation Scams\", December 2, 2026."},
            {"kind": "points", "title": "Your defense", "items": [
                "FBI San Diego: \"If someone contacts you claiming to be an FBI agent, hang up.\"",
                "Look up the agency's official number yourself and verify.",
                "Never send money to someone claiming to be a federal agent."],
             "size": 44, "note": "Summarized from the tips in the same FBI release. Report at ic3.gov."},
            {"kind": "cta", "head": [("New scam alert", WHITE), ("every Sunday.", RED)],
             "sub": "Follow @aiscamalert and send this to someone who always picks up."},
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
