"""Render every shot to its own mp4 (whips inside the shot files), concat with stream copy, add sound last."""
import os, sys, json, subprocess
import numpy as np
import soundfile as sf
from multiprocessing import Pool
from shots import SHOTS, CAPTIONS, TOTAL, wt
from engine import render_frame, whip, burn_caption, FPS, FW, FH
import sfx

OUT = "build"
os.makedirs(OUT, exist_ok=True)


def caption_at(tg):
    for txt, t0, t1 in CAPTIONS:
        if t0 <= tg < t1:
            return txt.replace(" ", " "), int(round((tg - t0) * FPS)) < 3
    return None, False


def render_shot(i):
    s = SHOTS[i]
    f0, f1 = int(round(s["t0"] * FPS)), int(round(s["t1"] * FPS))
    if i == len(SHOTS) - 1:
        f1 = int(round(TOTAL * FPS))
    nxt = SHOTS[i + 1] if i + 1 < len(SHOTS) else None
    prv = SHOTS[i - 1] if i > 0 else None
    path = f"{OUT}/{s['id']}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)
    n = f1 - f0
    for k in range(n):
        tg = (f0 + k) / FPS
        tl = tg - s["t0"]
        img = render_frame(s, tl, tg)
        # whips: 3 frames out at the tail, 2 frames in at the head (4-6 frames per transition)
        if nxt and k >= n - 3:
            st = (k - (n - 4)) / 3
            img = whip(img, st, "blur" if nxt["set"] != s["set"] else "zoom", 1)
        elif prv and k < 2:
            st = (2 - k) / 3
            img = whip(img, st, "blur" if prv["set"] != s["set"] else "zoom", 1)
        cap, dim = caption_at(tg)
        img = burn_caption(img, cap, dim)
        ff.stdin.write(np.asarray(img.convert("RGB")).tobytes())
    ff.stdin.close()
    ff.wait()
    return s["id"], n


def build_sfx():
    ev = []
    for i, s in enumerate(SHOTS[1:], 1):
        prv = SHOTS[i - 1]
        ev.append((s["t0"], "whoosh" if prv["set"] != s["set"] else "swish", {}))
    T = {s["id"]: s["t0"] for s in SHOTS}
    def at(sid, local):
        return T[sid] + local
    ev += [(at("S01", wt("S01", 5)), "hit", dict(f=90)),                  # sneeze
           (at("S04", 0.1), "sting", dict(base=196)),
           (at("S05", wt("S05", 2)), "pop", dict(f=500)),
           (at("S07", wt("S07", 6)), "splash", {}),
           (at("S07", wt("S07", 6) + 0.3), "chime", dict(base=880)),
           (at("S08", wt("S08", 2)), "hit", dict(f=60)),                  # fist on counter
           (at("S09", 0.15), "pop", dict(f=800)),
           (at("S10", 0.45), "boing", {}),
           (at("S11", wt("S11", 3)), "hit", dict(f=80)),                  # window shoved
           (at("S12", 0.1), "hit", dict(f=110)), (at("S12", 0.45), "hit", dict(f=110)),
           (at("S13", 0.05), "sting", dict(base=147)),
           (at("S14", 0.05), "sting", dict(base=233)),
           (at("S16", wt("S16", 3)), "hit", dict(f=100)),
           (at("S16", wt("S16", 5)), "pop", dict(f=700)),
           (at("S17", wt("S17", 5)), "hit", dict(f=75)),
           (at("S18", 0.25), "sting", dict(base=208)),
           (at("S19", 0.1), "chime", dict(base=784)),
           (at("S20", 0.05), "chime", dict(base=1175)),
           (at("S21", 0.15), "chime", dict(base=1046))]
    for k in range(5):  # finger pops
        ev.append((at("S03", wt("S03", 2) + k * 0.18), "pop", dict(f=520 + k * 90)))
    return ev


def main():
    which = range(len(SHOTS))
    with Pool(4) as p:
        for sid, n in p.imap_unordered(render_shot, which):
            print(sid, n, "frames", flush=True)
    with open(f"{OUT}/list.txt", "w") as f:
        for s in SHOTS:
            f.write(f"file '{s['id']}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/picture.mp4"], check=True)
    # sound last: voice + effects under it
    voice, sr = sf.read("audio/voice.wav")
    ev = build_sfx()
    print("sfx events:", len(ev), "->", round(len(ev) / TOTAL * 10, 1), "per 10s")
    fx = sfx.mix_events(ev, TOTAL, gain=0.16)
    n = max(len(voice), len(fx))
    mix = np.zeros(n)
    mix[:len(voice)] += voice / (np.abs(voice).max() + 1e-9) * 0.9
    mix[:len(fx)] += fx
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    sf.write(f"{OUT}/mix.wav", mix.astype(np.float32), sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/picture.mp4", "-i", f"{OUT}/mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "how_one_man_made_himself_sick_all_winter.mp4"], check=True)
    print("done")


if __name__ == "__main__":
    main()
