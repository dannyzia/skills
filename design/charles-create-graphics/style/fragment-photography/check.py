#!/usr/bin/env python3
"""Fragmented photography: measures a rendered piece the way the set was measured, as a blind critic sees it, and
prints a PROBLEM line for every number outside the set's range. Run it before saving and fix every PROBLEM.

    node <kit>/print.mjs render <dir> --layers
    python3 -I check.py <dir>

It reads <dir>/out/piece.png, the title's and the small type's masks from <dir>/out/layers/ (render --layers writes
them from the template's data-layer="title" and data-layer="small"), and <dir>/pic/fragments.json (frag.py cut's
record). The piece is first stored the way the blind set stores it beside the originals, which are X's JPEG copies
1080 px wide: shrunk to 1080 wide and saved once as JPEG at quality 80, then measured.

    python3 -I check.py --original <refs>/*.png --boxes <boxes.json> [--table]

measures originals as they are (no file history added), with their type's boxes read off them: how the ranges below
were set. Every original passes.

What it measures (the set's four at 1080 px wide):
  grade      darkest 1%, median and lightest 5% lightness, mean chroma, the lights' chroma, pure white and black
  flat       plain sky or ground with nothing on it (8 px blocks at 512 px, as the study counted it)
  grain      the noise on the flat sky: the set's generated files carry a fine one (0.36 to 0.48)
  title      cap height, line pitch, left margin and reach into the sheet, its ink (flat black or white), and the
             edge rise of its letters, from the title's mask
  small      the smallest cap, the title-to-smallest ratio, the small type's edge rise and tracking
  fragments  from frag.py's record: the pieces past the outline, their reach, the largest and typical piece, where the
             cloud sits, and how close any piece comes to the type (the set keeps 2.2 to 3.5% W clear, and nothing in
             the picture touches a letter)
  surface, straight edges, panes, rims, words
             the picture's fine detail against its mid detail and the subject's
             colour (a crisp, neutral photograph reads as real, the set's as generated and graded); the longest
             straight edge (a seam that rules the subject like a grid); the smallest and largest pieces past the
             outline (specks to blocks); the panes against the sky (darker, sky from higher up); the light rims; the
             subtitle's longest line against the title and its words a line; the sky behind white or black type.
             Measured on the set (the subtitle 0.32 to 0.44 of the title, one or two words a line; the sky behind
             white type L 0.40 to 0.71, behind black 0.70 to 0.73)
  grade, register, slivers, wobble
             the darkest 5% and the spread of lightness (a pale, low-contrast
             picture read "flat, even and ungraded"); from the record, the share of the pieces over the subject that
             hold a shifted, enlarged or swapped crop, and the longest line their sides make together ("the same
             grid with nothing moved"); the tone along the slivers ("flat white bars of even tone"); how far the
             pieces' edges wander off a straight line ("razor-sharp"). Measured on the set
  sky, ground, seams, panes
             the sky's hue at its top and its chroma at the horizon against
             the top's ("a cool slate sky washes to grey": the set's 228 to 245, and 0.44 to 0.72 under white type),
             the ground's hue ("straw grass": the set's 98 to 122), the ground behind small type on it ("the white
             footer disappears into that grass": white needs L 0.55 or darker, black lighter); from the record, the
             share of the seams inside the subject along its own lines ("cuts [that] trace the building's own window
             rows and floor lines") and the empty panes' size and hairline ("a large blank sky-blue box"). Measured on
             the set
"""
import argparse
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))      # frag.py beside it: the sky's fit and the seams
import frag  # noqa: E402

LUMA = np.array([0.299, 0.587, 0.114])

# The set's ranges at 1080 px wide (--original --table on the four, and the study's tags), widened by about a tenth
# of their span. name: (low, high, what it is, what to do)
LIMITS = {
    'L_p1': (0.08, 0.28, 'darkest 1% (OKLab L)', 'the set: 0.11 to 0.25. The subject\'s shade reaches a deep dark: ask '
             'the pictures page\'s hard sun and deep shade, and never lift the darks (frag.py fit --lift 0)'),
    'L_p50': (0.53, 0.75, 'median lightness', 'the set: 0.57 to 0.71. A sky too deep or too pale: the pictures page\'s sky, '
              'or fit --chroma'),
    'L_p95': (0.77, 0.865, 'lightest 5% (L)', 'the set: 0.81 to 0.84: the lights stop short of white, the sky\'s pale foot. '
              'frag.py fit --knee 0.84 (its default) eases them; round 1\'s lone oak at 0.88 placed last'),
    'C_mean': (0.035, 0.095, 'mean chroma', 'the set: 0.045 to 0.085: muted daylight. A generated deep blue sky runs '
               'over: frag.py fit --chroma 0.6 to 0.8'),
    'C_light': (0.0, 0.045, 'chroma of the lightest 5%', 'the set: 0.015 to 0.034: near-neutral lights (fit --chroma)'),
    'white': (0.0, 0.025, 'pure white share (L > 0.97 at 512 px)', 'the set: under 1.4%: no blown sky or white ground'),
    'black': (0.0, 0.01, 'pure black share (L < 0.08 at 512 px)', 'the set: under 0.3%: darks stop short of black'),
    'flat': (0.18, 0.68, 'plain sky or ground with nothing on it', 'the set: 21 to 62% (median 42): the subject alone in '
             'a big plain sky. Under it the subject is too big or the fringe too wide; over it, too small'),
    'grain': (0.33, 0.8, 'noise on the flat sky at 1080', 'the set: 0.36 to 0.48, a generated file\'s own fine noise '
              '(frag.py fit --noise 1.3, its default; a take with none measures 0.24 and round 1\'s critics read it as '
              '"a clean digital gradient sky"). Never print-grain or film grain (the kit\'s read 1.49)'),
    'title_cap': (5.0, 8.2, 'the title\'s cap height, % of W', 'the set: 5.3 to 7.9% W (--cap on .title)'),
    'title_pitch': (1.05, 1.35, 'the title\'s line pitch, in caps', 'the set: 1.11 to 1.28 (--pitch on .title)'),
    'title_left': (3.5, 5.4, 'the title\'s left edge, % of W', 'the set: 3.9 to 5.0% W from the left edge'),
    'title_reach': (0.0, 37.0, 'the title\'s right edge, % of W', 'the set: lines 19 to 32% W wide, inside the left third '
                    '(to 36% W at most): a smaller --cap, or a shorter word'),
    'title_edge': (1.35, 2.3, 'the title\'s edge rise, px at 1080', 'the set\'s letters were drawn by an image model and '
                   'came through a JPEG: display letters rise in 1.50 to 2.05 px. The template\'s .title softens them'),
    'small_cap': (0.5, 1.1, 'the smallest cap, % of W', 'the set: 0.56 to 0.83% W for the lists, 0.74 to 1.02 for the '
                  'subtitle (--cap on .small and .sub)'),
    'ratio': (6.5, 12.5, 'title cap over the smallest cap', 'the set: 7.1 to 11.9'),
    'small_edge': (0.7, 1.7, 'the small type\'s edge rise, px at 1080', 'the set: 0.81 to 1.51 px'),
    'fringe': (24, 35, 'pieces wholly past the subject\'s outline', 'frag.py cut --fringe'),
    'reach_side': (0.05, 0.14, 'the fringe\'s reach to the left or right, share of W (the larger side)',
                   'frag.py cut --reach'),
    'reach_up': (0.0, 0.065, 'the fringe\'s reach above the subject, share of W', 'frag.py cut --reach (third value)'),
    'largest': (0.05, 0.17, 'the largest piece\'s long side, share of W', 'frag.py cut --core'),
    'cloud_x': (0.46, 0.58, 'the centre of the cloud of pieces, share of W', 'the set: 0.49 to 0.55, at or a little '
                'right of centre, the left third free for the title: frag.py fit --at'),
    'clear': (2.0, 99.0, 'the nearest piece to any type, % of W', 'the set: 2.2 to 3.5% W: move the type, or give its '
              'box to frag.py cut --keep'),
    'fine': (0.50, 0.78, 'the picture\'s fine detail against its mid detail (the busiest quarter right of the type)',
             'the set: 0.53 to 0.74, generated pictures at about 1K; crisper reads as a sharp real photograph. frag.py '
             'fit --soft 0.45 or a little more'),
    'C_subject': (0.07, 0.23, 'the subject\'s chroma p95 (the busiest quarter right of the type)', 'the set: 0.082 to '
                  '0.208: the subject keeps its own colour while the sky is muted. frag.py fit --chroma mutes the sky '
                  'only; raise --subject-chroma'),
    'straight': (0.0, 150.0, 'the longest straight edge in the picture, px at 1080', 'the set: 95 to 140 px; a longer '
                 'seam rules the subject like a grid. Re-cut with another --seed'),
    'fringe_small': (0.0, 0.012, 'the smallest piece past the outline, its long side, share of W', 'the set\'s specks: '
                     '0.003 to 0.009 W (frag.py cut)'),
    'fringe_large': (0.07, 0.165, 'the largest piece past the outline, its long side, share of W', 'the set: 0.087 to '
                     '0.138 W (frag.py cut)'),
    'pane_dL': (-45.0, -5.0, 'the panes against the sky beside them, grey levels at 1080 (median)', 'the set: 13 to 32 '
                'levels darker, sky from higher up, never lighter (frag.py cut)'),
    'rim_share': (0.02, 0.5, 'the share of the isolated pieces\' sides that catch light', 'the set: 2 to 47%, a 1 px '
                  'line a shade lighter than the sky (frag.py cut --rims)'),
    'sub_ratio': (0.29, 0.47, 'the subtitle\'s longest line against the title\'s widest', 'the set: 0.32 to 0.44: one '
                  'or two words a line, a short phrase broken after every word or two (fragment-photography.md, step 4)'),
    'L_p5': (0.19, 0.42, 'darkest 5% (OKLab L)', 'the set: 0.21 to 0.40: a real mass of shade in the subject and the '
             'ground. A pale, low-contrast picture reads ungraded: frag.py fit --depth 0.06 to 0.14'),
    'spread': (0.42, 0.63, 'lightness spread, lightest 5% less darkest 5%', 'the set: 0.43 to 0.61 (a spread of 0.38 read '
               '"flat, even and ungraded"): frag.py fit --depth'),
    'moved': (0.6, 1.0, 'share of the pieces over the subject holding a shifted, enlarged or swapped crop',
              'the set\'s outlines jog at nearly every seam (19 of 25 in register read "nothing moved"): '
              'frag.py cut --slides, --scales, --swaps'),
    'lattice': (0.0, 0.38, 'the longest line the pieces\' sides make together, share of W', 'columns of '
                '0.41 W and 0.49 W read as a grid; frag.py\'s tiling gives 0.28 to 0.36. Cut again with '
                'another --seed'),
    'sliver_tone': (1.2, 5.5, 'the grey along the light slivers on the sky (std, median), levels at 1080', 'the set: '
                    '1.5 to 4.6, slices of the picture; a std of 0.3 read as "flat white bars", 6 and 7.4 as "glitches". frag.py cut makes them '
                    'from the subject: cut again'),
    'on_lines': (0.0, 0.15, 'share of the seams inside the subject that lie along its own lines (eaves, sills, floors)',
                 '0.27 (a random tiling\'s 0.21 to 0.35) read "cuts [that] trace the building\'s own window '
                 'rows and floor lines"; frag.py cut places seams off them (0.04 to 0.19). Cut again with another --seed'),
    'pane_large': (0.0, 0.07, 'the longest empty pane, share of W', 'the set\'s on the sky: 0.069 W at most (01\'s 74 x 38 '
                   'px); 0.098 W read as "a large blank sky-blue box". Cut again'),
    'pane_bare': (0, 0, 'empty panes 0.04 W or longer with no light hairline', 'the set\'s big panes are framed by a '
                  'hairline (02) or hold something (01): frag.py cut frames them. Cut again'),
    'wobble': (0.06, 2.0, 'how far the isolated pieces\' edges wander off a straight line, px at 1080 (median)',
               'the set: 0.10 to 0.35 (a generated picture\'s edges); 0.035 read "razor-sharp": frag.py cut '
               '--wobble 0.3'),
}


def oklab(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = 0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2]
    m = 0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2]
    s = 0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def box_blur(g, k):
    r = k // 2
    h, w = g.shape
    p = np.pad(g, ((r + 1, r), (r + 1, r)), mode='edge')
    c = p.cumsum(0).cumsum(1)
    return (c[k:k + h, k:k + w] - c[0:h, k:k + w] - c[k:k + h, 0:w] + c[0:h, 0:w]) / (k * k)


def flat_share(rgb):
    im = Image.fromarray(rgb.astype(np.uint8))
    s = 512 / max(im.size)
    small = np.asarray(im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS), float)
    L = oklab(small)[..., 0]
    h8, w8 = L.shape[0] // 8 * 8, L.shape[1] // 8 * 8
    b = L[:h8, :w8].reshape(h8 // 8, 8, w8 // 8, 8).std(axis=(1, 3))
    return float((b < 0.01).mean())


def sky_grain(g):
    """probe's noise on the still 32 px blocks (the sky): std of the image minus its 3 px box blur."""
    B = 32
    H, W = g.shape
    s9 = box_blur(g, 9)
    still = []
    for y in range(0, H - B, B):
        for x in range(0, W - B, B):
            if s9[y:y + B, x:x + B].std() < 2.0:
                still.append((y, x))
    if not still:
        return None
    d = g - box_blur(g, 3)
    v = np.concatenate([d[y + 2:y + B - 2, x + 2:x + B - 2].ravel() for y, x in still])
    return float(v.std())


def edge_rises(g, min_step=40.0, reach=6):
    rises = []
    for arr in (g, g.T):
        d = np.abs(np.diff(arr, axis=1))
        for r in range(arr.shape[0]):
            j = int(np.argmax(d[r]))
            if j - reach + 1 < 0 or j + reach + 1 > arr.shape[1]:
                continue
            p = arr[r, j - reach + 1:j + reach + 1]
            if p[-1] < p[0]:
                p = p[::-1]
            lo, hi = p[:2].mean(), p[-2:].mean()
            if hi - lo < min_step:
                continue
            t10, t90 = lo + 0.1 * (hi - lo), lo + 0.9 * (hi - lo)
            k = reach - 1
            while k > 0 and p[k] > t10:
                k -= 1
            x10 = k + ((t10 - p[k]) / (p[k + 1] - p[k]) if p[k + 1] != p[k] else 0)
            k = reach
            while k < len(p) - 1 and p[k] < t90:
                k += 1
            x90 = k - 1 + ((t90 - p[k - 1]) / (p[k] - p[k - 1]) if p[k] != p[k - 1] else 1)
            rises.append(x90 - x10)
    return float(np.median(rises)) if len(rises) >= 8 else None


def surface(rgb):
    """Fine detail against mid detail, and the chroma p95, on the busiest quarter right of the type's third."""
    g = rgb @ LUMA
    b3, b9 = box_blur(g, 3), box_blur(g, 9)
    fine, mid = g - b3, b3 - b9
    loc = box_blur(np.abs(mid), 15)
    busy = loc > np.percentile(loc, 75)
    busy[:, :int(0.36 * g.shape[1])] = False
    lab = oklab(rgb)
    C = np.hypot(lab[..., 1], lab[..., 2])[busy]
    return float(np.std(fine[busy]) / max(1e-6, np.std(mid[busy]))), float(np.percentile(C, 95))


def straight(rgb):
    """The longest straight vertical edge right of the type's third: a step of 20 grey levels on one column, its rows
    run together across gaps of up to 2."""
    g = rgb @ LUMA
    H, W = g.shape
    x0 = int(0.36 * W)
    e = np.abs(g[:, x0 + 1:] - g[:, x0:-1]) > 20
    e = e | np.roll(e, 1, 0) | np.roll(e, -1, 0)
    run = np.zeros(e.shape[1])
    best = 0.0
    for y in range(H):
        run = (run + 1) * e[y]
        best = max(best, float(run.max()))
    return max(0.0, best - 2)


def sky_behind(L, ink_m, y0, y1, x0, x1):
    """The median lightness of what lies behind a block of type: its box with the ink and 2 px round it left out."""
    m = ink_m[y0:y1, x0:x1]
    grown = box_blur(m.astype(float), 5) > 1e-6
    v = L[y0:y1, x0:x1][~grown]
    return float(np.median(v)) if v.size > 50 else None


def runs(v):
    on = np.r_[False, v, False].astype(int)
    return list(zip(np.where(np.diff(on) == 1)[0], np.where(np.diff(on) == -1)[0]))


def lines_of(mask):
    """Rows of ink as lines: (top, bottom) pairs, at least 3 px tall."""
    return [(a, b) for a, b in runs(mask.any(1)) if b - a >= 3]


def sky_rows(g, k=41):
    """The plain sky behind each pixel: the median of its row 9 to 41 px either side (every 4th px)."""
    from numpy.lib.stride_tricks import sliding_window_view
    H, W = g.shape
    pad = np.pad(g, ((0, 0), (k, k)), mode='reflect')
    return np.median(sliding_window_view(pad, 2 * k + 1, axis=1)[:, :W, ::4], axis=-1)


def edge_wobble(g):
    """How far the edges of the isolated pieces on the plain sky wander off a straight line: for each blob 12 grey
    levels or more off the sky, 14 px or more each way and at least 70% full, with sky 3 to 6 px out on both sides,
    the left and right edges found row by row at sub-pixel (halfway between the sky and the inside), a line fitted
    along each, and the std of what is left (px at 1080); the median over the edges, or None under four edges."""
    H, W = g.shape
    dev = np.abs(g - sky_rows(g))
    m = dev > 12
    seen = np.zeros_like(m)
    wob = []
    for y in range(H):
        for x in np.where(m[y] & ~seen[y])[0]:
            if seen[y, x]:
                continue
            todo, cnt = [(y, x)], 0
            seen[y, x] = True
            x0 = x1 = x
            y0 = y1 = y
            while todo:
                cy, cx = todo.pop()
                cnt += 1
                x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        todo.append((ny, nx))
            x1, y1 = x1 + 1, y1 + 1
            w, h = x1 - x0, y1 - y0
            if w < 14 or h < 14 or cnt < 0.7 * w * h or x0 < 7 or x1 > W - 7 or h > 0.3 * H:
                continue
            if dev[y0:y1, x0 - 6:x0 - 2].mean() > 4 or dev[y0:y1, x1 + 2:x1 + 6].mean() > 4:
                continue
            for left in (True, False):
                pts = []
                for yy in range(y0 + 3, y1 - 3):
                    seg = g[yy, x0 - 4:x0 + 4] if left else g[yy, x1 - 4:x1 + 4][::-1]
                    sk, ins = seg[0], seg[-1]
                    if abs(ins - sk) < 15:
                        continue
                    v = (seg - (sk + ins) / 2) * np.sign(ins - sk)
                    idx = np.where(v > 0)[0]
                    if not len(idx) or idx[0] == 0:
                        continue
                    i = idx[0]
                    pts.append((yy, i - 1 + (-v[i - 1]) / (v[i] - v[i - 1] + 1e-9)))
                if len(pts) >= 10:
                    ys, xs = np.array(pts).T
                    wob.append(float(np.std(xs - np.polyval(np.polyfit(ys, xs, 1), ys))))
    return float(np.median(wob)) if len(wob) >= 4 else None


def sliver_tone(g, rec=None):
    """The grey along each light sliver on the plain sky (lighter than the sky beside it): the std of its middle column
    after a straight trend, grey levels at 1080; the median over them. With a record, its slivers; without (an
    original), every line 1 to 8 px wide and 12 px or more long whose neighbours 5 px either side are sky."""
    H, W = g.shape
    st = []
    if rec is not None:
        for p in rec['pieces']:
            if p['kind'] != 'sliver':
                continue
            x0, y0, x1, y1 = (int(round(v * n)) for v, n in zip(p['box'], (W, H, W, H)))
            if y1 - y0 < 12 or x1 <= x0:
                continue
            xm = (x0 + x1) // 2
            seg = g[y0 + 1:y1 - 1, xm]
            beside = np.r_[g[y0 + 1:y1 - 1, max(0, x0 - 6):max(0, x0 - 3)].ravel(), g[y0 + 1:y1 - 1, x1 + 3:x1 + 6].ravel()]
            if not len(beside) or seg.mean() < np.median(beside) + 4:
                continue
            t = np.arange(len(seg))
            st.append(float(np.std(seg - np.polyval(np.polyfit(t, seg, 1), t))))
        return float(np.median(st)) if st else None
    k = 31
    pad = np.pad(g, ((0, 0), (k, k)), mode='edge')
    c = np.cumsum(pad, 1)
    right = (c[:, 2 * k:2 * k + W] - c[:, k + 8:k + 8 + W]) / (k - 8)
    left = (c[:, k - 8:k - 8 + W] - c[:, 0:W]) / (k - 8)
    sky = (right + left) / 2
    dev = np.abs(g - sky)
    l5 = np.full_like(g, 99.0)
    r5 = np.full_like(g, 99.0)
    l5[:, 5:] = np.abs(g[:, :-5] - sky[:, 5:])
    r5[:, :-5] = np.abs(g[:, 5:] - sky[:, :-5])
    thin = (np.abs(right - left) < 3) & (dev > 6) & (l5 < 3) & (r5 < 3)
    seen = np.zeros_like(thin)
    for x in range(8, W - 8):
        y = 0
        while y < H:
            if thin[y, x] and not seen[y, x]:
                y0 = y
                while y < H and thin[y, x - 1:x + 2].any():
                    y += 1
                if y - y0 >= 12:
                    seen[y0:y, x - 8:x + 9] = True
                    seg = g[y0:y, x]
                    if seg.mean() > sky[y0:y, x].mean():
                        t = np.arange(len(seg))
                        st.append(float(np.std(seg - np.polyval(np.polyfit(t, seg, 1), t))))
            y += 1
    return float(np.median(st)) if st else None


def lattice(rects, rec):
    """frag.py's measure, for an older record: the longest line the pieces' sides make together
    (within 0.25% W, run on across gaps up to 1% W, the feet on the floor left out), share of W (px at 2x)."""
    if not rects:
        return 0.0
    W = 2 * rec.get('sheet', [1080, 725])[0]
    tol, bridge = 0.0025 * W, 0.01 * W
    foot = max(r[3] for r in rects)
    best = 0.0
    for axis in (0, 1):
        segs = []
        for x0, y0, x1, y1 in rects:
            segs += [(x0, y0, y1), (x1, y0, y1)] if axis == 0 else \
                [(y0, x0, x1)] + ([(y1, x0, x1)] if foot - y1 > tol else [])
        for pos, _, _ in segs:
            iv = sorted((q[1], q[2]) for q in segs if abs(q[0] - pos) <= tol)
            cs, ce = iv[0]
            for a_, b_ in iv[1:]:
                if a_ <= ce + bridge:
                    ce = max(ce, b_)
                else:
                    best, cs, ce = max(best, ce - cs), a_, b_
            best = max(best, ce - cs)
    return round(best / W, 4)


def as_blind(path):
    """The render as the blind set stores it: 1080 wide, one JPEG save at quality 80."""
    im = Image.open(path).convert('RGB')
    im = im.resize((1080, round(1080 * im.height / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=80)
    return np.asarray(Image.open(io.BytesIO(buf.getvalue())).convert('RGB'), float)


def mask_at(path, W, H):
    if not Path(path).exists():
        return None
    a = Image.open(path).convert('RGBA')
    m = np.asarray(a.resize((W, H), Image.LANCZOS))[..., 3] > 96
    return m


def measure(rgb, title_m, small_m, boxes=None):
    H, W = rgb.shape[:2]
    lab = oklab(rgb)
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    s = 512 / max(W, H)
    small = np.asarray(Image.fromarray(rgb.astype(np.uint8)).resize((round(W * s), round(H * s)), Image.LANCZOS), float)
    Ls = oklab(small)[..., 0]
    lights = L >= np.percentile(L, 95)
    m = {
        'L_p1': float(np.percentile(L, 1)), 'L_p50': float(np.median(L)), 'L_p95': float(np.percentile(L, 95)),
        'L_p5': float(np.percentile(L, 5)), 'spread': float(np.percentile(L, 95) - np.percentile(L, 5)),
        'C_mean': float(C.mean()), 'C_light': float(np.median(C[lights])),
        'white': float((Ls > 0.97).mean()), 'black': float((Ls < 0.08).mean()),
        'flat': flat_share(rgb),
    }
    sc = frag.sky_colour(rgb / 255.0)
    m['sky_hue'], m['sky_top_L'], m['sky_fade'] = sc['hue'], sc['top_L'], sc['fade']
    if sc['ground']:
        m['ground_h'], m['ground_L'] = sc['ground']
    floor_y = sc['floor'] * H
    g = rgb @ LUMA
    m['grain'] = sky_grain(g)
    m['fine'], m['C_subject'] = surface(rgb)
    m['straight'] = straight(rgb)
    w_ = edge_wobble(g)
    if w_ is not None:
        m['wobble'] = w_
    if boxes:                                     # an original: its type's boxes, thresholded
        x0, y0, x1, y1 = boxes['title']
        reg = g[y0:y1, x0:x1]
        lo_, hi_ = np.percentile(reg, 1), np.percentile(reg, 99.5)
        t = lo_ + (0.35 if boxes['dark'] else 0.8) * (hi_ - lo_)   # white letters on a busy ground: near their own white
        tm = np.zeros((H, W), bool)
        tm[y0:y1, x0:x1] = reg < t if boxes['dark'] else reg > t
        title_m = tm
        lx0, ly0, lx1, ly1 = boxes['letter']
        m['title_edge'] = edge_rises(g[ly0:ly1, lx0:lx1])
        sx0, sy0, sx1, sy1 = boxes['smallest']
        reg = g[sy0:sy1, sx0:sx1]
        sm = np.zeros((H, W), bool)
        sm[sy0:sy1, sx0:sx1] = reg < (reg.max() + reg.min()) / 2 if boxes['dark'] else reg > (reg.max() + reg.min()) / 2
        small_m = sm
        bx0, by0, bx1, by1 = boxes['sub']
        m['small_edge'] = edge_rises(g[by0:by1, bx0:bx1])
        if boxes.get('foot') and boxes['foot'][1] > floor_y + 2:   # the foot lines on the ground: their ink's darkest
            fx0, fy0, fx1, fy1 = boxes['foot']                      # or lightest 12%, the ground the rest
            reg = L[fy0:fy1, fx0:fx1]
            t_ = np.percentile(reg, 12 if boxes['dark'] else 88)
            fm = np.zeros((H, W), bool)
            fm[fy0:fy1, fx0:fx1] = reg <= t_ if boxes['dark'] else reg >= t_
            m['foot_ground'] = sky_behind(L, fm, fy0, fy1, fx0, fx1)
    if title_m is not None and title_m.any():
        ys, xs = np.where(title_m)
        ln = lines_of(title_m)
        if len(ln) >= 2:
            caps = sorted(b - a for a, b in ln)
            cap = caps[0]                         # the shorter line: no descender (Q, J) in it
            m['title_cap'] = 100 * cap / W
            m['title_pitch'] = (ln[1][0] - ln[0][0]) / cap
        elif ln:
            m['title_cap'] = 100 * (ln[0][1] - ln[0][0]) / W
        m['title_left'] = 100 * xs.min() / W
        m['title_reach'] = 100 * (xs.max() + 1) / W
        core = title_m & np.roll(title_m, 1, 0) & np.roll(title_m, -1, 0) & np.roll(title_m, 1, 1) & np.roll(title_m, -1, 1)
        if core.sum() > 20:
            m['title_ink_L'] = float(np.median(L[core]))
        m['sky_title'] = sky_behind(L, title_m, ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
        if not boxes:
            pad = 3
            m['title_edge'] = edge_rises(g[max(0, ys.min() - pad):ys.max() + pad, max(0, xs.min() - pad):xs.max() + pad])
    if small_m is not None and small_m.any():
        caps = []
        # line runs inside each block: split the mask into column blocks first (gaps over 3% W)
        cols = runs(small_m.any(0))
        blocks, cur = [], None
        for a, b in cols:
            if cur and a - cur[1] < 0.03 * W:
                cur = (cur[0], b)
            else:
                if cur:
                    blocks.append(cur)
                cur = (a, b)
        if cur:
            blocks.append(cur)
        for a, b in blocks:
            for y0, y1 in lines_of(small_m[:, a:b]):
                h = y1 - y0
                if h >= 0.4 * W / 100 and (b - a) > 3 * h:   # a line of letters, not a rule
                    caps.append(h)
        if caps:
            m['small_cap'] = 100 * min(caps) / W
            if m.get('title_cap'):
                m['ratio'] = m['title_cap'] / m['small_cap']
        if not boxes and title_m is not None and title_m.any():
            # the subtitle: the small type's lines that start within 12% W under the title, in the title's column
            ty = np.where(title_m.any(1))[0]
            tl = lines_of(title_m)
            tw = max(int(np.ptp(np.where(title_m[a:b].any(0))[0])) + 1 for a, b in tl) if tl else 0
            tx0 = np.where(title_m.any(0))[0].min()
            sub_lines = [(a, b) for a, b in lines_of(small_m) if ty.max() < a < ty.max() + 0.12 * W]
            widths = []
            for a, b in sub_lines:
                cols_ = np.where(small_m[a:b, max(0, tx0 - 4):].any(0))[0]
                if len(cols_):
                    rr = runs(np.isin(np.arange(cols_.max() + 1), cols_))
                    x1_ = rr[0][1]
                    for a2, b2 in rr[1:]:
                        if a2 - x1_ < 0.02 * W:
                            x1_ = b2
                        else:
                            break
                    widths.append(x1_ - rr[0][0])
            if widths and tw:
                m['sub_ratio'] = max(widths) / tw
                sy0, sy1 = sub_lines[0][0], sub_lines[-1][1]
                m['sky_sub'] = sky_behind(L, small_m, sy0, sy1, max(0, tx0 - 4), tx0 + max(widths) + 4)
        if not boxes:
            # the small type on the ground (its lines below the horizon): the ground's lightness behind them
            foot = [(a_, b_) for a_, b_ in lines_of(small_m) if a_ > floor_y + 2]
            if foot:
                fy0, fy1 = foot[0][0], foot[-1][1]
                cols_ = np.where(small_m[fy0:fy1].any(0))[0]
                m['foot_ground'] = sky_behind(L, small_m, fy0, fy1, max(0, cols_.min() - 4), cols_.max() + 5)
            # the small type's edge: the left column's letters above the horizon, as the originals' subtitle box
            # (a remake: white foot lines over green grass read 2.99 px, the grass's own steps, not the type's)
            ys, xs = np.where(small_m)
            left = (xs < 0.45 * W) & (ys < floor_y - 2)
            if left.sum() < 50:
                left = xs < 0.45 * W
            if left.sum() > 50:
                yy, xx = ys[left], xs[left]
                m['small_edge'] = edge_rises(g[max(0, yy.min() - 2):yy.max() + 3, max(0, xx.min() - 2):xx.max() + 3])
    return m, title_m, small_m


def blocks_of(m, W):
    """Bounding boxes of the type's blocks: the mask grown by 1.2% W so lines of one block run together."""
    h, w = m.shape
    k = max(2, round(0.012 * W))
    grown = box_blur(m.astype(float), 2 * k + 1) > 1e-6
    lab = np.zeros((h, w), np.int32)
    n = 0
    out = []
    for y, x in zip(*np.where(grown)):
        if lab[y, x]:
            continue
        n += 1
        lab[y, x] = n
        todo, x0, y0, x1, y1 = [(y, x)], x, y, x + 1, y + 1
        while todo:
            cy, cx = todo.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = cy + dy, cx + dx
                    if 0 <= yy < h and 0 <= xx < w and grown[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n
                        todo.append((yy, xx))
                        x0, y0, x1, y1 = min(x0, xx), min(y0, yy), max(x1, xx + 1), max(y1, yy + 1)
        ys, xs = np.where(m[y0:y1, x0:x1])
        if len(xs):
            out.append((x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1))
    return out


def margins(title_m, small_m, W, H):
    m = np.zeros((H, W), bool)
    for t in (title_m, small_m):
        if t is not None:
            m |= t
    if not m.any():
        return None
    near = []
    for x0, y0, x1, y1 in blocks_of(m[::2, ::2], W // 2):
        X0, Y0, X1, Y1 = max(0, 2 * x0 - 3), max(0, 2 * y0 - 3), min(W, 2 * x1 + 3), min(H, 2 * y1 + 3)
        ys, xs = np.where(m[Y0:Y1, X0:X1])                      # the block's ink at full size
        x0, y0, x1, y1 = X0 + xs.min(), Y0 + ys.min(), X0 + xs.max() + 1, Y0 + ys.max() + 1
        d = {'left': x0, 'right': W - x1, 'top': y0, 'bottom': H - y1}
        near += [(side, 100 * v / W) for side, v in d.items() if 100 * v / W < 8]
    for side, v in near:
        same = {s2 for s2, v2 in near if abs(v2 - v) <= 0.1}        # one value: within a pixel at 1080
        if len(same) >= 3:
            return f"{', '.join(sorted(same))} at {v:.1f}% W"
    return ''


def fragments(rec, title_m, small_m, W, H):
    out = {}
    s = rec['summary']
    out['fringe'] = s['fringe']
    out['reach_side'] = max(s['reach'][0], s['reach'][1])
    out['reach_up'] = s['reach'][2]
    out['largest'] = s['largest']
    if s.get('cloud'):
        out['cloud_x'] = (s['cloud'][0] + s['cloud'][2]) / 2
    type_m = np.zeros((H, W), bool)
    for t in (title_m, small_m):
        if t is not None:
            type_m |= t
    if type_m.any():
        ys, xs = np.where(type_m)
        near = 99.0
        over = 0
        for p in rec['pieces']:
            x0, y0, x1, y1 = (int(round(v * d)) for v, d in zip(p['box'], (W, H, W, H)))
            if type_m[max(0, y0):y1, max(0, x0):x1].any():
                over += 1
            dx = np.maximum(0, np.maximum(x0 - xs, xs - x1))
            dy = np.maximum(0, np.maximum(y0 - ys, ys - y1))
            near = min(near, float(np.sqrt(dx * dx + dy * dy).min()) / W * 100)
        out['clear'] = near
        out['over'] = over
    fr = [p for p in rec['pieces'] if p['where'] != 'inside' and p['kind'] in ('picture', 'drift', 'pane')]
    if fr:
        longs = [max(p['box'][2] - p['box'][0], (p['box'][3] - p['box'][1]) * H / W) for p in fr]
        out['fringe_small'], out['fringe_large'] = min(longs), max(longs)
    out['rim_share'] = s.get('rim_share', 0.0)
    return out


def panes_against_sky(rgb, rec):
    """Each pane's inside against the sky in a ring 3 to 6 px round it, grey levels at 1080: the median."""
    g = rgb @ LUMA
    H, W = g.shape
    d = []
    for p in rec['pieces']:
        if p['kind'] != 'pane':
            continue
        x0, y0, x1, y1 = (int(round(v * n)) for v, n in zip(p['box'], (W, H, W, H)))
        if x1 - x0 < 6 or y1 - y0 < 6 or x0 < 7 or y0 < 7 or x1 > W - 7 or y1 > H - 7:
            continue
        inside = np.median(g[y0 + 2:y1 - 2, x0 + 2:x1 - 2])
        ring = np.r_[g[y0 - 6:y0 - 3, x0:x1].ravel(), g[y1 + 3:y1 + 6, x0:x1].ravel(),
                     g[y0:y1, x0 - 6:x0 - 3].ravel(), g[y0:y1, x1 + 3:x1 + 6].ravel()]
        d.append(inside - np.median(ring))
    return float(np.median(d)) if d else None


SOURCE_WORDS = ['ART STUDY', 'NO.001', 'NO. 001', 'PHOTOGRAPHIC FRAGMENTS', 'VISUAL RECONSTRUCTION', 'RECONSTRUCT A',
                'IN FRAGMENTS', 'FORM / SPACE', 'MEMORY']
# the words round 1's three makers reached for, which two critics read as one hand's vocabulary ("a RECORD/SURVEY
# label vocabulary", "the copy pattern again ends in / RETURN"): never again
OUR_WORDS = ['RECORD', 'SURVEY', 'RETURN', 'STILLNESS', 'SERIES', 'REGATHERED', 'LANDMARK']


def source_words(html):
    """The set's template words (the source's prompt), found in the page's text."""
    import re
    text = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', html, flags=re.S | re.I)
    text = re.sub(r'<!--.*?-->', ' ', text, flags=re.S)
    text = re.sub(r'<br\s*/?>', ' ', text, flags=re.I)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'\s+', ' ', text).upper()
    return [w for w in SOURCE_WORDS if w in text] + [w for w in OUR_WORDS if re.search(r'\b' + w + r'\b', text)]


def report(name, m, extra=None):
    probs = []
    for k, (lo, hi, what, fix) in LIMITS.items():
        v = m.get(k)
        if v is None:
            continue
        if not lo <= v <= hi:
            probs.append(f"PROBLEM {what}: {v:.3g}, the set's range {lo} to {hi}. {fix}")
    if m.get('source_words'):
        probs.append(f"PROBLEM stock words on the piece: {', '.join(m['source_words'])}. The set's template or a "
                     'maker\'s shared vocabulary, never ours: write this subject\'s own (fragment-photography.md, step 1)')
    if m.get('old_cut'):
        probs.append('PROBLEM the fragments were cut by an older frag.py (no --gapped in pic/fragments.json): cut again '
                     'with this style folder\'s, whose pieces visibly move and whose gaps open on only some sides')
    if m.get('no_record'):
        probs.append('PROBLEM no pic/fragments.json beside the picture: the fragments are frag.py cut\'s, on the model\'s '
                     'plain photograph (the pictures page). An image model asked for fragments draws an even confetti and a grid')
    if m.get('one_margin'):
        probs.append(m['one_margin'])
    if m.get('over'):
        probs.append(f"PROBLEM {m['over']} piece(s) of the picture touch the type: nothing in the picture crosses, cuts or "
                     'hides a letter on any original. Give every type block to frag.py cut --keep')
    ink = m.get('title_ink_L')
    for band in ('sky_title', 'sky_sub'):
        v = m.get(band)
        if v is None or ink is None:
            continue
        where = 'the title' if band == 'sky_title' else 'the subtitle'
        if ink > 0.9 and v > 0.72:
            probs.append(f"PROBLEM white type on a sky of L {v:.2f} behind {where}: the set's white type sits on L 0.40 "
                         'to 0.71 (02, 03, 04), its black title on 0.70 to 0.73 (01). Deepen the sky there (frag.py fit '
                         '--deepen 0.04 to 0.10), or set the black title (on-pale) on a pale sky')
        if ink < 0.2 and v < 0.66:
            probs.append(f"PROBLEM black type on a sky of L {v:.2f} behind {where}: the set's black title sits on L 0.70 "
                         'to 0.73 (01); on a deeper sky the type is white (on-deep)')
    # the sky's colour ("a cool slate sky washes to grey over straw grass"), measured on the set: the top's hue 228 to 245 (04's pale pastel, L 0.77, at 260); under white type
    # the horizon keeps 0.44 to 0.72 of the top's chroma (01's pale sky under black type 0.20); the ground green to
    # olive, hue 98 to 122; the foot lines' ground L 0.49 and 0.51 under white type (02, 04), 0.62 under black (01)
    hue, topL = m.get('sky_hue'), m.get('sky_top_L')
    if hue is not None and topL is not None:
        hi = 265 if topL >= 0.75 else 250
        if not 222 <= hue <= hi:
            probs.append(f"PROBLEM the sky's hue at the top is {hue:.0f} (L {topL:.2f}): the set's lean cyan, 228 to 245, "
                         'and only a pale pastel top (L 0.75 or over, 04) reaches 260; the model\'s blue (255) reads as '
                         '"a cool slate sky". frag.py fit --hue 230 to 242')
    fade = m.get('sky_fade')
    if fade is not None and ink is not None and ink > 0.6 and fade < 0.38:
        probs.append(f"PROBLEM the sky keeps {fade:.2f} of its top's chroma at the horizon under white type: the set's "
                     '0.44 to 0.72 (02, 03, 04), still blue there; greyer reads as "washes to grey". frag.py fit --fade 0.45 '
                     'to 0.65')
    gh = m.get('ground_h')
    if gh is not None and not 92 <= gh <= 128:
        probs.append(f"PROBLEM the ground's hue is {gh:.0f}: the set's grounds are green to olive (98 to 122), never straw "
                     'or bare earth. The pictures page\'s green field, or another picture')
    fg = m.get('foot_ground')
    if fg is not None and ink is not None:
        if ink > 0.6 and fg > 0.55:
            probs.append(f"PROBLEM white small type on a ground of L {fg:.2f}: it disappears (one on 0.60 did). The set's "
                         'white foot lines sit on ground of 0.49 to 0.51 (02, 04), its black ones on 0.62 (01). A darker '
                         'green ground (the pictures page; frag.py fit --depth), or the lines moved off it')
        if ink < 0.3 and fg < 0.55:
            probs.append(f"PROBLEM black small type on a ground of L {fg:.2f}: the set's black foot lines sit on 0.62 (01), "
                         'its white ones on 0.49 to 0.51')
    if m.get('sub_words'):
        probs.append(f"PROBLEM the subtitle has {m['sub_words']} words on a line: the set's break after every word or two "
                     '(NATURE / IN / FRAGMENTS, ARCHITECTURE / IN A / NEW LIGHT, SAME SKY / DIFFERENT / STORIES.)')
    if 'title_ink_L' in m and 0.16 < m['title_ink_L'] < 0.93:
        probs.append(f"PROBLEM the title's ink is L {m['title_ink_L']:.2f}: the set's is flat black (L 0.09) on a pale sky "
                     'or white (L 0.99) on a deep one, never a tint or a grey')
    return probs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dir', nargs='?')
    ap.add_argument('--original', nargs='*')
    ap.add_argument('--boxes')
    ap.add_argument('--table', action='store_true')
    a = ap.parse_args()
    if a.original:
        boxes = json.load(open(a.boxes))
        bad = 0
        for p in a.original:
            rgb = np.asarray(Image.open(p).convert('RGB'), float)
            if rgb.shape[1] != 1080:
                rgb = np.asarray(Image.fromarray(rgb.astype(np.uint8)).resize(
                    (1080, round(1080 * rgb.shape[0] / rgb.shape[1])), Image.LANCZOS), float)
            m, _, _ = measure(rgb, None, None, boxes[Path(p).name])
            st_ = sliver_tone(rgb @ LUMA)
            if st_ is not None:
                m['sliver_tone'] = st_
            probs = report(Path(p).name, m)
            bad += bool(probs)
            if a.table:
                print(Path(p).name + ': ' + ', '.join(f"{k} {v:.3g}" for k, v in m.items() if v is not None))
            for x in probs:
                print(f"{Path(p).name}: {x}")
        print(f"originals: {len(a.original) - bad} of {len(a.original)} pass")
        return
    d = Path(a.dir)
    out = d / 'out'
    rgb = as_blind(out / 'piece.png')
    H, W = rgb.shape[:2]
    title_m = mask_at(out / 'layers' / 'piece-title.png', W, H)
    small_m = mask_at(out / 'layers' / 'piece-small.png', W, H)
    notes = []
    if title_m is None or small_m is None:
        notes.append('check: no type masks in out/layers/: render with --layers (the template marks the title '
                     'data-layer="title" and the small type data-layer="small") for the type checks')
    m, title_m, small_m = measure(rgb, title_m, small_m)
    if (d / 'piece.html').exists():
        html = (d / 'piece.html').read_text()
        found = source_words(html)
        if found:
            m['source_words'] = found
        import re
        for blk in re.findall(r'<div[^>]*class="[^"]*\bsub\b[^"]*"[^>]*>(.*?)</div>', html, flags=re.S):
            parts = re.split(r'<br\s*/?>|</span>', blk)
            words = [len(re.sub(r'<[^>]+>', ' ', t).split()) for t in parts]
            if words and max(words) > 2:
                m['sub_words'] = max(words)
    one = margins(title_m, small_m, W, H)
    if one:
        m['one_margin'] = (f"PROBLEM one value for every margin: the type's blocks on {one}. The set's blocks sit 3.3 to 5.0% W "
                     'from the edges they meet, each its own: give each side its own value in that range')
    rec_p = d / 'pic' / 'fragments.json'
    if rec_p.exists():
        rec = json.load(open(rec_p))
        m.update(fragments(rec, title_m, small_m, W, H))
        if 'gapped' not in rec.get('settings', {}):
            m['old_cut'] = True
        st_ = sliver_tone(rgb @ LUMA)                           # found as on the originals: a record's boxes sit
        #                                                         between pixels at 1080, too thin to read
        if st_ is not None:
            m['sliver_tone'] = st_
        sm_ = rec.get('summary', {})
        for k_ in ('moved', 'lattice', 'on_lines'):
            if k_ in sm_:
                m[k_] = sm_[k_]
        if 'pane_largest' in sm_:
            m['pane_large'], m['pane_bare'] = sm_['pane_largest'], sm_['pane_bare']
        else:                                                   # an older record
            pl = [q for q in rec['pieces'] if q['kind'] == 'pane']
            m['pane_large'] = max((max(q['box'][2] - q['box'][0], (q['box'][3] - q['box'][1]) * H / W) for q in pl),
                                  default=0)
        if 'on_lines' not in sm_:
            ph = Path(rec['photo']) if rec.get('photo') else d / 'pic' / 'photo.png'
            if ph.exists():
                sub_ = frag.Subject(frag.load(str(ph)), rec.get('floor'))
                m['on_lines'] = frag.on_lines(sub_, [tuple(q['px']) for q in rec['pieces']
                                                     if q['where'] == 'inside' and q['kind'] != 'pane'])
        if 'lattice' not in sm_:                                # an older record
            m['lattice'] = lattice([q['px'] for q in rec['pieces'] if q['where'] == 'inside'], rec)
        if 'moved' not in sm_:
            inner = [q for q in rec['pieces'] if q['where'] == 'inside' and q['kind'] != 'pane']
            m['moved'] = sum(q['kind'] in ('swap', 'slide', 'scale', 'drift') for q in inner) / max(1, len(inner))
        pd = panes_against_sky(rgb, rec)
        if pd is not None:
            m['pane_dL'] = pd
        for p in rec.get('problems', []):
            notes.append(p)
    else:
        m['no_record'] = True
    aspect = W / H
    print(f"check: {d.name}: measured at 1080 x {H} after one JPEG save at q80 (as the blind set stores it); aspect "
          f"{aspect:.3f}")
    print('check: ' + ', '.join(f"{k} {v:.3g}" for k, v in m.items() if isinstance(v, (int, float))))
    for n in notes:
        print(n)
    probs = report(d.name, m)
    for x in probs:
        print(x)
    print(f"check: {len(probs)} PROBLEM{'s' * (len(probs) != 1)}")


if __name__ == '__main__':
    main()
