"""Voiceover with Kokoro (offline neural TTS). One clip per shot line -> exact shot timing."""
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from shots import SCRIPT
K = "/tmp/claude-0/s/251390858830/scratchpad/kokoro/"
VOICE = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else 1.08
k = Kokoro(K + "kokoro-v1.0.int8.onnx", K + "voices-v1.0.bin")
clips, meta = [], []
for sid, text in SCRIPT:
    say = text.replace("5", "five")
    a, sr = k.create(say, voice=VOICE, speed=SPEED, lang="en-us")
    # trim leading/trailing silence
    e = np.abs(a) > 0.01
    i0, i1 = np.argmax(e), len(a) - np.argmax(e[::-1])
    a = a[max(0, i0 - int(0.02 * sr)): i1 + int(0.03 * sr)]
    clips.append(a); meta.append((sid, text, len(a) / sr))
    print(sid, round(len(a) / sr, 2))
gap = {".": 0.12, ",": 0.05, ":": 0.08}
out, t, timing = [np.zeros(int(0.25 * sr))], 0.25, []
for (sid, text, d), a in zip(meta, clips):
    timing.append(dict(id=sid, text=text, t0=t, t1=t + d))
    out.append(a); t += d
    g = gap.get(text.strip()[-1], 0.04)
    out.append(np.zeros(int(g * sr))); t += g
out.append(np.zeros(int(0.7 * sr))); t += 0.7
sf.write("audio/voice.wav", np.concatenate(out), sr)
json.dump(dict(voice=VOICE, total=t, lines=timing), open("audio/voice_timing.json", "w"), indent=1)
print("total", round(t, 2))
