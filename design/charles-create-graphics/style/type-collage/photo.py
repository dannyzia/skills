#!/usr/bin/env python3
"""Brutalist typography: a photograph prepared for one block of the sheet, the way the set prints its pictures.

    python3 -I photo.py <take.png> --size 760x520 --out <dir>/pic/a.png [--focus 0.5,0.45] [--zoom 1.0]
                       [--seed 3] [--grain 12] [--keep '#FF5102'] [--halftone 4.2 [--ink '#082BE4'] [--angle 45]]
                       [--cut [--stroke]] [--dark 0.10] [--light 0.93] [--contrast 12]

--size is the block's size in CSS px on the piece's canvas, whatever its width; the picture comes out at twice that
(the kit renders at 2x) and goes in the block as <img class="tc-pic" src="pic/a.png">, filling it. --focus is the point of the take to keep
in the block (fractions of its width and height) and --zoom how far to enlarge round it (1 = the take just covers
the block). What it does, in order, each from the set's measurements at 1080 px wide:

  grade     neutral black and white (the set's photographs: chroma under 0.025 on nine of ten), its tones stretched so
            the darkest 1% land at --dark and the lightest 1% at --light (sRGB 0..1; the set's photographs run from L
            0.10 to 0.23 in their darkest 5% to 0.92 to 0.98 in their brightest 1%), warmed a hair toward the stock
            (C 0.006 to 0.012, hue 63 to 79, as the set's are)
  contrast  pushed to a hard print's contrast (proof 3's critic: "smooth grey plus noise", where the set's are "pushed
            to photocopy or halftone contrast"): an S-curve round the take's own middle grey. Measured at 1080 on each
            photograph's neutral pixels, the set keeps 13 to 45% of them in the middle greys, L 0.35 to 0.65 (median
            16; 03's sumo and 10's track the most), and the plain stretch kept 40 to 50% on all three proofs. --contrast
            12 (the default) brought two generated takes to 17 and 28%, and proof 3's page to 30% through the blind
            set's file history (check.py photo_mid); 0 is the plain stretch, and a halftone's default
  grain     film grain, strongest in the middle tones: --grain 12 measures about 14 on the plain greys at 1080 through
            check.py (the set's photographs 8.6 to 19.7 by probe; 14.2 and 16.3 where check.py can measure them;
            always grainier than the stock's 4 to 7)
  --keep    the spot ink enters the photograph (four of ten): the one object the take shows in colour (ask the model
            for it, type-collage-pictures.md) is recoloured in the ink, keeping its own light and shade, and everything else is grey
  --halftone  a coarse dot screen instead of tone (five of ten, each in one cell): dots of --ink (default black) at
            PITCH px at 1080 (the set's 3.3 to 6.1) and --angle, on --paper (the block's colour as the CSS sets it;
            the cream by default). A fine screen through a main photograph (two of ten) is PITCH 2.6
  --cut     a cut-out: the take's plain ground (its border colour, flood-filled) becomes transparent, so the object
            sits on the block's ground or crosses into the next block (five of ten), straight on it, with no rim.
            --stroke rings the object in white: never on a silhouette (proof 1's critic: "a 2-3 px white sticker halo";
            check.py prints a PROBLEM). The set's white hairlines (four of ten) run along straight cuts between blocks:
            draw those with the CSS's .tc-stroke on the block
  --keep-chroma  how coloured a pixel of the take must be to take the ink (default 0.07): lower it to 0.035 when the
            object's shaded side stays grey
"""
import argparse
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

LUMA = np.array([0.299, 0.587, 0.114])


def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


M1 = np.array([[0.4122214708, 0.2119034982, 0.0883024619], [0.5363325363, 0.6806995451, 0.2817188376],
               [0.0514459929, 0.1073969566, 0.6299787005]])
M2 = np.array([[0.2104542553, 1.9779984951, 0.0259040371], [0.7936177850, -2.4285922050, 0.7827717662],
               [-0.0040720468, 0.4505937099, -0.8086757660]])


def to_lab(rgb01):
    return np.cbrt(srgb_to_lin(rgb01) @ M1) @ M2


def from_lab(lab):
    lms = lab @ np.linalg.inv(M2)
    return lin_to_srgb((lms ** 3) @ np.linalg.inv(M1))


def hexrgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def cover(im, W, H, focus, zoom):
    s = max(W / im.width, H / im.height) * zoom
    big = im.resize((max(W, round(im.width * s)), max(H, round(im.height * s))), Image.LANCZOS)
    fx, fy = focus
    x0 = int(np.clip(fx * big.width - W / 2, 0, big.width - W))
    y0 = int(np.clip(fy * big.height - H / 2, 0, big.height - H))
    return big.crop((x0, y0, x0 + W, y0 + H))


def grain_field(rng, H, W, sigma_px):
    n = rng.standard_normal((H, W)).astype(np.float32)
    im = Image.fromarray(((n * 32) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma_px))
    a = np.asarray(im, np.float32) - 128
    return a / (a.std() + 1e-6)


def matte(rgb, tol):
    """The take's plain ground, flood-filled from its border: True where the object is."""
    lab = to_lab(rgb)
    H, W = lab.shape[:2]
    border = np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    ref = np.median(border, axis=0)
    near = np.linalg.norm(lab - ref, axis=2) < tol
    bg = np.zeros((H, W), bool)
    q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if near[y, x] and not bg[y, x]:
                bg[y, x] = True; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if near[y, x] and not bg[y, x]:
                bg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v, u = y + dy, x + dx
            if 0 <= v < H and 0 <= u < W and near[v, u] and not bg[v, u]:
                bg[v, u] = True; q.append((v, u))
    obj = ~bg
    # close small holes and smooth the edge a hair
    m = Image.fromarray((obj * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    return np.asarray(m.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('take')
    ap.add_argument('--size', required=True, help='the block, WxH in CSS px')
    ap.add_argument('--out', required=True)
    ap.add_argument('--focus', default='0.5,0.5')
    ap.add_argument('--zoom', type=float, default=1.0)
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--grain', type=float, default=12.0, help='noise at 1080 on the plain parts (the set 8.6 to 19.7)')
    ap.add_argument('--dark', type=float, default=0.10, help='where the darkest 1%% lands, sRGB 0..1')
    ap.add_argument('--light', type=float, default=0.93, help='where the lightest 1%% lands, sRGB 0..1')
    ap.add_argument('--contrast', type=float, help='the S-curve that thins the middle greys (0 = a plain stretch; '
                    'default 12, and 0 with --halftone, whose dots carry the contrast); the set keeps 13 to 45%% of a '
                    'photograph in the middle greys (L 0.35 to 0.65), median 16; a take that is mostly a middle grey '
                    '(a wall, an overcast street) takes up to 16')
    ap.add_argument('--keep', help='the spot ink for the one coloured object, e.g. "#FF5102"')
    ap.add_argument('--keep-chroma', type=float, default=0.07, help='how coloured the take must be to count as the object')
    ap.add_argument('--halftone', type=float, help='dot pitch in px at 1080 (coarse 3.3 to 6.1, fine 2.6)')
    ap.add_argument('--ink', default='#0C0B0A', help='the halftone\'s ink')
    ap.add_argument('--angle', type=float, default=45)
    ap.add_argument('--paper', default='#F8EFE2', help='the halftone\'s ground, its block\'s colour as the CSS sets it '
                    '(the cream by default); "none" leaves it transparent')
    ap.add_argument('--cut', action='store_true')
    ap.add_argument('--cut-tol', type=float, default=0.06, help='how far from the ground colour still counts as ground (OKLab)')
    ap.add_argument('--stroke', action='store_true')
    a = ap.parse_args()
    if a.contrast is None:
        a.contrast = 0.0 if a.halftone else 12.0

    W, H = (int(v) * 2 for v in a.size.lower().split('x'))
    im = cover(Image.open(a.take).convert('RGB'), W, H, [float(v) for v in a.focus.split(',')], a.zoom)
    rgb = np.asarray(im, np.float64) / 255
    rng = np.random.default_rng(a.seed)

    alpha = matte(rgb, a.cut_tol) if a.cut else None
    lab = to_lab(rgb)
    C = np.hypot(lab[..., 1], lab[..., 2])
    keep = None
    if a.keep:
        keep = np.asarray(Image.fromarray(((C > a.keep_chroma) * 255).astype(np.uint8))
                          .filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
        if keep.mean() < 0.002:
            print('photo.py: no coloured object found in the take (raise or lower --keep-chroma); the picture stays grey')

    # grade: neutral luma, levels from the take's own 1% and 99% (inside the object when cut out)
    Y = rgb @ LUMA
    sel = alpha > 0.5 if alpha is not None else np.ones_like(Y, bool)
    lo, hi = np.percentile(Y[sel], 1), np.percentile(Y[sel], 99)
    t = np.clip((Y - lo) / max(hi - lo, 1e-3), 0, 1)
    if a.contrast > 0:
        # pushed to the set's print contrast (proof 3): an S-curve round the take's own middle grey, so the middle
        # tones thin out toward black and the light greys, as a photocopy or a hard print does
        mid = float(np.median(t[sel]))
        s = lambda x: 1 / (1 + np.exp(-a.contrast * (x - mid)))
        t = (s(t) - s(0.0)) / (s(1.0) - s(0.0))
    t = a.dark + (a.light - a.dark) * t

    # film grain, strongest in the middle tones, scaled so the plain middle greys measure about --grain at 1080 once
    # rendered at 2x, stored as the blind set stores it and overlaid by stock.py (calibrated: --grain 12 measures
    # about 14 through check.py, where the set's two measurable photographs give 14.2 and 16.3)
    g = grain_field(rng, H, W, 0.7)
    weight = 0.35 + 2.6 * t * (1 - t)
    t = np.clip(t + g * weight * (a.grain / 255) / 0.42 / 1.32, 0, 1)

    grey = np.stack([t, t, t], -1)
    # warm a hair toward the stock in the lights (the set: C 0.006 to 0.012 at hue 63 to 79)
    glab = to_lab(grey)
    warm = 0.010 * np.clip(glab[..., 0], 0, 1)
    glab[..., 1] += warm * np.cos(np.radians(72))
    glab[..., 2] += warm * np.sin(np.radians(72))
    out = from_lab(glab)

    if keep is not None and keep.mean() >= 0.002:
        ink = to_lab(hexrgb(a.keep)[None, None, :])[0, 0]
        L = glab[..., 0]
        # the object's own light and shade, scaled so its lit side (its 90th percentile) prints the ink's lightness,
        # and the ink's full chroma there, falling off toward black and toward white from the ink's own lightness. Why
        # (proof 2's maker): the old fall-off peaked at L 0.5, so a light ink (yellow, lime, pink) on a lit object
        # printed pale (#FFCC05 came out #FFEE8C) and only pulling the whole picture's --light down fixed it
        Lref = max(0.05, float(np.percentile(L[keep > 0.5], 90))) if (keep > 0.5).any() else 0.8
        Lk = np.clip(L / Lref * ink[0], 0, 1)
        span = np.where(Lk > ink[0], 1 - ink[0], ink[0]) + 1e-6
        f = np.clip(1 - ((Lk - ink[0]) / span) ** 2, 0, 1)
        klab = np.stack([Lk, ink[1] * f, ink[2] * f], -1)
        kout = from_lab(klab)
        out = out * (1 - keep[..., None]) + kout * keep[..., None]

    rgba = np.concatenate([out, np.ones((H, W, 1))], -1)
    if a.halftone:
        pitch = a.halftone * 2            # device px
        ang = np.radians(a.angle)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
        u = (xx * np.cos(ang) + yy * np.sin(ang)) / pitch
        v = (-xx * np.sin(ang) + yy * np.cos(ang)) / pitch
        fu, fv = u - np.round(u), v - np.round(v)
        dist = np.sqrt(fu * fu + fv * fv) * 1.4142
        tone = (out @ LUMA)
        rad = np.sqrt(np.clip(1 - tone, 0, 1)) * 1.02
        cov = np.clip((rad - dist) * pitch * 0.9 + 0.5, 0, 1)
        ink = hexrgb(a.ink)
        if a.paper.lower() == 'none':
            rgba = np.concatenate([np.broadcast_to(ink, (H, W, 3)), cov[..., None]], -1)
        else:
            # dots of ink on the block's own ground, opaque: the kit reads it as a photograph filling its block
            paper = hexrgb(a.paper)
            rgb3 = paper * (1 - cov[..., None]) + ink * cov[..., None]
            rgba = np.concatenate([rgb3, np.ones((H, W, 1))], -1)
    if alpha is not None:
        rgba[..., 3] = rgba[..., 3] * alpha
        if a.stroke:
            edge = Image.fromarray((alpha * 255).astype(np.uint8))
            ring = (np.asarray(edge.filter(ImageFilter.MaxFilter(7)), np.float32) / 255) - alpha
            ring = np.clip(ring * 1.6, 0, 1)
            white = np.array([0.95, 0.93, 0.90])
            rgba[..., :3] = rgba[..., :3] * (1 - ring[..., None]) + white * ring[..., None]
            rgba[..., 3] = np.maximum(rgba[..., 3], ring)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(rgba, 0, 1) * 255).round().astype(np.uint8), 'RGBA').save(a.out)
    print(f'{a.out}: {W}x{H} px for a {W // 2} x {H // 2} block; levels {lo:.2f}-{hi:.2f} of the take -> {a.dark}-{a.light}'
          + (f', ink kept on {100 * keep.mean():.1f}% of it' if keep is not None else '')
          + (f', cut out ({100 * alpha.mean():.0f}% object)' if alpha is not None else '')
          + (f', halftone {a.halftone} px at {a.angle:.0f} degrees' if a.halftone else ''))


if __name__ == '__main__':
    main()
