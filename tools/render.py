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

# Week 2026-w53 (Mon Dec 28 to Sun Jan 3). Mon was already scheduled; Sat is left open. Post 1 is a Reel, built by tools/reel_passport.py.
DAYS = ["Wed Dec 30", "Thu Dec 31", "Fri Jan 1", "Sun Jan 3"]
G = "Source: Google, \"Our latest fraud and scams advisory\", December 10, 2026."
POSTS = [
    {
        "slug": "2_wed_spot_the_scam", "series": "Spot the scam",
        "slides": [
            {"kind": "sms", "title": "Dream deal, or a scam?", "sender": "Sponsored ad  |  ILLUSTRATIVE EXAMPLE",
             "message": ["Big-brand sneakers. 90% OFF.",
                         "Today only. Just 3 pairs left!",
                         "Shop now:",
                         "http://brand-outlet-deals.example"],
             "ask": "How many red flags can you find?"},
            {"kind": "points", "title": "The 3 red flags", "items": [
                "A brand-name product at an unusually low price. The FTC says that can lead to a knockoff, a poor-quality item, or nothing at all.",
                "A seller you have never bought from. The FTC says scammers impersonate real companies in social media ads.",
                "Our tip: \"today only\" and \"3 left\" are there to rush you. Slow down."],
             "size": 42,
             "note": "Illustrative example with a made-up seller. Red flags 1 and 2 are from the FTC consumer alert of December 21, 2026."},
            {"kind": "points", "title": "What the FTC says to do", "items": [
                "Research the seller. Search its name and the ad's URL with words like \"complaint\" or \"scam\".",
                "Find the item on the company's own website, using a URL you know is real, not the link in the ad.",
                "Keep records: what you ordered, when, and how you paid."],
             "size": 44, "note": "Source: FTC, \"A last-minute reminder about how to avoid holiday shopping scams online\", December 21, 2026."},
            {"kind": "cta", "head": [("How many did you catch?", WHITE), ("Tell us below.", RED)],
             "sub": "New Spot the Scam every week. Follow @aiscamalert so you see the next one."},
        ],
    },
    {
        "slug": "3_thu_ai_romance_messages", "series": "New this month",
        "slides": [
            {"kind": "cover", "head": [("Romance scammers", WHITE), ("now use AI to write the messages.", RED)],
             "size": 96, "sub": "Google fraud and scams advisory, December 10, 2026."},
            {"kind": "points", "title": "What Google found", "items": [
                "In the second half of 2026, scam networks were using advanced AI tools to target far more victims.",
                "Scammers paste a target's details, such as age, job, family and estimated savings, into AI prompts to keep up weeks of personalized messages.",
                "Asked for a video call, they use real-time face-swapping and voice-cloning software to join briefly as a stolen persona."],
             "size": 40, "note": G},
            {"kind": "points", "title": "Your defense", "items": [
                "Google: a brief live video call is no longer proof of identity.",
                "If a romantic interest pushes you to move to an encrypted chat app, share your screen, or transfer funds into an investment, end the conversation.",
                "Our tip: tell a friend or relative about a new online relationship early."],
             "size": 42, "note": "Points 1 and 2 are summarized from the safety tip in the same advisory. Point 3 is ours."},
            {"kind": "cta", "head": [("Know someone", WHITE), ("dating online?", RED)],
             "sub": "Send them this. Follow @aiscamalert for the newest warnings as they are published."},
        ],
    },
    {
        "slug": "4_fri_scam_check_prompts", "series": "Scam check prompts",
        "slides": [
            {"kind": "cover", "head": [("4 prompts to sanity-check", WHITE), ("an ad, a seller, a website or a new online match.", RED)],
             "size": 88, "sub": "Our prompts. The scams they cover are described in December 2026 warnings from the FTC and Google."},
            {"kind": "prompt", "title": "1. An ad with a huge markdown",
             "text": "I saw this ad on social media: [the ad text and the web address]. What are the warning signs that it could be a scam, and how can I find the brand's real website myself?",
             "size": 44},
            {"kind": "prompt", "title": "2. A seller you do not know",
             "text": "I want to buy from a seller I have never used: [the seller's name and web address]. What should I search for to check it, and which records should I keep if I buy?",
             "size": 44},
            {"kind": "prompt", "title": "3. A \"government\" website",
             "text": "I searched for a government service and landed on this site: [the web address]. How can I tell if it is the official site, and how do I find the official one myself?",
             "size": 44},
            {"kind": "prompt", "title": "4. A new online match",
             "text": "Someone I met online is asking me to [move to another app / share my screen / invest money]. Here is what they wrote: [the message]. Which parts are warning signs?",
             "size": 44},
            {"kind": "points", "title": "Our tips: read before you rely on it", "items": [
                "The AI's answer is a second opinion, not proof.",
                "The real check is reaching the company or agency through a channel you already trust.",
                "Never paste passwords, card numbers or ID numbers into a chat."],
             "size": 44, "note": "The prompts and tips are ours. The scams are described in FTC consumer alerts of December 21 and 22, 2026 and Google's advisory of December 10, 2026."},
            {"kind": "cta", "head": [("Save these 4 prompts.", WHITE), ("Use them before you click.", RED)],
             "sub": "Follow @aiscamalert for the newest warnings as they are published."},
        ],
    },
    {
        "slug": "5_sun_scam_alert_5", "series": "Scam alert 5",
        "slides": [
            {"kind": "cover", "head": [("The \"agent\" shows FBI credentials.", WHITE), ("They can be made with AI.", RED)],
             "size": 92, "sub": "FBI Atlanta, December 2026."},
            {"kind": "points", "title": "What FBI Atlanta says", "items": [
                "Scammers use AI to create fake FBI credentials and to spoof official phone numbers.",
                "It often starts with an unsolicited call that claims to be from a bank, then a transfer to a fake agent.",
                "The fake agent may threaten arrest, cite fake warrants, and demand \"bond\" money or a transfer to a \"secure account\"."],
             "size": 42,
             "note": "Source: FBI Atlanta, \"FBI Atlanta Warns Public of FBI Agent Impersonation Scams Using Fake Credentials\", December 2026."},
            {"kind": "points", "title": "In the FBI's words", "items": [
                "\"The FBI will never demand payment, threaten arrest for failure to pay, or instruct anyone to transfer money for safekeeping.\""],
             "size": 56, "note": "Quoted from the same FBI Atlanta release."},
            {"kind": "points", "title": "Your defense", "items": [
                "Never send money, gift cards, cryptocurrency or valuables to someone claiming to be a federal law enforcement officer.",
                "Never use phone numbers or links a suspicious caller gives you. Look up official contact information yourself.",
                "Verify an agent's identity by contacting your local FBI field office directly."],
             "size": 42, "note": "From the Protect Yourself list in the same FBI release. Report at ic3.gov."},
            {"kind": "cta", "head": [("New scam alert", WHITE), ("every Sunday.", RED)],
             "sub": "Follow @aiscamalert and send this to someone who trusts a badge."},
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
