"""Render week one of @aiscamalert as 1080x1350 PNG slides plus a contact sheet."""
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


KIND = {"cover": cover, "points": points, "stat": stat, "sms": sms, "cta": cta}

POSTS = [
    {
        "slug": "1_mon_voice_clone", "series": "Deepfake defense",
        "slides": [
            {"kind": "cover", "head": [("That panicked call from your child", WHITE), ("might not be your child.", RED)],
             "size": 92, "sub": "AI can copy a voice from a short clip posted online."},
            {"kind": "points", "title": "How the scam works", "items": [
                "A scammer finds a short audio clip of someone you love, often from social media.",
                "A voice cloning tool copies the voice.",
                "You get a call: an accident, an arrest, a need for money right now."],
             "note": "Source: FTC consumer guidance on family emergency scams."},
            {"kind": "points", "title": "The warning signs", "items": [
                "It is urgent, and only you can help.",
                "You are told to keep it secret.",
                "They want money sent fast, in a way that is hard to get back."]},
            {"kind": "points", "title": "What to do", "items": [
                "Do not trust the voice. Hang up.",
                "Call the person back on a number you know is theirs.",
                "Can't reach them? Call another family member.",
                "Agree on a family code word tonight."],
             "note": "Steps 1 to 3 follow FTC advice. A code word is a widely recommended extra."},
            {"kind": "cta", "head": [("Send this to your parents.", WHITE), ("Today.", RED)],
             "sub": "Save it. Share it. Follow for a new defense every day."},
        ],
    },
    {
        "slug": "2_tue_stat_fbi", "series": "By the numbers",
        "slides": [
            {"kind": "stat", "big": ["$20.9", "BILLION"], "size": 220,
             "line": "reported lost to internet crime in the US in 2025.",
             "sub": "Up 26% in one year. Over 1 million complaints.",
             "source": "Source: FBI Internet Crime Complaint Center, 2025 annual report (latest full year)"},
        ],
    },
    {
        "slug": "3_wed_spot_the_scam", "series": "Spot the scam",
        "slides": [
            {"kind": "sms", "title": "Real delivery notice, or a scam?", "sender": "Text message  |  +1 (628) 555-0142",
             "message": ["USPS: Your package could not be delivered due to an incomplete address.",
                         "Pay the $1.99 redelivery fee within 12 hours to avoid return:",
                         "http://usps-redeliver-help.example"],
             "ask": "How many red flags can you find?"},
            {"kind": "points", "title": "The 4 red flags", "items": [
                "It came out of the blue. You never asked for tracking texts.",
                "It asks you to pay to get a package redelivered.",
                "A deadline, to make you rush.",
                "A link that is not the real company website."],
             "note": "Illustrative example. Source for the red flags: FTC consumer alerts on package delivery scams."},
            {"kind": "points", "title": "What to do instead", "items": [
                "Do not click the link. Do not reply.",
                "Check the order on the retailer's own site or app.",
                "Report it: forward the text to 7726 (SPAM), then delete it."],
             "note": "If you pay, your card number and address go straight to the scammer."},
            {"kind": "cta", "head": [("How many did you catch?", WHITE), ("Tell us below.", RED)],
             "sub": "New Spot the Scam every week. Follow so you see the next one."},
        ],
    },
    {
        "slug": "4_thu_parents", "series": "For parents",
        "slides": [
            {"kind": "cover", "head": [("5 things to do tonight", WHITE), ("to protect your kids from AI scams.", RED)],
             "size": 92, "sub": "About 10 minutes. No tech skills needed."},
            {"kind": "points", "title": "Lock it down", "items": [
                "Set accounts that show your children's photos to private.",
                "Check photos other people have tagged of your kids."]},
            {"kind": "points", "title": "Know what they use", "items": [
                "Look through the apps on your child's phone. Many now have AI chatbots built in.",
                "Ask what they talk to the chatbot about. Stay curious, not angry."]},
            {"kind": "points", "title": "Make a plan", "items": [
                "Pick a family code word for emergency calls.",
                "Agree on one rule: if a message scares you or asks for money or photos, show a parent first."]},
            {"kind": "cta", "head": [("Which one are you doing first?", WHITE)],
             "sub": "Save this checklist and send it to another parent."},
        ],
    },
    {
        "slug": "5_fri_stat_ai", "series": "By the numbers",
        "slides": [
            {"kind": "stat", "big": ["$893", "MILLION"], "size": 220,
             "line": "in reported losses tied to AI-related complaints in 2025.",
             "sub": "The first year the FBI tracked AI in its crime report: 22,364 complaints.",
             "source": "Source: FBI Internet Crime Complaint Center, 2025 annual report (latest full year)"},
        ],
    },
    {
        "slug": "6_sat_holiday", "series": "Holiday shopping",
        "slides": [
            {"kind": "cover", "head": [("That store in your feed", WHITE), ("may have been built by AI last week.", RED)],
             "size": 96, "sub": "Fake holiday stores are the scam of the 2026 season."},
            {"kind": "stat", "big": ["74%"], "size": 300,
             "line": "of confirmed scam stores used AI-generated images, reviews or text.",
             "sub": "4 in 10 were less than 90 days old. Checked March to October 2026.",
             "source": "Source: Savi Security, 2026 Holiday Shopping Scam Report"},
            {"kind": "points", "title": "Before you pay", "items": [
                "Type the store's address yourself. Do not shop through links in ads, emails or texts.",
                "Search the store name with the word \"scam\" or \"reviews\".",
                "Pay by credit card, not debit, gift card or transfer.",
                "A price far below everyone else is a warning, not a win."],
             "size": 42,
             "note": "Based on FBI holiday shopping guidance. A polished site is no longer proof of a real store."},
            {"kind": "cta", "head": [("Shopping this week?", WHITE), ("Save this first.", RED)],
             "sub": "Share it with the person in your family who loves a bargain."},
        ],
    },
    {
        "slug": "7_sun_scam_alert_1", "series": "Scam alert #1",
        "slides": [
            {"kind": "cover", "head": [("The \"FBI agent\" offering to recover your money", WHITE), ("may be a deepfake.", RED)],
             "size": 88, "sub": "The FBI issued this warning in July 2026."},
            {"kind": "points", "title": "How it works", "items": [
                "Scammers target people who already lost money to a scam.",
                "An AI-generated video of an \"FBI official\" promises to get it back.",
                "You are sent to a copy of the FBI's complaint site that collects your details."],
             "note": "Source: FBI Internet Crime Complaint Center public service announcement, July 20, 2026."},
            {"kind": "points", "title": "Your defense", "items": [
                "The FBI's complaint center does not contact victims through social media or chat apps.",
                "No real agency charges a fee to recover stolen money.",
                "Report only at ic3.gov. Type the address yourself."]},
            {"kind": "cta", "head": [("New scam alert", WHITE), ("every Sunday.", RED)],
             "sub": "Follow @aiscamalert and send this to someone who answers unknown calls."},
        ],
    },
]


# Revision 2: lead with the newest warnings (all published November 2026).
POSTS[1] = {
    "slug": "2_tue_ai_shopping_assistants", "series": "New this week",
    "slides": [
        {"kind": "cover", "head": [("Asked an AI where to buy it?", WHITE), ("It may send you to a fake store.", RED)],
         "size": 96, "sub": "New research, published this week."},
        {"kind": "stat", "big": ["18%"], "size": 300,
         "line": "of AI shopping answers in one study pointed to a fake, infringing or invalid website.",
         "sub": "Scammers can now copy a real store in minutes.",
         "source": "Source: Podqi study, reported by CBS News, November 2026"},
        {"kind": "points", "title": "If you shop with AI", "items": [
            "Treat the AI's link as a suggestion, not a verified store.",
            "Check the web address letter by letter against the brand's real site.",
            "Keep purchase approval switched on. Never let an AI agent pay without your final OK."]},
        {"kind": "cta", "head": [("Know someone who shops with an AI assistant?", WHITE), ("Send them this.", RED)],
         "sub": "Follow for the newest AI scam warnings as they are published."},
    ],
}
POSTS[3] = {
    "slug": "4_thu_posts_fuel_scams", "series": "New research",
    "slides": [
        {"kind": "cover", "head": [("Your public posts", WHITE), ("can now write the scam email for you.", RED)],
         "size": 96, "sub": "University of Texas at Arlington research, November 2026."},
        {"kind": "points", "title": "What researchers showed", "items": [
            "Widely available AI tools can collect details from public social media posts.",
            "They turn those details into highly personalized scam emails, fast and at scale.",
            "The email mentions your real trip, concert or interests, so it feels genuine."],
         "note": "Source: The University of Texas at Arlington, November 2, 2026. The tactic is called context-aware spear phishing."},
        {"kind": "points", "title": "Your defense", "items": [
            "An email that knows your plans is not proof it is real.",
            "Do not click. Go to the company's site or app yourself.",
            "Post about trips and events after they happen, not before.",
            "Review who can see your posts."]},
        {"kind": "cta", "head": [("Personal no longer means genuine.", WHITE), ("Save this.", RED)],
         "sub": "Send it to the friend who posts every boarding pass."},
    ],
}
POSTS[4] = {
    "slug": "5_fri_stat_ai_shopping", "series": "New this month",
    "slides": [
        {"kind": "stat", "big": ["28%"], "size": 320,
         "line": "of shoppers say they were hit by an AI-related shopping scam in the past year.",
         "sub": "Among Gen Z it is 42%.",
         "source": "Source: Malwarebytes consumer survey, November 2026"},
    ],
}
POSTS[5]["series"] = "New this week"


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
            paths.append(path)
        rows.append((p, paths))

    # contact sheet
    tw, th, pad, lab = 270, 338, 18, 46
    cols = max(len(r[1]) for r in rows)
    sheet = Image.new("RGB", (pad + cols * (tw + pad), pad + len(rows) * (th + lab + pad)), (40, 40, 44))
    d = ImageDraw.Draw(sheet)
    days = ["Mon Nov 30", "Tue Dec 1", "Wed Dec 2", "Thu Dec 3", "Fri Dec 4", "Sat Dec 5", "Sun Dec 6"]
    for r, (p, paths) in enumerate(rows):
        y = pad + r * (th + lab + pad)
        d.text((pad, y + 6), f"{r + 1}. {days[r]}  |  {p['series']}", font=F("Bold", 26), fill=WHITE)
        for c, path in enumerate(paths):
            im = Image.open(path).resize((tw, th), Image.LANCZOS)
            sheet.paste(im, (pad + c * (tw + pad), y + lab))
    sheet.save(os.path.join(OUT, "contact_sheet.png"))
    print("slides:", sum(len(r[1]) for r in rows), "sheet:", sheet.size)


if __name__ == "__main__":
    main()
