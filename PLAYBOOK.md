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

## Weekly mix (7 posts)

- 4 to 5 posts on the newest warnings and findings
- 1 "Spot the scam" (mock message with red flags)
- 1 "Scam alert #N" on Sunday (numbered series)
- Every week or two, 1 "Scam check prompts" carousel: 4 to 6 copy-paste prompts readers can use with any AI assistant to sanity-check a suspicious text, email, store or call script. One prompt per slide, large type, built to be saved. Always include a slide saying the AI's answer is a second opinion, not proof, and that the real check is contacting the company or person through a channel you already trust.
- Evergreen defenses and "For parents" only when tied to a current event

## Format

- 1080 x 1350 JPEG slides, dark background, red and white text, `@aiscamalert` in the footer
- `tools/render.py` is the reference renderer. Edit the `POSTS` list and run it.
- Images go in a folder per ISO week, for example `2026-w50/`, and are referenced from Buffer by their raw GitHub URL.
- Captions: short paragraphs, a `Source:` line, then 5 to 6 hashtags starting with `#aiscamalert`. Write "Scam alert 3", not "#3", in captions.


## Approval

Nothing is scheduled to publish without the owner's approval of that batch. The owner wants to spend no more than 10 minutes a week.

## Review point

After 90 days (around 2027-02-26), report follower growth, saves and shares so the owner can decide whether to continue.

## Backlog (drafted, not yet used)

- Idea, not yet possible: "Comment a keyword and get the checklist by DM" posts. Needs a DM automation tool and owner setup; revisit once there is an audience.

- For parents: 5 things to do tonight
- Scam alert: the fake bank fraud team (FTC 2025 imposter data)
