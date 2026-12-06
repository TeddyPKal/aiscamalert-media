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
    d.rounded_rectangle([M, top, W - M, top + 620], radius=36, fill=PANEL)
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
    block(d, s["ask"], F("ExtraBold", 54), RED, top + 670, center=True)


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

# Week 2026-w50 (Mon Dec 7 to Sun Dec 13). Post 1 is a Reel, built by tools/reel.py.
DAYS = ["Tue Dec 8", "Wed Dec 9", "Thu Dec 10", "Fri Dec 11", "Sat Dec 12", "Sun Dec 13"]
POSTS = [
    {
        "slug": "2_tue_fbi_automated_attacks", "series": "New this week",
        "slides": [
            {"kind": "cover", "head": [("The FBI says attackers now use AI tools to run break-ins", WHITE), ("start to finish.", RED)],
             "size": 88, "sub": "FBI public service announcement, December 5, 2026."},
            {"kind": "points", "title": "What the FBI says", "items": [
                "Since at least October 2026, campaigns have targeted organizations worldwide, including government.",
                "Automated tools carry out the attack, from the first scan through stealing data.",
                "They move fast: quick decisions, and newly found logins used right away."],
             "size": 44,
             "note": "Source: FBI Internet Crime Complaint Center, PSA I-120526-PSA, December 5, 2026. The notice calls these tools \"Super Intelligence\" frameworks."},
            {"kind": "points", "title": "If you run a business", "items": [
                "List everything you own that faces the internet. Switch off what you do not need.",
                "Keep admin logins reachable only from trusted networks.",
                "Do not let an AI tool that reads outside content make payments or change records without a person approving.",
                "Report suspected activity to your FBI field office or ic3.gov."],
             "size": 40, "note": "Summarized from the FBI's recommendations in the same notice."},
            {"kind": "cta", "head": [("Run a small business?", WHITE), ("Send this to whoever looks after your IT.", RED)],
             "sub": "Follow @aiscamalert for the newest warnings as they are published."},
        ],
    },
    {
        "slug": "3_wed_spot_the_scam", "series": "Spot the scam",
        "slides": [
            {"kind": "letter", "title": "Real notice, or a scam?", "sender": "HOME WARRANTY PROCESSING CENTER",
             "stamp": "FINAL NOTICE",
             "message": ["Our records show the home warranty tied to your mortgage is about to expire.",
                         "Immediate response required. Coverage is mandatory for your account.",
                         "Call 1-800-555-0137 within 5 days."],
             "ask": "How many red flags can you find?"},
            {"kind": "points", "title": "The 4 red flags", "items": [
                "It looks like it comes from your mortgage or utility company, but never names it.",
                "\"Final notice\" and \"immediate response required\" are there to rush you.",
                "It says coverage is required. It may not be.",
                "The only way to reply is the phone number on the letter."],
             "size": 42,
             "note": "Illustrative example with a made-up sender. Red flags from the FTC consumer alert of December 3, 2026."},
            {"kind": "points", "title": "What to do instead", "items": [
                "Call your mortgage or utility company on a number you know is real, not the one on the letter.",
                "No such relationship, or no warranty required? Ignore the letter.",
                "Interested anyway? Slow down and get the offer in writing.",
                "Report scams at ReportFraud.ftc.gov."],
             "size": 42, "note": "FTC: a home warranty is really just a service contract."},
            {"kind": "cta", "head": [("How many did you catch?", WHITE), ("Tell us below.", RED)],
             "sub": "New Spot the Scam every week. Follow @aiscamalert so you see the next one."},
        ],
    },
    {
        "slug": "4_thu_scam_check_prompts", "series": "Scam check prompts",
        "slides": [
            {"kind": "cover", "head": [("5 prompts to check a scam", WHITE), ("before it costs you.", RED)],
             "size": 100, "sub": "Copy one, add the suspicious message, and ask any AI assistant. Save this for the holidays."},
            {"kind": "prompt", "title": "1. A text out of the blue",
             "text": "Here is a text I just received. List every sign it could be a scam, and tell me how to check it safely without using any link or number in it: [paste the text]"},
            {"kind": "prompt", "title": "2. A store you have never heard of",
             "text": "I am thinking of buying from this store: [store name and web address]. What should I check before I pay to tell whether it is a real store?"},
            {"kind": "prompt", "title": "3. A money-making offer",
             "text": "Here is a money-making offer I saw: [paste the offer]. Which claims would need proof, and what questions should I ask before paying anything?"},
            {"kind": "prompt", "title": "4. An urgent call for money",
             "text": "Someone called saying [what they said] and asked for money urgently. What are the warning signs, and how do I confirm it through a channel I already trust?"},
            {"kind": "prompt", "title": "5. An email from \"your bank\"",
             "text": "This email says it is from my bank: [paste the email]. What looks off, and what is the safe way to check my account?"},
            {"kind": "points", "title": "Read this before you rely on it", "items": [
                "The AI's answer is a second opinion, not proof.",
                "The real check: contact the company or person through a channel you already trust.",
                "Never paste passwords, card numbers or ID numbers into a chat."],
             "note": "The FTC's advice on unexpected requests: use contact information you know is real."},
            {"kind": "cta", "head": [("Save these 5 prompts.", WHITE), ("You will need one this month.", RED)],
             "sub": "Send this to someone who uses an AI assistant. Follow @aiscamalert."},
        ],
    },
    {
        "slug": "5_fri_charity_scams", "series": "Holiday giving",
        "slides": [
            {"kind": "cover", "head": [("Giving this season?", WHITE), ("Check the charity before you donate.", RED)],
             "size": 96, "sub": "FTC consumer alert, November 30, 2026."},
            {"kind": "points", "title": "How fake charities get you", "items": [
                "A name that sounds almost like a real charity.",
                "A page on a crowdfunding site pretending to be a real charity.",
                "A post a friend shared. A share is not proof it is legitimate."],
             "note": "Source: FTC consumer alert, \"How to avoid charity scams when donating this Giving Tuesday\", November 30, 2026."},
            {"kind": "points", "title": "Before you give", "items": [
                "Search the charity's name with \"complaint\", \"review\", \"rating\" or \"scam\".",
                "Look it up on Give.org or Charity Watch.",
                "Donate using contact details you know are real, not the ones in the request.",
                "Walk away if they only take cash, gift cards, wire transfers or crypto."],
             "size": 42},
            {"kind": "cta", "head": [("Giving this month?", WHITE), ("Save this first.", RED)],
             "sub": "Share it with the most generous person you know. Follow @aiscamalert."},
        ],
    },
    {
        "slug": "6_sat_grandkid_voice_clone", "series": "For families",
        "slides": [
            {"kind": "cover", "head": [("\"Grandpa, I need your help.\"", WHITE), ("It may be a cloned voice.", RED)],
             "size": 96, "sub": "FTC consumer alert, November 18, 2026."},
            {"kind": "points", "title": "How it works", "items": [
                "A caller says they are your grandchild, in trouble, and needs money now, often for bail or car repairs.",
                "They ask you to keep it secret.",
                "Some scammers use digital tools to fake a video or clone a loved one's voice."],
             "size": 44,
             "note": "Source: FTC consumer alert, \"Grandpa, I need your help!\", November 18, 2026."},
            {"kind": "points", "title": "What to do", "items": [
                "Slow down. Hang up, or say you will call back.",
                "Call another family member or friend to check the story.",
                "Never send money to anyone who insists on a wire transfer, crypto, a payment app or a gift card.",
                "Asked to join a video call? A person's image can be faked too."],
             "size": 42},
            {"kind": "cta", "head": [("Call your grandparents this weekend.", WHITE), ("Tell them this.", RED)],
             "sub": "Or send it to the family group chat. Follow @aiscamalert."},
        ],
    },
    {
        "slug": "7_sun_scam_alert_2", "series": "Scam alert #2",
        "slides": [
            {"kind": "cover", "head": [("The overseas investor who loves your startup", WHITE), ("may be after your crypto.", RED)],
             "size": 88, "sub": "The FBI issued this warning on December 1, 2026."},
            {"kind": "points", "title": "How it works", "items": [
                "An unexpected email offers to invest. Talks can run for months, with contracts signed.",
                "You are invited to meet in a European city.",
                "Then they ask for cryptocurrency as \"collateral\", usually at least 10% of the investment, and vanish with it."],
             "size": 44,
             "note": "Source: FBI Internet Crime Complaint Center, PSA I-120126-PSA, December 1, 2026."},
            {"kind": "points", "title": "Your defense", "items": [
                "Verify the investor through third parties. Letterhead and a familiar-looking email prove nothing.",
                "Paying a lump sum up front for interest or escrow is not standard.",
                "Be wary of anyone who will only deal in cryptocurrency.",
                "Report it at ic3.gov. Type the address yourself."],
             "size": 42},
            {"kind": "cta", "head": [("New scam alert", WHITE), ("every Sunday.", RED)],
             "sub": "Follow @aiscamalert and send this to a founder you know."},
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
