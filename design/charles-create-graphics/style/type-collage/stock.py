#!/usr/bin/env python3
"""Brutalist typography: the sheet's print grain, one texture through the stock, the inks and the letters, from a seed.

    python3 -I stock.py <dir>/pic --seed 7 [--w 1080 --h 1440] [--scale 2]

writes three overlays the template lays over the whole sheet, above everything (type included):
    <dir>/pic/stock-dark.png    mix-blend-mode: multiply. Darkens what is light: fine clumped grain, a slow mottle,
                                irregular dark specks (each a short random walk of dots: a blob, a comma, a tick) and
                                hairline fibres, sharp at the output scale. It shows on the cream stock, the inks and the
                                cream letters, and hardly on black (multiply scales by the colour).
    <dir>/pic/stock-light.png   mix-blend-mode: screen. Lightens what is dark: a fine grain, a broad mottle, sharp
                                pale pinholes (half of them in clumps), and where the ink broke up: irregular pale
                                blobs and thin scratches, sharp at the output scale. It shows on the black ground,
                                inside the black letters and across the inks.
    <dir>/pic/stock-mid.png     mix-blend-mode: overlay. A grain and a slow mottle that peak on the middle tones:
                                the spot inks, whose density varies like a real print's (proof 3).
Why three: the set's grain is not one even noise (a copy's tell). Measured at 1080 px wide (check.py: noise, the std of
the image minus its 3 px box blur, and clumping r), the set's flat cream carries noise 4.7 to 6.7 (median 5.9), its
black 3.9 to 5.1 (4.4), its inks 4.2 to 9.0 (4.5), clumping r 0.37 to 0.59 (0.52), with dark specks on the cream and
pale ones on the black; and every letter carries the grain of its own colour. Calibrated through the blind set's file
history (the 2160-wide render shrunk to 1536, one JPEG save at quality 80, then 1080): rendered by the kit, the defaults give
cream about 5.8, black 4.3, inks 5.0, r 0.53. The overlays darken the lights by about 6% and lift the darks by about 9
levels on average: type-collage.css's colours are set before the grain, so they print at the set's values.

The marks (proof 2). Proof 1's critic saw "an even dust-speckle over flat, unmottled black", and proof 2's, after
proof 1's fix, "one even digital grain with round dust specks" where the set is "printed on one mottled paper scan
where the ink breaks up like real print". Measured on the set's flats at 1080 (check.py marks and mottle): 1.0 to 1.8%
of the black's 1-3 px band lies beyond 3 of its std (median 1.3; Gaussian grain gives 0.27, proof 2 had 0.73), 0.5 to
2.5% of the cream's (1.3; proof 2 0.66), and the black's 15-31 px band carries 0.9 to 2.1 (1.2; proof 2 0.88). So the
round specks are gone, the marks are irregular and sharp and gather where a slow density map says (some places crowded,
some nearly clean), and the black carries a broad mottle. Through the blind set's file history the defaults give
marks 1.5 to 1.6% on the black and 1.3 to 1.6% on the cream, the black's broad band 1.0 to 1.1, and grain cream 6.3
to 6.8, black 4.9 to 5.0, inks 5.7 to 6.2, r 0.53 to 0.57 (three seeds): the grain is
sharpened (gauss's sharpen) because the kit's 2x render and the blind set's two resamples clumped it to r 0.61 to 0.63.

Each seed puts its specks, fibres and mottle in new places: give every piece its own --seed. --amount scales the
grain of all three (1.0 = near the set's median; 0.8 to 1.4 stays inside its range). The overlays are the sheet's size times
--scale (the kit renders at 2x).
"""
import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PINHOLES = 6500     # sharp pale specks per million px of the 1080-wide sheet (the light layer, so they show on the blacks)


def gauss(rng, h, w, sigma, sharpen=0.0):
    """White noise blurred to clumps of about sigma px, scaled to std 1. sharpen takes that share of its 1 px blur back
    out, so the grain arrives at 1080 as fine as the set's after the kit's 2x render and the blind set's two resamples,
    which clump it (check.py r_grain: the set 0.37 to 0.59, median 0.52; unsharpened, ours 0.60 to 0.63)."""
    n = Image.fromarray(((rng.standard_normal((h, w)) * 40) + 128).clip(0, 255).astype(np.uint8))
    if sigma > 0:
        n = n.filter(ImageFilter.GaussianBlur(sigma))
    a = np.asarray(n, np.float32) - 128
    if sharpen:
        b = np.asarray(Image.fromarray((a + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)), np.float32) - 128
        a = a - sharpen * b
    return a / (a.std() + 1e-6)


def slow(rng, h, w, cell):
    """A slow mottle: noise on a coarse lattice, enlarged smoothly, std 1."""
    gh, gw = max(2, h // cell + 2), max(2, w // cell + 2)
    small = Image.fromarray(((rng.standard_normal((gh, gw)) * 40) + 128).clip(0, 255).astype(np.uint8))
    a = np.asarray(small.resize((w + cell, h + cell), Image.BICUBIC), np.float32)[:h, :w] - 128
    return a / (a.std() + 1e-6)


def specks(rng, h, w, per_mpx, rmin, rmax, lo, hi):
    """Sparse round specks of radius rmin..rmax px with strength lo..hi, as an array 0..1."""
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    n = int(per_mpx * w * h / 1e6)
    xs, ys = rng.uniform(0, w, n), rng.uniform(0, h, n)
    rs = rng.uniform(rmin, rmax, n) ** 1.0
    vs = rng.uniform(lo, hi, n)
    for x, y, r, v in zip(xs, ys, rs, vs):
        # an irregular speck: two overlapping dots
        d.ellipse([x - r, y - r * rng.uniform(0.6, 1.0), x + r, y + r], fill=int(255 * v))
        if r > 0.9:
            ox, oy = rng.uniform(-r, r, 2)
            d.ellipse([x + ox - r * 0.6, y + oy - r * 0.6, x + ox + r * 0.6, y + oy + r * 0.6], fill=int(255 * v * 0.8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.45)), np.float32) / 255


def pinholes(rng, h, w, per_mpx, clump, rmin, rmax, lo, hi):
    """Sharp pale specks where the ink missed the paper, drawn at the output scale (no blur, no enlarging) and in
    clumps: per_mpx specks per million px of the 1080-wide sheet, about half of them in clumps of up to 12 a few px
    apart. Why: the set's black letters carry 6 to 20 pale specks per 1000 px, sharp (a point brighter than its 3 px
    ring at least as often as a blob brighter than its 11 px ring: 1.0 to 1.5 times), and a soft, even dust reads as an
    overlay (proof 1's critic: "an even dust-speckle over flat, unmottled black")."""
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    area = w * h / 4                                   # the 1080-wide sheet's px (the overlay is drawn at 2x)
    n = int(per_mpx * area / 1e6)
    loose = n // 2
    xs, ys = list(rng.uniform(0, w, loose)), list(rng.uniform(0, h, loose))
    while len(xs) < n:                                 # clumps: a centre and up to 12 specks round it
        cx, cy, k, sp = rng.uniform(0, w), rng.uniform(0, h), int(rng.integers(3, 13)), rng.uniform(4, clump)
        xs += list(cx + rng.normal(0, sp, k)); ys += list(cy + rng.normal(0, sp, k))
    for x, y in zip(xs[:n], ys[:n]):
        r = rng.uniform(rmin, rmax)
        v = int(255 * (lo + (hi - lo) * rng.uniform() ** K['skew']))
        if r < 1.0:
            d.point((x, y), fill=v)
        else:
            d.ellipse([x - r, y - r * rng.uniform(0.6, 1.0), x + r, y + r], fill=v)
    return np.asarray(im, np.float32) / 255


def fibres(rng, h, w, per_mpx, lmin, lmax, lo, hi, width=1):
    """Short bent fibres or scratches, as an array 0..1."""
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    n = int(per_mpx * w * h / 1e6)
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        ang, L = rng.uniform(0, math.pi), rng.uniform(lmin, lmax)
        bend = rng.uniform(-0.6, 0.6)
        pts = []
        for k in range(6):
            t = k / 5
            a = ang + bend * (t - 0.5)
            pts.append((x + math.cos(a) * L * (t - 0.5), y + math.sin(a) * L * (t - 0.5)))
        d.line(pts, fill=int(255 * rng.uniform(lo, hi)), width=width)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.4)), np.float32) / 255


def density(rng, h, w, cell, lo, hi, slope=1.6):
    """Where the marks gather: a slow noise mapped to lo..hi (0 to 1), so a print's specks and scratches crowd some
    places and leave others nearly clean, as the set's do, never spread evenly over the sheet."""
    m = slow(rng, h, w, cell)
    m = 1 / (1 + np.exp(-slope * m))                  # 0..1, about half the sheet above 0.5
    return lo + (hi - lo) * m


def scatter(rng, h, w, n, dens):
    """n points placed with a chance that follows dens (0..1, h x w)."""
    xs, ys = [], []
    while len(xs) < n:
        k = max(64, 2 * (n - len(xs)))
        x, y = rng.uniform(0, w, k), rng.uniform(0, h, k)
        keep = rng.uniform(0, 1, k) < dens[np.clip(y.astype(int), 0, h - 1), np.clip(x.astype(int), 0, w - 1)]
        xs += list(x[keep]); ys += list(y[keep])
    return np.array(xs[:n]), np.array(ys[:n])


def breakup(rng, h, w, per_mpx, dens, rmin, rmax, lo, hi, scale):
    """Irregular marks where the ink broke up or the paper took a speck, drawn sharp at the output scale: each a short
    random walk of 1 to 3 dots (K['walk']), so it comes out a blob or a comma, never a round dot and never a hair, most
    of them faint (K['skew']: round 2's critics saw deep specks "sprinkled across" as a digital overlay). Why: proof 2's critic
    saw "one even digital grain with round dust specks", where the set's print breaks up "like real print"; the set's
    flats have 1.0 to 1.8% of their 1-3 px band beyond 3 of its std on the black, 0.5 to 2.5% on the cream, and
    proof 2 had 0.73 and 0.66 (check.py marks)."""
    im = Image.new('L', (w * scale, h * scale), 0)
    d = ImageDraw.Draw(im)
    n = int(per_mpx * w * h / 1e6)
    xs, ys = scatter(rng, h, w, n, dens)
    for x, y in zip(xs, ys):
        v = int(255 * (lo + (hi - lo) * rng.uniform() ** K['skew']))
        k = int(rng.integers(1, K['walk']))
        ang = rng.uniform(0, 2 * math.pi)
        px, py = x * scale, y * scale
        for _ in range(k):
            r = rng.uniform(rmin, rmax) * scale
            d.ellipse([px - r, py - r * rng.uniform(0.5, 1.0), px + r, py + r], fill=v)
            ang += rng.normal(0, 0.9)
            step = rng.uniform(0.6, 1.4) * scale
            px, py = px + math.cos(ang) * step, py + math.sin(ang) * step
    return np.asarray(im, np.float32) / 255


def scratches(rng, h, w, per_mpx, dens, lmin, lmax, lo, hi, scale):
    """Thin scratches and hairline fibres, sharp, drawn at the output scale one output px wide, mostly long and
    slightly bent, gathered where dens is high."""
    im = Image.new('L', (w * scale, h * scale), 0)
    d = ImageDraw.Draw(im)
    n = int(per_mpx * w * h / 1e6)
    xs, ys = scatter(rng, h, w, n, dens)
    base_ang = rng.uniform(0, math.pi)
    for x, y in zip(xs, ys):
        ang = base_ang + rng.normal(0, 0.5) if rng.uniform() < 0.6 else rng.uniform(0, math.pi)
        L, bend = rng.uniform(lmin, lmax) * scale, rng.uniform(-0.5, 0.5)
        pts = []
        for k in range(8):
            t = k / 7
            a = ang + bend * (t - 0.5)
            pts.append((x * scale + math.cos(a) * L * (t - 0.5), y * scale + math.sin(a) * L * (t - 0.5)))
        d.line(pts, fill=int(255 * rng.uniform(lo, hi)), width=1)
    return np.asarray(im, np.float32) / 255


# How the marks are set (proofs 2 and 3), at the 1080-wide sheet: per million px, size, strength. Tuned through the
# blind set's file history to the set's medians (check.py: marks on the black 1.3%, on the cream 1.3%; the black's
# broad mottle 1.2), with the grain numbers kept where proof 1 put them. Proof 3's critic saw "the same small curly
# hairs ... scattered at one density over cream, black and orange" and "the orange strike bar is a flat rectangle":
# the long scratches and fibres are cut to a few short ones, each break-up walk to 1 to 3 dots, the density map
# steepened (dens_lo, dens_slope) so the marks gather, and the overlay layer carries a mottle the inks take
# (ink_mottle). Measured on the set at 1080 (check.py marks_long, marks_spread, mottle_ink): 2 to 13% of the black's
# mark px lie in marks 6 px or longer (proof 3 16%, proof 2's fixed render 20%), the marks' count per 32 px tile varies
# by 0.76 to 1.28 of its mean on the black (proof 2's fixed render 0.63), and the inks' 15-31 px band carries 1.6 to
# 4.3 (proof 3's orange 1.1). Three seeds on two pages: black marks 1.3 to 1.4% and long
# 3 to 10%, spread 0.82 to 1.00, cream spread 0.83 to 0.90, the black's mottle 1.08 to 1.10, the inks' 2.0 to 2.4
# (orange) and 3.5 (yellow), grain as before.
# Round 1 (18 Dec): every same-hand critic caught all three of ours on the mottle, "a blotchy, cloudy fill, like a
# render-clouds filter" in the pink, the cream letters and the yellow. The set's mottle falls off with size (the std of
# its 31-63 px band over its 15-31 px band, 0.68 to 0.91 over its flats), where ours rose (1.24 to 1.35): the slow
# noises' 18 to 24 px cells put their weight at 36 to 48 px, and the 56 to 70 px ones on top. So the mottle cells are
# 9 to 12 px, the slow 56 to 70 px noises are off (their weights 0), and the weights are cut to keep the 15-31 px band
# where the set's is (check.py mottle_*): through the blind set's file history, seeds 11, 23 and 318 give the ratio
# 0.61 to 0.70 on cream, black, pink, yellow, cobalt and orange, mottle cream 1.3, black 1.1, inks 1.5 to 2.5, and
# grain and marks as before (check.py mottle_scale).
# Round 2 (18 Dec): every same-hand critic caught ours on the specks, "an even digital noise with black specks sprinkled
# across", "a uniform digital speckle of black and white dots [that] sits on top of everything". The set's flats carry
# many faint marks and few deep ones: the marks 60 luma off their 9 px neighbourhood are 0.07 to 0.20 of those 25 off on
# the black (median 0.12), 0.05 to 0.31 on the cream (0.16), where round 2's three had 0.21 to 0.39 on the black (check.py
# speck_deep_*). So the break-up marks are about four times as many and fainter, their strength drawn toward the faint
# end (skew: u ** 1.5), the pinholes fewer, and the density map's cells 90 px with a steeper slope and no floor, so the
# marks still gather on a word's band (marks_spread 0.77 to 1.0 over four seeds on 270 px bands of black). Seeds 11,
# 23, 318 and 7 on flat blocks: deep 0.14 to 0.17 on the cream and 0.12 to 0.13 on the black, marks cream 1.3 to 1.5%,
# black 1.7%, grain and mottle as before; re-rendered WIDOW 0.12 and 0.13, BASELINE 0.32 and 0.08
# (check.py marks).
K = dict(skew=1.5, walk=4, dens_cell=90, dens_lo=0.0, dens_hi=1.0, dens_slope=6.0,
         d_soft_fib=120, d_soft_fib_len=(4, 12), l_soft_fib=0, ink_mottle=0.034, ink_mottle2=0.0,
         l_break=12000, l_break_r=(0.3, 0.6), l_break_v=(0.11, 0.3),
         l_scr=150, l_scr_len=(3, 12), l_scr_v=(0.08, 0.26),
         d_break=16000, d_break_r=(0.25, 0.5), d_break_v=(0.13, 0.36),
         d_fib=200, d_fib_len=(4, 14), d_fib_v=(0.06, 0.2),
         holes=2000, round_specks=0, black_mottle=0.0085, black_mottle2=0.0, cream_mottle=0.002, cream_mottle2=0.0,
         cell_cream=9, cell_cream2=70, cell_black=12, cell_black2=56, cell_ink=11, cell_ink2=60,
         dark_grain=0.056, light_grain=0.037, sharpen=1.1, fine2x=0.0, fine2x_light=0.0)


def make(w, h, seed, amount=1.0, scale=2):
    rng = np.random.default_rng(seed)
    dens = density(rng, h, w, K['dens_cell'], K['dens_lo'], K['dens_hi'], K['dens_slope'])
    # the darkening layer (multiply): grain + mottle + specks + fibres
    g = gauss(rng, h, w, 0.3, K['sharpen'])
    m1 = slow(rng, h, w, K['cell_cream'])
    m2 = slow(rng, h, w, K['cell_cream2'])
    dark = 0.060 + (K['dark_grain'] * g + K['cream_mottle'] * m1 + K['cream_mottle2'] * m2) * amount
    dark += specks(rng, h, w, K['round_specks'], 0.5, 1.4, 0.2, 0.6) if K['round_specks'] else 0
    dark += fibres(rng, h, w, K['d_soft_fib'], *K['d_soft_fib_len'], 0.08, 0.22) if K['d_soft_fib'] else 0
    dark = dark.clip(0, 1)
    # the lightening layer (screen): grain + a broad mottle (the black is never flat) + pale scratches
    g2 = gauss(rng, h, w, 0.3, K['sharpen'])
    m3 = slow(rng, h, w, K['cell_black'])
    m4 = slow(rng, h, w, K['cell_black2'])
    light = 0.035 + (K['light_grain'] * g2 + K['black_mottle'] * m3 + K['black_mottle2'] * m4) * amount
    light += fibres(rng, h, w, K['l_soft_fib'], 4, 14, 0.08, 0.25) if K['l_soft_fib'] else 0
    light = light.clip(0, 1)
    # at the output scale, sharp: pinholes, the ink's break-up and scratches (light); dark specks and fibres (dark)
    holes = pinholes(rng, h * scale, w * scale, K['holes'], 16 * scale, 0.5, 1.1, 0.2, 0.55)
    lmarks = np.maximum(breakup(rng, h, w, K['l_break'], dens, *K['l_break_r'], *K['l_break_v'], scale),
                        scratches(rng, h, w, K['l_scr'], dens, *K['l_scr_len'], *K['l_scr_v'], scale))
    dmarks = np.maximum(breakup(rng, h, w, K['d_break'], dens, *K['d_break_r'], *K['d_break_v'], scale),
                        scratches(rng, h, w, K['d_fib'], dens, *K['d_fib_len'], *K['d_fib_v'], scale))
    # the middle-tone layer (overlay): grain centred on grey, which overlay applies most to the inks' middle tones
    g3 = gauss(rng, h, w, 0.3)
    m5, m6 = slow(rng, h, w, K['cell_ink']), slow(rng, h, w, K['cell_ink2'])
    mid = (0.5 + (0.075 * g3 + K['ink_mottle'] * m5 + K['ink_mottle2'] * m6) * amount).clip(0, 1)
    return dark, light, mid, holes, lmarks, dmarks


def write(out, w, h, seed, amount=1.0, scale=2):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    dark, light, mid, holes, lmarks, dmarks = make(w, h, seed, amount, scale)
    size = (w * scale, h * scale)
    d = np.asarray(Image.fromarray(((1 - dark) * 255).round().astype(np.uint8)).resize(size, Image.BILINEAR), np.float32) / 255
    d = d * (1 - dmarks * amount)                          # the dark marks multiplied in at the output scale
    # a fine grain at the output scale, uncorrelated pixel to pixel: the 1080 grain alone, through the kit's 2x render
    # and the blind set's file history, clumps to r 0.61 to 0.63, at the top of the set's 0.37 to 0.59 (check.py r_grain)
    fine = np.random.default_rng(seed + 7919)
    d = d * (1 + K['fine2x'] * amount * fine.standard_normal(d.shape).astype(np.float32))
    Image.fromarray((d.clip(0, 1) * 255).round().astype(np.uint8)).save(out / 'stock-dark.png')
    big = np.asarray(Image.fromarray((light * 255).round().astype(np.uint8)).resize(size, Image.BILINEAR), np.float32) / 255
    big = big * (1 + K['fine2x_light'] * amount * fine.standard_normal(big.shape).astype(np.float32))
    big = 1 - (1 - big) * (1 - holes * amount) * (1 - lmarks * amount)   # pinholes and break-up screened on
    Image.fromarray((big.clip(0, 1) * 255).round().astype(np.uint8)).save(out / 'stock-light.png')
    Image.fromarray((mid * 255).round().astype(np.uint8)).resize(size, Image.BILINEAR).save(out / 'stock-mid.png')
    return size


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out', help='the piece\'s pic/ folder')
    ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--w', type=int, default=1080)
    ap.add_argument('--h', type=int, default=1440)
    ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--amount', type=float, default=1.0)
    a = ap.parse_args()
    size = write(a.out, a.w, a.h, a.seed, a.amount, a.scale)
    print(f'{a.out}/stock-dark.png, stock-light.png and stock-mid.png, {size[0]}x{size[1]}, seed {a.seed}, amount {a.amount}')


if __name__ == '__main__':
    main()
