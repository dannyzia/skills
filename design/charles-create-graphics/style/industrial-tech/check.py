#!/usr/bin/env python3
"""Industrial sci-fi: measures a rendered piece the way the set was measured, as a blind critic sees it, and prints a
PROBLEM line for every number outside the set's range. Run it before saving and fix every PROBLEM.

    node <kit>/print.mjs render <dir> > <dir>/work/render.txt 2>&1
    python3 -I check.py <dir>/out/piece.png

It also reads <dir>/piece.html (faces, words, see-through or soft parts, the giant code) and <dir>/work/render.txt
(the kit's "type:" line: the largest and smallest type). The piece is first stored the way the blind set stores it
beside the originals, which are X's JPEG copies: 1500 px wide, saved once as JPEG at quality 80, then measured at
1080 px wide.

    python3 -I check.py --original <refs>/*.jpg [--table]

measures originals as they are: how the ranges below were set. Every original passes.

What it measures (the set's eleven at 1080 px wide):
  grade      darkest 1% and 5%, the median, the lightest 5%, pure black and pure white
  orange     its share of the sheet, its flat value (L, C, hue), how much of it sits in its largest block, how many
             separate orange marks there are, and any second hue
  greys      the neutrals' chroma (the set's greys are neutral, a hair warm, never tinted), and a dark sheet's ground
  flat       dead-flat surface: 16 px tiles with no variation at all (the set's grounds and panels are digital fills)
  grain      the noise on the flats (median and 90th percentile: a grainy picture's plain areas), and on the smooth
             tiles that are not dead flat, leaving out a hatch (its power sits in a few frequencies) and a dot field
             (most of its pixels sit at the ground): the set's renders are clean
  halo       light or orange spilling 4 to 10 px round the orange blocks and the big white letters (a glow, bloom or
             blur), against the plain ground 40 to 50 px out: the set's edges stop dead
  edge       the 10-90% rise of the big white letters' edges (vector-crisp in the set: 1.2 to 1.9 px)
  bleed      how many sides of the sheet something runs off (a panel, a stripe block, a picture, a cut letter)
  empty      the largest rectangle of plain ground with nothing on it (one large dark area stays empty)
  squares    tiny white squares alone on a dark sheet's ground (3 to 12 px, nearly full, nothing light within 6 px):
             the grid points, panel corners and rule ends every dark sheet with panels marks (2 to 13, median 6)
  square_far the loosest of those squares' distance to a panel, rule, mark or type (the set's at most 120 px)
  orange_wide, orange_bare  the orange's main block: never a band from side to side, never empty and standing free
From the page: the faces, case, the source's words, the giant code's length, see-through, blurred, shadowed, rounded
or grained parts, a hatch or dot field, the type sizes from the kit's render log, and where the parts sit (from their
px): a hatch drawn over the giant, a menu's numbers before its words, a plus mark loose on the ground, every block of
type on one left edge, and full-width bands with nothing crossing their seams ; a giant left whole
(nothing breaks it into shapes, or only a sliver off its feet), three or more panels stacked on one pair of edges,
blocks of type set loose (lines over 1.65 caps apart), tiny codes that are values with their units or sit in three
corners, a dark sheet with no icon, and a measured value on the orange block; a giant code with no
letter the face cuts at 45 degrees, and a dark sheet where nothing overlaps; an upright giant cut
off by the trim or its panel, a grey or ghost hero giant, a bare dot field, a mono block in the top-left corner, a
hard shadow on a dark surface, and a render sheet's giant off the title's left edge. It reads the
industrial-tech.css beside piece.html for the classes' sizes, so a page keeps the CSS it was made with.
A full-bleed render sheet (dead-flat surface under 0.3, as one original's 0.135) skips the orange's main block, the empty
rectangle, the orange halo, the ground and the small-type and size-count checks: the set's render sheets carry 2 and 3 sizes, the
smallest at 1.5 to 2.5% of the width, and their orange is the render's painted parts. It checks instead that the
orange is spread over many small parts, that the title stays small beside a giant, that no block runs past 3 lines,
that it carries no plus mark or numbered menu, and that its giant hangs on the title's edge but not where an original's stood.
"""
import argparse
import io
import math
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

import numpy as np
from PIL import Image

LUMA = np.array([0.299, 0.587, 0.114])
ORANGE = (35.0, 80.0)          # the orange's hue band (OKLCH degrees)
HANN = np.outer(np.hanning(12), np.hanning(12))

# The set's ranges, measured with this script on the eleven at 1080 px wide (--original --table). Each limit runs a
# little wider than the set so the originals pass at their extremes; aim at industrial-tech.md's ranges.
# name: (low, high, what it is, what to do)
LIMITS = {
    'L_p1': (0.05, 0.205, 'darkest 1% (OKLab L)', 'the set: 0.07 to 0.20; a lifted black reads washed out, and only a '
             'render\'s deepest shadow goes under the #161616 ground'),
    'L_p5': (0.14, 0.21, 'darkest 5% (L)', 'the set: 0.15 to 0.20 (the ground #161616 is L 0.20 on 8 of 11): use '
             '--ground, never #000 or a lifted charcoal'),
    'L_p95': (0.62, 1.0, 'lightest 5% (L)', 'the set: 0.67 to 1.0'),
    'black': (0.0, 0.015, 'pure black share (L < 0.08 at 512 px)', 'true black is 0.1% of the median sheet (a render\'s '
              'vents at most 1.2%): the darkest flat is the ground #161616, never #000'),
    'white': (0.0, 0.13, 'pure white share (L > 0.97 at 512 px)', 'the set: 0 to 12% (median 3%): white is for type and '
              'the giant code, never a white panel'),
    'hue2': (0.0, 0.0015, 'a second hue: share of colour (C > 0.05) outside the orange\'s hues',
             'orange is the only hue on 11 of 11 (0.0% on every original): no blue, red, lime, cyan or neon, in the '
             'picture or the parts'),
    'grey_C': (0.0, 0.022, 'the greys\' chroma (median C of the neutrals)', 'the set\'s greys are neutral, a hair warm '
               '(C 0.000 to 0.017): never a blue-black or a tinted grey'),
    'ground_dark': (0.185, 0.215, 'a dark sheet\'s ground (L of its most common colour)', 'every dark original is '
                    '#161616, L 0.196: use --ground'),
    'orange_share': (0.006, 0.18, 'orange share of the sheet', 'the set: 0.8 to 17% (median 2.8%, middle half 1.6 to '
                     '4.9%)'),
    'orange_L': (0.735, 0.80, 'the flat orange\'s lightness', 'the set\'s orange is #FF973E oklch(0.771 0.159 57) '
                 '(one a hair deeper at 0.745): use --orange, never safety orange, #E5701B or a darker, redder one'),
    'orange_L_render': (0.60, 0.80, 'the flat orange\'s lightness on a full-bleed render sheet',
                        'use --orange for every flat part'),
    'orange_C': (0.13, 0.185, 'the flat orange\'s chroma', 'the set: 0.138 to 0.176 (#FF973E is 0.159)'),
    'orange_h': (50.0, 63.0, 'the flat orange\'s hue (degrees)', 'the set: 52.6 to 60.4: a light carrot orange, '
                 'yellower than safety orange (hue 37 to 45)'),
    'orange_main': (0.45, 1.0, 'the share of the orange in its largest block', 'the set keeps its orange in one place: '
                    'one block (a tile, a card, a panel, a bar) holds 53 to 94% of it (median 66%), and the rest is '
                    'a few small marks. Never orange scattered evenly over many small marks'),
    'orange_main_render': (0.0, 0.5, 'the share of the orange in its largest part on a full-bleed render sheet',
                           'one original\'s render spreads its orange over 22 small painted parts (clips, arm ends, a stripe), '
                           'the largest 27% of it: ask industrial-tech-pictures.md for many small orange parts, never one orange cap, '
                           'panel or housing (one take\'s cap held 87%)'),
    'orange_halo': (0.0, 0.03, 'orange spilling 4 to 10 px round the flat orange blocks', 'the set\'s orange stops dead '
                    'at its edge (0.000 to 0.016): no glow, bloom, blur or see-through spill'),
    'deadflat': (0.03, 0.80, 'dead-flat surface (16 px tiles with no variation)', 'the set: 0.14 to 0.78 (median 0.69; a full-bleed render sheet as low as 0.06): '
                 'every ground and panel is a flat digital fill. No grain, noise, paper or gradient'),
    'grain_flat': (0.0, 0.8, 'noise on the flats (median)', 'the set: 0.0 (its renders 0.16 to 0.34, a generated render\'s concrete about 0.5): no grain anywhere'),
    'grain_flat_p90': (0.0, 2.0, 'noise on the flats (90th percentile: a grainy picture\'s plain areas)',
                       'the set\'s renders are clean (at most 1.05; a generated render\'s concrete about 1.5): make the picture clean, never grainy film'),
    'grain_smooth': (0.0, 2.3, 'noise in the smooth parts that are not dead flat (a picture\'s walls and sky)',
                     'the set: 0.0 to 1.9 (median 0.0): no grain in a picture or a gradient'),
    'edge_giant': (0.9, 2.05, 'the big white letters\' edge rise (px at 1080)', 'the set: 1.2 to 1.9 (median 1.4): '
                   'vector-crisp, no blur, glow or ink spread'),
    'white_halo': (-0.02, 0.012, 'light spilling 4 to 10 px round the big white letters, against plain ground 40 to '
                   '50 px out', 'the set: 0.000 to 0.004 (a 14 px text-shadow glow measured 0.093): no glow or bloom '
                   'round any letter'),
    'empty': (0.045, 0.135, 'the largest rectangle of plain ground with nothing on it', 'the set: 5.3 to 12.6% of the '
              'sheet (median 9%): one large area of plain ground stays empty, never a sheet filled edge to edge or '
              'left mostly bare (a 13% half-band read as unfinished)'),
    'square_far': (0, 120, 'the loosest tiny white square: px at 1080 to the nearest panel, rule, mark or type',
                   'the set\'s 54 squares sit on a panel\'s corner or edge, a rule\'s end or beside a code (37 within '
                   '20 px, the loosest 120): never a square or a pair floating in open ground'),
    'orange_wide': (0.0, 0.8, 'the orange\'s main block, its width as a share of the sheet\'s',
                    'the set\'s widest is a card, 0.76 W, and none runs across the sheet: never an orange band '
                    'from side to side'),
    'orange_bare': (0, 0, 'an empty orange block standing free (no ink in it, touching no trim)',
                    'the set\'s orange block holds something (a title, a second numeral, a code, an icon: 6 to 66% '
                    'ink) or is an empty tab on the trim (at the right edge or the top): never an empty '
                    'orange square floating in the field'),
    'grid_squares': (2, 80, 'tiny white squares alone on a dark sheet\'s ground', 'every dark original with panels '
                     'marks its grid with them: 2 to 13 (median 6). Put <it-sq size="5"> '
                     'at the grid\'s points: a panel\'s or an empty box\'s corners, a rule\'s end, beside a code '
                     '(industrial-tech.md, step 5)'),
}


def lab_of(rgb):
    c = np.asarray(rgb, np.float64) / 255
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(lin @ np.array([[0.4122214708, 0.2119034982, 0.0883024619],
                                  [0.5363325363, 0.6806995451, 0.2817188376],
                                  [0.0514459929, 0.1073969566, 0.6299787005]]))
    return lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371],
                           [0.7936177850, -2.4285922050, 0.7827717662],
                           [-0.0040720468, 0.4505937099, -0.8086757660]])


def box_blur(a, k):
    p = np.pad(a, k // 2, mode='edge')
    c = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def dilate(m, r):
    """A square dilation by r px (a box sum over 2r+1)."""
    return box_blur(m.astype(np.float64), 2 * r + 1) > 1e-9


def erode(m, r):
    return box_blur(m.astype(np.float64), 2 * r + 1) > 1 - 1e-9


def components(mask):
    """4-connected components of a boolean mask: (labels, sizes)."""
    H, W = mask.shape
    lab = np.zeros((H, W), np.int32)
    sizes = [0]
    ys, xs = np.nonzero(mask)
    n = 0
    for y0, x0 in zip(ys, xs):
        if lab[y0, x0]:
            continue
        n += 1
        stack = [(y0, x0)]
        lab[y0, x0] = n
        cnt = 0
        while stack:
            y, x = stack.pop()
            cnt += 1
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    stack.append((yy, xx))
        sizes.append(cnt)
    return lab, np.array(sizes)


def as_blind(img):
    """Ours stored the way the blind set stores it: the originals' 1500 px width, one JPEG save at quality 80."""
    im = img.convert('RGB')
    im = im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=80)
    buf.seek(0)
    return Image.open(buf).convert('RGB')


def at1080(im):
    return im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)


def edge_rise(g, min_step=60.0, reach=6):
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
    return float(np.median(rises)) if len(rises) >= 10 else None


def largest_rect(grid):
    """The largest all-True rectangle in a boolean grid, as a cell count (the histogram method)."""
    h = np.zeros(grid.shape[1], int)
    best = 0
    for row in grid:
        h = np.where(row, h + 1, 0)
        stack = []
        for i in range(len(h) + 1):
            cur = h[i] if i < len(h) else 0
            start = i
            while stack and stack[-1][1] >= cur:
                start, hh = stack.pop()
                best = max(best, hh * (i - start))
            stack.append((start, cur))
    return best


def measure(rgb, render_sheet=None):
    """Every pixel number, on an RGB array at 1080 px wide."""
    H, W = rgb.shape[:2]
    g = rgb @ LUMA
    lab = lab_of(rgb)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(a, b)
    h = np.degrees(np.arctan2(b, a)) % 360
    res = {}
    # grade
    small = Image.fromarray(rgb.astype(np.uint8))
    s = 512 / max(small.size)
    SL = lab_of(np.asarray(small.resize((round(small.width * s), round(small.height * s)), Image.LANCZOS),
                           np.float64))[..., 0]
    res['L_p1'] = float(np.percentile(L, 1))
    res['L_p5'] = float(np.percentile(L, 5))
    res['L_median'] = float(np.median(L))
    res['L_p95'] = float(np.percentile(L, 95))
    res['black'] = float((SL < 0.08).mean())
    res['white'] = float((SL > 0.97).mean())
    # orange
    inband = (h >= ORANGE[0]) & (h <= ORANGE[1])
    orange = (C > 0.09) & inband
    res['orange_share'] = float(orange.mean())
    other = (C > 0.05) & ~((h >= ORANGE[0] - 10) & (h <= ORANGE[1] + 10))
    res['hue2'] = float(other.mean())
    core = erode(orange, 2)
    sm = box_blur(g, 5)
    flat_or = core & (np.abs(g - sm) < 2.0) & (box_blur(np.abs(g - sm), 5) < 1.5)
    if flat_or.sum() >= 300:
        res['orange_L'] = float(np.median(L[flat_or]))
        res['orange_C'] = float(np.median(C[flat_or]))
        res['orange_h'] = float(np.median(h[flat_or]))
    if orange.sum() >= 300:
        lab_o, sizes = components(orange)
        big = sizes[1:]
        res['orange_main'] = float(big.max() / big.sum())
        res['orange_marks'] = int((big >= 15).sum())
        # halo: orange tint 4 to 10 px outside the orange, where a glow or a see-through spill would sit
        # flat blocks only: components whose flat core is most of their inside (a render's lit part is not one)
        inner = np.bincount(lab_o[core].ravel(), minlength=len(sizes))
        flatc = np.bincount(lab_o[flat_or].ravel(), minlength=len(sizes))
        ids = [k for k in range(1, len(sizes)) if inner[k] >= 40 and flatc[k] >= 0.8 * inner[k]]
        blocks = np.isin(lab_o, ids)
        ring = dilate(blocks, 10) & ~dilate(orange, 3)
        far = dilate(blocks, 30) & ~dilate(blocks, 24)
        plain = (box_blur(np.abs(g - box_blur(g, 5)), 9) < 0.6) & (C < 0.03)
        # only the part of the ring whose far ring is plain neutral ground: a render's orange is left out
        ok = ring & dilate(far & plain, 20)
        if ok.sum() > 500:
            res['orange_halo'] = float(((C > 0.03) & inband & ok).sum() / ok.sum())
    # greys
    neutral = (C < 0.06) & (L > 0.15) & (L < 0.92)
    res['grey_C'] = float(np.median(C[neutral])) if neutral.sum() > 2000 else 0.0
    # flat and grain, on 16 px tiles
    T = 16
    hp = g - box_blur(g, 3)
    s9 = box_blur(g, 9)
    dead, flats, grainy, smooth = 0, [], 0, []
    n = 0
    for y in range(0, H - T + 1, T):
        for x in range(0, W - T + 1, T):
            n += 1
            tile = g[y:y + T, x:x + T]
            if tile.std() < 0.7:
                dead += 1
                flats.append(0.0)
                continue
            sm9 = s9[y + 4:y + T - 4, x + 4:x + T - 4]
            rng = sm9.max() - sm9.min()
            hpt = hp[y + 2:y + T - 2, x + 2:x + T - 2]
            if rng < 4 and tile.std() < 6:
                # a hatch or a dot field is periodic: a few frequencies hold most of its power, where grain spreads
                # its power over all of them. Only the unpatterned tiles count as a picture's smooth parts
                # (a Hann window keeps a period that doesn't fit the tile from smearing), and a dot field is sparse:
                # most of its pixels sit at the ground, where grain moves nearly all of them
                z = hpt - hpt.mean()
                P = np.abs(np.fft.fft2(z * HANN)) ** 2
                P[0, 0] = 0
                tot = P.sum()
                peak = np.sort(P.ravel())[-8:].sum() / tot if tot > 0 else 1.0
                dense = (np.abs(z) > 0.5 * z.std()).mean() if z.std() > 0 else 0.0
                # a hatch is pattern, never grain: a dark hatch band over a render's dark base counted as
                # flats with noise and lifted grain_flat_p90 from 1.6 to 1.96
                if peak < 0.45:
                    flats.append(float(hpt.std()))
                if peak < 0.45 and dense > 0.5:
                    smooth.append(float(hpt.std()))
            # grain: fine noise spread through the tile, not an edge or a line (a letter's edge moves a few rows only)
            if (np.abs(hpt) > 2.0).mean() > 0.35:
                grainy += 1
    res['deadflat'] = dead / n
    res['grain_flat'] = float(np.median(flats)) if len(flats) >= 20 else 0.0
    res['grain_flat_p90'] = float(np.percentile(flats, 90)) if len(flats) >= 20 else 0.0
    res['smooth_n'] = len(smooth) / n
    res['grain_smooth'] = float(np.median(smooth)) if len(smooth) >= 12 else 0.0
    # the big white letters: their edge rise and any light spilling round them
    white = (L > 0.93) & (C < 0.05)
    if white.sum() > 2000:
        lab_w, sizes = components(white)
        order = np.argsort(sizes[1:])[::-1][:6] + 1
        halos, rises = [], []
        for k in order:
            if sizes[k] < 600:
                break
            m = lab_w == k
            ys, xs = np.nonzero(m)
            ty0, ty1, tx0, tx1 = max(ys.min() - 6, 0), min(ys.max() + 7, H), max(xs.min() - 6, 0), min(xs.max() + 7, W)
            r = edge_rise(g[ty0:ty1, tx0:tx1])
            if r is not None:
                rises.append(r)
            y0, y1, x0, x1 = max(ys.min() - 56, 0), min(ys.max() + 57, H), max(xs.min() - 56, 0), min(xs.max() + 57, W)
            mm = m[y0:y1, x0:x1]
            LL = L[y0:y1, x0:x1]
            other = LL > 0.9
            near = dilate(mm, 10) & ~dilate(mm, 3) & ~other
            far = dilate(mm, 50) & ~dilate(mm, 40) & ~other
            if near.sum() < 50 or far.sum() < 50:
                continue
            # only a letter standing on plain ground: a glow lifts the ground near it and fades by 40 px
            if np.percentile(LL[far], 75) - np.percentile(LL[far], 25) > 0.03 or np.median(LL[far]) > 0.6:
                continue
            halos.append(float(np.median(LL[near]) - np.median(LL[far])))
        if halos:
            res['white_halo'] = float(max(halos))
        if rises:
            res['edge_giant'] = float(np.median(rises))
    # bleed: sides where something other than the ground touches the trim
    q = (rgb // 6).astype(np.int32)
    keyc = q[..., 0] * 10000 + q[..., 1] * 100 + q[..., 2]
    vals, cnts = np.unique(keyc, return_counts=True)
    ground = vals[np.argmax(cnts)]
    gcol = np.array([ground // 10000, (ground // 100) % 100, ground % 100]) * 6 + 3
    diff = np.abs(rgb - gcol).max(-1) > 10
    sides = 0
    edge = np.abs(rgb - gcol).max(-1) > 5     # a #1D1D1D panel is 7 levels off the ground: it runs off too
    for strip in (edge[:3].any(0), edge[-3:].any(0), edge[:, :3].any(1), edge[:, -3:].any(1)):
        if strip.mean() > 0.04:
            sides += 1
    res['bleed_sides'] = sides
    res['ground_L'] = float(lab_of(gcol[None, None, :].astype(np.float64))[0, 0, 0])
    # empty: the largest rectangle of plain ground in 8 px cells
    E = 8
    hh, ww = H // E, W // E
    d8 = diff[:hh * E, :ww * E].reshape(hh, E, ww, E).any(axis=(1, 3))
    res['empty'] = largest_rect(~d8) / (hh * ww)
    if render_sheet is None:
        render_sheet = res['deadflat'] < 0.3
    res['render_sheet'] = int(render_sheet)
    if render_sheet:
        # a full-bleed render sheet: its orange is the render's painted parts, and it has no plain ground.
        # Its orange is spread over many small parts (one original: 22 parts, the largest 27% of it), never one orange cap
        if 'orange_main' in res:
            res['orange_main_render'] = res['orange_main']
        for k in ('orange_main', 'empty', 'orange_halo'):
            res.pop(k, None)
        if 'orange_L' in res:
            res['orange_L_render'] = res.pop('orange_L')
    elif res['ground_L'] < 0.5:
        # a render has no ground: its commonest colour is a wall or a base, never the #161616
        res['ground_dark'] = res['ground_L']
        res['grid_squares'] = tiny_squares(rgb)
        res['square_far'] = loose_square(rgb, gcol)
        lab3 = lab_of(rgb)
        Co = np.hypot(lab3[..., 1], lab3[..., 2])
        ho = np.degrees(np.arctan2(lab3[..., 2], lab3[..., 1])) % 360
        orng = (Co > 0.09) & (ho >= ORANGE[0]) & (ho <= ORANGE[1])
        if orng.sum() >= 300:
            ol, osz = components(orng)
            k = int(np.argmax(osz[1:]) + 1)
            ys, xs = np.nonzero(ol == k)
            y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
            res['orange_wide'] = float((x1 - x0 + 1) / W)
            ink = float((~orng[y0:y1 + 1, x0:x1 + 1]).mean())
            trim = y0 <= 2 or x0 <= 2 or y1 >= H - 3 or x1 >= W - 3
            res['orange_bare'] = int(ink < 0.02 and not trim and osz[k] >= 0.004 * H * W)
    return res


def loose_square(rgb, gcol, lo=3, hi=12, iso=6):
    """The px (at 1080) from the loosest tiny white square to the nearest thing that is not ground: a panel (even a
    #1D1D1D one), a rule, a mark or type. 0 with no squares. The square's own JPEG ringing (5 px) is left out."""
    L = lab_of(rgb)[..., 0]
    light = L > 0.86
    lab, sizes = components(light)
    sq = np.zeros(light.shape, bool)
    boxes = []
    for i in range(1, len(sizes)):
        if sizes[i] > 200:
            continue
        ys, xs = np.nonzero(lab == i)
        w, h = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
        if not (lo <= w <= hi and lo <= h <= hi and abs(w - h) <= 2 and sizes[i] >= 0.7 * w * h):
            continue
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        if light[max(0, y0 - iso):y1 + iso + 1, max(0, x0 - iso):x1 + iso + 1].sum() > sizes[i]:
            continue
        boxes.append((y0, y1, x0, x1))
        sq[max(0, y0 - 1):y1 + 2, max(0, x0 - 1):x1 + 2] = True
    if not boxes:
        return 0
    struct = (np.abs(rgb - gcol).max(-1) > 8) & ~dilate(sq, 5)
    worst = 0
    for (y0, y1, x0, x1) in boxes:
        for r in (8, 12, 20, 30, 45, 60, 90, 120, 160, 200, 300):
            if struct[max(0, y0 - r):y1 + r + 1, max(0, x0 - r):x1 + r + 1].any():
                break
        worst = max(worst, r)
    return worst


def tiny_squares(rgb, lo=3, hi=12, iso=6):
    """Tiny near-white squares alone on the ground: a component of L > 0.86 whose box is lo to hi px a side, nearly
    square and nearly full, with no other light pixel within `iso` px of its box (a word's full stop is left out)."""
    light = lab_of(rgb)[..., 0] > 0.86
    lab, sizes = components(light)
    n = len(sizes) - 1
    if n < 1:
        return 0
    ys, xs = np.nonzero(lab)
    k = lab[ys, xs]
    y0 = np.full(n + 1, 10 ** 9); x0 = np.full(n + 1, 10 ** 9); y1 = np.full(n + 1, -1); x1 = np.full(n + 1, -1)
    np.minimum.at(y0, k, ys); np.minimum.at(x0, k, xs); np.maximum.at(y1, k, ys); np.maximum.at(x1, k, xs)
    count = 0
    for i in range(1, n + 1):
        w, h = x1[i] - x0[i] + 1, y1[i] - y0[i] + 1
        if not (lo <= w <= hi and lo <= h <= hi and abs(w - h) <= 2 and sizes[i] >= 0.7 * w * h):
            continue
        if light[max(0, y0[i] - iso):y1[i] + iso + 1, max(0, x0[i] - iso):x1[i] + iso + 1].sum() > sizes[i]:
            continue
        count += 1
    return count


# ---- the page ----
SOURCE_WORDS = ['ND-0', 'ND0', 'ND8', 'ND:', 'ND/', 'CREATIVE ' 'MINTS', 'CREATIVE' 'MINTS', 'CM-08', 'TUNDORA', 'CARROT',
                'GAINSBORO', 'BUNKER', 'E5701B', 'BRAND GUIDE', 'BRAND MANUAL', 'IDENTITY SYSTEM', 'GRAPHIC MANUAL',
                'VISUAL IDENTITY', 'DIGITAL DESIGN', 'BRAND ELEMENTS', 'FIELD NOTES', 'RENDER ASSETS', 'PTRN',
                'AR-0', 'AR.0', 'FR-0', 'FR.0', 'DF.X', 'DF.ARCH', 'NODE-0', 'SUBJ.', 'ARCHITECTURE KIT',
                'DOWNLOAD NOW', 'DECEMBER, 2035', 'NO-86', 'AF.05', 'NEXT PAGE']
FACES = {'chakra petch', 'jetbrains mono'}
CUT_GLYPHS = '0235689BCDGOPQRSU'   # Chakra Petch Bold's glyphs with a 45-degree cut corner


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text, self.styles, self.inline, self.giant, self.tags, self.classes = [], [], [], [], [], set()
        self.cur = None
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if tag in ('style', 'script'):
            self.cur = tag
        cls = (a.get('class') or '').split()
        self.classes.update(cls)
        if a.get('style'):
            self.inline.append(a['style'])
        if 'it-giant' in cls:
            self.giant.append('')
            self.cur = 'giant'

    def handle_data(self, data):
        if self.cur == 'style':
            self.styles.append(data)
        elif self.cur == 'script':
            pass
        else:
            if self.cur == 'giant':
                self.giant[-1] += data
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag in ('style', 'script') or (self.cur == 'giant' and tag in ('span', 'div')):
            self.cur = None

    def handle_comment(self, data):
        pass


def page_problems(html_path, render_log):
    out = []
    src = Path(html_path).read_text()
    p = Page()
    p.feed(src)
    css = '\n'.join(p.styles + p.inline)
    text = ' '.join(t for t in p.text if t.strip())
    up = text.upper()
    for w in SOURCE_WORDS:
        if w in up:
            out.append(f'the source\'s own words on the sheet: "{w}". Its codes, headings, swatch names and fiction '
                       'never go on a piece: every word is this subject\'s own (industrial-tech.md, step 1)')
    for f in re.findall(r'font-family\s*:\s*([^;}"]+|"[^"]+")', css):
        names = {n.strip().strip('"\'').lower() for n in f.split(',')}
        if not names & FACES:
            out.append(f'a face outside the look: font-family {f.strip()}. Every line is Chakra Petch (giant) or '
                       'JetBrains Mono (everything else): use the classes in industrial-tech.css')
    if re.search(r'text-transform\s*:\s*(none|lowercase|capitalize)', css):
        out.append('lowercase type: every line in the set is capitals (11 of 11). Keep the classes\' uppercase')
    if re.search(r'(^|[;{\s])opacity\s*:\s*0?\.\d', css) or 'mix-blend-mode' in css:
        out.append('a see-through part (opacity or a blend mode): every panel, block and letter in the set is opaque '
                   'and flat. A ghost is a solid grey one step off its ground, never a transparent white')
    for m in re.finditer(r'box-shadow\s*:\s*([^;}]+)', css):
        v = m.group(1)
        nums = re.findall(r'(-?\d*\.?\d+)px', v)
        if 'none' not in v and len(nums) >= 3 and float(nums[2]) > 0:
            out.append(f'a blurred shadow ({v.strip()}): the set has none; at most one hard offset shadow with no blur')
    if (re.search(r'text-shadow\s*:\s*(?!none)', css) or re.search(r'filter\s*:\s*[^;]*(blur|drop-shadow|glow)', css)
            or re.search(r'feGaussianBlur|feDropShadow', src)):
        out.append('a glow, blur or text shadow: the set\'s edges are vector-crisp, with no glow anywhere')
    for m in re.finditer(r'border-radius\s*:\s*([^;}]+)', css):
        if re.search(r'[1-9]', m.group(1)):
            out.append(f'a rounded corner (border-radius {m.group(1).strip()}): the set\'s corners are square or cut at '
                       '45 degrees (.it-cut)')
    if '<print-grain' in src or re.search(r'ground-texture="(?!flat)', src) or '<print-paper' in src:
        out.append('grain or paper on the sheet: the set is dead-flat digital fills, no grain, paper or print anywhere')
    for gtxt in p.giant:
        t = re.sub(r'\s+', '', gtxt)
        if len(t) > 4:
            out.append(f'a giant line of {len(t)} characters ("{gtxt.strip()}"): the set\'s giant type is a code or '
                       'number of 2 to 4 characters, never the name spelled out across the sheet (the X-ray poster\'s)')
        if t and not set(t.upper()) & set(CUT_GLYPHS):
            out.append(f'a giant code with no letter the face cuts ("{gtxt.strip()}"): every giant in the set holds one '
                       f'of Chakra Petch\'s 45-degree corners ({CUT_GLYPHS}: ND01, 04, 86, HO/ZK, PTRN), and one '
                       'built only of straight strokes (1 4 7 A E F H K L M N T V W X Y Z) reads as a plain grotesk '
                       'Choose a code that has one')
    if not ({'it-hatch', 'it-dots'} & p.classes):
        out.append('no hatch and no dot field: 10 of 11 originals carry one or both (.it-hatch, .it-dots)')
    sizes = None
    if render_log and Path(render_log).exists():
        m = re.search(r'type: (\d+) sizes from ([\d.]+)px to ([\d.]+)px .*?cap height is ([\d.]+)px = ([\d.]+)%',
                      Path(render_log).read_text())
        if m:
            sizes = {'n': int(m.group(1)), 'small': float(m.group(2)), 'big': float(m.group(3)),
                     'small_cap_pct': float(m.group(5))}
    return out, sizes, p


def big_picture(html_path):
    """A full-bleed render sheet, by the page: an .it-pic covering 60% of the canvas or more."""
    src = Path(html_path).read_text()
    cw = re.search(r'<print-canvas[^>]*\sw="(\d+)"', src)
    ch = re.search(r'<print-canvas[^>]*\sh="(\d+)"', src)
    if not (cw and ch):
        return False
    area = int(cw.group(1)) * int(ch.group(1))
    for m in re.finditer(r'<img[^>]*class="[^"]*it-pic[^"]*"[^>]*>', src):
        w = re.search(r'width\s*:\s*([\d.]+)px', m.group(0))
        h = re.search(r'height\s*:\s*([\d.]+)px', m.group(0))
        if w and h and float(w.group(1)) * float(h.group(1)) >= 0.6 * area:
            return True
    return False


def page_size_problems(sizes, W, render_sheet=False):
    out = []
    if not sizes:
        return out
    giant_cap = 70.5 * sizes['big'] / W          # Chakra Petch's capitals are 0.705 of its size
    if giant_cap < 12.5 or giant_cap > 43:
        out.append(f'the largest type\'s cap is {giant_cap:.1f}% of the width: the set\'s giant code is 13 to 42% '
                   '(middle half 18 to 22). Under it the sheet reads as a page of labels; over it, as a word poster')
    if sizes['small_cap_pct'] > 0.85 and not render_sheet:
        out.append(f'the smallest type\'s cap is {sizes["small_cap_pct"]:.2f}% of the width: the set steps down to '
                   '0.3 to 0.8% on 9 of 11 (codes that read as texture on a phone). Labels made big enough to read '
                   'give a copy away')
    if sizes['n'] < 5 and not render_sheet:
        out.append(f'{sizes["n"]} type sizes: the set has 5 to 12 (median 9), a giant, a title and a run of small '
                   'sizes stepping down to 0.3 to 0.8%')
    return out


# ---- where the parts sit (from the page's px), the tells a blind critic named ----
VOID = {'img', 'br', 'meta', 'link', 'input', 'hr', 'source'}
TEXT_BLOCKS = {'it-title': (52.0, 0.98), 'it-list': (26.0, 1.55), 'it-small': (17.0, 0.98), 'it-code': (8.0, 0.98)}
FONT_GIANT = Path(__file__).resolve().parent / 'fonts' / 'ChakraPetch-Bold.ttf'
_FONTS = {}
# a value with its unit ("263 S", "8,400 KG", "6.77 MN", "69%"): the set's tiny codes are designations (AR.01, FR-02,
# DF.ARCH/*), and its one unit is a reading time "3 MIN"
UNIT = re.compile(r'(?<![A-Z0-9.])\d[\d,.]*\s+(?:KG|TONNES?|TONS?|T|MM|CM|KM|M|SEC|S|MS|MIN|HRS?|H|MN|KN|N|LBF|LBS?|'
                  r'LB/S|KG/S|RPM|BHP|HP|MW|KW|GW|W|KV|V|HZ|KHZ|MHZ|GHZ|BAR|PSI|KPA|MPA|PA|NM|M/S|KM/H|MPH|TESLA|K|L)'
                  r'(?![A-Z0-9])|\d\s*%')


def giant_ink(text, size, track=-0.02):
    """The giant's ink in its own face at this size: (left bearing, width), its tracking added between letters.
    Without the font file it falls back to 0.6 em a character."""
    t = re.sub(r'\s+', '', text).upper()
    try:
        from PIL import ImageFont
        k = int(round(size))
        if k not in _FONTS:
            _FONTS[k] = ImageFont.truetype(str(FONT_GIANT), max(1, k))
        x0, _, x1, _ = _FONTS[k].getbbox(t)
        return float(x0), float(x1 - x0) + track * size * (len(t) - 1)
    except Exception:
        return 0.0, 0.6 * size * max(len(t), 2)
ORIGINAL_GIANT = (0.122, 0.642, 0.487, 0.806)   # an original's giant (x0, y0, x1, y1 as shares of the sheet): its cap box


def px(style, key):
    m = re.search(r'(?:^|;)\s*' + key + r'\s*:\s*(-?[\d.]+)px', style or '')
    return float(m.group(1)) if m else None


class Parts(HTMLParser):
    """Every element inside print-canvas: its classes, inline px, data-*, its parent, and a text block's lines."""
    def __init__(self):
        super().__init__()
        self.els, self.stack, self.inside = [], [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'print-canvas':
            self.inside = True
            return
        if not self.inside:
            return
        st = a.get('style') or ''
        el = {'tag': tag, 'cls': set((a.get('class') or '').split()), 'style': st, 'a': a,
              'parent': self.stack[-1] if self.stack else None, 'lines': [[]], 'text': '', 'i': len(self.els)}
        for k in ('left', 'top', 'width', 'height', 'font-size'):
            el[k] = px(st, k)
        self.els.append(el)
        blk = self.block()
        if blk is not None:
            if tag == 'br' or (tag == 'div' and self.els[blk]['lines'][-1]):
                self.els[blk]['lines'].append([])
            if 'it-num' in el['cls']:
                self.els[blk]['lines'][-1].append(('num', ''))
        if tag not in VOID:
            self.stack.append(el['i'])

    def block(self):
        for i in reversed(self.stack):
            if self.els[i]['cls'] & set(TEXT_BLOCKS):
                return i
        return None

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack:
            self.stack.pop()

    def handle_data(self, data):
        if self.inside and self.stack:
            self.els[self.stack[-1]]['text'] += data
        blk = self.block()
        if blk is not None and data.strip():
            cur = self.els[self.stack[-1]]
            kind = 'num' if 'it-num' in cur['cls'] else 'text'
            self.els[blk]['lines'][-1].append((kind, data.strip()))

    def handle_endtag(self, tag):
        if tag == 'print-canvas':
            self.inside = False
        elif self.inside and tag not in VOID and self.stack:
            self.stack.pop()


def origin(els, el):
    """An element's left/top on the sheet: its own px plus its positioned ancestors'."""
    x, y, p = el['left'] or 0.0, el['top'] or 0.0, el['parent']
    while p is not None:
        x += els[p]['left'] or 0.0
        y += els[p]['top'] or 0.0
        p = els[p]['parent']
    return x, y


def giant_boxes(els):
    out = []
    for el in els:
        if 'it-giant' not in el['cls']:
            continue
        a = el['a']
        text = el['text'] or a.get('data-text', '')
        track = float(a['data-track']) if a.get('data-track') else -0.02
        if 'data-size' in a:              # placed by fit.js: its ink at data-x, its capitals' top at data-y
            size = float(a['data-size'])
            x0, y0 = float(a.get('data-x', 0)), float(a.get('data-y', 0))
            px0, py0 = origin(els, {'left': 0, 'top': 0, 'parent': el['parent']})
            x0, y0 = x0 + px0, y0 + py0
            w = giant_ink(text, size, track)[1]
        elif el['font-size']:
            size = el['font-size']
            x0, y0 = origin(els, el)
            y0 += 0.02 * size
            lb, w = giant_ink(text, size, track)
            x0 += lb
        else:
            continue
        out.append((el['i'], (x0, y0, x0 + w, y0 + 0.705 * size)))
    return out


def overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return max(w, 0) * max(h, 0)


def block_style(src, cls, el, css=''):
    """A text block's font size and line height (in em): inline, then the page's own rule, then the industrial-tech.css
    beside the page, then this script's copy of the CSS's."""
    fs0, lh0 = TEXT_BLOCKS[cls]
    rules = ' '.join(m.group(1) for m in re.finditer(r'\.' + cls + r'\s*\{([^}]*)\}', src + '\n' + css))
    fs = el['font-size'] or px(rules.replace(' ', ''), 'font-size') or fs0
    for where in (el['style'], rules):
        m = re.search(r'line-height\s*:\s*([\d.]+)(px)?\s*(?:;|$)', where or '')
        if m:
            return fs, float(m.group(1)) / (fs if m.group(2) else 1.0)
    return fs, lh0


def layout_problems(src, rgb, W, render_sheet, css=''):
    """PROBLEM lines for where the parts sit: the hatch over a giant, menu numbers before their words, loose plus
    marks, a render sheet's crowded or large type, and a giant restaged where an original's stood. Sizes are the page's px; rgb is the piece
    at 1080 wide. (A line of type crossing a picture's light and dark parts is no tell: one original's
    runs from its backdrop, L 0.61, onto the dark housing, 0.25.)"""
    p = Parts()
    p.feed(src)
    els = p.els
    out = []
    s = rgb.shape[1] / W
    H = rgb.shape[0] / s
    giants = giant_boxes(els)

    def clipped(gi, gb):
        """The panels a giant sits in cut it (their overflow hides the rest), and so does the sheet: (the clip, the
        giant's visible box)."""
        c = (0.0, 0.0, float(W), float(H))
        q = els[gi]['parent']
        while q is not None:
            pe = els[q]
            if 'it-panel' in pe['cls'] and pe['width'] and pe['height']:
                x, y = origin(els, pe)
                c = (max(c[0], x), max(c[1], y), min(c[2], x + pe['width']), min(c[3], y + pe['height']))
            q = pe['parent']
        return c, (max(gb[0], c[0]), max(gb[1], c[1]), min(gb[2], c[2]), min(gb[3], c[3]))
    # 1. a hatch band lies behind type: the letters stay whole in front
    for el in els:
        if 'it-hatch' not in el['cls'] or el['width'] is None or el['height'] is None:
            continue
        x, y = origin(els, el)
        hb = (x, y, x + el['width'], y + el['height'])
        for gi, gb in giants:
            vb = clipped(gi, gb)[1]
            if vb[2] <= vb[0] or vb[3] <= vb[1]:
                continue
            if el['i'] > gi and overlap(hb, vb) > 0.02 * (vb[2] - vb[0]) * (vb[3] - vb[1]):
                out.append('a hatch drawn over the giant: the set\'s bands lie behind type, the letters whole in front '
                           'in the originals. Put the .it-hatch before the giant in the page, in lines a step lighter '
                           'than what is under them (industrial-tech.md, step 5)')
                break
    # 2. a menu counts its items in tiny superscripts after each word
    for el in els:
        if 'it-list' not in el['cls']:
            continue
        for line in el['lines']:
            if not line:
                continue
            kind, t = line[0]
            t = t.lstrip('–—-  ')
            if kind == 'num' or re.match(r'\d{1,2}\.', t):
                out.append('a menu number before its word ("' + ' '.join(x for _, x in line)[:24] + '"): the set sets '
                           'each as a tiny grey superscript after the word (NEWS 01., 4 of 4 menus): '
                           'ITEM<span class="it-num">01.</span> (industrial-tech.md, step 5)')
                break
            if render_sheet and any(k == 'num' for k, _ in line):
                out.append('a numbered menu on a render sheet: the set\'s render sheets carry none (industrial-tech.md, step 2)')
                break
    # 3. plus marks sit on a block, a cell, a hatch or a letter, never loose; a render sheet has none
    hosts = []
    for el in els:
        if el['cls'] & {'it-panel', 'it-hatch', 'it-dots', 'it-stripes'} and el['width'] and el['height']:
            x, y = origin(els, el)
            hosts.append((x, y, x + el['width'], y + el['height']))
    hosts += [gb for _, gb in giants]
    for el in els:
        if el['tag'] != 'it-plus':
            continue
        if render_sheet:
            out.append('a plus mark on a render sheet: the set\'s render sheets carry none; their marks are a rule and a bar '
                       '(industrial-tech.md, step 2)')
            break
        size = float(el['a'].get('size', 14))
        x, y = origin(els, el)
        cx, cy = x + size / 2, y + size / 2
        if el['parent'] is None and not any(h[0] <= cx <= h[2] and h[1] <= cy <= h[3] for h in hosts):
            out.append(f'a plus mark loose on the ground at {x:.0f}, {y:.0f}: the set\'s sit on a block, a cell, a hatch '
                       'or a letter or under a swatch\'s label (industrial-tech.md, step 5)')
    # 4. type on 2 to 4 left edges: the title stack on one, the list, labels and small blocks on a panel's or a band's
    #    (2 to 4 edges); only the render sheets keep one
    if not render_sheet:
        xs = []
        for el in els:
            if not el['cls'] & {'it-title', 'it-list', 'it-small'} or 'it-turn' in el['cls']:
                continue
            q, in_tile = el['parent'], False
            while q is not None:           # a tile's or a card's own label (under a quarter of W) is the tile's
                if 'it-panel' in els[q]['cls'] and els[q]['width'] and els[q]['width'] < 0.25 * W:
                    in_tile = True
                q = els[q]['parent']
            if not in_tile:
                xs.append(origin(els, el)[0])
        if len(xs) >= 3 and max(xs) - min(xs) <= 6:
            out.append(f'all {len(xs)} blocks of type (title, list, small blocks) hang on one left edge at '
                       f'{min(xs):.0f} px: the set hangs its title stack on one edge and the list, labels and small '
                       'blocks on 1 to 3 others, a panel\'s or a band\'s; only the '
                       'render sheets keep one (industrial-tech.md, step 3)')
    # 5. full-width bands: something crosses their seams (a label column and rule, a column, the giant and the
    #    drawing over the halves' seam); never a stack of bands with nothing across them
    bands, seams = [], {}
    for el in els:
        if el['parent'] is None and 'it-panel' in el['cls'] and el['width'] and el['height'] \
                and (el['left'] or 0) <= 0 and (el['left'] or 0) + el['width'] >= W:
            bands.append(el['i'])
            for yy in (el['top'] or 0, (el['top'] or 0) + el['height']):
                if 8 < yy < H - 8:
                    seams[round(yy)] = max(seams.get(round(yy), -1), el['i'])   # the last band painted at the seam
    if len(bands) >= 2 and seams and not render_sheet:
        crossing = False
        for el in els:
            if el['parent'] is not None or el['i'] in bands:
                continue
            box = None
            if el['cls'] & {'it-panel', 'it-hatch', 'it-dots', 'it-stripes', 'it-lines', 'it-fill', 'it-pic'} \
                    and el['width'] and el['height']:
                x, y = origin(els, el)
                box = (y, y + el['height'])
            elif el['tag'] in ('it-bar', 'it-rule', 'it-axis') and el['top'] is not None:
                a = el['a']
                ln = float(a.get('len', a.get('w', 0)) or 0)
                if el['tag'] == 'it-axis' and a.get('dir', 'down') in ('down', 'up') and not a.get('angle'):
                    box = (el['top'], el['top'] + ln)
                elif el['tag'] == 'it-bar' and 'up' in el['cls']:
                    box = (el['top'], el['top'] + ln)
                elif el['height']:
                    box = (el['top'], el['top'] + el['height'])
            for gi, gb in giants:
                if gi == el['i']:
                    box = (gb[1], gb[3])
            # it spans a seam and is painted after the bands there (a band painted later would hide it)
            if box and any(box[0] < sy - 8 and box[1] > sy + 8 and el['i'] > last for sy, last in seams.items()):
                crossing = True
                break
        if not crossing:
            out.append(f'{len(bands)} full-width bands with nothing crossing their seams (at '
                       + ', '.join(str(v) for v in sorted(seams)) + ' px): the set always runs something across '
                       'them, a column, a rule or a label strip down through the bands, or the giant or the '
                       'drawing over the seam (industrial-tech.md, step 2)')
    # 6. a render sheet's type: few words, small; never an original's giant restaged
    if render_sheet:
        for el in els:
            if 'it-title' in el['cls'] and giants:
                fs, _ = block_style(src, 'it-title', el)
                cap = 73.0 * fs / W
                if cap > 2.7:
                    out.append(f'the title\'s cap is {cap:.1f}% of the width on a render sheet with a giant: the set\'s is '
                               '2.4% in the regular mono, so the numeral carries the page (industrial-tech.md, step 2)')
            if el['cls'] & {'it-list', 'it-small'}:
                n = sum(1 for line in el['lines'] if line)
                if n > 3:
                    out.append(f'a block of {n} lines on a render sheet: the set carries 2 or 3 lines a block '
                               '(industrial-tech.md, step 2)')
        for _, gb in giants:
            tb = (ORIGINAL_GIANT[0] * W, ORIGINAL_GIANT[1] * H, ORIGINAL_GIANT[2] * W, ORIGINAL_GIANT[3] * H)
            inter = overlap(gb, tb)
            iou = inter / ((gb[2] - gb[0]) * (gb[3] - gb[1]) + (tb[2] - tb[0]) * (tb[3] - tb[1]) - inter)
            if iou > 0.4:
                out.append(f'the giant sits where an original\'s stood (its box overlaps it by {iou:.2f}): a render sheet\'s '
                           'giant hangs whole on the title\'s left edge, above the title or in the upper or middle '
                           'third, never at the foot of the left edge under the title (industrial-tech.md, step 2)')
    # ---- tells a blind critic named: the giant left whole, a column grid, loose small type, codes that are values in
    #      the corners, no icon, a stat on the orange block ----
    def anc(el):
        a, q = set(), el['parent']
        while q is not None:
            a.add(q)
            q = els[q]['parent']
        return a

    def text_box(el):
        cls = next((c for c in TEXT_BLOCKS if c in el['cls']), None)
        if not cls:
            return None
        fs, lh = block_style(src, cls, el, css)
        lines = [ln for ln in el['lines'] if ln] or [[('text', el['text'].strip())]]
        longest = max(len(' '.join(t for _, t in ln)) for ln in lines)
        x, y = origin(els, el)
        w, h = 0.6 * fs * longest, len(lines) * lh * fs
        if 'it-turn' in el['cls']:
            return (x, y - w, x + h, y)
        return (x, y, x + w, y + h)

    def el_box(el):
        if el['cls'] & set(TEXT_BLOCKS):
            return text_box(el)
        if el['width'] and el['height']:
            x, y = origin(els, el)
            return (x, y, x + el['width'], y + el['height'])
        return None

    def turned(el):
        return 'it-turn' in el['cls'] or any('it-turn' in els[q]['cls'] for q in anc(el))

    def in_card(el):
        return any('it-panel' in els[q]['cls'] and els[q]['width'] and els[q]['width'] < 0.4 * W for q in anc(el))

    # 7. the giant broken into shapes (industrial-tech.md, step 3): a panel's side edge or the trim through its letters,
    #    cut on 2 or 3 sides, a card over part of two letters, a drawing or type across it, a hatch
    #    band behind it. A sliver off its feet or top leaves the code whole ("F-1 stays fully legible")
    # the sheet's giant, never a card's own numeral, which a ghost giant used to leave as the one judged
    main = [(gi, gb) for gi, gb in giants if not els[gi]['cls'] & {'ghost', 'outline'} and not in_card(els[gi])] \
        or [(gi, gb) for gi, gb in giants if not in_card(els[gi])] or giants
    notes = []
    for gi, gb in main:
        el = els[gi]
        c, vis = clipped(gi, gb)
        gw, gh = gb[2] - gb[0], gb[3] - gb[1]
        cut = {'left': max(0.0, c[0] - gb[0]) / gw, 'right': max(0.0, gb[2] - c[2]) / gw,
               'top': max(0.0, c[1] - gb[1]) / gh, 'feet': max(0.0, gb[3] - c[3]) / gh}
        va = max(1.0, (vis[2] - vis[0]) * (vis[3] - vis[1]))
        how = None
        mine = anc(el)
        for o in els:
            if o['i'] == gi or o['i'] in mine:
                continue
            b = el_box(o)
            if not b or overlap(b, vis) <= 0:
                continue
            share = overlap(b, vis) / va
            if o['i'] > gi and 'it-panel' in o['cls']:
                if b[0] <= vis[0] + 2 and b[2] >= vis[2] - 2:     # a band across its whole width: a top or foot cut
                    side = 'top' if b[1] <= vis[1] + 2 else 'feet' if b[3] >= vis[3] - 2 else None
                    if side:
                        cut[side] = max(cut[side], (min(b[3], vis[3]) - max(b[1], vis[1])) / gh)
                    elif share >= 0.05:
                        how = 'a panel across it'
                elif share >= 0.05:
                    how = 'a card over part of it'
            elif o['i'] > gi and (o['cls'] & (set(TEXT_BLOCKS) | {'it-lines', 'it-fill', 'it-pic'})
                                  or o['tag'] in ('it-rule', 'it-axis')) and share >= 0.01:
                how = 'type or a drawing across it'
            elif o['i'] < gi and 'it-hatch' in o['cls'] and share >= 0.02:
                how = 'a hatch band behind it'
        if (cut['left'] >= 0.08 or cut['right'] >= 0.08 or cut['top'] >= 0.3 or cut['feet'] >= 0.3
                or sum(v > 0.02 for v in cut.values()) >= 2) and turned(el):
            how = how or 'cut'     # only a turned giant is cut by the trim or a seam; check 14 below
        if how:
            break
        side = max(cut, key=cut.get)
        notes.append((el['text'] or '').strip() + (f' (only {cut[side]:.0%} of its cap off its {side})' if cut[side] > 0.02
                                                    else ' (nothing cuts, covers or crosses it)'))
    else:
        if main:
            out.append('the giant stays whole: ' + '; '.join(notes) + '. The set breaks an upright giant with a card '
                       'over part of two letters, a drawing or type across it or a hatch band behind it; only a '
                       'turned giant runs off the trim or under a seam mid-letter (industrial-tech.md, step 3)')
    if not render_sheet:
        # 8. never three panels stacked on one pair of edges: the set's step (one spine runs through 12 x-edges)
        cols = [e for e in els if e['parent'] is None and 'it-panel' in e['cls'] and e['width'] and e['height']
                and e['width'] < 0.95 * W]
        best = []
        for a_ in cols:
            l0, r0 = a_['left'] or 0.0, (a_['left'] or 0.0) + a_['width']
            same = sorted((b for b in cols if abs((b['left'] or 0.0) - l0) <= 4
                           and abs((b['left'] or 0.0) + b['width'] - r0) <= 4), key=lambda e: e['top'] or 0.0)
            run = same[:1]
            for b in same[1:]:
                if (b['top'] or 0.0) <= (run[-1]['top'] or 0.0) + run[-1]['height'] + 4:
                    run.append(b)
                else:
                    best = run if len(run) > len(best) else best
                    run = [b]
            best = run if len(run) > len(best) else best
        if len(best) >= 3:
            l0 = best[0]['left'] or 0.0
            out.append(f'{len(best)} panels stacked on one pair of edges (x {l0:.0f} to {l0 + best[0]["width"]:.0f}): a '
                       'column of one width reads as a template grid. The set\'s panels differ in width and step (one '
                       'spine runs through 12 x-edges), and cards overlap (industrial-tech.md, step 3)')
    # 9. blocks of type set tight: lines 1.14 to 1.65 caps apart (median 1.34 over 13 blocks), a list's 2.1
    worst = {}
    for el in els:
        cls = next((k for k in ('it-title', 'it-small', 'it-code') if k in el['cls']), None)
        if not cls or sum(1 for ln in el['lines'] if ln) < 2:
            continue
        fs, lh = block_style(src, cls, el, css)
        if lh / 0.73 > 1.68 and lh / 0.73 > worst.get(cls, (0.0, 0.0))[0]:
            worst[cls] = (lh / 0.73, lh)
    for cls, (ratio, lh) in worst.items():
        out.append(f'.{cls} set loose: its lines {ratio:.2f} caps apart (line-height {lh:g}); the set\'s blocks run 1.14 '
                   'to 1.65 caps apart (median 1.34), a list 2.1: line-height 0.83 to 1.2 (industrial-tech.md, step 4)')
    # 10. tiny codes are designations hung on a rule, a header or a panel's top or foot: never values with their
    #     units and never in three corners (2 at most)
    codes = [el for el in els if 'it-code' in el['cls']]
    valued = [w for w in (' / '.join(' '.join(t for _, t in ln) for ln in el['lines'] if ln) or (el['text'] or '')
                          for el in codes) if UNIT.search(w.upper())]
    if len(valued) >= 2:
        out.append(f'{len(valued)} tiny codes are values with their units ("' + '", "'.join(v[:18] for v in valued[:3])
                   + '"): the set\'s are designations, letters and digits joined by a dot, dash or slash (AR.01, FR-02, '
                   'DF.ARCH/*); a value goes in a bar or a list (industrial-tech.md, step 5)')
    corners = set()
    for el in codes:
        b = text_box(el)
        if b is None:
            continue
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        hx = 'l' if cx < 0.2 * W else 'r' if cx > 0.8 * W else None
        hy = 't' if cy < 0.2 * W else 'b' if cy > H - 0.2 * W else None
        if hx and hy:
            corners.add(hy + hx)
    if len(corners) >= 3:
        out.append(f'tiny codes in {len(corners)} corners of the sheet: the set holds one in 2 corners at most; it hangs its codes on a rule, a header or a panel\'s top or foot (industrial-tech.md, step 5)')
    # 11. small line icons on 7 of the 8 dark sheets with panels
    dark = float(np.median(rgb[..., :3] @ LUMA)) < 100
    if not render_sheet and dark and sum(1 for e in els if 'it-panel' in e['cls']) >= 2 \
            and not any(e['tag'] == 'it-icon' for e in els):
        out.append('no icon: 7 of the 8 dark sheets with panels carry small line icons, 9 to 18 px, white or grey (a '
                   'circled arrow, a cube, a diamond, a globe, an x box): <it-icon kind="circle-arrow"> (industrial-tech.md, '
                   'step 5)')
    # 12. the orange block holds no measured value: a plain square or tab, a second giant numeral or a code, a title
    for el in els:
        if 'it-panel' in el['cls'] and 'orange' in el['cls']:
            words = ' '.join(o['text'].strip() for o in els if el['i'] in anc(o) and (o['text'] or '').strip())
            m_ = UNIT.search(words.upper())
            if m_:
                out.append(f'a measured value on the orange block ("{m_.group(0).strip()}"): no original\'s orange block '
                           'holds a value with its unit; it is a plain square or tab, a card with a second giant numeral '
                           'or a code, or a panel holding the title (industrial-tech.md, '
                           'step 5)')
                break
    # 13. layers: a card or panel lies across another panel's edge, the giant or the picture ("nothing overlaps,
    #     nothing is rotated and nothing casts a shadow"). Every dark original with panels stacks at least once, most
    #     in two or more places
    dark = float(np.median(rgb[..., :3] @ LUMA)) < 100
    pans = [e for e in els if ('it-panel' in e['cls'] or 'it-pic' in e['cls']) and e['width'] and e['height']
            and e['width'] < 0.95 * W]
    if not render_sheet and dark and len(pans) >= 3:
        def box(e):
            x, y = origin(els, e)
            return (x, y, x + e['width'], y + e['height'])

        def inside(a, b):
            return a[0] >= b[0] - 1 and a[1] >= b[1] - 1 and a[2] <= b[2] + 1 and a[3] <= b[3] + 1
        stacks = 0
        for a_ in pans:
            ba = box(a_)
            for b_ in pans + [els[gi] for gi, _ in giants]:
                if b_ is a_ or b_['i'] > a_['i'] or b_['i'] in anc(a_) or a_['i'] in anc(b_):
                    continue
                bb = box(b_) if b_ in pans else dict(giants)[b_['i']]
                if overlap(ba, bb) > 64 and not inside(ba, bb) and not inside(bb, ba):
                    stacks += 1
                    break
                if b_ not in pans and overlap(ba, bb) > 64:
                    stacks += 1
                    break
        if stacks == 0:
            out.append('nothing overlaps: no card or panel lies across another panel\'s edge, the giant or the picture. '
                       'Every dark original with panels stacks at least once, most in two or more '
                       'places: lay a card (.it-cut; a #0F0F0F shade panel '
                       '10 px behind it only where it falls on white or pale) across a panel\'s edge and the giant or the picture '
                       '(industrial-tech.md, step 3)')
    # ---- giants cut off by the trim or left grey, a bare dot field, a description at the top left, a black shadow
    #      on dark, a render sheet's numeral off the text margin ----
    # 14. an upright giant stays whole on the sheet (5 of 5); only a turned giant runs off the trim or under a seam.
    #     A giant cut by the trim or a panel's side reads as "cut off ... like an accident". A card's own numeral
    #     and a ghost behind a white giant are exempt
    for gi, gb in giants:
        el = els[gi]
        if turned(el) or in_card(el) or el['cls'] & {'ghost', 'outline'}:
            continue
        c, vis = clipped(gi, gb)
        gw, gh = gb[2] - gb[0], gb[3] - gb[1]
        lost = {'left': c[0] - gb[0], 'right': gb[2] - c[2], 'top': c[1] - gb[1], 'feet': gb[3] - c[3]}
        side = max(lost, key=lost.get)
        share = lost[side] / (gw if side in ('left', 'right') else gh)
        if share >= 0.04:
            out.append(f'the upright giant "{(el["text"] or "").strip()}" is cut off: {share:.0%} of it lost past its '
                       f'{side} edge (the trim or its panel). The set\'s upright giants stay whole on the sheet (5 of 5), broken by a card over part of two letters, a drawing or type across it, or '
                       'a hatch band behind it; only a turned giant runs off. Bring it inside, or turn it '
                       '(industrial-tech.md, step 3)')
    # 15. the hero giant (the largest) is white, or the ink on orange or pale (7 of 9); grey only turned, a
    #     ghost only under a drawing. A grey or ghost hero "makes no move", "pick one hero"
    if giants:
        hi, hb = max(giants, key=lambda g: g[1][3] - g[1][1])
        he = els[hi]
        tone = he['cls'] & {'ghost', 'outline', 'grey', 'mid'}
        # a drawing runs across most of its ghost giant; a drawing's box meeting only its last letter (0.21) is not enough
        crossed = any(o['i'] > hi and 'it-lines' in o['cls'] and el_box(o)
                      and overlap(el_box(o), hb) > 0.3 * (hb[2] - hb[0]) * (hb[3] - hb[1]) for o in els)
        if tone and not (tone <= {'grey', 'mid'} and turned(he)) and not (tone <= {'ghost', 'outline'} and crossed):
            out.append(f'the largest giant "{(he["text"] or "").strip()}" is {"/".join(sorted(tone))}: the set\'s hero '
                       'giant is white, or the ink on orange or pale (7 of 9); grey only '
                       'turned or as a white giant\'s second half (a smaller giant), a ghost only under the '
                       'drawing that crosses it (industrial-tech.md, step 3)')
    # 16. a dot field lies under something: a giant, a drawing, a card, type. Never a bare rectangle of dots with only
    #     squares or plus marks on it ("an empty dotted rectangle doing nothing")
    for el in els:
        if 'it-dots' not in el['cls'] or not el['width'] or not el['height']:
            continue
        x, y = origin(els, el)
        db = (x, y, x + el['width'], y + el['height'])
        area = el['width'] * el['height']
        mine = anc(el)
        held = any(overlap(gb, db) > 0.08 * area for _, gb in giants)
        for o in els:
            if held:
                break
            if o['i'] == el['i'] or o['i'] in mine or o['tag'] in ('it-sq', 'it-plus') \
                    or o['cls'] & {'it-dots', 'it-hatch', 'it-shade'}:
                continue
            b = el_box(o)
            if not b:
                continue
            if 'it-panel' in o['cls'] and o['i'] < el['i']:
                continue                                  # the panel it lies on
            if overlap(b, db) > 0.08 * area:
                held = True
        if not held:
            out.append(f'a bare dot field at {x:.0f}, {y:.0f} ({el["width"]:.0f} x {el["height"]:.0f}): nothing lies on '
                       'it but marks. Lay it under the giant, the drawing, a card or a block of type, or delete it '
                       '(industrial-tech.md, step 5)')
    # 17. no mono block of two or more lines in the top-left corner (only a title in the wide face sits there).
    #     A mid-weight headline or a description set loosely leaded there reads as a template
    for el in els:
        if not el['cls'] & {'it-title', 'it-list', 'it-small'} or el['cls'] & {'wide', 'it-turn'}:
            continue
        lines = [ln for ln in el['lines'] if ln]
        if len(lines) < 2 or any(k == 'num' for ln in lines for k, _ in ln):
            continue
        b = text_box(el)
        if b and b[0] < 0.22 * W and b[1] < 0.17 * H:
            out.append(f'a mono block of {len(lines)} lines in the top-left corner ("'
                       + ' '.join(t for _, t in lines[0])[:20] + '"): never the mono title or a description there; '
                       'the title goes where its layout puts it (industrial-tech.md, step 4)')
            break
    # 18. a hard shadow falls on a light surface (a card on a white giant); on a dark panel or the ground a near-black
    #     slab reads as "a heavy black offset"
    sc = rgb.shape[1] / W
    for el in els:
        if not el['cls'] & {'it-shade', 'it-offset'} or not el['width'] or not el['height']:
            continue
        x, y = origin(els, el)
        w, h = el['width'], el['height']
        o = 10 if 'it-offset' in el['cls'] else 0
        pts = [(x + w + o + 4, y + o + t * (h - 4)) for t in np.linspace(0.15, 0.95, 9)] \
            + [(x + o + t * (w - 4), y + h + o + 4) for t in np.linspace(0.15, 0.95, 9)]
        vals = [float(rgb[int(py * sc), int(px_ * sc), :3] @ LUMA) / 255.0 for px_, py in pts
                if 0 <= int(px_ * sc) < rgb.shape[1] and 0 <= int(py * sc) < rgb.shape[0]]
        if vals and float(np.median(vals)) < 0.45:
            out.append(f'a hard shadow at {x:.0f}, {y:.0f} falls on a dark surface (L {float(np.median(vals)):.2f} '
                       'beside it): the set\'s one shadow lies on the white giant; on a dark panel the card casts '
                       'none (industrial-tech.md, step 3)')
    # 19. a render sheet's giant hangs on the type's left edge ("the designer anchors the big numeral on the text
    #     margin")
    if render_sheet and giants:
        hi, hb = max(giants, key=lambda g: g[1][3] - g[1][1])
        xs = [origin(els, e)[0] for e in els if 'it-title' in e['cls'] and 'it-turn' not in e['cls']]
        if xs and not turned(els[hi]) and min(abs(hb[0] - xx) for xx in xs) > 12:
            out.append(f'the giant\'s ink starts at {hb[0]:.0f} px and the title at {min(xs):.0f}: on a render sheet '
                       'the giant hangs on the title\'s left edge (industrial-tech.md, step 2)')
    return out


def report(m, label, limits):
    bad = 0
    for k, (lo, hi, what, fix) in limits.items():
        if k not in m:
            continue
        v = m[k]
        ok = lo <= v <= hi
        bad += not ok
        print(f'{"check:" if ok else "PROBLEM"} {k} {v:.3f} ({what}; the set {lo} to {hi})' + ('' if ok else f': {fix}'))
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('images', nargs='+')
    ap.add_argument('--original', action='store_true', help='measure originals as they are')
    ap.add_argument('--table', action='store_true', help='one row per original')
    a = ap.parse_args()
    if a.original:
        rows = []
        for f in a.images:
            if not re.search(r'\.(jpe?g|png|webp)$', f, re.I):
                continue
            rgb = np.asarray(at1080(Image.open(f).convert('RGB')), np.float64)
            m = measure(rgb)
            rows.append((Path(f).name, m))
        keys = sorted({k for _, m in rows for k in m})
        if a.table:
            print('piece ' + ' '.join(keys))
            for name, m in rows:
                print(name[:14], ' '.join(f'{k}={m[k]:.3f}' if k in m else f'{k}=-' for k in keys))
            print('range:')
            for k in keys:
                v = [m[k] for _, m in rows if k in m]
                print(f'  {k}: {min(v):.3f} to {max(v):.3f}, median {float(np.median(v)):.3f}, '
                      f'p25-p75 {np.percentile(v, 25):.3f}-{np.percentile(v, 75):.3f} ({len(v)} of {len(rows)})')
        bad = 0
        for name, m in rows:
            for k, (lo, hi, *_r) in LIMITS.items():
                if k in m and not lo <= m[k] <= hi:
                    bad += 1
                    print(f'outside: {name} {k} {m[k]:.3f} (limits {lo} to {hi})')
        print(f'{len(rows)} originals, {bad} numbers outside the limits')
        return
    n = 0
    for f in a.images:
        piece = Path(f)
        d = piece.parent.parent if piece.parent.name == 'out' else piece.parent
        rgb = np.asarray(at1080(as_blind(Image.open(f))), np.float64)
        html = d / 'piece.html'
        m = measure(rgb, big_picture(html) if html.exists() else None)
        print(f'== {f}')
        n += report(m, f, LIMITS)
        print(f'check: bleed_sides {m["bleed_sides"]} (sides something runs off: 9 of 11 originals break the margin on 1 to 4 '
              'sides; only two keep one all round, with a central spine or a frame)')
        if html.exists():
            probs, sizes, _ = page_problems(html, d / 'work' / 'render.txt')
            W = 1080
            mw = re.search(r'<print-canvas[^>]*\sw="(\d+)"', html.read_text())
            if mw:
                W = int(mw.group(1))
            probs += page_size_problems(sizes, W, bool(m.get('render_sheet')))
            cssf = d / 'industrial-tech.css'
            probs += layout_problems(html.read_text(), rgb, W, bool(m.get('render_sheet')),
                                     cssf.read_text() if cssf.exists() else '')
            if sizes:
                print(f'check: type {sizes["n"]} sizes, the largest cap {70.5 * sizes["big"] / W:.1f}% of the width, '
                      f'the smallest cap {sizes["small_cap_pct"]:.2f}%')
            else:
                print('check: no "type:" line in work/render.txt: render with '
                      '`node <kit>/print.mjs render <dir> > <dir>/work/render.txt 2>&1` to have the sizes checked')
            for msg in probs:
                print('PROBLEM ' + msg)
            n += len(probs)
        else:
            print(f'check: no piece.html beside {f}: the page checks were skipped. Run check.py on <dir>/out/piece.png, '
                  'where it reads <dir>/piece.html and <dir>/work/render.txt')
        print(f'{n} PROBLEM lines' if n else 'no PROBLEM lines')


if __name__ == '__main__':
    main()
