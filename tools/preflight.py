"""Gate 1 for @aiscamalert: mechanical checks on posts before they may be scheduled.

python3 tools/preflight.py posts.json [--recent recent.json] [--review review.json]

posts.json   list of Buffer post objects (get_post / list_posts nodes), or a list_posts result
recent.json  same shape, posts already sent, used to catch repeats
review.json  Gate 2 verdicts (see REVIEWER.md). With it, a post needs PASS from both gates.

Prints one line per post. Exit code 0 only if every post passes. A post that fails is held; the others may go on."""
import datetime as dt, json, re, sys, urllib.request

TZ = dt.timezone(dt.timedelta(hours=-5))
MAX_TAGS = 5
STOP = set("the a an and or to of in is it for on your you that this with from be are not if as at by they their who do can or its will scam scams scammers alert source december november january new".split())


def load(path):
    d = json.load(open(path))
    if isinstance(d, list) and d and d[0].get("type") == "text":
        d = json.loads(d[0]["text"])
    if isinstance(d, dict):
        d = [e["node"] for e in d["edges"]] if "edges" in d else [d]
    return d


def words(t):
    t = re.split(r"\nSource:", t)[0].lower()
    return {w for w in re.findall(r"[a-z]{4,}", t) if w not in STOP}


def similar(a, b):
    a, b = words(a), words(b)
    return len(a & b) / max(1, min(len(a), len(b)))


def reachable(url):
    # Files uploaded to Buffer are already stored there; Buffer reports their status (list_assets: "ready").
    if url.startswith(("https://buffer-media-uploads.s3.amazonaws.com/", "https://images.buffer.com/")):
        return True
    try:
        req = urllib.request.Request(url, headers={"Range": "bytes=0-1023", "User-Agent": "preflight"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status in (200, 206)
    except Exception:
        return False


def check(p, recent):
    bad, t, m = [], p.get("text") or "", p.get("metadata") or {}
    tags = re.findall(r"#\w+", t)
    if len(t) > 2200: bad.append("caption over 2200 characters")
    if len(tags) > MAX_TAGS: bad.append(f"{len(tags)} hashtags (limit {MAX_TAGS})")
    if "\u2014" in t: bad.append("em dash in caption")
    if not re.search(r"^Source: .{10,}", t, re.M): bad.append("no Source line")
    if re.search(r"\b(like if|tag \d|tag a friend|tag someone|follow for follow|f4f|giveaway|double tap)\b", t, re.I): bad.append("engagement bait")
    if re.search(r"\b(guaranteed to|100% safe|never be scammed)\b", t, re.I): bad.append("absolute promise")
    if re.search(r"(?<!\w)@(?!aiscamalert\b)\w+", t): bad.append("names another account")
    if re.search(r"\b(buy now|discount|promo code|affiliate|link in bio|limited time|\$\d+ guide)\b", t, re.I): bad.append("selling: needs the owner's yes")
    kind, assets = m.get("type"), p.get("assets") or []
    if not assets: bad.append("no media")
    for i, a in enumerate(assets, 1):
        if a["type"] == "video":
            s = (a.get("video") or {}).get("durationMs", 0) / 1000
            if kind != "reel": bad.append("video not set as a Reel")
            if not 5 <= s <= 60: bad.append(f"Reel is {s:.0f}s")
            if m.get("isAiGenerated") is not True: bad.append("AI label is off")
            if "AI-generated voice" not in t: bad.append("caption does not disclose the AI voice")
        else:
            im = a.get("image") or {}
            if not (im.get("altText") or "").strip(): bad.append(f"slide {i} has no alt text")
            if (im.get("width"), im.get("height")) != (1080, 1350): bad.append(f"slide {i} is {im.get('width')}x{im.get('height')}")
        if not reachable(a["source"]): bad.append(f"media {i} does not load")
    if re.search(r"spot the scam", t, re.I) and not re.search(r"illustrative example", t, re.I): bad.append("mock message not marked as illustrative")
    for r in recent:
        if r["id"] != p["id"] and (s := similar(t, r["text"])) >= .6: bad.append(f"close repeat of {r['text'][:45]!r} ({s:.0%})")
    return bad


def main():
    args = sys.argv[1:]
    opt = lambda k: args[args.index(k) + 1] if k in args else None
    posts = load(args[0]); recent = load(opt("--recent")) if opt("--recent") else []
    review = {r["id"]: r for r in json.load(open(opt("--review")))} if opt("--review") else None
    days, held = {}, 0
    for p in posts:
        bad = check(p, recent + posts)
        if p.get("dueAt"):
            d = dt.datetime.fromisoformat(p["dueAt"].replace("Z", "+00:00")).astimezone(TZ).date()
            if d in days: bad.append(f"second post on {d}")
            days[d] = 1
        if review is not None:
            v = review.get(p["id"])
            if not v or v.get("verdict") != "PASS": bad.append("reviewer: " + ("; ".join(v.get("reasons") or ["held"]) if v else "no verdict"))
            elif not v.get("sources_opened"): bad.append("reviewer opened no source")
        held += bool(bad)
        print("HOLD" if bad else "PASS", p["id"], repr(p["text"][:50]), "|", "; ".join(bad) or "ok")
    print(f"{len(posts) - held} pass, {held} held")
    sys.exit(1 if held else 0)


if __name__ == "__main__":
    main()
