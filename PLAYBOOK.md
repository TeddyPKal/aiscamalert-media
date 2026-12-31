# @aiscamalert playbook

Rules for producing each weekly batch. The account owner approved these on 2026-11-28.

## Goal

Grow @aiscamalert (Instagram) by helping everyday people stay safe from AI-enabled scams. Monetizing later is welcome, but never at the cost of accuracy.

## Editorial rules

1. **Newest first.** Every post leads with a warning, finding or alert published in the last few weeks (FBI and IC3 announcements, FTC consumer alerts, Treasury and Secret Service advisories, university research, security company research).
2. **Older published statistics are allowed as supporting evidence**, but each one must be tied to something happening now. Never lead with an old number on its own.
3. **Accuracy over reach.** Every figure is checked against its source before it goes on a slide. Name the source and date on the slide and in the caption.
4. **Vendor and research findings:** say "in one study" or "one report found", name the source, and only use a finding that at least two outlets report.
5. **No exaggeration to scare people into sharing.** No invented quotes, no fake testimonials, no real person's photo.
6. **Illustrative scam examples** (mock texts, emails) are labelled as examples and use reserved placeholder details: 555 phone numbers and `.example` web addresses.
7. **Every post ends with a practical defense** the reader can use today.
8. Plain language. No em dashes.

### Legal safety rule (owner's rule, 2026-12-05: "Nothing that can result in a lawsuit")

This overrides growth, trends and every other rule.

- Never call a named or identifiable person, account, creator, company or product a scam, scammer, fraud or criminal. Only repeat such a charge when a government agency, court or major news outlet has made it, attribute it to them, and say "alleged" or "accused" unless there is a final judgment or settlement (for example: "the FTC alleges...").
- Critique patterns, tactics and red flags, not people. When a real post inspired the content, recreate it generically: no usernames, handles, faces, names, logos or screenshots of other people's posts or profiles.
- Mock scam messages use made-up senders and are labelled "illustrative example". Never use a real company's logo or make a mock look like an official document from it.
- Every factual claim needs a named primary source the post links or cites, and figures must match it exactly. If a claim cannot be sourced, cut it.
- Use only original or properly licensed images, video, music and fonts. No clips, stills, art or audio taken from other creators, films, TV or brands, and no imitation of a specific creator's recognizable art style.
- No personal legal, financial or medical advice. General safety steps from official sources (FTC, FBI, banks) are fine.
- When in doubt, leave it out, and flag anything borderline to the owner instead of posting it.

## Video only (owner's direction, 2026-12-28)

This overrides anything below that mentions carousels or slides.

- Every new post is a Reel. 4 a week: Monday, Wednesday, Friday, and the numbered "Scam alert" on Sunday.
- Show, do not write. Something moves in every frame, the scene changes every 3 to 6 seconds, and the picture acts out the sentence being spoken.
- Beyond the word-by-word caption, at most one short label or one large number at a time.
- `tools/motion.py` is the engine (camera moves, public domain Earth map, timed captions, transitions). `tools/reel_badge.py` is the reference Reel: copy it and write new scenes, do not reuse the same ones each week.
- Steps, from a work folder: `pip install cairocffi opencv-python-headless kokoro-onnx soundfile`; `npm pack three-globe us-atlas` and unpack each into `x_<file name>/` (Earth images from NASA, state lines from the U.S. Census); run the voice script (writes `vo.wav` and `vo.json`), then the mix script (writes `mix.wav`), then `python3 reel_badge.py stills` to check frames and `python3 reel_badge.py build` for the MP4.
- Check for dead spots before posting: `ffmpeg -i reel.mp4 -vf freezedetect=n=0.0003:d=0.4 -f null -` should report none.

## Audience: global first (2026-12-28)

This overrides the mix below where they differ.

- Of the 4 weekly Reels, 3 are global and 1 may be country-specific (U.S., Jamaica and the Caribbean, or elsewhere).
- Global test: would someone in Kingston, London, Lagos or Manila have seen this scam themselves? If it only works with a U.S. agency, bank, form or phone number, it is country-specific.
- Open a global Reel on the situation (a message from your child, a code request, a parcel text), never on an agency or country. No dollar signs or country names in the hook.
- The defense must work anywhere: hang up, call back on a number you already have, never share a code, agree a family word. Do not send viewers to a U.S.-only reporting site; say "report it to your local police or cybercrime unit".
- Still name the real source and its country, small on screen and in the caption. Never present one country's figures as worldwide.
- Look beyond U.S. sources: INTERPOL, Europol, the UK NCSC, Australia's Scamwatch, Singapore Police, the Canadian Anti-Fraud Centre, JaCIRT, and the safety pages of global apps such as WhatsApp. Every editorial and legal rule still applies: open the primary source before using it.
- Global topics to research first: the "send me the 6-digit code" WhatsApp takeover; "Hi Mum, this is my new number"; a cloned voice of a family member; fake parcel texts; fake job offers by message; AI faces on romance video calls; fake celebrity investment videos (never name or show the celebrity).
- Check recent posts first and do not repeat a topic. Compare global and country-specific Reels in the weekly numbers.

## Open loop format (2026-12-28)

A storytelling test for 2 of the 4 weekly Reels. The other 2 use the normal format, for comparison.

- How it works: each line answers the last question and raises a new one, so the viewer keeps watching to find out. Aim for 2 or 3 loops in 20 to 30 seconds.
- Shape: strange situation, how it was done, what they wanted, how to stop it.
- **Always close the loop.** The last line is the safety step. Never hold back the defense for a comment, a follow or a part 2.
- **Never pass fiction off as real.** Label a made-up story "illustrative example" on screen and in the caption. Write it as "imagine" or "you", never as something that happened to us or to a real person, because that would be a fake testimonial.
- **No hype about the method or the scam.** No "impossible to scroll past" style claims, and no question the Reel does not answer truthfully. The tactic itself still needs a primary source.
- Use the technique only. No footage, audio, script or look from other creators.
- First one: the cloned voice of a family member (global). "Imagine your mom gets a call from you. You never made it." Then: an AI copy of your voice, made from a video you posted; it wants money now and says tell no one; hang up and call the number you saved.
- In the weekly numbers, compare average watch time and reach of the 2 open loop Reels with the other 2. Review after 4 weeks: keep, change or drop it.

## Viral patterns (2026-12-31)

From a study of the 100 most viewed recent Reels on 10 accounts that already hold our audience. This overrides the Format section below where they differ. Every editorial, legal, global-first and open loop rule above still applies.

- **Hook rule, every Reel.** Line 1 names the viewer by something they use or someone they love, then gives one action: "If you use WhatsApp, check this today", "If your mother answers unknown numbers, send her this". Say the whole situation in one sentence. No country, agency or dollar sign in the hook.
- **Real dates only.** Put "this week", a date or a deadline in line 1 only when the source gives one. Never invent urgency.
- **Checklist loop Reel (test: one a week for 4 weeks from 2027-01-04).** 6 to 8 seconds. One headline of at most 10 words stays on screen the whole time, with motion behind it, and one spoken line. The 3 to 5 steps go in the caption, each taken from the source. It replaces one of the two normal format Reels. Why: in the study, Reels of 5 to 7 seconds with the list in the caption were the most viewed Reel on two accounts, and our own viewers watch for 5 to 10 seconds.
- **Family frame.** At least one Reel a week is about protecting a parent or a child, for example "3 things to check on your parents' phone". The steps come from an official source, such as the safety pages of the phone maker or the app.
- **Bait and reveal.** For a fake voice, message or video: play our own made-up example first, say what it really was by second 10, then give the defense. The example is ours, never someone else's clip, and "illustrative example" is on screen while it plays.
- **Caption close.** End the caption body with "Save this and send it to your family", or a close variant, before the Source line. No "comment a word" offers until the owner says yes, and never hold the defense back for one.
- **Do not copy.** Technique only. No scam baiting, no real victims, no named accounts, and no clips, sounds, scripts or look from other creators. "Wait until you hear" captions were the weakest group in the study: show the payoff in the Reel.
- **Measure.** In the weekly numbers, mark the checklist loop Reel and compare its reach, watch time, saves and sends with the other Reels. Review it with the open loop test.

## Weekly mix (7 posts)

- At least 1 Reel leading the week (from week 50, decided 2026-12-05), with carousels as save-worthy follow-ups
- 4 to 5 posts on the newest warnings and findings
- 1 "Spot the scam" (mock message with red flags)
- 1 "Scam alert #N" on Sunday (numbered series)
- Every week or two, 1 "Scam check prompts" carousel: 4 to 6 copy-paste prompts readers can use with any AI assistant to sanity-check a suspicious text, email, store or call script. One prompt per slide, large type, built to be saved. Always include a slide saying the AI's answer is a second opinion, not proof, and that the real check is contacting the company or person through a channel you already trust.
- Evergreen defenses and "For parents" only when tied to a current event

## Format

- 1080 x 1350 JPEG slides, dark background, red and white text, `@aiscamalert` in the footer
- `tools/render.py` is the reference renderer. Edit the `POSTS` list and run it.
- Images go in a folder per ISO week, for example `2026-w50/`, and are referenced from Buffer by their raw GitHub URL.
- Reels: vertical 1080 x 1920 MP4, 20 to 30 seconds (shortened 2026-12-28, because viewers were leaving after 5 to 10 seconds), H.264, no copyrighted music. Open with a short relatable story, name the tactic, show how it works, give the tell, end with the defense and "Follow @aiscamalert". A new original illustration every 3 to 4 seconds in the house style, bold captions that appear word by word with one key word highlighted, readable with the sound off, and a short headline bar at the top. `tools/reel.py` builds the Reel, a 1080 x 1920 WhatsApp status card and the contact sheet.
- Captions: short paragraphs, a `Source:` line, then at most 5 hashtags (Instagram's limit) starting with `#aiscamalert`. Write "Scam alert 3", not "#3", in captions.


## Publishing (owner's decision, 2026-12-17)

Posts go out automatically once they pass both gates. The owner gets a preview and can reply "stop" at any time; no reply means they go ahead.

1. **Gate 1, automatic checks:** `tools/preflight.py`. Hashtags, alt text, sizes, AI label and disclosure, source line, engagement bait, selling, repeats, one post a day, media loads.
2. **Gate 2, separate reviewer:** a fresh agent that did not write the posts follows `REVIEWER.md` and opens every primary source.
3. A post is scheduled only with PASS from both. Anything else stays a draft. The writer never overrides a HOLD: fix the post and have the reviewer check it again, at most twice, then leave it held.
4. Likes, reach and growth are never a reason to pass a post.

**Always needs the owner's yes first:** anything that sells, involves money or affiliates, names a company or person in a negative light, replies to people, opens a new channel, or is a new type of content.

**Emergency stop:** if Instagram sends a warning or removes a post, the account is restricted, a post shows an error, or someone complains or makes a legal threat, schedule nothing new, move the remaining scheduled posts to draft, and tell the owner.

Avoid "new this week" on slides: posts can move. Use "new this month" or the date.

## Review point

After 90 days (around 2027-02-26), report follower growth, saves and shares so the owner can decide whether to continue.

## Backlog (drafted, not yet used)

- Idea, not yet possible: "Comment a keyword and get the checklist by DM" posts. Needs a DM automation tool and owner setup; revisit once there is an audience.

- For parents: 5 things to do tonight
- Check before investing: AI-made investment promotions (UK FCA figures, late 2026). Hold until the FCA release itself has been read and the figures checked.
- AI customer service impersonation (BBB study, 2026). Hold until the BBB study itself has been read.
- Scam alert: the fake bank fraud team (FTC 2025 imposter data)
