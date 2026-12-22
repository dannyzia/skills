"""Find every reach for the phone in a raw take: his hand or arm going to the phone to start, pause, resume or stop the
recording, and coming back from it. Each one is a cut cue, like silence: no frame of it stays in the reel unless it
carries his words.

Where to look comes from the take itself. A recording app that pauses (Edits) joins the recordings into one file, so
every pause leaves a join: one frame where the whole picture jumps, often with a few ms of digital silence or a hole in
the audio's timestamps. He reaches for the phone before each join and his hand comes back after it, often while he
starts the next line; the take starts just after he taps record and ends just after he taps stop. So this finds the
joins, then measures the picture's movement (mean change per frame, which catches an arm crossing toward the lens, the
frame shaking as he taps and his face leaving its place) around each join and at both ends of the take, against his
own movement while he talks. Before a join or the stop, a reach is a big movement or a slow one: a steady rise in his
silence (his arm lifting, his head rising) that never peaks but lasts until just before the join. Only his silence
counts for the slow kind, so his gestures while he talks never do. A reach runs from the first frame the movement leaves
his still level to the first frame he's still again;
one that ends in a pause runs on to the join, because his hand is on the phone until then.

usage (from a video's edit folder, after voice_map.py; the defaults are cut_take.py's layout):
  python3 <skill>/scripts/reaches.py [--raw ../footage/raw.mov] [--work work] [--out work/reaches.jpg]
Prints the joins and every reach with what his voice does in it, how long he's still after his last word before it (the
only place a hold may come from) and how long he's settled before his next word after it. Writes work/reaches.json and
a sheet with one row of frames per reach (red = inside it, blue bar = his voice) to check by eye: a hand that barely
enters the frame can be missed, so look at the frames either side of every join too. When work/cut.cuts.json exists it
also checks the cut: FAIL for every kept frame of a reach without his voice, and for a clip that opens more than 0.1 s
before his first word. Needs numpy, Pillow and ffmpeg."""
import argparse, json, os, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline_audio  # noqa: E402

FPS = 30
SW = 108                 # the take is measured at this width
LOOK = 3.0               # how far from a join or an end of the take a reach is looked for (s)
SPEECH = 0.25            # a stretch of sound at least this long, with words when the map has them, is his voice
RISE_RUN = 8             # frames in a row over the rise level, in his silence, for a slow reach (0.27 s)
RISE_GAP = 0.6           # and that rise lasts until this close to the join or the end of the take (s)
EDGE = 2                 # frames added on a reach's silent side: the movement starts before the measure shows it
TW = 108                 # a tile in the sheet


def font(size):
    for path in ("/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc", "DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def movement(raw):
    """Mean absolute change from the frame before (grey, 0-255), every frame on the take's 30 fps grid."""
    st = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                             "stream=width,height:stream_tags=rotate:stream_side_data=rotation", "-of", "json", raw]))["streams"][0]
    rot = st.get("tags", {}).get("rotate") or next((x["rotation"] for x in st.get("side_data_list", []) if "rotation" in x), 0)
    w, h = (st["height"], st["width"]) if abs(int(float(rot))) % 180 == 90 else (st["width"], st["height"])   # as ffmpeg turns it
    sh = max(2, round(SW * h / w / 2) * 2)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", raw, "-vf", f"fps={FPS},scale={SW}:{sh}:flags=area,format=gray",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    d, prev, size = [0.0], None, SW * sh
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        f = np.frombuffer(buf, np.uint8).astype(np.int16)
        if prev is not None:
            d.append(float(np.abs(f - prev).mean()))
        prev = f
    p.wait()
    return np.array(d), sh / SW


def find_joins(d, raw):
    """Frames where the whole picture jumps at once: far more change than in the frames either side. Next to a hole in
    the audio's timestamps or a run of digital silence, a smaller jump counts too."""
    x, rate, holes = timeline_audio.load(raw)
    z = np.r_[0, (np.abs(x).max(axis=1) == 0).astype(np.int8), 0]
    on, off = np.flatnonzero(np.diff(z) == 1), np.flatnonzero(np.diff(z) == -1)
    dur = len(x) / rate
    cues = [h[0] for h in holes] + [s / rate for s, e in zip(on, off) if (e - s) / rate >= 0.01 and 0.15 < s / rate < dur - 0.15]
    joins = []
    for k in range(2, len(d) - 2):
        ratio = d[k] / (max(d[k - 1], d[k + 1]) + 0.3)
        cue = any(abs(c - k / FPS) <= 0.1 for c in cues)
        if ((ratio >= 3 and d[k] >= 2.0) or (cue and ratio >= 2 and d[k] >= 1.5)) and not (joins and k - joins[-1] < 6):
            joins.append(k)
    return joins


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", default="../footage/raw.mov")
    ap.add_argument("--work", default="work")
    ap.add_argument("--out", default=None, help="the sheet (default: <work>/reaches.jpg)")
    a = ap.parse_args()
    out = a.out or os.path.join(a.work, "reaches.jpg")
    vm_path = os.path.join(a.work, "voice_map.json")
    if not os.path.exists(vm_path):
        sys.exit(f"no {vm_path}: run voice_map.py first")
    islands = json.load(open(vm_path))["islands"]
    words = any(s.get("text", "").strip() for s in islands)     # transcribed: a stretch with no words isn't his voice
    voice = [(s["start"], s["end"]) for s in islands if s["end"] - s["start"] >= SPEECH and (s.get("text", "").strip() or not words)]
    if not words:
        print(f"note: {vm_path} has no words, so a rustle or tap of {SPEECH} s or more counts as his voice and can hide a reach "
              "next to it: run voice_map.py with words")

    d, aspect = movement(a.raw)
    n = len(d)
    joins = find_joins(d, a.raw)
    m = d.copy()                                   # movement, with each join's jump taken out
    for k in joins:
        m[k] = float(np.median(np.r_[d[k - 2:k], d[k + 1:k + 3]]))
    t = np.arange(n) / FPS
    voiced = np.zeros(n, bool)
    for s, e in voice:
        voiced[(t + 1 / FPS > s) & (t < e)] = True           # any frame that holds some of his voice
    talk = float(np.median(m[voiced])) if voiced.any() else float(np.median(m))
    still = float(np.percentile(m, 10))
    th = np.where(voiced, 1.2 * talk, max(2 * still, 0.6 * talk))   # moving: while he talks, only beyond his talking
    peak = max(1.5 * talk, 3 * still, 3.0)         # a reach peaks over this; 3.0 keeps a very still take's nods out
    rise = max(4 * still, 1.0)                     # or, in his silence before a join, rises over this and stays there
    lift = 2.5 * still                             # in his silence a reach starts where the movement first leaves his still level

    def walk(k, step, limit):
        """From k, the last frame of the movement going in direction step: it ends after 3 frames at or under limit(j)."""
        last, j, below = k, k, 0
        while 0 < j + step < n and below < 3:
            j += step
            if m[j] > limit(j):
                last, below = j, 0
            else:
                below += 1
        return last

    def toward(k_anchor):
        """A reach that ends at k_anchor (a pause, or the stop): its first frame, or None. The first big movement after
        his last word, or the first steady rise in his silence that carries on to within RISE_GAP of the anchor (a slow
        reach that never peaks, like an arm lifting and his head rising), walked back to where it began, inside his
        word if that's where it began."""
        k0 = max(1, round(max(max([e for s, e in voice if e <= k_anchor / FPS + 0.05] + [0.0]) - 0.1, k_anchor / FPS - LOOK) * FPS))
        big = [k for k in range(k0, k_anchor) if m[k] > peak]
        starts = big[:1]
        run = 0
        for k in range(k0, k_anchor):       # silent frames over the rise level, RISE_RUN in a row
            run = run + 1 if m[k] > rise and not voiced[k] else 0
            if run >= RISE_RUN:
                k_end = k
                while k_end + 1 < k_anchor and m[k_end + 1] > rise:
                    k_end += 1
                if k_anchor - k_end <= RISE_GAP * FPS:
                    starts.append(k - run + 1)
                    break
                run = 0
        return walk(min(starts), -1, lambda j: th[j] if voiced[j] else lift) if starts else None

    def back(k_anchor):
        """A reach that starts at k_anchor (a resume, or the start): the first frame after it, or None. The biggest
        movement up to 0.6 s into his first words (his hand often comes back while he starts talking), followed until it
        falls to half its peak or to his still level."""
        first = min([s for s, e in voice if s >= k_anchor / FPS - 0.05] + [n / FPS])
        k1 = min(n, round(min(first + 0.6, k_anchor / FPS + LOOK) * FPS))
        if k1 <= k_anchor + 1:
            return None
        k_pk = k_anchor + 1 + int(np.argmax(m[k_anchor + 1:k1]))
        return walk(k_pk, 1, lambda j: max(th[j], 0.5 * m[k_pk])) + 1 if m[k_pk] > peak else None

    # Each window: "a" its first frame, "b" the first frame after it; "to": it ends in a pause or the stop (a hold
    # before it comes from his still tail), "from": it starts at a resume or the start (the next clip opens after it).
    windows = []
    first = back(0)
    if first:
        windows.append({"what": ["the start: his hand back from tapping record"], "a": 0, "b": first, "from": True})
    for k in joins:
        s, e = toward(k), back(k)
        if s is None and e is None:
            continue
        what = ([f"reach from {s / FPS:.3f}"] if s is not None else []) + [f"join {k / FPS:.3f}"] + \
               ([f"his hand back from the phone to {e / FPS:.3f}"] if e is not None else [])
        windows.append({"what": [", ".join(what)], "a": s if s is not None else k, "b": e if e is not None else k + 1,
                        "to": s is not None, "from": e is not None})
    last = toward(n)
    if last is not None:
        windows.append({"what": ["the end: reaching to stop"], "a": last, "b": n, "to": True})
    for w in windows:
        if w.get("to"):
            a0 = w["a"]
            while w["a"] > max(0, a0 - EDGE) and not voiced[w["a"] - 1]:
                w["a"] -= 1
        if w.get("from"):
            b0 = w["b"]
            while w["b"] < min(n, b0 + EDGE) and not voiced[w["b"]]:
                w["b"] += 1
    windows.sort(key=lambda w: w["a"])
    rows = []
    for w in windows:
        if rows and w["a"] <= rows[-1]["b"]:
            rows[-1]["b"] = max(rows[-1]["b"], w["b"])
            rows[-1]["what"] += w["what"]
            rows[-1]["from"] = w.get("from", False)
        else:
            rows.append(w)

    print(f"his movement while talking {talk:.2f}, still {still:.2f} (mean change per frame, 0-255): a reach peaks over {peak:.2f}")
    print("joins, where the recording paused: " + (" ".join(f"{k / FPS:.3f}" for k in joins) or "none"))
    print("reaches (cut every frame of each that doesn't carry his voice):" if rows else "reaches: none")
    for i, w in enumerate(rows):
        ta, tb = w["a"] / FPS, w["b"] / FPS
        k_pk = w["a"] + int(np.argmax(m[w["a"]:w["b"]]))
        over = [(max(s, ta), min(e, tb)) for s, e in voice if s < tb and e > ta]
        ve = None if any(s < ta < e for s, e in voice) else max([e for s, e in voice if e <= ta] + [0.0])
        vs = None if any(s < tb < e for s, e in voice) else min([s for s, e in voice if s >= tb] + [n / FPS])
        notes = ["HIS VOICE INSIDE " + ", ".join(f"{s:.3f}-{e:.3f}" for s, e in over) + ": keep every word, hide the reach under it"
                 if over else "silent: cut it whole"]
        if w.get("to") and ve:
            notes.append(f"still for {ta - ve:.2f} s after his voice ends at {ve:.3f}: a hold comes from there")
        if w.get("from") and vs is not None and vs < n / FPS:
            notes.append(f"settled {vs - tb:.2f} s before his voice starts at {vs:.3f}")
        w.update({"start": round(ta, 3), "end": round(tb, 3), "peak": round(k_pk / FPS, 3), "peak_x_talking": round(float(m[k_pk] / talk), 1),
                  "voice": [[round(s, 3), round(e, 3)] for s, e in over]})
        print(f"{i + 1:2d}  {ta:7.3f}-{tb:7.3f} s (frames {w['a']}-{w['b'] - 1})  {'; '.join(w['what'])}; peak {w['peak']:.2f} "
              f"(x{w['peak_x_talking']} his talking)\n      " + "; ".join(notes))
    json.dump({"joins": [round(k / FPS, 3) for k in joins], "talk": talk, "still": still, "peak_over": peak,
               "reaches": [{k: v for k, v in w.items() if k not in ("a", "b", "to", "from")} for w in rows]},
              open(os.path.join(a.work, "reaches.json"), "w"), indent=1)

    cut_path = os.path.join(a.work, "cut.cuts.json")
    if os.path.exists(cut_path):
        kept, fails = json.load(open(cut_path))["kept"], 0
        for i, k in enumerate(kept):
            early = kept[i - 1].get("lcut", 0) if i else 0
            f0 = round(k["in"] * FPS) - early                   # the clip's picture on the take, as cut_take.py cuts it
            f1 = round(k["in"] * FPS) + k["frames"] - k.get("lcut", 0)
            lead = k["voice_in"] - round(k["in"] * FPS) / FPS   # an L-cut's early frames carry the word before: not a hold
            if lead > 0.1:
                fails += 1
                print(f"FAIL: clip {i + 1} ('{k['text'][:30]}') opens {lead:.2f} s before his first word: a hold comes from the "
                      "tail of the clip before, never the head of this one")
            for j, w in enumerate(rows):
                g0, g1 = max(f0, w["a"]), min(f1, w["b"])
                if g1 <= g0:
                    continue
                silent = int((~voiced[g0:g1]).sum())
                fails += silent > 0
                print(f"{'FAIL' if silent else 'check'}: clip {i + 1} ('{k['text'][:30]}') keeps frames {g0}-{g1 - 1} "
                      f"({g0 / FPS:.3f}-{g1 / FPS:.3f} s) of reach {j + 1}, {silent} of them without his voice"
                      + ("" if silent else ": hide the reach under his words"))
        print("cut: no frame of a reach without his voice, no clip opening early" if not fails else f"cut: {fails} FAIL")

    if rows:
        f, th_ = font(12), round(TW * aspect)
        sheet_rows = []
        for i, w in enumerate(rows):
            k0, k1 = max(0, w["a"] - 6), min(n - 1, w["b"] + 6)
            ks = sorted(set(np.linspace(k0, k1, min(16, k1 - k0 + 1)).round().astype(int)))
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.raw, "-vf", f"fps={FPS},select='between(n\\,{k0}\\,{k1})',scale={TW}:{th_}",
                                  "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
            arr = np.frombuffer(raw, np.uint8).reshape(-1, th_, TW, 3)
            row = Image.new("RGB", (len(ks) * TW, th_ + 34), (20, 20, 20))
            dr = ImageDraw.Draw(row)
            dr.text((4, 3), f"{i + 1}  {w['start']:.2f}-{w['end']:.2f} s  {'; '.join(w['what'])}", font=f, fill=(255, 230, 120))
            for j, k in enumerate(ks):
                if k - k0 >= len(arr):
                    continue
                im = Image.fromarray(arr[k - k0])
                di = ImageDraw.Draw(im)
                if w["a"] <= k < w["b"]:
                    di.rectangle((0, 0, TW - 1, th_ - 1), outline=(255, 40, 40), width=3)
                if k in joins:
                    di.text((4, th_ - 32), "join", font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
                di.text((4, th_ - 16), f"{k / FPS:.2f}", font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
                row.paste(im, (j * TW, 18))
                if voiced[k]:
                    dr.rectangle((j * TW, th_ + 22, (j + 1) * TW - 2, th_ + 30), fill=(70, 140, 255))
            sheet_rows.append(row)
        sheet = Image.new("RGB", (max(r.width for r in sheet_rows), sum(r.height for r in sheet_rows)), (20, 20, 20))
        y = 0
        for r in sheet_rows:
            sheet.paste(r, (0, y))
            y += r.height
        sheet.save(out, quality=88)
        print(f"-> {out}: red = inside a reach, blue bar = his voice. Each reach should start on the first frame his hand or face "
              "moves toward the phone and end on the first frame he's still again.")


if __name__ == "__main__":
    main()
