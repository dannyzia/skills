#!/usr/bin/env python3
"""Fragmented photography: the model's plain photograph, fitted to the sheet and cut into fragments, for a sheet of any
shape.

The sheet is the print-canvas's w x h in CSS px: --sheet WxH on any command (default: the template's canvas). Every layer this writes is the whole sheet at 2x, in register, so it lies under the type as one
picture. x and every size are shares of the sheet's width W; y is a share of its height H.

    python3 -I frag.py fit <photograph> --out <dir>/pic/photo.png [--focus 0.6,0.5] [--at 0.55,0.5] [--zoom 1]
                       [--chroma 1] [--subject-chroma 1] [--soft 0.45] [--noise 1.3] [--depth 0] [--deepen 0]
                       [--lift 0] [--knee 0.84] [--hue 236] [--fade 0.55]
    python3 -I frag.py mask <dir>/pic/photo.png --out <dir>/work/mask.png [--floor 0.8] [--matte <m.png>]
    python3 -I frag.py keep <dir>          (after a render with --layers: prints the type's boxes for --keep)
    python3 -I frag.py cut <dir>/pic/photo.png --out <dir>/pic/fragments.png --keep x0,y0,x1,y1[;x0,y0,x1,y1]
                       [--seed 7] [--tall 0.5] [--reach 0.09,0.07,0.03,0] [--pieces 30] [--fringe 30]
                       [--floor 0.8] [--matte m.png] [--plate p.png] [--largest 0.15] [--core 0.10] [--edge 0.026]
                       [--gap 0.0028,0.0056] [--gapped 0.5] [--seam 0.3] [--swaps 0.25] [--scales 0.2] [--slides 0.4]
                       [--shift 6,16] [--enlarge 1.15,1.5]
                       [--drift 0.4] [--panes 7] [--slivers 8] [--rims 0.15] [--rim 0.4] [--wobble 0.3]
                       [--clear 0.028] [--debug <png>]

fit   Crops the photograph to the sheet's shape at 2x. --focus is a point of the photograph (fractions, read off
      `print.mjs grid`), --at is where on the sheet it lands, --zoom how much larger (or, under 1, smaller) than just
      covering the sheet. Where the crop runs past the photograph, its open sky carries on from its own gradient and
      the ground under the horizon carried on from beside it, both blended into the photograph's own edge, so a
      subject can move or shrink as the set's posters remake the scene. --chroma scales the sky's and the ground's
      colour (0.6 to 0.8 brings a generated deep blue sky into the set's), --subject-chroma the subject's (keep it at
      1 or lift it: the set's subjects keep their full colour, chroma p95 0.08 to 0.21), --soft blurs the photograph
      by that many px at 1080 (0.45: a generated picture's fine detail, the set's 0.53 to 0.74 of its mid detail),
      --deepen darkens the sky by that much OKLab L at the top, nothing at the horizon (white type needs the sky
      behind it at L 0.71 or under; under 0 it pales the sky for the black title), --depth grades the subject's and
      the ground's shade deeper (nothing above L 0.8, the most at L 0.25 to 0.5: the set's darkest 5% sits at L 0.21
      to 0.40, its spread at 0.43 to 0.61), --lift raises the blacks, --knee eases the lights under it (the set's lightest 5%
      at L 0.81 to 0.84), --noise adds a 1080 file's fine noise (grey levels: the set's sky noise 0.36 to 0.48 in
      check.py, a take's 0.24). Under the horizon, --chroma takes only what is
      the ground's own colour, so the subject's foot keeps its colour. --hue turns the sky's fitted gradient to that
      hue at its top (the set's 228 to 245, leaning cyan; the model's blue sits at 255) and --fade keeps that share of
      the top's chroma at the horizon (under white type the set's 0.44 to 0.72; the model's fades to about 0.25), the
      sky's own texture kept. Prints the grade, the surface and the sky (with the ground's hue) at 1080 against the
      set's.
mask  Shows what cut will treat as the subject: the photograph with the subject tinted, the floor (the horizon,
      under which nothing is cut) as a line, and the subject's box. The subject is everything that departs from the
      sky's smooth gradient above the floor, grass tips along the horizon and stray specks left out. A subject in
      front of land, not sky: give --matte (white = subject, from the kit's fusion/matte.py) and --plate (the same
      photograph with the subject removed, an edit of our own photograph), or the gaps show a smeared fill.
keep  Reads the title's and the small type's layers from a render with --layers and prints their boxes as cut's
      --keep string, so no piece comes within --clear (2.8% W) of a letter (the set: 2.2 to 3.5% W).
cut   Writes the fragmented layer, and <out>.json (every piece, and the counts check.py reads). Only the subject is
      cut, into upright rectangles at random places kept off its own lines (each seam the one of eight draws that lies
      least along an eave, a sill, a floor or a window's edge, so the cut crosses its features: proof 3's random seams
      traced a signal box's window rows), tiled as pinwheels (four rectangles round a fifth) down to pieces of their
      own size, then split in two (taller with --tall above 0.5, for a tower or a standing figure), so no line of
      seams runs through the subject; of six tilings the one whose seams lie least on the subject's lines, among
      those with no long line, is kept. Sizes are scaled until --pieces (the set's 25 to 35) lie over the subject,
      big at its core and smaller at its outline (--core, --edge), none longer than --largest W. Most hold a moved
      crop: --swaps show a patch from near it that holds an edge of the subject and some sky, --scales
      their own crop enlarged --enlarge 1.15 to 1.5 times, --slides slip --shift 6 to 16 px, so the outline jogs at nearly every seam; --drift of the pieces at the outline
      move outward with their own picture, so the cloud thickens there. Only --gapped of the pieces' sides open a gap of half --gap W (the set's 3 to 6 px at 1080
      where two meet), the rest butting on their neighbour as a plain step; a gap is the sky with its own noise, a
      shade paler and greyer by --seam where it crosses the subject (0 is the sky itself, 1 a near-neutral bar). The subject's parts outside the pieces are erased to the sky, so its outline turns
      rectangular. Then --fringe pieces lie wholly past the outline in all (drifted ones count), thinning outward,
      each side's farthest near its --reach left,right,up,down (shares of W from the subject's box; the set's 0.05 to
      0.14 sideways, 0 to 0.06 above, 0 to 0.05 below), gathering round one or two heights on each flank, one flank
      fuller: patches of the subject from specks (0.4% W) to blocks (11% W), --panes empty panes of sky from higher
      up (13 to 25 grey levels darker than the sky beside them; over the subject, glass it shows through), --slivers upright slivers 1 to 8 px wide,
      each a slice of the subject: half paled to a light line that still carries it, the rest with a light lip. --rims of the isolated pieces' sides
      catch light: a 1 px line a shade lighter than the sky (the set: 2 to 47% of the sides, +8 to +32 grey levels);
      --rim of the panes get a light 1 px frame (02's), and every pane 0.04 W or longer one on two or three of its
      sides (02's top and left); no pane is longer than
      0.068 W (the set's 0.069 at most), and the fringe's largest piece is a block of the subject 0.087 to 0.13 W long
      (the set's 8.7 to 13.8% W). Nothing is rotated, shadowed, grained or graded, and nothing
      enters a --keep box or its --clear margin. --wobble lets every edge wander a hair (px at 1080, the set's
      0.10 to 0.35 off a line). --seed moves every cut: three seeds give three different cuts.
      --debug writes a half-size copy with every piece outlined by kind. It prints a PROBLEM for any count outside
      the set's.
"""
import argparse
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None

# The set's numbers at 1080 px wide: the defaults sit inside them.
SET = {
    'gap': (0.0028, 0.0056),        # 3 to 6 px between neighbouring pieces
    'fringe': (24, 35),             # pieces wholly past the outline
    'reach_side': (0.05, 0.14),     # past the outline to the left and right
    'reach_up': (0.0, 0.06),
    'reach_down': (0.0, 0.05),
    'largest': (0.056, 0.161),      # the largest piece's long side
    'typical': (0.016, 0.027),      # a typical piece
    'sliver_w': (1, 8),             # px at 1080
    'clear': (0.022, 0.035),        # the cutting stops this far short of the type
}
SHEET = (1080, 725)

# ------------------------------------------------------------------------------------------------------------------
# colour

M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
               [0.0883024619, 0.2817188376, 0.6299787005]])
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
               [0.0259040371, 0.7827717662, -0.8086757660]])
M1i, M2i = np.linalg.inv(M1), np.linalg.inv(M2)


def oklab(rgb):
    c = np.clip(rgb, 0, 1)
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.cbrt(c @ M1.T) @ M2.T


def from_oklab(lab):
    c = ((lab @ M2i.T) ** 3) @ M1i.T
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def shade(rgb, dL=0.0, kC=1.0):
    """Lightness moved by dL and chroma scaled by kC, in OKLab."""
    lab = oklab(rgb)
    lab[..., 0] += dL
    lab[..., 1:] *= kC
    return from_oklab(lab)


def load(p):
    return np.asarray(Image.open(p).convert('RGB'), np.float32) / 255


def save(a, p):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p)


def resize(a, w, h):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


def resize_mask(m, w, h):
    im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.resize((w, h), Image.BILINEAR), np.float32) / 255


def pair(t):
    a, b = (float(v) for v in t.split(','))
    return a, b


def boxes(t):
    out = []
    for part in (t or '').split(';'):
        if part.strip():
            v = [float(x) for x in part.split(',')]
            out.append(tuple(v))
    return out


def set_sheet(spec):
    global SHEET
    w, h = (int(v) for v in spec.lower().split('x'))
    SHEET = (w, h)


# ------------------------------------------------------------------------------------------------------------------
# masks (bool or float arrays, Pillow and NumPy only)

def box_mean(a, r):
    a = a.astype(np.float64)
    h, w = a.shape
    k = 2 * r + 1
    p = np.zeros((h + k, w + k))
    p[r + 1:r + 1 + h, r + 1:r + 1 + w] = a
    c = p.cumsum(0).cumsum(1)
    return (c[k:k + h, k:k + w] - c[0:h, k:k + w] - c[k:k + h, 0:w] + c[0:h, 0:w]) / (k * k)


def blur_edge(a, r):
    """box_mean with the edges carried on rather than zeros, for pictures."""
    p = np.pad(np.asarray(a, np.float64), r + 1, mode='edge')
    return box_mean(p, r)[r + 1:-(r + 1), r + 1:-(r + 1)]


def texture(h, w, sd, seed=0):
    """Fine luminance noise for a picture h x w at 2x: drawn at 1x and carried up, so it is as fine as a 1080 file's,
    `sd` grey levels (of 255) std at 1x. Returns an (h, w, 1) float array in 0..1 units."""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, sd / 255.0, (max(2, h // 2), max(2, w // 2))).astype(np.float32)
    return np.asarray(Image.fromarray(n, mode='F').resize((w, h), Image.BICUBIC))[..., None]


def hi_sd(g, m=None):
    """std of a grey picture less its 3 px box blur (check.py's sky noise), over mask m."""
    d = g - blur_edge(g, 1)
    return float(d[m].std()) if m is not None and m.any() else float(d.std())


def dilate(m, r):
    return box_mean(m, r) > 1e-9 if r > 0 else m.copy()


def erode(m, r):
    return box_mean(m, r) > 1 - 1e-9 if r > 0 else m.copy()


def integral(a):
    c = np.zeros((a.shape[0] + 1, a.shape[1] + 1))
    c[1:, 1:] = a.astype(np.float64).cumsum(0).cumsum(1)
    return c


def rect_sum(c, x0, y0, x1, y1):
    return c[y1, x1] - c[y0, x1] - c[y1, x0] + c[y0, x0]


def skylike(lab):
    C = np.hypot(lab[..., 1], lab[..., 2])
    h = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    return ((h > 180) & (h < 300) & (C > 0.012)) | ((C < 0.03) & (lab[..., 0] > 0.66))


def detect_floor(lab):
    """The first row, from a quarter down, where the outer columns stop looking like sky for three rows running."""
    h, w, _ = lab.shape
    cols = np.r_[0:int(0.2 * w), int(0.95 * w):w]
    frac = skylike(lab[:, cols]).mean(1)
    for y in range(int(0.25 * h), h - 3):
        if frac[y] < 0.5 and frac[y + 1] < 0.5 and frac[y + 2] < 0.5:
            return y
    return h


def feats(x, y):
    return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y, x ** 3, x * x * y, x * y * y, y ** 3], -1)


def fit_sky(lab, floor):
    h, w, _ = lab.shape
    yy, xx = np.mgrid[0:h, 0:w]
    sel = (yy < floor) & ((yy + xx) % 2 == 0)
    X, Y = feats(xx[sel] / w, yy[sel] / h), lab[sel]
    keep = skylike(Y)
    if keep.sum() < 200:
        keep = np.ones(len(Y), bool)
    for _ in range(6):
        coef = np.linalg.lstsq(X[keep].astype(np.float64), Y[keep].astype(np.float64), rcond=None)[0]
        r = np.linalg.norm(Y - np.einsum('nk,kc->nc', X, coef), axis=1)
        keep = r < max(0.008, 3.0 * np.median(r[keep]))
    return coef, float(np.median(r[keep]))


def sky_at(coef, w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    F = feats(xx / w, yy / h)
    return np.einsum('hwk,kc->hwc', F, coef.astype(np.float64)).astype(np.float32)


class Subject:
    """The subject at a working size (540 px wide), its floor, the sky's fit and the plate at 2x."""

    def __init__(self, photo, floor=None, matte=None, plate=None):
        self.PH, self.PW = photo.shape[:2]
        self.w = 540
        self.h = round(self.w * self.PH / self.PW)
        self.f = self.w / self.PW
        small = resize(photo, self.w, self.h)
        lab = oklab(small)
        self.floor = round(floor * self.h) if floor is not None else detect_floor(lab)
        self.coef, self.noise = fit_sky(lab, max(8, self.floor))
        if matte:
            m = load(matte)[..., 0]
            self.soft = resize_mask(m, self.w, self.h)
            raw = self.soft > 0.5
        else:
            resid = np.linalg.norm(lab - sky_at(self.coef, self.w, self.h), axis=-1)
            thr = max(0.03, 5 * self.noise)
            self.soft = np.clip((resid - 0.5 * thr) / thr, 0, 1)
            raw = resid > thr
            raw[self.floor:] = False
            raw = dilate(erode(raw, 1), 1)                     # specks out
            if self.floor < self.h:                            # grass tips along the horizon: columns under 2% H tall
                up = np.cumprod(raw[self.floor - 1::-1], axis=0).sum(0)
                for x in np.where((up > 0) & (up <= max(2, int(0.02 * self.h))))[0]:
                    raw[self.floor - up[x]:self.floor, x] = False
            raw = largest_parts(raw)                           # the horizon's edge and stray bits out
        self.raw = raw
        self.solid = erode(dilate(raw, 6), 6) | raw            # gaps closed: the region the pieces cover
        if not matte:
            self.solid[self.floor:] = False
        ys, xs = np.where(self.solid)
        if not len(xs):
            raise SystemExit('no subject found: is the sky plain? give --floor, or --matte for a subject before land')
        self.box = (xs.min() / self.w, ys.min() / self.h, (xs.max() + 1) / self.w, (ys.max() + 1) / self.h)
        depth = np.zeros(self.solid.shape)
        cur = self.solid.copy()
        for _ in range(int(0.07 * self.w)):
            cur = erode(cur, 1)
            if not cur.any():
                break
            depth += cur
        self.depth = depth / self.w                             # share of W from the outline, inside it
        self.cov_i, self.dep_i = integral(self.solid), integral(depth / self.w)
        g = lab[..., 0]
        self.gx = np.zeros_like(g)
        self.gy = np.zeros_like(g)
        self.gx[:, 1:] = np.abs(np.diff(g, axis=1))
        self.gy[1:, :] = np.abs(np.diff(g, axis=0))
        # the plate: what lies behind the subject, at 2x
        if plate:
            self.plate = resize(load(plate), self.PW, self.PH)
        else:
            self.plate = photo.copy()
            region = resize_mask(dilate(self.solid, 3).astype(np.float32), self.PW, self.PH) > 0.02
            above = np.zeros_like(region)
            above[:round(self.floor / self.f)] = True
            sky = from_oklab(sky_at(self.coef, self.PW, self.PH))
            fill = region & above
            # the fitted sky carries the photograph's own noise, so the gaps, the erased outline and the panes are
            # sky, not paint (round 1: every critic called our panes and gaps "flat, opaque, matte" chips and
            # "painted gutters", the set's "glassy" with "slightly shifted sky"; the fit is noise-free)
            g2 = photo @ np.array([0.299, 0.587, 0.114], np.float32)
            far = above & ~(resize_mask(dilate(self.solid, 12).astype(np.float32), self.PW, self.PH) > 0.02)
            want = hi_sd(g2, far)
            tex = texture(self.PH, self.PW, 1.0, seed=1)
            got = hi_sd(tex[..., 0])
            if got > 0 and want > 0:
                sky = sky + tex * (want / got)
            self.plate[fill] = sky[fill]
            below = region & ~above
            if below.any():                                     # no plate under the floor: a row fill
                self.plate = row_fill(self.plate, below)
        self.erase = resize_mask(dilate(self.solid, 2).astype(np.float32), self.PW, self.PH)
        if not matte:
            self.erase[round(self.floor / self.f):] = 0
        self.soft2 = resize_mask(self.soft, self.PW, self.PH)

    def cov(self, r):
        x0, y0, x1, y1 = (int(round(v * self.f)) for v in r)
        x0, y0 = max(0, min(x0, self.w - 1)), max(0, min(y0, self.h - 1))
        x1, y1 = max(x0 + 1, min(x1, self.w)), max(y0 + 1, min(y1, self.h))
        a = (x1 - x0) * (y1 - y0)
        return rect_sum(self.cov_i, x0, y0, x1, y1) / a, rect_sum(self.dep_i, x0, y0, x1, y1) / a

    def profile(self, r, vertical):
        x0, y0, x1, y1 = (int(round(v * self.f)) for v in r)
        x0, y0 = max(0, min(x0, self.w - 2)), max(0, min(y0, self.h - 2))
        x1, y1 = max(x0 + 2, min(x1, self.w)), max(y0 + 2, min(y1, self.h))
        if vertical:
            return self.gx[y0:y1, x0:x1].mean(0), x0
        return self.gy[y0:y1, x0:x1].mean(1), y0


def largest_parts(m, share=0.03):
    """The connected parts of m (8-connected) at least `share` of the largest one's area."""
    h, w = m.shape
    label = np.zeros((h, w), np.int32)
    flat_m, flat_l = m.ravel(), label.ravel()
    areas = [0]
    for start in np.flatnonzero(flat_m):
        if flat_l[start]:
            continue
        n = len(areas)
        flat_l[start] = n
        todo, area = [start], 0
        while todo:
            i = todo.pop()
            area += 1
            y, x = divmod(int(i), w)
            for dy in (-1, 0, 1):
                yy = y + dy
                if yy < 0 or yy >= h:
                    continue
                for dx in (-1, 0, 1):
                    xx = x + dx
                    if 0 <= xx < w:
                        j = yy * w + xx
                        if flat_m[j] and not flat_l[j]:
                            flat_l[j] = n
                            todo.append(j)
        areas.append(area)
    if len(areas) == 1:
        return m
    big = max(areas)
    keep = np.array([a >= share * big for a in areas])
    keep[0] = False
    return keep[label]


def part_boxes(m):
    """Bounding boxes (x0, y0, x1, y1) of the 8-connected parts of m."""
    h, w = m.shape
    seen = np.zeros((h, w), bool)
    flat_m, flat_s = m.ravel(), seen.ravel()
    out = []
    for start in np.flatnonzero(flat_m):
        if flat_s[start]:
            continue
        flat_s[start] = True
        todo, x0, y0, x1, y1 = [start], w, h, 0, 0
        while todo:
            i = todo.pop()
            y, x = divmod(int(i), w)
            x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x + 1), max(y1, y + 1)
            for dy in (-1, 0, 1):
                yy = y + dy
                if 0 <= yy < h:
                    for dx in (-1, 0, 1):
                        xx = x + dx
                        if 0 <= xx < w:
                            j = yy * w + xx
                            if flat_m[j] and not flat_s[j]:
                                flat_s[j] = True
                                todo.append(j)
        out.append((x0, y0, x1, y1))
    return out


def row_fill(img, hole):
    out = img.copy()
    for y in np.where(hole.any(1))[0]:
        row, m = out[y], hole[y]
        xs = np.arange(len(m))
        good = ~m
        if good.sum() < 2:
            continue
        for c in range(3):
            row[m, c] = np.interp(xs[m], xs[good], row[good, c])
    return out


# ------------------------------------------------------------------------------------------------------------------
# fit

def grade_line(rgb):
    small = resize(rgb, 1080, round(1080 * rgb.shape[0] / rgb.shape[1]))
    lab = oklab(small)
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    lights = L > np.percentile(L, 95)
    return (f"grade at 1080: darkest 1% L {np.percentile(L, 1):.2f} (the set 0.11 to 0.25; check.py's counts the "
            f"type too), darkest 5% {np.percentile(L, 5):.2f} (0.21 to 0.40: --depth), spread p5 to p95 "
            f"{np.percentile(L, 95) - np.percentile(L, 5):.2f} (0.43 to 0.61: --depth), median L "
            f"{np.median(L):.2f} (0.57 to 0.71), lightest 5% L {np.percentile(L, 95):.2f} (0.81 to 0.84), mean chroma "
            f"{C.mean():.3f} (0.045 to 0.085), lights' chroma {np.median(C[lights]):.3f} (0.015 to 0.034)")


def extend(big, l, r, t, b):
    """The photograph carried past its edges: open sky from its own fitted gradient (each pad pixel takes the sky at
    the nearest edge point), the ground under the horizon mirrored. The subject is never copied."""
    sh, sw = big.shape[:2]
    w = 540
    h = round(w * sh / sw)
    lab = oklab(resize(big, w, h))
    floor = detect_floor(lab)
    coef, _ = fit_sky(lab, max(8, floor))
    H2, W2 = sh + t + b, sw + l + r
    out = np.zeros((H2, W2, 3), np.float32)
    out[t:t + sh, l:l + sw] = big
    yy, xx = np.mgrid[0:H2, 0:W2]
    pad = np.ones((H2, W2), bool)
    pad[t:t + sh, l:l + sw] = False
    py, px = yy[pad] - t, xx[pad] - l
    cy, cx = np.clip(py, 0, sh - 1), np.clip(px, 0, sw - 1)
    fy = floor / h * sh
    sky = cy < fy
    vals = np.zeros((len(py), 3), np.float32)
    if sky.any():
        F = feats(cx[sky] / sw, cy[sky] / sh)
        vals[sky] = from_oklab(np.einsum('nk,kc->nc', F, coef))
    g = ~sky
    if g.any():
        ry = np.where(py < 0, -py, np.where(py >= sh, 2 * (sh - 1) - py, py))
        rx = np.where(px < 0, -px, np.where(px >= sw, 2 * (sw - 1) - px, px))
        ry, rx = np.clip(ry, 0, sh - 1), np.clip(rx, 0, sw - 1)
        vals[g] = big[ry[g], rx[g]]
    out[pad] = vals
    # blend the carried part into the photograph's own edge: the sky's offset from its fit at the edge (smoothed along
    # the edge) fades out over 6% of the width, and the ground crossfades from a mirror at the seam to a shifted copy
    # within 24 px, so neither a step at the old edge nor a mirrored butterfly shows
    if sky.any():
        fit_full = from_oklab(sky_at(coef, sw, sh))
        resid = big - fit_full
        k = max(3, int(0.01 * sw)) | 1
        for c in range(3):
            resid[..., c] = blur_edge(resid[..., c], k // 2)
        dist = np.maximum(np.abs(py - cy), np.abs(px - cx)).astype(np.float32)
        fade = np.exp(-dist / (0.06 * sw))[:, None]
        corr = resid[cy, cx] * fade
        v = out[pad]
        v[sky] = np.clip(v[sky] + corr[sky], 0, 1)
        out[pad] = v
    if g.any():
        ty_ = np.where(py < 0, py + t + 24, np.where(py >= sh, py - b - 24, py))
        tx_ = np.where(px < 0, px + l + 24, np.where(px >= sw, px - r - 24, px))
        ty_, tx_ = np.clip(ty_, 0, sh - 1), np.clip(tx_, 0, sw - 1)
        dist = np.maximum(np.abs(py - cy), np.abs(px - cx)).astype(np.float32)
        wgt = np.clip(dist / 24.0, 0, 1)[:, None]
        v = out[pad]
        v[g] = v[g] * (1 - wgt[g]) + big[ty_[g], tx_[g]] * wgt[g]
        out[pad] = v
    return out


def sky_colour(rgb):
    """The sky's fitted colour at 1080: its top's L, chroma and hue, its chroma at the horizon over the top's, and the
    ground's hue and lightness (None with no ground), as check.py measures them."""
    small = resize(rgb, 540, round(540 * rgb.shape[0] / rgb.shape[1]))
    lab = oklab(small)
    h, w, _ = lab.shape
    floor = detect_floor(lab)
    coef, _ = fit_sky(lab, max(8, floor))
    sky = sky_at(coef, w, h)
    ty = max(1, int(0.03 * h))
    hy = max(ty + 1, min(floor, h) - int(0.03 * h) - 1)
    top = np.median(sky[ty, int(0.06 * w):int(0.94 * w)], 0)
    hz = np.median(sky[hy, int(0.06 * w):int(0.94 * w)], 0)
    Ct, Ch = float(np.hypot(top[1], top[2])), float(np.hypot(hz[1], hz[2]))
    ground = None
    if floor < 0.94 * h:
        g = lab[floor + int(0.02 * h):].reshape(-1, 3)
        gm = np.median(g, 0)
        ground = (float(np.degrees(np.arctan2(gm[2], gm[1])) % 360), float(gm[0]))
    return {'top_L': float(top[0]), 'top_C': Ct, 'hue': float(np.degrees(np.arctan2(top[2], top[1])) % 360),
            'fade': Ch / max(1e-6, Ct), 'ground': ground, 'floor': floor / h}


def sky_line(rgb):
    s = sky_colour(rgb)
    g = s['ground']
    return (f"sky at 1080: top hue {s['hue']:.0f} at L {s['top_L']:.2f} (the set 228 to 245, leaning cyan; only a pale "
            f"pastel top, L 0.75 or over, to 262: --hue), the horizon's chroma {s['fade']:.2f} of the top's (under white "
            f"type the set keeps 0.44 to 0.72; 01's pale sky under the black title fades to 0.20: --fade); "
            + (f"the ground's hue {g[0]:.0f} at L {g[1]:.2f} (the set's green to olive, 98 to 122)" if g else 'no ground'))


def surface_line(rgb):
    """The picture's surface at 1080 as check.py measures it: the fine detail against the mid detail on the busiest
    quarter right of the type's third, and the colour of that quarter (the subject's)."""
    small = resize(rgb, 1080, round(1080 * rgb.shape[0] / rgb.shape[1])) * 255
    g = small @ np.array([0.299, 0.587, 0.114])
    b3, b9 = blur_edge(g, 1), blur_edge(g, 4)
    fine, mid = g - b3, b3 - b9
    loc = blur_edge(np.abs(mid), 7)
    busy = loc > np.percentile(loc, 75)
    busy[:, :int(0.36 * g.shape[1])] = False
    lab = oklab(small / 255)
    C = np.hypot(lab[..., 1], lab[..., 2])[busy]
    return (f"surface at 1080: fine detail {np.std(fine[busy]) / max(1e-6, np.std(mid[busy])):.2f} of the mid "
            f"(the set 0.53 to 0.74; over it, raise --soft), the subject's chroma p95 {np.percentile(C, 95):.3f} "
            f"(the set 0.082 to 0.208; under it, raise --subject-chroma)")


def cmd_fit(a):
    im = load(a.photograph)
    ih, iw = im.shape[:2]
    PW, PH = 2 * SHEET[0], 2 * SHEET[1]
    s = max(PW / iw, PH / ih) * a.zoom
    sw, sh = round(iw * s), round(ih * s)
    ox = a.focus[0] * sw - a.at[0] * PW
    oy = a.focus[1] * sh - a.at[1] * PH
    big = resize(im, sw, sh)
    pl, pr = int(math.ceil(max(0, -ox))), int(math.ceil(max(0, ox + PW - sw)))
    pt, pb = int(math.ceil(max(0, -oy))), int(math.ceil(max(0, oy + PH - sh)))
    notes = []
    if pl or pr or pt or pb:
        big = extend(big, pl, pr, pt, pb)
        notes.append(f"carried the photograph past its edges (left {pl / PW:.3f}, right {pr / PW:.3f}, top {pt / PH:.3f}, "
                     f"bottom {pb / PH:.3f} of the sheet): sky from its own gradient and ground from beside it, both blended into the edge. Look at the seams "
                     'in mask\'s preview: a subject cut by the old edge keeps that straight edge')
        ox += pl
        oy += pt
    x0, y0 = int(round(ox)), int(round(oy))
    out = big[y0:y0 + PH, x0:x0 + PW]
    if a.chroma != 1 or a.subject_chroma != 1 or a.lift or a.deepen or a.depth or a.knee or a.hue is not None or \
            a.fade is not None:
        # each pixel by how far it sits from the sky's own fit (at full size, so the subject's edge pixels take a mix
        # and no halo forms): the sky takes --chroma and --deepen, the subject --subject-chroma, the ground --chroma
        w = 540
        h = round(w * PH / PW)
        lab_s = oklab(resize(out, w, h))
        floor = detect_floor(lab_s)
        coef, noise = fit_sky(lab_s, max(8, floor))
        thr = max(0.03, 5 * noise)
        lab = oklab(out)
        resid = np.linalg.norm(lab - sky_at(coef, PW, PH), axis=-1)
        sky_w = np.clip(1.5 - resid / thr, 0, 1)
        fy = int(round(floor / h * PH))
        above = (np.arange(PH) < fy)[:, None]
        # under the horizon, each pixel by how far it sits from the ground's own colour along its row: the subject's
        # foot keeps the subject's colour (proof 2: the chapel's door under the horizon took the ground's --chroma,
        # a pale band across its foot that its critic read as "a pale translucent strip")
        ground_w = np.ones((PH, PW), np.float32)
        if fy < PH:
            gl = lab[fy:]
            gd = np.linalg.norm(gl - np.median(gl, axis=1, keepdims=True), axis=-1)
            ground_w[fy:] = np.clip(1.5 - gd / max(0.05, 2.5 * float(np.median(gd))), 0, 1)
        kC = np.where(above, a.chroma * sky_w + a.subject_chroma * (1 - sky_w),
                      a.chroma * ground_w + a.subject_chroma * (1 - ground_w))
        lab[..., 1:] *= kC[..., None]
        if a.hue is not None or a.fade is not None:
            # the sky's own colour moved, not its texture: its fitted gradient turned to --hue at the top and kept to
            # --fade of the top's chroma at the horizon. Why (proof 3): all three proofs' skies sat at hue 255 (the
            # model's blue), washing to grey at the horizon (0.02 chroma, 0.22 to 0.25 of the top's), and the critic
            # read "a cool slate sky washes to grey"; the set's lean cyan (01 228, 02 235, 03 245; only 04's pale
            # pastel, L 0.77, at 260) and under white type stay blue to the horizon (0.44 to 0.72 of the top's)
            fit_ab = sky_at(coef, PW, PH)[..., 1:] * a.chroma
            Cf = np.hypot(fit_ab[..., 0], fit_ab[..., 1])
            hf = np.arctan2(fit_ab[..., 1], fit_ab[..., 0])
            ty = max(1, int(0.03 * PH))
            top_ab = np.median(fit_ab[ty, int(0.06 * PW):int(0.94 * PW)], 0)
            C_top, h_top = float(np.hypot(*top_ab)), float(np.arctan2(top_ab[1], top_ab[0]))
            dh = math.radians(a.hue) - h_top if a.hue is not None else 0.0
            h_new = hf + dh
            C_new = Cf
            if a.fade is not None:
                t = np.clip(np.arange(PH, dtype=np.float32)[:, None] / max(1.0, fy), 0, 1)
                C_new = np.broadcast_to(C_top * (1 - t * (1 - a.fade)), Cf.shape)
                # where the fitted sky is nearly grey its hue is noise: take the top's there
                wgt = np.clip((Cf - 0.012) / 0.02, 0, 1)
                h_top_new = h_top + dh
                h_new = np.arctan2(wgt * np.sin(h_new) + (1 - wgt) * math.sin(h_top_new),
                                   wgt * np.cos(h_new) + (1 - wgt) * math.cos(h_top_new))
            new_ab = np.stack([C_new * np.cos(h_new), C_new * np.sin(h_new)], -1)
            lab[..., 1:] += (new_ab - fit_ab) * (sky_w * above)[..., None]
        if a.deepen:                                            # under 0, it pales the sky for the black title
            yy = np.arange(PH, dtype=np.float32)[:, None] / max(1.0, fy)
            lab[..., 0] -= a.deepen * np.clip(1 - yy, 0, 1) * sky_w * above
        if a.depth:
            # the subject's and the ground's shade deepened, nothing above L 0.8 and most at L 0.25 to 0.5: the set's
            # darkest 5% sits at L 0.21 to 0.40 with lightness spread 0.43 to 0.61 (p95 - p5); proof 2's chapel, 0.46
            # and 0.38, read "flat, even and ungraded"
            nonsky = np.where(above, 1 - sky_w, 1.0)
            Lc = lab[..., 0]
            lab[..., 0] = Lc - a.depth * np.clip((0.82 - Lc) / 0.45, 0, 1) ** 0.8 * nonsky
        lab[..., 0] = a.lift + lab[..., 0] * (1 - a.lift)
        if a.knee:
            # the lights eased under --knee: two round-1 makers had no handle on them (a white tower and a pale horizon
            # at L 0.87 to 0.93 against the set's lightest 5% at 0.81 to 0.84), and fit's --depth stops at L 0.8.
            # Above knee - 0.08 the lightness bends toward knee + 0.03, so the lightest 5% lands near knee
            k0, top = a.knee - 0.08, a.knee + 0.03
            Lc = lab[..., 0]
            lab[..., 0] = np.where(Lc > k0, k0 + (top - k0) * np.tanh((Lc - k0) / (top - k0)), Lc)
        out = from_oklab(lab)
    if a.soft > 0:
        from PIL import ImageFilter
        im = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
        out = np.asarray(im.filter(ImageFilter.GaussianBlur(a.soft * PW / 1080)), np.float32) / 255
    if a.noise > 0:
        # a generated file's own fine noise, as fine as a 1080 file's: the set's skies measure 0.36 to 0.48 (check.py's
        # grain), a take after fit 0.24, and round 1's critics read ours' skies as "a clean digital gradient" on all
        # three pieces. 1.3 brings a take to about 0.40. Not print-grain: the kit's grain read 1.49
        out = np.clip(out + texture(PH, PW, a.noise, seed=0), 0, 1)
    save(out, a.out)
    print(f"{a.out}: {PW} x {PH} (the {SHEET[0]} x {SHEET[1]} sheet at 2x), scale {s:.3f}")
    for n in notes:
        print('  ' + n)
    print('  ' + grade_line(out))
    print('  ' + surface_line(out))
    print('  ' + sky_line(out))


# ------------------------------------------------------------------------------------------------------------------
# mask

def cmd_mask(a):
    photo = load(a.photo)
    sub = Subject(photo, a.floor, a.matte)
    small = resize(photo, sub.w, sub.h)
    tint = small.copy()
    tint[sub.solid] = 0.5 * tint[sub.solid] + 0.5 * np.array([1.0, 0.15, 0.3])
    tint[sub.raw] = 0.4 * tint[sub.raw] + 0.6 * np.array([1.0, 0.0, 0.1])
    im = Image.fromarray((tint * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if sub.floor < sub.h:
        d.line([(0, sub.floor), (sub.w, sub.floor)], fill=(255, 230, 0), width=1)
    b = sub.box
    d.rectangle([b[0] * sub.w, b[1] * sub.h, b[2] * sub.w, b[3] * sub.h], outline=(0, 255, 255))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    im.save(a.out)
    print(f"{a.out}: subject box x {b[0]:.3f} to {b[2]:.3f} W, y {b[1]:.3f} to {b[3]:.3f} H; floor "
          f"{'none' if sub.floor >= sub.h else f'{sub.floor / sub.h:.3f} H'}; sky fit residual {sub.noise:.4f}")
    cx = (b[0] + b[2]) / 2
    if cx < 0.47:
        print(f"  the subject's centre is at {cx:.2f} W: the set's cloud centres at 0.49 to 0.55 (fit --at further right)")


# ------------------------------------------------------------------------------------------------------------------
# keep

def cmd_keep(a):
    """The type's boxes from a render's layers, as cut's --keep string."""
    d = os.path.abspath(a.dir)
    boxes_ = []
    for name in ('title', 'small'):
        p = os.path.join(d, 'out', 'layers', f'piece-{name}.png')
        if not os.path.exists(p):
            raise SystemExit(f'no {p}: render the piece with --layers first (the type alone is enough)')
        im = Image.open(p).convert('RGBA')
        W, H = im.size
        w = 540
        h = round(w * H / W)
        al = np.asarray(im.resize((w, h), Image.BILINEAR))[..., 3] > 40
        grown = dilate(al, max(2, round(0.012 * w)))           # letters and lines of one block run together
        for x0, y0, x1, y1 in part_boxes(grown):
            sub_ = al[y0:y1, x0:x1]
            ys, xs = np.where(sub_)
            if not len(xs):
                continue
            bx = (x0 + xs.min()) / w, (y0 + ys.min()) / h, (x0 + xs.max() + 1) / w, (y0 + ys.max() + 1) / h
            boxes_.append(bx)
    print(';'.join(','.join(f'{v:.3f}' for v in b) for b in boxes_))


# ------------------------------------------------------------------------------------------------------------------
# cut

def partition(sub, rng, a, x0, y0, x1, y1):
    """Tile the subject's box with rectangles at random places, big at its core and small at its outline, so no seam
    runs on past one piece's side: a region longer than 0.16 W splits as a pinwheel (four rectangles turning round a
    fifth, so every seam ends in a T against a piece), a smaller one in two across its longer side (or as the subject's
    --tall asks) at 30 to 70%. Why (proof 2): bands split at their sides' jog points stood the chapel's pieces in
    0.1 W columns in line through every row (one seam line 0.41 W long), and its critic read "the same grid"."""
    W = sub.PW
    out = []
    max_tall = 2.2 + 4 * max(0.0, a.tall - 0.5) * 2
    max_wide = 2.2 + 2 * max(0.0, 0.5 - a.tall) * 2
    stack = [(x0, y0, x1, y1)]
    while stack:
        r = tuple(int(round(v)) for v in stack.pop())
        w, h = r[2] - r[0], r[3] - r[1]
        if w < 2 or h < 2:
            continue
        cov, dep = sub.cov(r)
        if cov <= 0 and max(w, h) <= a.largest * W:
            out.append((r, 0.0))
            continue
        d = dep / max(cov, 1e-6)
        t = (a.edge + (a.core - a.edge) * min(1.0, d / 0.022)) * W * rng.uniform(0.75, 1.3)
        if cov < 0.05:
            t = max(t, 3 * a.edge * W)
        if (max(w, h) <= t or max(w, h) < 0.024 * W) and max(w, h) <= a.largest * W:
            out.append((r, cov))
            continue
        if max(w, h) > 0.16 * W and min(w, h) > 0.05 * W:
            # a pinwheel: c1 < c2 across, mb < ma down; mirrored at random so it turns either way
            c1 = off_line(sub, rng, r, True, r[0] + 0.28 * w, r[0] + 0.48 * w)
            c2 = off_line(sub, rng, r, True, min(r[2] - 0.12 * w, c1 + 0.14 * w), min(r[2] - 0.12 * w, c1 + 0.3 * w))
            mb = off_line(sub, rng, r, False, r[1] + 0.28 * h, r[1] + 0.48 * h)
            ma = off_line(sub, rng, r, False, min(r[3] - 0.12 * h, mb + 0.14 * h), min(r[3] - 0.12 * h, mb + 0.3 * h))
            X0, Y0, X1, Y1 = r
            parts = [(X0, Y0, c1, ma), (c1, Y0, X1, mb), (c2, mb, X1, Y1), (X0, ma, c2, Y1), (c1, mb, c2, ma)]
            if rng.random() < 0.5:                              # the mirror image: flip across the region's middle
                parts = [(X0 + X1 - q[2], q[1], X0 + X1 - q[0], q[3]) for q in parts]
            stack += parts
            continue
        if w / h > max_wide or h < 0.012 * W:
            vertical = True
        elif h / w > max_tall or w < 0.012 * W:
            vertical = False
        else:
            vertical = w > h if rng.random() < 0.7 else w <= h
        lo, hi = (r[0], r[2]) if vertical else (r[1], r[3])
        c = int(round(off_line(sub, rng, r, vertical, lo + 0.3 * (hi - lo), lo + 0.7 * (hi - lo))))
        if vertical:
            stack += [(r[0], r[1], c, r[3]), (c, r[1], r[2], r[3])]
        else:
            stack += [(r[0], r[1], r[2], c), (r[0], c, r[2], r[3])]
    return out


def off_line(sub, rng, r, vertical, lo, hi, n=8):
    """A seam's place between lo and hi across region r (x for an upright seam, y for a level one), in 2x px: of n drawn
    at random, the one that lies least along a line of the photograph (an eave, a sill, a floor, a window's edge), so
    the cut crosses the subject's features instead of tracing them. Why (proof 3): drawn once at random, a quarter of
    the seams on a signal box lay on its own lines (0.21 to 0.35 of them over eleven seeds) and its critic saw "cuts
    [that] trace the building's own window rows and floor lines, so the brick courses and the arched window stay
    whole"; the set's cuts run through its subjects' floors and walls (03's strips across the tower's floors)."""
    if hi - lo < 2:
        return lo
    prof, off = sub.profile(r, vertical)
    best, best_v = None, None
    for _ in range(n):
        c = rng.uniform(lo, hi)
        k = int(round(c * sub.f)) - off
        v = float(prof[max(0, k - 1):max(1, k + 2)].max()) if len(prof) else 0.0
        if best_v is None or v < best_v:
            best, best_v = c, v
    return best


def partition_bands(sub, rng, a, x0, y0, x1, y1):
    """The cut before proof 2 (kept for comparison): bands first, each band split on its own."""
    W = sub.PW
    out = []
    cols = a.tall >= 0.5
    stack = []
    lo, hi = (x0, x1) if cols else (y0, y1)                    # across the bands
    alo, ahi = (y0, y1) if cols else (x0, x1)                  # along them
    bounds = [lo]
    p = lo
    while p < hi:
        step = a.core * W * rng.uniform(0.35, 0.9) * (0.55 if cols and a.tall > 0.6 else 1)
        q = min(hi, p + step)
        if hi - q < 0.4 * step:
            q = hi
        bounds.append(q)
        p = q
    # each inner side of a band jogs sideways every 15 to 27% of the length, so no seam runs straight along the
    # whole subject (one did on proof 1's keep, 525 px at 1080; the set's longest straight edge is 95 to 140 px)
    nb, L = len(bounds) - 1, ahi - alo
    jogs = []
    for j in range(1, nb):
        room = min(bounds[j] - bounds[j - 1], bounds[j + 1] - bounds[j])
        cuts, t = [], alo + rng.uniform(0.15, 0.27) * L
        while t < ahi - 0.12 * L:
            cuts.append(t)
            t += rng.uniform(0.15, 0.27) * L
        edges = [alo] + cuts + [ahi]
        sign = 1 if rng.random() < 0.5 else -1
        segs = []
        for e0, e1 in zip(edges[:-1], edges[1:]):
            segs.append((e0, e1, bounds[j] + sign * rng.uniform(0.08, 0.3) * room))
            sign = -sign
        jogs.append(segs)

    def bound_at(j, t):
        if j == 0 or j == nb:
            return bounds[j]
        for e0, e1, v in jogs[j - 1]:
            if e0 <= t < e1:
                return v
        return jogs[j - 1][-1][2]

    for j in range(nb):
        pts = {alo, ahi}
        for jj in (j, j + 1):
            if 0 < jj < nb:
                for e0, e1, _ in jogs[jj - 1]:
                    pts.update((e0, e1))
        pts = sorted(pts)
        for t0, t1 in zip(pts[:-1], pts[1:]):
            if t1 - t0 < 1:
                continue
            tm = (t0 + t1) / 2
            b0, b1 = bound_at(j, tm), bound_at(j + 1, tm)
            stack.append(((b0, t0, b1, t1) if cols else (t0, b0, t1, b1), not cols))
    max_tall = 2.2 + 4 * max(0.0, a.tall - 0.5) * 2
    max_wide = 2.2 + 2 * max(0.0, 0.5 - a.tall) * 2
    while stack:
        r, force = stack.pop()
        r = tuple(int(round(v)) for v in r)
        w, h = r[2] - r[0], r[3] - r[1]
        if w < 2 or h < 2:
            continue
        cov, dep = sub.cov(r)
        if cov <= 0 and max(w, h) <= a.largest * W:
            out.append((r, 0.0))
            continue
        d = dep / max(cov, 1e-6)
        t = (a.edge + (a.core - a.edge) * min(1.0, d / 0.022)) * W * rng.uniform(0.75, 1.3)
        if cov < 0.05:
            t = max(t, 3 * a.edge * W)
        if (max(w, h) <= t or max(w, h) < 0.024 * W) and max(w, h) <= a.largest * W:
            out.append((r, cov))
            continue
        if force is not None and (h if force else w) > 0.024 * W:
            vertical = not force
        elif w / h > max_wide or h < 0.012 * W:
            vertical = True
        elif h / w > max_tall or w < 0.012 * W:
            vertical = False
        else:
            vertical = w > h if rng.random() < 0.7 else w <= h
        lo, hi = (r[0], r[2]) if vertical else (r[1], r[3])
        c = int(round(lo + rng.uniform(0.3, 0.7) * (hi - lo)))   # at random: the set's cuts ignore the subject's lines
        if vertical:
            stack += [((r[0], r[1], c, r[3]), None), ((c, r[1], r[2], r[3]), None)]
        else:
            stack += [((r[0], r[1], r[2], c), None), ((r[0], c, r[2], r[3]), None)]
    return out


def overlaps(r, others, m=0):
    return any(r[0] < o[2] + m and o[0] < r[2] + m and r[1] < o[3] + m and o[1] < r[3] + m for o in others)


def cmd_cut(a):
    rng = np.random.default_rng(a.seed)
    photo = load(a.photo)
    PH, PW = photo.shape[:2]
    if abs(PW / PH - SHEET[0] / SHEET[1]) > 0.01:
        raise SystemExit(f'{a.photo} is {PW} x {PH}, not the {SHEET[0]} x {SHEET[1]} sheet\'s shape: run fit first, '
                         'or give --sheet')
    sub = Subject(photo, a.floor, a.matte, a.plate)
    W, H = PW, PH
    keep = [(k[0] * W - a.clear * W, k[1] * H - a.clear * W, k[2] * W + a.clear * W, k[3] * H + a.clear * W)
            for k in boxes(a.keep)]
    bx0, by0, bx1, by1 = sub.box[0] * W, sub.box[1] * H, sub.box[2] * W, sub.box[3] * H
    floor = sub.floor / sub.f
    notes = []
    def touches(k):                                             # the subject itself, not its box (proofs 2 and 3:
        x0, y0, x1, y1 = (int(round(v * sub.f)) for v in k)     # an empty corner of the box against a type block's
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(sub.w, x1), min(sub.h, y1)   # margin moved the picture)
        return x1 > x0 and y1 > y0 and bool(sub.solid[y0:y1, x0:x1].any())

    if any(touches(k) for k in keep):
        notes.append('PROBLEM the subject reaches into a --keep box and its clear margin: move the picture (fit --at) '
                     'or the type; the set keeps every piece 2.2 to 3.5% W short of the type')
    pad = 0.006 * W
    box_ = (int(bx0 - pad), int(max(0, by0 - pad)), int(bx1 + pad), int(min(floor, by1 + pad)))

    def leaves_at(k):
        b = argparse.Namespace(**vars(a))
        b.core, b.edge = a.core * k, a.edge * k
        return partition(sub, np.random.default_rng(a.seed), b, *box_)

    lo, hi, k = 0.3, 6.0, 1.0
    for _ in range(14):                                         # the set has 25 to 35 pieces over the subject
        leaves = leaves_at(k)
        n = sum(1 for _, c in leaves if c >= 0.10)
        if abs(n - a.pieces) <= max(2, 0.1 * a.pieces):
            break
        if n > a.pieces:
            lo = k
        else:
            hi = k
        k = (lo + hi) / 2

    best = None                                                 # of six tilings at this size, the one whose seams
    for t_ in range(6):                                         # lie least along the subject's lines, of those with
        cand = leaves if t_ == 0 else partition(sub, np.random.default_rng([a.seed, t_]), argparse.Namespace(
            **{**vars(a), 'core': a.core * k, 'edge': a.edge * k}), *box_)   # no long line of sides (no grid)
        nn = sum(1 for _, c in cand if c >= 0.10)
        if abs(nn - a.pieces) > max(3, 0.15 * a.pieces):
            continue
        rects = [r for r, c in cand if c >= 0.10]
        lt = lattice(rects, W)
        key = (lt > 0.32, on_lines(sub, rects), lt)
        if best is None or key < best[0]:
            best = (key, cand)
    if best:
        leaves = best[1]

    canvas = photo.copy()
    e = sub.erase[..., None]
    canvas = canvas * (1 - e) + sub.plate * e

    def seam_colour(x0, y0, x1, y1):
        plate = sub.plate[y0:y1, x0:x1]
        on = np.clip(sub.soft2[y0:y1, x0:x1, None] * 1.5, 0, 1)
        return plate * (1 - on) + shade(plate, 0.05 * a.seam, 1 - 0.6 * a.seam) * on

    def gapw():
        return rng.uniform(*a.gap_range) * W / 2

    pieces = []
    big_pieces = [(r, c) for r, c in leaves if c >= 0.10]
    small_pieces = [(r, c) for r, c in leaves if 0 < c < 0.10]
    panes_left = a.panes
    drifted = []
    # interior: in register, swapped, slid, or a pane
    for r, c in leaves:
        x0, y0, x1, y1 = (int(v) for v in r)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(W, x1), min(H, y1)
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        kind = None
        if c >= 0.10:
            kind = 'register'
        elif c > 0 and panes_left > a.panes // 2 and rng.random() < 0.35 and max(x1 - x0, y1 - y0) < 0.05 * W:
            kind = 'pane'                                       # small: a big empty pane ate the chapel's bell-cote
        if kind is None:
            continue
        if overlaps((x0, y0, x1, y1), keep):
            continue
        # only some sides open a gap (--gapped); the rest butt on their neighbour, a plain step where the crops part.
        # Why (round 1): a gap on every side drew a lattice of pale lines over a subject that stayed whole, "opaque
        # white seams laid over it like window mullions" (all three critics, all three of ours), where the set's
        # seams are mostly plain steps (01, 03) with a narrow pale gap here and there
        g = [gapw() if rng.random() < a.gapped else 0.0 for _ in range(4)]
        s0, t0 = int(round(x0 + g[0])), int(round(y0 + g[1]))
        s1, t1 = int(round(x1 - g[2])), int(round(y1 - (g[3] if y1 < floor - 2 else 0)))
        if s1 - s0 < 3 or t1 - t0 < 3:
            continue
        if kind == 'register' and c < 0.7 and rng.random() < a.drift * (1.4 if c < 0.4 else 0.8):
            cx = (sub.box[0] + sub.box[2]) / 2 * W
            out = 1 if (s0 + s1) / 2 > cx else -1
            dx = int(out * (0.004 + rng.random() ** 1.5 * 0.03) * W)
            dy = int(rng.uniform(-0.006, 0.006) * W)
            r2 = (s0 + dx, t0 + dy, s1 + dx, t1 + dy)
            if r2[0] > 0.02 * W and r2[2] < 0.98 * W and r2[1] > 0.02 * W and r2[3] < min(H, floor) and not overlaps(r2, keep):
                drifted.append((r2, (s0, t0)))
                continue
        canvas[y0:y1, x0:x1] = seam_colour(x0, y0, x1, y1)     # the gap round a piece that stays
        if kind == 'register' and panes_left > 0 and max(s1 - s0, t1 - t0) < 0.05 * W and \
                rng.random() < (0.25 if c < 0.3 else 0.03):
            kind = 'pane'
        if kind == 'register':
            # most pieces hold their crop shifted, enlarged or taken from elsewhere, so the outline jogs at nearly every
            # seam while the subject still reads (proof 2: 19 of 25 in register, "nothing moved", where the set's
            # panes each hold "a crop that is shifted, enlarged or taken from elsewhere")
            u = rng.random()
            if u < a.swaps:
                kind = 'swap' if c > 0.4 and (s1 - s0) < 0.11 * W else 'slide'
            elif u < a.swaps + a.scales:
                kind = 'scale'
            elif u < a.swaps + a.scales + a.slides:
                kind = 'slide'
        if kind == 'pane':
            panes_left -= 1
        pieces.append(draw_piece(canvas, photo, sub, rng, a, kind, (s0, t0, s1, t1), 'inside'))

    inner = [p['px'] for p in pieces]
    for r2, (sx, sy) in drifted:
        if overlaps(r2, inner, 0.002 * W) or overlaps(r2, [p['px'] for p in pieces if p['where'] == 'drift'], 0.002 * W):
            continue
        x0, y0, x1, y1 = r2
        patch = photo[sy:sy + (y1 - y0), sx:sx + (x1 - x0)].copy()
        nr = light_rims(patch, sub.plate[y0:y1, x0:x1], rng, W, a.rims)
        canvas[y0:y1, x0:x1] = patch
        pieces.append({'kind': 'drift', 'where': 'drift', 'rims': nr, 'px': (int(x0), int(y0), int(x1), int(y1)),
                       'box': [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)],
                       'src': [round(sx / W, 4), round(sy / H, 4)]})
    # the outline, row by row, from the pieces as cut
    ib = (min(p[0] for p in inner), min(p[1] for p in inner), max(p[2] for p in inner), max(p[3] for p in inner)) \
        if inner else (bx0, by0, bx1, by1)

    def side_x(y0, y1, left):
        xs = [p[0] if left else p[2] for p in inner if p[1] < y1 and p[3] > y0]
        if not xs:
            return ib[0] if left else ib[2]
        return min(xs) if left else max(xs)

    def top_y(x0, x1):
        ys = [p[1] for p in inner if p[0] < x1 and p[2] > x0]
        return min(ys) if ys else ib[1]

    reach = dict(zip(('left', 'right', 'up', 'down'), a.reach))
    sides = ['left', 'right', 'up', 'down']
    lean = rng.uniform(0.3, 0.7)                                # one flank fuller (02 and 03 lean left, 04 right)
    weights = np.array([0.84 * lean, 0.84 * (1 - lean), 0.12 if reach['up'] > 0.004 else 0,
                        0.04 if reach['down'] > 0.004 else 0])
    weights /= weights.sum()
    focus = {s_: list(rng.uniform(0.12, 0.72, int(rng.integers(1, 3)))) for s_ in ('left', 'right')}
    n_past = sum(1 for p in pieces if p['where'] == 'drift' and sub.cov(p['px'])[0] < 0.02)
    n_slivers, n_panes = a.slivers, panes_left
    kinds = ['sliver'] * n_slivers + ['pane'] * n_panes
    kinds += ['picture'] * max(0, a.fringe - n_past - len(kinds))
    rng.shuffle(kinds)
    placed = []
    m_edge = 0.02 * W
    far = ['left', 'right']                                     # each side's first piece lands near its reach
    got_block = False
    for kind in kinds:
        # each piece's size is drawn once, then shrinks only if it can't find room: redrawn at every try, the big ones
        # never landed and the fringe came out all small (specks to blocks: the set's isolated pieces run from 0.3 to
        # 0.9% W up to 8.7 to 13.8% W)
        ar = math.exp(rng.uniform(math.log(0.33), math.log(1.5)))          # w / h: the set's median 0.37 to 1.13
        size0 = W * min(0.13 * math.sqrt(min(ar, 1 / ar)), max(0.004, math.exp(rng.normal(math.log(0.021), 0.8))))
        if kind == 'pane':                                      # the set's empty panes on the sky: 0.069 W long at
            size0 = min(size0, 0.068 * W / math.sqrt(max(ar, 1 / ar)))   # most (01's 74 x 38 px; proof 3's 0.098 W
                                                                # one read as "a large blank sky-blue box")
        block = kind == 'picture' and not got_block             # the fringe's largest is a block of the subject, 0.087
        if block:                                               # to 0.13 W long (the set's 8.7 to 13.8% W), near it
            size0 = W * rng.uniform(0.087, 0.13) / math.sqrt(max(ar, 1 / ar))
        for _try in range(80):
            forced = far[0] if far and kind != 'sliver' and not block and _try < 60 else None
            side = forced or sides[rng.choice(4, p=weights)]
            lim = reach[side] * W
            if lim < 2:
                continue
            u = rng.uniform(0.93, 1.0) if forced else rng.random() ** 1.9
            shrink = 1 - 0.5 * u
            if kind == 'sliver':
                sw = max(2, int(round(rng.choice([1, 1, 2, 2, 2, 3, 3, 4, 5, 6, 8]) * W / 1080)))
                sl = int(W * math.exp(rng.uniform(math.log(0.015), math.log(0.13))))
                pw, ph = sw, sl                                 # upright, as fragment-photography.md says (a flat one read as a bar)
            else:
                size = size0 * (0.8 + 0.2 * shrink) * (0.9 ** max(0, (_try - 30) // 8))
                pw, ph = max(4, int(size * math.sqrt(ar))), max(4, int(size / math.sqrt(ar)))
            g0 = 0.004 * W
            if side in ('left', 'right'):
                span = ib[3] - ib[1]
                if rng.random() < 0.7:                          # most gather round a height or two: a cloud, not a column
                    f_ = focus[side][int(rng.integers(len(focus[side])))]
                    yc = ib[1] + span * float(np.clip(rng.normal(f_, 0.12), 0.02, 0.98))
                else:
                    yc = ib[1] + span * (0.5 + 0.42 * (rng.random() + rng.random() - 1))
                y0 = int(yc - ph / 2)
                edge_x = side_x(y0, y0 + ph, side == 'left')
                if side == 'left':                              # the far edge lands between the outline and the reach
                    far_x = edge_x - g0 - u * max(0.0, edge_x - g0 - (ib[0] - lim))
                    x0 = int(min(far_x, edge_x - g0 - pw))
                else:
                    far_x = edge_x + g0 + u * max(0.0, ib[2] + lim - edge_x - g0)
                    x0 = int(max(far_x - pw, edge_x + g0))
            else:
                xc = ib[0] + (ib[2] - ib[0]) * (0.5 + 0.45 * (rng.random() + rng.random() - 1))
                x0 = int(xc - pw / 2)
                ty = top_y(x0, x0 + pw)
                if side == 'up':
                    far_y = ty - g0 - u * max(0.0, ty - g0 - (ib[1] - lim))
                    y0 = int(min(far_y, ty - g0 - ph))
                else:
                    y0 = int(ib[3] + g0 + u * max(0.0, lim - g0 - ph))
            r = (x0, y0, x0 + pw, y0 + ph)
            if r[0] < ib[0] - reach['left'] * W or r[2] > ib[2] + reach['right'] * W or \
                    r[1] < ib[1] - max(reach['up'], 0.004) * W or r[3] > ib[3] + reach['down'] * W + (ib[3] - ib[1]):
                continue
            if r[0] < m_edge or r[1] < m_edge or r[2] > W - m_edge or r[3] > min(H - m_edge, floor - 2):
                continue
            if overlaps(r, keep) or overlaps(r, inner, 0.003 * W) or overlaps(r, placed, 0.004 * W) or \
                    overlaps(r, [p['px'] for p in pieces if p['where'] == 'drift'], 0.003 * W):
                continue
            placed.append(r)
            pieces.append(draw_piece(canvas, photo, sub, rng, a, kind, r, side))
            if forced:
                far.pop(0)
            if block:
                got_block = True
            break

    if a.wobble > 0:
        canvas = wobble(canvas, rng, a.wobble)
    if a.soften > 0:
        canvas = soften_edges(canvas, pieces, a.soften)
    save(canvas, a.out)
    rec = record(pieces, sub, W, H, a, keep, notes)
    with open(os.path.splitext(a.out)[0] + '.json', 'w') as f:
        json.dump(rec, f, indent=1)
    if a.debug:
        debug(canvas, pieces, a.debug)
    s = rec['summary']
    print(f"{a.out}: {s['inside']} pieces inside the outline ({s['swaps']} swapped, {s['slides']} slid, "
          f"{s['panes_inside']} panes), {s['fringe']} past it ({s['slivers']} slivers, {s['panes_fringe']} panes); "
          f"reach left {s['reach'][0]:.3f}, right {s['reach'][1]:.3f}, up {s['reach'][2]:.3f}, down {s['reach'][3]:.3f} W; "
          f"largest {s['largest']:.3f} W, typical {s['typical']:.3f} W; seed {a.seed}")
    for n in rec['problems']:
        print(n)


def draw_piece(canvas, photo, sub, rng, a, kind, r, where):
    x0, y0, x1, y1 = r
    W, H = sub.PW, sub.PH
    w, h = x1 - x0, y1 - y0
    src = None
    if kind in ('register', 'slide'):
        dx = dy = 0
        if kind == 'slide':
            s = rng.uniform(*a.shift) * W / 1080                  # 4 to 12 px at 1080: the outline steps at the seam
            # (the set's jumps across a seam: 5 to 9 px on 02's barn, 3 to 24 on 03; round 1's 3 to 8 vanished in
            # foliage and sails, "no misregistration")
            ang = rng.uniform(0, 2 * math.pi)
            dx, dy = int(round(s * math.cos(ang))), int(round(s * math.sin(ang)))
        sx0, sy0 = min(max(0, x0 + dx), W - w), min(max(0, y0 + dy), H - h)
        src = (sx0, sy0)
        patch = photo[sy0:sy0 + h, sx0:sx0 + w].copy()
        sky = 1 - sub.soft2[sy0:sy0 + h, sx0:sx0 + w, None]
        dL = rng.uniform(-0.01, 0.01)
        patch = patch * (1 - sky) + shade(patch, dL, 0.95) * sky
    elif kind == 'scale':
        # its own crop enlarged 1.1 to 1.35 times about a point near its middle (01's foliage at other scales, 03's
        # balcony repeated at other offsets)
        k = rng.uniform(*a.enlarge)
        sw_, sh_ = max(2, int(round(w / k))), max(2, int(round(h / k)))
        cx_ = (x0 + x1) / 2 + rng.uniform(-0.12, 0.12) * w
        cy_ = (y0 + y1) / 2 + rng.uniform(-0.12, 0.12) * h
        sx0 = int(np.clip(round(cx_ - sw_ / 2), 0, W - sw_))
        sy0 = int(np.clip(round(cy_ - sh_ / 2), 0, H - sh_))
        src = (sx0, sy0)
        patch = resize(photo[sy0:sy0 + sh_, sx0:sx0 + sw_], w, h)
        sky = 1 - resize_mask(sub.soft2[sy0:sy0 + sh_, sx0:sx0 + sw_], w, h)[..., None]
        patch = patch * (1 - sky) + shade(patch, rng.uniform(-0.01, 0.01), 0.95) * sky
    elif kind in ('swap', 'picture'):
        # from near where it lies, so the outline repeats locally and no landmark is copied across the subject (round
        # 1: a swapped or fringe crop of the whole lantern read as "an obvious pasted duplicate" to all three critics;
        # two makers threw out seeds that doubled a trunk or a lantern)
        if kind == 'swap':
            # a crop that holds an edge and some sky (cover 0.45 to 0.9), from near it: a crop of the subject's
            # inside swapped into its inside is invisible on foliage, stone or glass (round 1: "the tree is intact")
            src = pick_source(sub, rng, w, h, y0, near_x=x0, spread=(2.0 * w, 2.0 * h), band=(0.45, 0.9),
                              middle=True)
        else:
            src = pick_source(sub, rng, w, h, y0, middle=True)
        patch = photo[src[1]:src[1] + h, src[0]:src[0] + w].copy()
        if kind == 'picture':
            sky = 1 - sub.soft2[src[1]:src[1] + h, src[0]:src[0] + w, None]
            patch = patch * (1 - sky) + shade(patch, rng.uniform(0.0, 0.025), 0.95) * sky
    elif kind == 'pane':
        # sky from higher up: 13 to 25 grey levels darker than the sky beside it (OKLab L 0.04 to 0.075), its own
        # gradient and noise kept (01's panes sit 30 to 32 levels under the sky, 02's 13; proof 1's, lighter, read as
        # tinted; round 1's, 19 to 22 levels down, as "flat matte grey-blue filler squares")
        patch = shade(sub.plate[y0:y1, x0:x1], -rng.uniform(0.04, 0.075), rng.uniform(1.0, 1.12))
        if where == 'inside':
            # a pane over the subject is glass: the subject shows through it (02's panes over the cypress). Round 1's
            # opaque ones inside a crown read as "failed loads", "UI placeholders", "missing images"
            k = rng.uniform(0.45, 0.65)
            patch = photo[y0:y1, x0:x1] * (1 - k) + patch * k
        # a pane 0.04 W or longer is always framed by the light hairline (02's: "an empty pane a shade darker than
        # the sky with a light hairline along its edges"; 01's 74 px one held a faint cloud): proof 3's, 0.098 W and
        # bare, read as "a large blank sky-blue box"
        pane_rim = 0
        if max(w, h) >= 0.04 * W:                               # two or three of its sides, as 02's (top and left):
            only = [int(v) for v in rng.permutation(4)[:int(rng.integers(2, 4))]]   # proof 2's 0.086 W pane framed
            pane_rim = light_rims(patch, sub.plate[y0:y1, x0:x1], rng, W, 1.0, only)  # all round read as "a flat box
        elif rng.random() < a.rim:                                                   # with a 1-px keyline"
            pane_rim = light_rims(patch, sub.plate[y0:y1, x0:x1], rng, W, 1.0)
    elif kind == 'sliver':
        t = max(1, round(W / 1080))
        src = pick_source(sub, rng, w, h, y0, solid=0.8, middle=True)
        cut_ = photo[src[1]:src[1] + h, src[0]:src[0] + w].copy()
        if rng.random() < 0.5:
            # a light hairline that still holds a slice of the subject (02, 03): proof 2's, the sky made near white,
            # were "flat white bars of even tone" (0.3 grey levels along them; the set's light ones 1.5 to 4.6)
            k = rng.uniform(0.3, 0.45)
            patch = shade(sub.plate[y0:y1, x0:x1], rng.uniform(0.14, 0.22), 0.25) * (1 - k) + cut_ * k
        else:                                                   # the subject's, with a light lip (01's, 03's pairs)
            patch = cut_
            if w <= h:
                side = np.s_[:, :t] if rng.random() < 0.5 else np.s_[:, -t:]
            else:
                side = np.s_[:t, :] if rng.random() < 0.5 else np.s_[-t:, :]
            patch[side] = shade(sub.plate[y0:y1, x0:x1][side], rng.uniform(0.12, 0.2), 0.3)
    nr = 0
    if kind == 'picture':
        nr = light_rims(patch, sub.plate[y0:y1, x0:x1], rng, W, a.rims)
    elif kind == 'pane':
        nr = -1
    canvas[y0:y1, x0:x1] = patch
    out = {'kind': kind, 'where': where, 'rims': nr, 'px': (int(x0), int(y0), int(x1), int(y1)),
           'box': [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)],
           'src': [round(src[0] / W, 4), round(src[1] / H, 4)] if src else None}
    if kind == 'pane':
        out['pane_rim'] = pane_rim
    return out


def light_rims(patch, plate, rng, W, share, only=None):
    """Some sides catch light: a 1 px line (at 1080) of the sky beside it made lighter (+8 to +32 grey levels, OKLab L
    +0.03 to +0.10) and near neutral, on each side with chance share. The set: 7 of 74 isolated piece sides on 01, 30
    of 64 on 02, 10 of 68 on 03, one piece on 04. Returns how many sides it drew."""
    t = max(1, round(W / 1080))
    if patch.shape[0] <= 2 * t or patch.shape[1] <= 2 * t:
        return 0
    n = 0
    dL = rng.uniform(0.03, 0.10)
    for i, sl in enumerate((np.s_[:t, :], np.s_[-t:, :], np.s_[:, :t], np.s_[:, -t:])):
        if (i in only) if only is not None else rng.random() < share:
            patch[sl] = shade(plate[sl], dL, 0.5)
            n += 1
    return n


def pick_source(sub, rng, w, h, near_y, solid=0.6, near_x=None, spread=None, band=None, middle=False):
    """A crop of the subject: the first of 60 draws at least `solid` covered, or with `band` (lo, hi) the first whose
    cover lies in it (a crop that holds an edge of the subject and some sky). `middle` keeps it off the top and the
    foot of the subject (its lantern or spire, its trunk or door): round 1's fringe copy of the whole lantern read as
    "an obvious pasted duplicate", and a swap beside the trunk doubled it."""
    W, H = sub.PW, sub.PH
    bx0, by0, bx1, by1 = sub.box[0] * W, sub.box[1] * H, sub.box[2] * W, min(sub.box[3] * H, sub.floor / sub.f)
    if middle:
        span = by1 - by0
        by0, by1 = by0 + 0.2 * span, by1 - 0.15 * span
    best, best_c = None, -1
    for _ in range(60):
        if near_x is None:
            x = int(rng.uniform(bx0, max(bx0 + 1, bx1 - w)))
            y = int(np.clip(near_y + rng.normal(0, 0.15 * H), by0, max(by0 + 1, by1 - h)))
        else:
            x = int(np.clip(near_x + rng.normal(0, spread[0]), bx0, max(bx0 + 1, bx1 - w)))
            y = int(np.clip(near_y + rng.normal(0, spread[1]), by0, max(by0 + 1, by1 - h)))
        x, y = min(max(0, x), W - w), min(max(0, y), H - h)
        c, _ = sub.cov((x, y, x + w, y + h))
        if band is not None:
            if band[0] <= c <= band[1]:
                return x, y
            c = -abs(c - (band[0] + band[1]) / 2)
        elif c >= solid:
            return x, y
        if c > best_c:
            best, best_c = (x, y), c
    return best


def wobble(canvas, rng, amp):
    """Every straight edge wanders a hair, as a generated picture's do: the whole cut layer resampled through a smooth
    random shift of `amp` px at 1080 (std each way), changing over about 1% W. Why (proof 2): its cut edges sat on
    dead-straight lines (0.035 px off a line fitted along each, the median) where the set's wander 0.10 to 0.35 px, and
    its critic called them "razor-sharp", the set's "soft and uneven"."""
    H, W = canvas.shape[:2]
    s = W / 1080
    step = max(6, int(round(0.01 * W)))
    gh, gw = H // step + 3, W // step + 3
    fields = []
    for _ in range(2):
        n = rng.normal(0, 1, (gh, gw)).astype(np.float32)
        f = np.asarray(Image.fromarray(n, mode='F').resize((gw * step, gh * step), Image.BICUBIC))[:H, :W]
        fields.append(f / (f.std() + 1e-6) * amp * s)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sy = np.clip(yy + fields[0], 0, H - 1.001)
    sx = np.clip(xx + fields[1], 0, W - 1.001)
    y0, x0 = np.floor(sy).astype(np.int32), np.floor(sx).astype(np.int32)
    fy, fx = (sy - y0)[..., None], (sx - x0)[..., None]
    return (canvas[y0, x0] * (1 - fy) * (1 - fx) + canvas[y0 + 1, x0] * fy * (1 - fx)
            + canvas[y0, x0 + 1] * (1 - fy) * fx + canvas[y0 + 1, x0 + 1] * fy * fx)


def soften_edges(canvas, pieces, sigma):
    """A hair of softness on the cut edges only (sigma in px at 2x), as a picture's cuts come through a JPEG."""
    from PIL import ImageFilter
    im = Image.fromarray((np.clip(canvas, 0, 1) * 255 + 0.5).astype(np.uint8))
    blur = np.asarray(im.filter(ImageFilter.GaussianBlur(sigma)), np.float32) / 255
    ring = np.zeros(canvas.shape[:2], bool)
    for p in pieces:
        x0, y0, x1, y1 = p['px']
        for sl in (np.s_[y0 - 1:y0 + 2, x0 - 1:x1 + 1], np.s_[y1 - 2:y1 + 1, x0 - 1:x1 + 1],
                   np.s_[y0 - 1:y1 + 1, x0 - 1:x0 + 2], np.s_[y0 - 1:y1 + 1, x1 - 2:x1 + 1]):
            ring[sl] = True
    out = canvas.copy()
    out[ring] = blur[ring]
    return out


def on_lines(sub, rects, thr=2.0):
    """The share of the seams inside the subject that lie along a line of the photograph (an eave, a sill, a floor, a
    window's edge): for each side of a piece over the subject with the subject beyond it too, the photograph's mean
    gradient across that side (within 1 px at 540 either way, the most of the three) against its mean over the subject.
    Over thr the side traces a line. Why (proof 3): its seams ran along the signal box's eave, window band and floor
    line, so "the brick courses and the arched window stay whole", where the set's cuts cross the subject's features
    (03's strips run through the tower's floors)."""
    f = sub.f
    solid = sub.solid
    base_x = float(sub.gx[solid].mean()) + 1e-6
    base_y = float(sub.gy[solid].mean()) + 1e-6
    h, w = solid.shape
    on = n = 0
    for x0, y0, x1, y1 in rects:
        X0, Y0, X1, Y1 = x0 * f, y0 * f, x1 * f, y1 * f
        if X1 - X0 < 3 or Y1 - Y0 < 3:
            continue
        ya, yb = int(round(Y0 + 0.15 * (Y1 - Y0))), int(round(Y1 - 0.15 * (Y1 - Y0)))
        xa, xb = int(round(X0 + 0.15 * (X1 - X0))), int(round(X1 - 0.15 * (X1 - X0)))
        for pos, vertical, out in ((X0, True, -1), (X1, True, 1), (Y0, False, -1), (Y1, False, 1)):
            c = int(round(pos))
            beyond = c + 3 * out
            if vertical:
                if not (0 <= beyond < w) or yb <= ya or solid[ya:yb, beyond].mean() < 0.6:
                    continue
                v = max(float(sub.gx[ya:yb, k].mean()) for k in range(max(0, c - 1), min(w, c + 2))) / base_x
            else:
                if not (0 <= beyond < h) or xb <= xa or solid[beyond, xa:xb].mean() < 0.6:
                    continue
                v = max(float(sub.gy[k, xa:xb].mean()) for k in range(max(0, c - 1), min(h, c + 2))) / base_y
            n += 1
            on += v > thr
    return round(on / n, 3) if n else 0.0


def lattice(rects, W):
    """The longest line the pieces' sides make together, as a share of W: sides within 0.25% W of one line, run on
    across gaps of up to 1% W (a crossing seam), leaving out the pieces' feet on the floor (the subject stands on the
    ground in a line, in the set too). A seam beside one big piece is as long as its side (up to --largest, 0.15 W); a
    longer line runs through several rows or columns. Proof 2's 0.1 W columns stood in line for 0.41 W and proof 1's
    for 0.49 W, both read as a grid; the pinwheel tiling gives 0.28 to 0.36 W."""
    if not rects:
        return 0.0
    tol, bridge = 0.0025 * W, 0.01 * W
    foot = max(r[3] for r in rects)
    best = 0.0
    for axis in (0, 1):
        segs = []
        for x0, y0, x1, y1 in rects:
            if axis == 0:
                segs += [(x0, y0, y1), (x1, y0, y1)]
            else:
                segs += [(y0, x0, x1)] + ([(y1, x0, x1)] if foot - y1 > tol else [])
        for pos, _, _ in segs:
            iv = sorted((s[1], s[2]) for s in segs if abs(s[0] - pos) <= tol)
            cs, ce = iv[0]
            for a_, b_ in iv[1:]:
                if a_ <= ce + bridge:
                    ce = max(ce, b_)
                else:
                    best, cs, ce = max(best, ce - cs), a_, b_
            best = max(best, ce - cs)
    return round(best / W, 4)


def record(pieces, sub, W, H, a, keep, notes):
    for p in pieces:
        if p['where'] == 'drift':
            c, _ = sub.cov(p['px'])
            p['where'] = 'past' if c < 0.02 else 'inside'
    inside = [p for p in pieces if p['where'] == 'inside']
    fringe = [p for p in pieces if p['where'] != 'inside']
    ins = [p['px'] for p in inside if p['kind'] != 'drift'] or [(sub.box[0] * W, sub.box[1] * H, sub.box[2] * W, sub.box[3] * H)]
    ib = (min(p[0] for p in ins), min(p[1] for p in ins), max(p[2] for p in ins), max(p[3] for p in ins))
    reach = [0.0, 0.0, 0.0, 0.0]
    for p in fringe:
        x0, y0, x1, y1 = p['px']
        reach[0] = max(reach[0], (ib[0] - x0) / W)
        reach[1] = max(reach[1], (x1 - ib[2]) / W)
        reach[2] = max(reach[2], (ib[1] - y0) / W)
        reach[3] = max(reach[3], (y1 - ib[3]) / W)
    sides = [max((p['px'][2] - p['px'][0]), (p['px'][3] - p['px'][1])) / W for p in pieces if p['kind'] != 'sliver']
    k2 = (1080 / W) ** 2
    out_w = [(p['px'][2] - p['px'][0]) / W for p in fringe
             if (p['px'][2] - p['px'][0]) * (p['px'][3] - p['px'][1]) * k2 >= 40 and p['kind'] != 'sliver']
    inner = [p for p in inside if p['kind'] != 'pane']
    s = {
        'inside': len(inside), 'fringe': len(fringe),
        'swaps': sum(p['kind'] == 'swap' for p in inside), 'slides': sum(p['kind'] == 'slide' for p in inside),
        'scales': sum(p['kind'] == 'scale' for p in inside),
        'moved': round(sum(p['kind'] in ('swap', 'slide', 'scale', 'drift') for p in inner) / max(1, len(inner)), 3),
        'lattice': lattice([p['px'] for p in inside], W),
        'on_lines': on_lines(sub, [p['px'] for p in inside if p['kind'] != 'pane']),
        'panes_inside': sum(p['kind'] == 'pane' for p in inside), 'panes_fringe': sum(p['kind'] == 'pane' for p in fringe),
        'slivers': sum(p['kind'] == 'sliver' for p in fringe),
        'pane_largest': round(max((max(p['px'][2] - p['px'][0], p['px'][3] - p['px'][1]) / W for p in pieces
                                   if p['kind'] == 'pane'), default=0), 4),
        'pane_bare': sum(1 for p in pieces if p['kind'] == 'pane' and p.get('pane_rim', 0) == 0
                         and max(p['px'][2] - p['px'][0], p['px'][3] - p['px'][1]) >= 0.04 * W),
        'reach': [round(v, 4) for v in reach],
        'rim_share': round(sum(max(0, p.get('rims', 0)) for p in fringe if p['kind'] in ('picture', 'drift'))
                           / max(1, 4 * sum(1 for p in fringe if p['kind'] in ('picture', 'drift'))), 3),
        'fringe_long': [round(min((max(p['px'][2] - p['px'][0], p['px'][3] - p['px'][1]) / W for p in fringe
                                   if p['kind'] in ('picture', 'drift', 'pane')), default=0), 4),
                        round(max((max(p['px'][2] - p['px'][0], p['px'][3] - p['px'][1]) / W for p in fringe
                                   if p['kind'] in ('picture', 'drift', 'pane')), default=0), 4)],
        'largest': round(max(sides), 4) if sides else 0, 'typical': round(float(np.median(out_w)), 4) if out_w else 0,
        'cloud': [round(min(p['px'][0] for p in pieces) / W, 4), round(min(p['px'][1] for p in pieces) / H, 4),
                  round(max(p['px'][2] for p in pieces) / W, 4), round(max(p['px'][3] for p in pieces) / H, 4)]
        if pieces else None,
    }
    probs = list(notes)
    lo, hi = SET['fringe']
    if not lo <= s['fringe'] <= hi:
        probs.append(f"PROBLEM {s['fringe']} pieces past the outline: the set has {lo} to {hi} (--fringe; room may be "
                     'short: a --keep box or the floor too near the subject)')
    for i, (name, rng_) in enumerate((('left', SET['reach_side']), ('right', SET['reach_side']), ('up', SET['reach_up']),
                                      ('down', SET['reach_down']))):
        if reach[i] > rng_[1] + 0.005:
            probs.append(f"PROBLEM the fringe reaches {reach[i]:.3f} W {name}: the set's {rng_[0]} to {rng_[1]}")
    if max(reach[0], reach[1]) < SET['reach_side'][0]:
        probs.append(f"PROBLEM the fringe reaches only {max(reach[0], reach[1]):.3f} W to the sides: the set's 0.05 to 0.14")
    if s['largest'] and not SET['largest'][0] <= s['largest'] <= SET['largest'][1] + 0.01:
        probs.append(f"PROBLEM the largest piece is {s['largest']:.3f} W: the set's 0.056 to 0.161 (--core)")
    if s['typical'] and not 0.013 <= s['typical'] <= 0.031:
        probs.append(f"PROBLEM the pieces past the outline are {s['typical']:.3f} W wide (median): the set's 0.016 to 0.027")
    if s['rim_share'] == 0:
        probs.append('PROBLEM no side of a piece past the outline catches light: the set\'s pieces carry a light 1 px rim '
                     'on 2 to 47% of their sides (--rims)')
    lo_, hi_ = 25, 35
    if not lo_ <= s['inside'] <= hi_:
        probs.append(f"PROBLEM {s['inside']} pieces over the subject: the set has 25 to 35 (--pieces)")
    if s['moved'] < 0.6:
        probs.append(f"PROBLEM {s['moved']:.0%} of the pieces over the subject hold a shifted, enlarged or swapped crop: "
                     'at 60% or more the outline jogs at nearly every seam, as the set\'s does (--slides, --scales, --swaps)')
    if s['lattice'] > 0.38:
        probs.append(f"PROBLEM the pieces' sides stand in one line for {s['lattice']:.3f} W: a grid (proof 2's columns, "
                     "0.41 W, and proof 1's, 0.49 W, read as one; this tiling gives 0.28 to 0.36). Cut again with "
                     'another --seed')
    if s['on_lines'] > 0.15:
        probs.append(f"PROBLEM {s['on_lines']:.0%} of the seams inside the subject lie along its own lines (eaves, sills, "
                     "floors, a window's edge): the cut traces it, where the set's cuts cross its features (proof 3's "
                     '0.27 read "the brick courses and the arched window stay whole"; this tiling gives 0.04 to 0.19). '
                     'Cut again with another --seed')
    if s['pane_largest'] > 0.07:
        probs.append(f"PROBLEM an empty pane is {s['pane_largest']:.3f} W long: the set's on the sky are 0.069 W at most "
                     '(proof 3\'s 0.098 W read as "a large blank sky-blue box"). Cut again')
    if s['pane_bare']:
        probs.append(f"PROBLEM {s['pane_bare']} empty pane(s) 0.04 W or longer with no light hairline: the set's big panes "
                     'are framed by one (02) or hold something (01). Cut again')
    return {'sheet': list(SHEET), 'seed': a.seed, 'photo': os.path.abspath(a.photo), 'floor': round(sub.floor / sub.h, 4), 'subject': [round(v, 4) for v in sub.box],
            'keep': [[round(v[0] / W, 4), round(v[1] / H, 4), round(v[2] / W, 4), round(v[3] / H, 4)] for v in keep],
            'settings': {k: getattr(a, k) for k in ('pieces', 'core', 'edge', 'tall', 'fringe', 'reach', 'gap_range', 'seam', 'swaps',
                                                    'slides', 'scales', 'drift', 'panes', 'slivers', 'rims', 'rim',
                                                    'wobble', 'soften', 'gapped', 'shift', 'enlarge')},
            'summary': s, 'problems': probs, 'pieces': pieces}


def debug(canvas, pieces, path):
    im = Image.fromarray((np.clip(canvas, 0, 1) * 255 + 0.5).astype(np.uint8))
    d = ImageDraw.Draw(im)
    col = {'register': (255, 40, 40), 'slide': (255, 140, 0), 'swap': (255, 230, 0), 'scale': (160, 60, 255), 'pane': (0, 230, 255),
           'picture': (40, 255, 80), 'sliver': (255, 0, 255), 'drift': (255, 255, 255)}
    for p in pieces:
        d.rectangle(p['px'], outline=col[p['kind']], width=2)
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(path)


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--sheet', default=os.environ.get('FRAG_SHEET', '1080x725'))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('fit', parents=[common])
    f.add_argument('photograph')
    f.add_argument('--out', required=True)
    f.add_argument('--focus', type=pair, default=(0.5, 0.5))
    f.add_argument('--at', type=pair, default=None)
    f.add_argument('--zoom', type=float, default=1.0)
    f.add_argument('--chroma', type=float, default=1.0)
    f.add_argument('--subject-chroma', dest='subject_chroma', type=float, default=1.0)
    f.add_argument('--soft', type=float, default=0.45)
    f.add_argument('--noise', type=float, default=1.3)
    f.add_argument('--knee', type=float, default=0.84)
    f.add_argument('--deepen', type=float, default=0.0)
    f.add_argument('--depth', type=float, default=0.0)
    f.add_argument('--lift', type=float, default=0.0)
    f.add_argument('--hue', type=float, default=None)
    f.add_argument('--fade', type=float, default=None)
    m = sub.add_parser('mask', parents=[common])
    m.add_argument('photo')
    m.add_argument('--out', required=True)
    m.add_argument('--floor', type=float)
    m.add_argument('--matte')
    k = sub.add_parser('keep', parents=[common])
    k.add_argument('dir')
    c = sub.add_parser('cut', parents=[common])
    c.add_argument('photo')
    c.add_argument('--out', required=True)
    c.add_argument('--keep', default='')
    c.add_argument('--clear', type=float, default=0.028)
    c.add_argument('--seed', type=int, default=7)
    c.add_argument('--floor', type=float)
    c.add_argument('--matte')
    c.add_argument('--plate')
    c.add_argument('--core', type=float, default=0.10)
    c.add_argument('--edge', type=float, default=0.026)
    c.add_argument('--tall', type=float, default=0.5)
    c.add_argument('--pieces', type=int, default=30)
    c.add_argument('--largest', type=float, default=0.15)
    c.add_argument('--fringe', type=int, default=30)
    c.add_argument('--reach', type=lambda t: tuple(float(v) for v in t.split(',')), default=(0.09, 0.07, 0.03, 0.0))
    c.add_argument('--gap', dest='gap_range', type=pair, default=(0.0028, 0.0056))
    c.add_argument('--seam', type=float, default=0.3)
    c.add_argument('--gapped', type=float, default=0.5)
    c.add_argument('--shift', type=pair, default=(6, 16))
    c.add_argument('--enlarge', type=pair, default=(1.15, 1.5))
    c.add_argument('--swaps', type=float, default=0.25)
    c.add_argument('--scales', type=float, default=0.2)
    c.add_argument('--slides', type=float, default=0.4)
    c.add_argument('--wobble', type=float, default=0.3)
    c.add_argument('--drift', type=float, default=0.4)
    c.add_argument('--panes', type=int, default=7)
    c.add_argument('--slivers', type=int, default=8)
    c.add_argument('--rims', type=float, default=0.15)
    c.add_argument('--rim', type=float, default=0.4)
    c.add_argument('--soften', type=float, default=0.0)
    c.add_argument('--debug')
    a = ap.parse_args()
    set_sheet(a.sheet)
    if a.cmd == 'fit':
        if a.at is None:
            a.at = a.focus
        cmd_fit(a)
    elif a.cmd == 'mask':
        cmd_mask(a)
    elif a.cmd == 'keep':
        cmd_keep(a)
    else:
        cmd_cut(a)


if __name__ == '__main__':
    main()
