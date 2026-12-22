#!/usr/bin/env python3
"""Does the song end with the reel, or just stop? And where could it start so that it ends well?

    python3 song_end.py check <song or music stem> --start 36.10 --length 18.2 [--fade 1.0]
    python3 song_end.py fit   <song> --word 17.6 --length 18.07 [--now 36.10] [--top 8]

check lists every new hit (a note, a chord, a drum) the song starts in the reel's last seconds, and fails when one starts
inside the last fade loud enough to hear: faded out in its first instant, it sounds chopped. --start is where the song
starts under the reel, --length the reel's length, --fade how long the last fade runs (a straight ramp to nothing is
worked out here). For a music stem that already has its fade in it, add --faded and leave --start at 0. Never give it the
export: his words count as hits.

fit lists the starts that put a hit of the song on the reel's last word (--word, that word's start) with nothing new after
it before the reel ends, so the hit rings out under his last look. The song's own last chord comes first when it's there.
Each line gives the start, where the last hit lands, how long it rings before the next one, and how loud the song is over
the reel against its own middle (a start in a quiet verse loses the energy). --now marks the starts nearest the current one.

A hit is a jump of 6 dB or more in 5 ms steps, in any of four bands, over the loudest of the 50 ms before it. It is
measured, not heard: listen to the last three seconds of the export before anyone else does. A new start moves every other
beat under the picture too, so check the hits you had placed on changes again.
Needs ffmpeg and numpy.

Why: six of one batch's first eight exports had a kick or a note starting inside the last fade, and each one made a
finished reel sound cut off.
"""
import argparse
import subprocess
import sys

import numpy as np

RATE = 44100
HOP = 220                       # 5 ms
WIN = 1024
BANDS = [(40, 160), (160, 800), (800, 3000), (3000, 12000)]
RISE = 6.0                      # dB over the loudest of the 50 ms before
QUIET = 26.0                    # a hit this far under its band's loud moments doesn't count
APART = 0.06                    # two rises closer than this are one hit
BURIED = 16.0                   # a hit in the fade this far under the last seconds' loudest is gone already


def load(path, start=0.0, length=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0.0, start):.3f}", "-i", path]
    if length:
        cmd += ["-t", f"{length:.3f}"]
    raw = subprocess.run(cmd + ["-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def levels(x):
    """Each band's level in dB, one column every 5 ms, the window ending where the column starts to count."""
    x = np.concatenate([np.zeros(WIN // 2, np.float32), x, np.zeros(WIN, np.float32)])
    n = (len(x) - WIN) // HOP
    w = np.hanning(WIN).astype(np.float32)
    f = np.fft.rfftfreq(WIN, 1 / RATE)
    out = np.empty((len(BANDS), n), np.float32)
    for a in range(0, n, 4000):
        b = min(n, a + 4000)
        idx = np.arange(a, b)[:, None] * HOP + np.arange(WIN)[None]
        p = np.abs(np.fft.rfft(x[idx] * w, axis=1)) ** 2
        for k, (lo, hi) in enumerate(BANDS):
            out[k, a:b] = p[:, (f >= lo) & (f < hi)].sum(axis=1)
    return 10 * np.log10(out + 1e-9)


def hits(db):
    """[(seconds, dB of the jump)] for every hit."""
    top = np.percentile(db, 99, axis=1, keepdims=True)
    n = db.shape[1]
    before = np.full_like(db, -200.0)
    for k in range(3, 13):                      # the loudest from 60 to 15 ms before
        before[:, k:] = np.maximum(before[:, k:], db[:, :n - k])
    now = db.copy()
    now[:, :-1] = np.maximum(now[:, :-1], db[:, 1:])
    jump = np.where(now > top - QUIET, now - before, 0).max(axis=0)
    jump[:12] = 0
    out = []
    for i in np.where(jump >= RISE)[0]:
        t = i * HOP / RATE
        if out and t - out[-1][0] < APART:
            out[-1] = (out[-1][0], max(out[-1][1], float(jump[i])))
        else:
            out.append((t, float(jump[i])))
    return out


def loud(db, a, b):
    seg = db[:, int(max(0, a) * RATE / HOP):int(b * RATE / HOP)]
    return 10 * np.log10((10 ** (seg / 10)).sum(axis=0).mean() + 1e-9)


def check(a):
    pre = min(a.start, 1.0)                     # a run-up, so the first hits have something before them
    db = levels(load(a.file, a.start - pre, a.length + pre))
    fade, tail = a.length - a.fade, max(3.0, a.fade)
    whole = 10 * np.log10((10 ** (db / 10)).sum(axis=0) + 1e-9)
    at = np.arange(len(whole)) * HOP / RATE - pre
    if not a.faded:
        whole = whole + 20 * np.log10(np.clip((a.length - at) / a.fade, 1e-4, 1))
    loudest = whole[(at > a.length - tail) & (at < a.length)].max()
    bad = []
    print(f"the last {tail:.1f} s of {a.length:.2f}, the fade from {fade:.2f}:")
    for t, d in hits(db):
        t -= pre
        if not a.length - tail <= t < a.length - 0.01:
            continue
        under = loudest - whole[(at >= t) & (at < t + 0.06)].max()
        inside = t > fade
        if inside and under < BURIED:
            bad.append(t)
        print(f"  {t:6.2f} s  +{d:4.1f} dB, {under:4.1f} dB under the loudest"
              f"{'' if not inside else '   INSIDE THE FADE' if under < BURIED else '   in the fade, buried'}")
    if bad:
        print(f"FAIL: {len(bad)} new hit{'s' if len(bad) > 1 else ''} heard inside the last fade. Move the song's start "
              f"(fit), or finish the fade by {bad[0] - 0.02:.2f} s.")
        return 1
    print("ok: nothing new is heard starting inside the last fade.")
    return 0


def fit(a):
    db = levels(load(a.file))
    dur = db.shape[1] * HOP / RATE
    t = [h[0] for h in hits(db)]
    middle = np.median([loud(db, s, s + a.length) for s in np.arange(0, max(1, dur - a.length), 5)])
    rows = []
    for i, h in enumerate(t):
        start = h - a.word - 0.05               # the hit just after the last word starts
        if start < 0 or start + a.length > dur + 0.3:
            continue
        nxt = t[i + 1] if i + 1 < len(t) else dur + 9
        if nxt < start + a.length - 0.01:
            continue
        rows.append((start, nxt - h, loud(db, start, start + a.length) - middle, i + 1 == len(t)))
    if not rows:
        print("no start puts a hit on that word with a rest after it: try the word before it, or end the fade before the "
              "next hit (check says when).")
        return 1
    rows.sort(key=lambda r: (not r[3], r[2] < -4, -min(r[1], 2.0)))
    print(f"{len(rows)} starts end on a hit; the best {min(a.top, len(rows))}:")
    for s, ring, d, own in rows[:a.top]:
        near = "   nearest to now" if a.now is not None and abs(s - a.now) == min(abs(r[0] - a.now) for r in rows) else ""
        print(f"  start {s:7.2f} s   the hit at {a.word + 0.05:.2f} rings {min(ring, 9):.2f} s   {d:+.1f} dB"
              f"{'   the song ends itself' if own else ''}{near}")
    if a.now is not None:
        s, ring, d, own = min(rows, key=lambda r: abs(r[0] - a.now))
        print(f"nearest to {a.now:.2f}: start {s:.2f} s, rings {min(ring, 9):.2f} s, {d:+.1f} dB")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="do", required=True)
    c = s.add_parser("check")
    c.add_argument("file")
    c.add_argument("--start", type=float, default=0.0)
    c.add_argument("--length", type=float, required=True)
    c.add_argument("--fade", type=float, default=1.0)
    c.add_argument("--faded", action="store_true", help="the file already has its fade in it")
    f = s.add_parser("fit")
    f.add_argument("file")
    f.add_argument("--word", type=float, required=True)
    f.add_argument("--length", type=float, required=True)
    f.add_argument("--now", type=float, default=None)
    f.add_argument("--top", type=int, default=8)
    a = p.parse_args()
    sys.exit(check(a) if a.do == "check" else fit(a))


if __name__ == "__main__":
    main()
