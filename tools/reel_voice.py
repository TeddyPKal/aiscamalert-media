"""Voiced version of the week's Reel. Narration is a stock synthetic voice (Kokoro, open source);
no real person's voice is used or cloned. Captions are timed to the speech.
Needs: pip install kokoro-onnx soundfile, and the Kokoro model files in $KOKORO_DIR.
Run: OUT=<folder> KOKORO_DIR=<folder> python3 tools/reel_voice.py"""
import os, subprocess, numpy as np, soundfile as sf
import reel
from kokoro_onnx import Kokoro

KD = os.environ.get("KOKORO_DIR", ".")
VOICE, SPEED, SR = "am_michael", 1.0, 24000
# (caption, highlight, illustration, spoken text). Write AI and FTC without full stops.
SCENES = [
    ("Picture this. Weeks of chatting with someone online.", ["Weeks"], reel.i_chat,
     "Picture this. You've been chatting with someone online for weeks."),
    ("Something feels off, so you ask for a video call.", ["video", "call."], reel.i_ask,
     "Something feels off, so you ask for a video call."),
    ("They call. A face. A voice. One minute.", ["One", "minute."], reel.i_call, "They call. A face. A voice. One minute."),
    ("Feels like proof, right?", ["proof,"], reel.i_proof, "Feels like proof, right?"),
    ("This month Google warned: it is not.", ["Google"], reel.i_advisory, "This month, Google warned that it isn't."),
    ("Scammers now use real-time face swaps and voice cloning on live calls.", ["face", "swaps"], reel.i_swap,
     "Scammers now use real-time face swaps and voice cloning on live calls."),
    ("AI writes the sweet messages, using your age, job and family.", ["AI"], reel.i_robot,
     "AI writes the sweet messages, using your age, job and family."),
    ("The tell is what comes next.", ["tell"], reel.i_tell, "The tell is what comes next."),
    ("A push to an encrypted chat app, to share your screen, or to invest.", ["invest."], reel.i_three,
     "A push to move to an encrypted chat app, to share your screen, or to put money into an investment."),
    ("Pressured like that? Google's advice: end the conversation.", ["end"], reel.i_stop,
     "If you're pressured like that, Google's advice is simple. End the conversation."),
    ("Our tip: tell someone you trust.", ["trust."], reel.i_talk, "Our tip: tell someone you trust."),
    ("Send this to a friend who dates online. Follow @aiscamalert.", ["Follow"], reel.i_end,
     "Send this to a friend who's dating online, and follow AI Scam Alert."),
]


def main():
    out = reel.OUT; fd = os.path.join(out, "_vframes"); os.makedirs(fd, exist_ok=True)
    k = Kokoro(os.path.join(KD, "kokoro-v1.0.onnx"), os.path.join(KD, "voices-v1.0.bin"))
    reel.SCENES = [(c, h, i, 0) for c, h, i, _ in SCENES]  # progress bar length
    audio, lst, n = [], [], 0
    for i, (text, hl, illus, spoken) in enumerate(SCENES):
        a, sr = k.create(spoken, voice=VOICE, speed=SPEED, lang="en-us"); assert sr == SR
        a = np.concatenate([np.zeros(int(.08 * SR), a.dtype), a, np.zeros(int(.22 * SR), a.dtype)])
        if i == len(SCENES) - 1:
            a = np.concatenate([a, np.zeros(int(1.0 * SR), a.dtype)])
        dur = len(a) / SR; audio.append(a)
        b = reel.base(i, illus); words = text.split(); step = (dur - 0.6 - (1.0 if i == len(SCENES) - 1 else 0)) / len(words); used = 0
        for s in range(1, len(words) + 1):
            p = f"{fd}/{n:04d}.png"; reel.caption(b, text, hl, s).save(p); n += 1
            dt = step if s < len(words) else dur - used; lst.append((p, dt)); used += dt
    au = np.concatenate(audio); total = len(au) / SR
    sf.write(f"{fd}/vo.wav", au, SR)
    with open(f"{fd}/list.txt", "w") as f:
        for p, dt in lst:
            f.write(f"file '{os.path.abspath(p)}'\nduration {dt:.3f}\n")
        f.write(f"file '{os.path.abspath(lst[-1][0])}'\n")
    mp4 = f"{out}/{reel.SLUG}_voice.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{fd}/list.txt",
                    "-i", f"{fd}/vo.wav", "-t", f"{total:.2f}", "-vf", "fps=30,format=yuv420p",
                    "-c:v", "libx264", "-profile:v", "high", "-crf", "18", "-af", "loudnorm=I=-16:TP=-1.5",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart", mp4], check=True)
    print("voiced reel:", mp4, f"{total:.1f}s")


if __name__ == "__main__":
    main()


def build_from_audio(wav, line_starts, trim_lead=0.0):
    """Build the Reel over an externally generated narration (for example Gemini TTS in AI Studio).
    line_starts: the second at which each scene's line begins in the WAV (one per SCENES entry).
    Captions for each scene appear word by word across that line's speech."""
    out = reel.OUT; fd = os.path.join(out, "_xframes"); os.makedirs(fd, exist_ok=True)
    au, sr = sf.read(wav)
    if au.ndim > 1:
        au = au.mean(axis=1)
    au = au[int(trim_lead * sr):]
    st = [max(0.0, s - trim_lead) for s in line_starts]
    total = len(au) / sr
    bounds = [0.0] + [max(0.0, s - 0.25) for s in st[1:]] + [total]
    reel.SCENES = [(c, h, i, 0) for c, h, i, _ in SCENES]
    lst, n = [], 0
    for i, (text, hl, illus, _) in enumerate(SCENES):
        a, b = bounds[i], bounds[i + 1]
        speech_end = (st[i + 1] - 0.35) if i + 1 < len(st) else total - 0.4
        b0 = reel.base(i, illus); words = text.split()
        lead = max(0.0, st[i] - a)
        step = max(0.05, (speech_end - st[i]) * 0.9 / len(words))
        used = 0.0
        if lead > 0.02:
            p = f"{fd}/{n:04d}.png"; reel.caption(b0, text, hl, 0).save(p); n += 1; lst.append((p, lead)); used = lead
        for s in range(1, len(words) + 1):
            p = f"{fd}/{n:04d}.png"; reel.caption(b0, text, hl, s).save(p); n += 1
            dt = step if s < len(words) else (b - a) - used
            lst.append((p, dt)); used += dt
    sf.write(f"{fd}/vo.wav", au, sr)
    with open(f"{fd}/list.txt", "w") as f:
        for p, dt in lst:
            f.write(f"file '{os.path.abspath(p)}'\nduration {dt:.3f}\n")
        f.write(f"file '{os.path.abspath(lst[-1][0])}'\n")
    mp4 = f"{out}/{reel.SLUG}_voice2.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{fd}/list.txt",
                    "-i", f"{fd}/vo.wav", "-t", f"{total:.2f}", "-vf", "fps=30,format=yuv420p",
                    "-c:v", "libx264", "-profile:v", "high", "-crf", "18", "-af", "loudnorm=I=-16:TP=-1.5",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart", mp4], check=True)
    print("voiced reel:", mp4, f"{total:.1f}s")
