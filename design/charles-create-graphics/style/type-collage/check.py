#!/usr/bin/env python3
"""Brutalist typography: measures a rendered piece the way the set was measured, as a blind critic sees it, and prints a
PROBLEM line for every number outside the set's range. Run it before saving and fix every PROBLEM.

    node <kit>/print.mjs render <dir> > <dir>/work/render.txt 2>&1
    python3 -I check.py <dir>/out/piece.png

It reads <dir>/piece.html (each giant word's and Japanese box from its data-x/y/w/h, which type-collage.js fills; the
kit saves no out/tc.json, so that file is read only when one exists), its pictures in <dir>/pic/, and
<dir>/work/render.txt (the kit's "type:" line, for the smallest type). The piece is first
stored the way the blind set stores it beside the originals, which are X's JPEG copies: shrunk to 1536 px wide, saved
once as JPEG at quality 80, then measured at 1080 px wide.

    python3 -I check.py --original <refs>/*.jpg [--table]

measures originals as they are (no file history added): how the ranges below were set. Every original passes.

What it measures (the set's ten at 1080 px wide):
  grade      darkest 1% and 5%, the median, the lights' chroma, pure black and pure white
  inks       the share of saturated colour, how many hue families, and that the neutrals stay neutral
  flat       plain ground with nothing on it (8 px blocks at 512 px, as `E set` counts it)
  grain      the noise on each flat surface: cream stock, black ground, spot ink (probe's noise: the std of the image
             minus its 3 px box blur; clumping r: lag-1 correlation of the image minus its 9 px box blur)
  letters    the grain inside the giant letters against their own colour's ground, and their edge rise
  sizes      the largest word's cap, the Japanese, the smallest type and the ratio between them (from the page)
  edges      a margin of plain stock on all four sides, and a tilt, shadow, radius or tape in the page
  black      the black inside the giant letters: the set's print a deep ink, never a dark grey (proof 1)
  voice      the label cell's voice, from the page: the number and the tagline in the mono (proof 1)
  rims       a light rim round a cut-out picture (photo.py --stroke on a silhouette: proof 1's "sticker halo")
  marks      the share of the black's and the cream's 1-3 px band beyond 3 of its std: the print's specks, scratches
             and break-up, which an even digital grain lacks (proof 2's "one even digital grain with round dust specks")
  mottle     the 15-31 px band on the black and the cream: the paper scan's mottle (proof 1's "flat, unmottled black")
  jp weight  from the page: the CSS's stroke that thickens the Japanese to the set's weight (proof 2's "looks thin")
  touching   the giant letters, at the render's own 2x: a word whose letters print as fewer pieces than it has
             letters has two touching (rule 1; round 3's KERN and DROP at the old default track)
  voice      every small word in the mono: a bold grotesk label (.tc-label) prints a PROBLEM (round 3's BY EYE)
  counter    the folio, from the page: NN / NN in the mono, its zeros slashed, never dotted (proof 2), counting to 10
             unless <print-canvas data-series="N"> names the brief's own series (proof 3), and never a place the
             set's six hold, 01, 02, 03, 06, 08 or 10 (rounds 1 and 2: every same-hand critic held a repeat)
  marks_long, marks_spread   the black's marks: how many are long (hairs) and how unevenly they gather (proof 3)
  mottle_ink the spot ink's broad mottle: an ink that prints evenly reads as a flat fill (proof 3)
  photo_mid  the main photograph's middle greys: the set's are pushed to a hard print's contrast (proof 3)
  edge_wobble  the giant letters' edges: the set's are worn, a vector edge is straight (proof 3)
  mottle_scale the flats' mottle by size: the set's falls off from the 15-31 px band to the 31-63 px band, where a
             cloud filter's rises (round 1's "Photoshop Clouds" pink and cream)
  speck_deep the flats' deep marks over their faint ones, on the black and the cream: the set's many faint marks and
             few deep ones, where round 2's sparse deep specks read as "an even digital noise with black specks
             sprinkled across"
For an original, photo_mid and edge_wobble need its boxes (--boxes: a JSON of each original's giant words and main
photograph as fractions of the sheet, read off it by eye; the study keeps it with its numbers).
"""
import argparse
import io
import json
import math
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

import numpy as np
from PIL import Image

LUMA = np.array([0.299, 0.587, 0.114])

# The set's ranges, measured with this script on the ten at 1080 px wide (--original --table), or from the tags where
# a number needs the type alone. name: (low, high, what it is, what to do)
LIMITS = {
    'L_p1': (0.0, 0.17, 'darkest 1% (OKLab L)',
             'the shadows reach near black: darkest 1% at L 0.0 to 0.16 on all ten. Let a photograph\'s shadows or a black '
             'block go down to #141312; never lift the blacks to grey'),
    'L_p5': (0.08, 0.26, 'darkest 5% (L)', 'the set: 0.11 to 0.22. A sheet with no black block or deep shadow reads washed out'),
    'L_p95': (0.62, 0.98, 'lightest 5% (L)', 'the set: 0.66 to 0.98: the lights stop at the cream stock or a '
              'photograph\'s highlight, never a white ground'),
    'C_light': (0.0, 0.046, 'chroma of the flat cream stock (median C of its flat tiles)',
                'the stock is a warm near-neutral cream (C 0.008 to 0.042, 02\'s peach the warmest): a tinted ground '
                'is off the set'),
    'white': (0.0, 0.045, 'pure white share (L > 0.97 at 512 px)', 'paper is never #fff: under 4.3% on all ten'),
    'black': (0.0, 0.03, 'pure black share (L < 0.08 at 512 px)', 'printed black is never #000: under 2.3% on all ten'),
    'flat': (0.0, 0.20, 'plain ground with nothing on it (8 px blocks at 512 px with L std < 0.01)',
             'the set has almost none: 0.00 to 0.03 on nine of ten (10\'s cobalt field 0.19). Fill the sheet: blocks, '
             'pictures, type, cells; and keep the grain on every surface (stock.py), which also breaks a flat'),
    'ink_share': (0.02, 0.40, 'share of the sheet in a saturated spot ink (C > 0.12)',
                  'one spot ink covers 2.5 to 36% of the sheet (median 12): a block, bars, marks, one object'),
    'hues': (1, 2, 'hue families over 1% of the sheet', 'one spot ink (eight of ten), two at most (04, 10)'),
    'C_neutral': (0.0, 0.03, 'chroma of the neutral areas (median C where C < 0.12 and 0.2 < L < 0.85)',
                  'the photographs stay neutral black-and-white (C under 0.025 on nine of ten): grey the picture, '
                  'and let the ink colour only one object (photo.py --keep)'),
    'grain_cream': (4.2, 9.5, 'grain on the flat cream stock (noise at 1080)',
                    'the stock carries noise 4.4 to 8.5 with specks: lay stock.py\'s two overlays over the whole sheet'),
    'grain_black': (3.2, 6.5, 'grain on the flat black ground', 'the black carries noise 3.5 to 5.0 with pale specks: stock.py'),
    'grain_ink': (4.0, 14.0, 'grain on the flat spot ink', 'the inks carry noise 4.7 to 13.5: stock.py, never a clean fill'),
    'r_grain': (0.22, 0.62, 'clumping of the stock\'s grain (r)', 'the set: 0.29 to 0.58: a fine, clumped grain, never '
                'pixel noise (r near 0) or a blur (r near 1)'),
    'photo_vs_stock': (1.6, 6.0, 'grain on the photographs\' plain middle tones over the stock\'s',
                       'the photographs are grainier than the stock, and the stock is never clean (their plain greys 8.6 '
                       'to 19.7 against the stock\'s 4 to 7; measured 2.4 and 2.7 on the two originals with plain greys): '
                       'one even grain over everything, or grain on the pictures only, is a copy\'s tell. photo.py\'s '
                       'grain on each picture (--grain 12), stock.py\'s overlays over the whole sheet'),
    'letter_grain': (3.2, 12.0, 'grain deep inside the giant letters (7 px in from every edge at 1080)',
                     'the letters carry the stock\'s grain: noise 3.7 to 10.7 inside the set\'s giant strokes. Crisp, clean '
                     'letters over grainy stock or a grainy picture are a copy\'s first tell: the overlays go last, over the type'),
    'letter_vs_ground': (0.7, 3.0, 'grain inside the giant letters over the grain on their colour\'s flat ground',
                         'the letters carry the stock\'s grain and no less (inside giant strokes noise 3.7 to 10.7 against '
                         'their grounds\' 3.6 to 8.5): the overlays must lie over the type, never under it'),
    'edge_display': (0.75, 1.6, 'edge rise of the giant letters, px at 1080', 'crisp: 0.9 to 1.45 px on all ten; nothing '
                     'blooms, blurs or bleeds them'),
    'cap_max': (18.0, 46.0, 'the largest word\'s cap height, % of the width', 'the set: 19 to 45% (median 27, middle half '
                '25 to 32)'),
    'jp': (8.0, 30.0, 'the Japanese gloss\'s height, % of the width', 'the set: 8.5 to 29% (median 15)'),
    'small_cap': (1.2, 2.7, 'cap height of the smallest type, % of the width', 'the set: 1.3 to 2.6% (median 1.9)'),
    'ratio': (9.0, 36.0, 'largest cap over smallest cap', 'three tiers and no middle: 9.5 : 1 to 35 : 1 (median 13.5)'),
    'trim': (0.0, 1.6, 'the largest word\'s nearest trim, % of the width', 'giant words stop within 1.5% of the width of a '
             'trim or run off it (nine of ten): no margin'),
    'marks_black': (0.95, 2.2, 'marks on the flat black (% of its 1-3 px band beyond 3 of its std, at 1080)',
                    'the set\'s blacks are pocked and scratched where the ink broke up: 0.99 to 1.80% (median 1.3; even '
                    'grain gives 0.27, proof 2 had 0.73 and its critic saw "one even digital grain with round dust specks"). '
                    'Lay stock.py\'s overlays over the whole sheet, last, with its default amount'),
    'marks_cream': (0.45, 2.8, 'marks on the flat cream (% of its 1-3 px band beyond 3 of its std)',
                    'the set\'s cream carries specks and fibres: 0.48 to 2.54% (median 1.3): stock.py\'s overlays'),
    'mottle_black': (0.85, 2.4, 'the broad mottle of the flat black (std of its 15-31 px band)',
                     'the set\'s black is never flat: 0.89 to 2.12 (median 1.2): stock.py\'s overlays'),
    'mottle_cream': (0.95, 2.6, 'the broad mottle of the flat cream (std of its 15-31 px band)',
                     'the set\'s cream is a mottled paper: 1.02 to 2.37 (median 1.6): stock.py\'s overlays'),
    'marks_long': (0.0, 0.14, 'the black\'s marks 6 px or longer (share of its mark px, 17 px in from anything else)',
                   'the set\'s blacks break up in specks and short marks: 2 to 13% of their mark px lie in marks 6 px or '
                   'longer (median 9), where proof 3 had 16% and its critic saw "small curly hairs ... a tiled overlay". '
                   'Copy the style folder\'s stock.py and lay its overlays with their defaults'),
    'marks_spread': (0.72, 2.5, 'how unevenly the black\'s marks gather (std over mean of their count per 32 px tile)',
                     'the set\'s marks crowd some places and leave others clean: 0.76 to 1.28 on the black (median 0.92), '
                     'where an even overlay gives 0.63 and proof 3\'s critic saw marks "at one density": stock.py\'s '
                     'defaults'),
    'mottle_ink': (1.4, 4.6, 'the broad mottle of the spot ink\'s flats (std of its 15-31 px band, 16 px in)',
                   'the set\'s inks print unevenly: 1.6 to 4.3 (median 2.7; 09\'s and 02\'s orange 1.6 and 2.0, 05\'s '
                   'yellow 4.3), where proof 3\'s orange had 1.1 and its critic saw "a flat rectangle": stock.py\'s '
                   'overlays, last, over the inks too'),
    'photo_mid': (0.10, 0.46, 'the main photograph\'s middle greys (share of its neutral px at L 0.35 to 0.65)',
                  'the set\'s photographs are pushed to a hard print\'s contrast: 13 to 45% of their neutral px in the '
                  'middle greys (median 16), where the three proofs\' plain stretch kept 40 to 50% and proof 3\'s critic '
                  'saw "smooth grey plus noise". photo.py\'s --contrast (default 12; up to 16 for a take that is mostly '
                  'a middle grey)'),
    'edge_wobble': (0.062, 0.2, 'the giant letters\' edges: the residual std (px at 1080) of their straight runs',
                    'the set\'s letters print with worn edges: 0.067 to 0.153 px (median 0.087), where the proofs\' '
                    'vector edges measured 0.051 to 0.058 and proof 3\'s critic saw "clean, unworn letters". '
                    'type-collage.js wears every giant word, Japanese character and empty block: keep the style '
                    'folder\'s JS and never set data-wear="0"'),
    'mottle_scale': (0.0, 1.0, 'the flats\' mottle by size: the std of the 31-63 px band over the 15-31 px band, on '
                     'the cream, black and ink flats (each 33 px in), averaged by their size',
                     'the set\'s mottle falls off with size: 0.68 to 0.91 (median 0.80), where round 1\'s three measured '
                     '1.24 to 1.35 and every same-hand critic saw "a uniform cloudy mottle ... laid over everything as a '
                     'filter", "a render-clouds filter". Copy the style folder\'s stock.py (its mottle cells are 9 to '
                     '12 px since round 1) and never add a slow noise, cloud or texture image of your own'),
    'speck_deep_black': (0.0, 0.21, 'the black\'s deep marks: pale marks 60 luma or more over its 9 px neighbourhood, '
                         'over those 25 or more (17 px in, where 40 or more)',
                         'the set\'s blacks break up in many faint marks and few deep ones: 0.07 to 0.20 (median 0.12), '
                         'where round 2\'s three measured 0.21 to 0.39 and every same-hand critic saw "an even digital '
                         'noise with ... specks sprinkled across", "a uniform digital speckle ... on top of everything". '
                         'Copy the style folder\'s stock.py (its marks are faint and many since round 2) and lay its '
                         'overlays with their defaults'),
    'speck_deep_cream': (0.0, 0.48, 'the cream\'s deep marks: dark marks 60 luma or more under its 9 px neighbourhood, '
                         'over those 25 or more (17 px in, where 40 or more)',
                         'the set\'s cream: 0.05 to 0.31 on nine of ten (median 0.16; 10\'s 0.47), where round 2\'s '
                         'BASELINE measured 0.61: stock.py\'s defaults'),
    'letter_black': (0.0, 17.5, 'the black inside the giant black letters (median luma 0 to 255 of their cores, 12 px in, at 1080)',
                     'the set\'s black words on the stock print a deep ink black: luma 8 to 16 (median 9) inside GRID, ART, '
                     'DIRECTION, LOUD, MAKE, SOFT POWER, PAPER, JAM and HAND, where proof 1\'s #141312 printed 20 and its '
                     'critic saw "flat, unmottled black". Letters and blocks on the stock take --black (#020202 before the '
                     'grain); only a black sheet\'s ground takes --black-stock'),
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


def lag1(a, mask=None):
    rs = []
    for u, v, m in ((a[:, :-1], a[:, 1:], None if mask is None else mask[:, :-1] & mask[:, 1:]),
                    (a[:-1], a[1:], None if mask is None else mask[:-1] & mask[1:])):
        if m is not None:
            u, v = u[m], v[m]
        u, v = u.ravel() - u.mean(), v.ravel() - v.mean()
        d = math.sqrt((u * u).sum() * (v * v).sum())
        rs.append((u * v).sum() / d if d else math.nan)
    return float(np.nanmean(rs))


def as_blind(img):
    """Ours stored the way the blind set stores it: 1536 px wide, one JPEG save at quality 80, then 1080 wide."""
    im = img.convert('RGB')
    im = im.resize((1536, round(im.height * 1536 / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=80)
    buf.seek(0)
    return Image.open(buf).convert('RGB')


def at1080(im):
    return im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)


def edge_rise(g, min_step=40.0, reach=6):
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


def surfaces(rgb, pics=None):
    """Flat surfaces of the sheet at 1080: 24 px tiles whose 9 px-smoothed tone barely moves, sorted into cream stock,
    black ground and spot ink, with the median grain of each. pics (a boolean mask of the page's pictures) keeps a
    photograph's black shadow or a halftone's solid out of the flats (proof 3's maker: on a black sheet grain_black read
    them, 8 to 22, over the ground's 5)."""
    g = rgb @ LUMA
    s9 = box_blur(g, 9)
    hp = g - box_blur(g, 3)
    lab = lab_of(rgb)
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    T = 24
    H, W = g.shape
    out = {'cream': [], 'black': [], 'ink': [], 'photo': []}
    masks = {k: np.zeros_like(g, bool) for k in out}
    for y in range(0, H - T + 1, T):
        for x in range(0, W - T + 1, T):
            sm = s9[y + 4:y + T - 4, x + 4:x + T - 4]
            rng = sm.max() - sm.min()
            l, c = float(np.median(L[y:y + T, x:x + T])), float(np.median(C[y:y + T, x:x + T]))
            if 0.38 < l < 0.75 and c < 0.035 and rng < 18:
                # a photograph's plain middle tone: its own grain lifts the smoothed range, so the test is looser
                out['photo'].append(float(hp[y:y + T, x:x + T].std()))
                continue
            if rng > 7:                           # structure, an edge or a picture's detail: not a flat
                continue
            if pics is not None and pics[y:y + T, x:x + T].any():
                continue
            kind = 'cream' if (l > 0.80 and c < 0.06) else 'black' if (l < 0.30 and c < 0.04) else 'ink' if c > 0.11 else None
            if kind:
                out[kind].append(float(hp[y:y + T, x:x + T].std()))
                masks[kind][y:y + T, x:x + T] = True
    res = {}
    for k, v in out.items():
        if len(v) >= 6:
            # the photograph's plainest quarter, where detail adds least to its grain
            res['grain_' + k] = float(np.percentile(v, 25) if k == 'photo' else np.median(v))
            res['n_' + k] = len(v)
    if masks['cream'].sum() > 3000:
        res['C_light'] = float(np.median(C[masks['cream']]))
    if 'grain_photo' in res and ('grain_cream' in res or 'grain_black' in res):
        res['photo_vs_stock'] = res['grain_photo'] / max(res.get('grain_cream', 0), res.get('grain_black', 0))
    allm = masks['cream'] | masks['black'] | masks['ink']
    if allm.sum() > 2000:
        res['r_grain'] = lag1(g - s9, allm)
    return res


def texture(rgb):
    """The print's marks and the paper's mottle on the flat black and cream (proof 2): each surface's interior, 16 px
    in from anything else, so no letter or edge enters the 31 px window. marks: the share of the 1-3 px band (the image
    minus its 3 px box blur) beyond 3 of its own std, in %; mottle: the std of the 15-31 px band."""
    g = rgb @ LUMA
    sm = np.stack([box_blur(rgb[..., i], 5) for i in range(3)], -1)
    lab = lab_of(sm)
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    fine = g - box_blur(g, 3)
    broad = box_blur(g, 15) - box_blur(g, 31)
    res = {}
    for k, m in (('cream', (L > 0.78) & (C < 0.06)), ('black', (L < 0.30) & (C < 0.045))):
        inner = box_blur(m.astype(np.float64), 33) > 0.999
        if inner.sum() < 4 * 48 * 48:
            continue
        x = fine[inner]
        res['marks_' + k] = float((np.abs(x - x.mean()) > 3 * x.std()).mean() * 100)
        res['mottle_' + k] = float(broad[inner].std())
    return res


def grade(rgb):
    lab = lab_of(rgb)
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    h = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    small = Image.fromarray(rgb.astype(np.uint8))
    s = 512 / max(small.size)
    sl = lab_of(np.asarray(small.resize((round(small.width * s), round(small.height * s)), Image.LANCZOS), np.float64))
    SL = sl[..., 0]
    h8, w8 = SL.shape[0] // 8 * 8, SL.shape[1] // 8 * 8
    sat = C > 0.12
    res = {
        'L_p1': float(np.percentile(L, 1)), 'L_p5': float(np.percentile(L, 5)), 'L_median': float(np.median(L)),
        'L_p95': float(np.percentile(L, 95)),
        'white': float((SL > 0.97).mean()), 'black': float((SL < 0.08).mean()),
        'flat': float((SL[:h8, :w8].reshape(h8 // 8, 8, w8 // 8, 8).std(axis=(1, 3)) < 0.01).mean()),
        'ink_share': float(sat.mean()),
    }
    neutral = (C < 0.12) & (L > 0.2) & (L < 0.85)
    res['C_neutral'] = float(np.median(C[neutral])) if neutral.sum() > 2000 else 0.0
    hist = np.bincount((h[sat] // 30).astype(int), minlength=12) / L.size
    fam = hist > 0.01
    # neighbouring 30-degree bins are one family
    res['hues'] = int(sum(1 for i in range(12) if fam[i] and not fam[i - 1]) or (12 if fam.all() else 0))
    return res


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.words, self.jp, self.styles, self.inline = [], [], [], []
        self.tag_stack = []
        self.cur = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'style':
            self.cur = 'style'
        st = a.get('style', '') or ''
        if st:
            self.inline.append(st)
        cls = (a.get('class') or '').split()
        if 'tc-word' in cls or 'tc-jp' in cls:
            self.cur = ('word' if 'tc-word' in cls else 'jp', {k: a.get(k) for k in a})

    def handle_data(self, data):
        if self.cur == 'style':
            self.styles.append(data)
        elif isinstance(self.cur, tuple):
            kind, a = self.cur
            (self.words if kind == 'word' else self.jp).append((data.strip(), a))
            self.cur = None

    def handle_endtag(self, tag):
        if tag == 'style':
            self.cur = None


def page_facts(html_path):
    """What the page says: its giant words and Japanese (from data-x/y/w/h), and any tilt, shadow, radius or blur."""
    p = Page()
    p.feed(Path(html_path).read_text())
    css = '\n'.join(p.styles + p.inline)
    probs = []
    for m in re.finditer(r'rotate\(\s*(-?[\d.]+)deg', css):
        if abs(float(m.group(1))) % 90 > 0.5:
            probs.append(f'a turn of {m.group(1)} degrees: nothing tilts in the set; only type turns, by 90 degrees')
    if re.search(r'(box-shadow|drop-shadow|text-shadow)\s*[:(]', css):
        probs.append('a shadow: the set\'s blocks butt flat, with no shadow, paper edge or tape')
    if re.search(r'border-radius\s*:\s*(?!0)', css):
        probs.append('a rounded corner: every block in the set is a hard rectangle')
    if re.search(r'filter\s*:\s*blur', css):
        probs.append('a blur filter on the page: the set\'s edges are crisp')
    return p.words, p.jp, probs


def small_voice(html_path):
    """The label cell's voice (proof 1's critic: "There's no folio. It has a lone bold-grotesque "320" and a
    bold-grotesque caption"). In the set the mono carries the small lines on 7 of 10, every folio but 01's (5 of 6)
    and the tagline on 6 (02, 05, 06, 07, 08, 09); the bold grotesk only labels a few words (04's LOOK HERE)."""
    s = re.sub(r'<!--.*?-->', '', Path(html_path).read_text(), flags=re.S)
    monos, labels, probs = 0, [], []
    for m in re.finditer(r'<(div|span|p)\b[^>]*class="([^"]*)"[^>]*>(?=(.*?)</\1>)', s, re.S):   # (?=...): a classed wrapper doesn't hide what it holds
        cls = m.group(2).split()
        text = ' '.join(re.sub(r'<[^>]+>', ' ', m.group(3)).split())
        if 'tc-mono' in cls:
            monos += 1
        if 'tc-label' in cls and text:
            labels.append((text, 'tc-num' in cls))
    # round 3: the grotesk labels of 03, 04 and 10 are out. Beside the lineup every critic who met one called it
    # foreign: BY EYE on KERN PAIR was "a geometric sans that matches nothing else" to three critics, and proof 1's
    # "320" and NOBODY PLANNED FOR THIS to every same-hand critic who saw them
    for text, isnum in labels:
        probs.append(f'"{text}" in the bold grotesk (.tc-label): set every small word, number and tagline in the mono '
                     f'(.tc-mono). Beside the lineup a grotesk label reads as a foreign sans (round 3\'s BY EYE, three critics)')
    if labels and not monos:
        probs.append('no mono line in the label cell: the mono carries the small tier on 7 of 10')
    return probs


SET_FOLIOS = {'01', '02', '03', '06', '08', '10'}   # the places the set's six NN / 10 folios hold


def counter(html_path):
    """The folio (proof 2's critic: "there's no series counter. "03 / 04" is set in a mono with dotted zeros that no other
    piece uses"; proof 1's: "There's no folio"). The set's six folios are NN / 10 in a squared mono or grotesk between
    rules, their zeros plain or slashed (05's, 08's), never dotted; JetBrains Mono's default zero is dotted, and its
    slashed one comes only with font-variant-numeric: slashed-zero (type-collage.css sets it on .tc-mono and .tc-num)."""
    d = Path(html_path).parent
    s = re.sub(r'<!--.*?-->', '', Path(html_path).read_text(), flags=re.S)
    probs, found, totals, places = [], False, [], []
    for m in re.finditer(r'<(div|span|p)\b[^>]*class="([^"]*)"[^>]*>(?=(.*?)</\1>)', s, re.S):   # (?=...): a classed wrapper doesn't hide what it holds
        cls = m.group(2).split()
        text = ' '.join(re.sub(r'<[^>]+>', ' ', m.group(3)).split())
        f = re.search(r'(?<!\d)(\d{2})\s*/\s*(\d{2})(?!\d)', text)
        if ('tc-mono' in cls or 'tc-num' in cls) and f:
            found = True
            totals.append(f.group(2))
            places.append(f.group(1))
    if found and '10' not in totals and not re.search(r'data-series="\d+"', s):
        # proof 3's critic: "the tag reads "04 / 08" ... The designer would [tag it] "NN / 10""; proof 2's: "counts to
        # 04, not 10". The set's six folios all count to 10
        probs.append(f'the folio counts to {totals[0]}: the set\'s six folios are all NN / 10, and two critics held a '
                     f'series of another length against ours (proof 3\'s "04 / 08"). Count the subject\'s run of ten '
                     f'(type-collage.md, step 1), or, when the brief names a series of another length, put data-series="N" '
                     f'on <print-canvas>')
    held = sorted({p for p, t in zip(places, totals) if t == '10' and p in SET_FOLIOS})
    if held and not re.search(r'data-series="\d+"', s):
        # round 2: every same-hand critic held ours' 01 / 10 and 06 / 10 against them as repeats of the set's own
        # (GRID LOCK's and TYPE IN TRANSIT's), as round 1's critics held 03 / 10 (SOFT POWER's)
        probs.append(f'the folio {held[0]} / 10 is one the set\'s six already hold ({", ".join(sorted(SET_FOLIOS))}): a '
                     f'critic reads it as a repeat (round 1\'s 03, round 2\'s 01 and 06, by every same-hand critic). Take '
                     f'one the set leaves free, by the layout: A 04, B 05, C 07, a second piece of one layout 09 '
                     f'(type-collage.md, step 1)')
    if not found:
        probs.append('no folio: set the counter NN / NN in the mono (.tc-mono tc-num) between rules, the piece\'s place '
                     'over its series\' length (type-collage.md, step 1). Six of ten carry NN / 10, and two critics caught ours '
                     'without one')
    css = (d / 'type-collage.css').read_text() if (d / 'type-collage.css').exists() else ''
    for rule in ('.tc-mono', '.tc-num'):
        mm = re.search(re.escape(rule) + r'\s*\{([^}]*)\}', css)
        if not mm or 'slashed-zero' not in mm.group(1):
            probs.append(f'{rule} in type-collage.css lacks font-variant-numeric: ... slashed-zero: JetBrains Mono\'s default '
                         f'zero is dotted, which no original has (proof 2\'s critic). Copy the style folder\'s CSS')
    for st in re.findall(r'style="([^"]*)"', s):
        if re.search(r'font-variant-numeric\s*:(?![^;]*slashed-zero)', st) or re.search(r'font-feature-settings\s*:[^;]*"zero"\s*(0|off)', st):
            probs.append(f'an inline font-variant-numeric without slashed-zero ("{st[:60]}"): it brings back the dotted zero')
    return probs


def jp_kit(html_path):
    """The Japanese's weight, from the page: type-collage.css thickens Noto Sans JP Black with a stroke in its own colour
    (.tc-jp, .tc-jp-ch), because the set's glosses print heavier than any open Black (proof 2)."""
    d = Path(html_path).parent
    css = (d / 'type-collage.css').read_text() if (d / 'type-collage.css').exists() else ''
    mm = re.search(r'\.tc-jp, \.tc-jp-ch\s*\{([^}]*)\}', css)
    if not mm or '-webkit-text-stroke' not in mm.group(1):
        return ['.tc-jp in type-collage.css has no stroke: Noto Sans JP Black alone prints lighter than the set\'s glosses '
                '(proof 2\'s critic: "in bold weight and looks thin"). Copy the style folder\'s CSS']
    return []


def cut_rims(html_path):
    """A light rim round a cut-out (proof 1's critic: "a 2-3 px white sticker halo"): the set's cut-outs (04's hand,
    07's panther, 08's sheet) sit straight on their ground; its white hairlines (01, 04, 05, 10) run along straight
    cuts between blocks. Reads each picture of the page that has a transparent ground."""
    d = Path(html_path).parent
    s = re.sub(r'<!--.*?-->', '', Path(html_path).read_text(), flags=re.S)
    probs = []
    for src in sorted(set(re.findall(r'<img[^>]*src="([^"]+\.png)"', s))):
        p = d / src
        if 'stock-' in src or not p.exists():
            continue
        im = Image.open(p)
        if im.mode != 'RGBA':
            continue
        a = np.asarray(im, np.float64)
        solid = a[..., 3] > 127
        if solid.mean() < 0.03 or solid.mean() > 0.97:
            continue
        clear = (~solid).astype(float)
        ring = solid & (box_blur(clear, 9) > 1e-6)           # the outermost 4 px of the object (2 at 1080)
        inner = solid & (box_blur(clear, 49) < 1e-6)         # 24 px and more inside it
        if ring.sum() < 200 or inner.sum() < 200:
            continue
        luma = a[..., :3] @ LUMA
        r, i = float(np.median(luma[ring])), float(np.median(luma[inner]))
        if r > 215 and r - i > 40:
            probs.append(f'a light rim round the cut-out {src} (its edge {r:.0f}, inside {i:.0f}): the set\'s cut-outs sit '
                         f'straight on their ground; make it without photo.py --stroke')
    return probs


def num(a, k):
    v = a.get(k)
    return float(v) if v not in (None, '') else None


def measure_piece(path, html, render_log, placed):
    img = Image.open(path)
    blind = at1080(as_blind(img))
    rgb = np.asarray(blind, np.float64)
    W = rgb.shape[1]
    # every box below arrives on this 1080-wide copy's scale: main() and picture_boxes() map it from the canvas
    m = grade(rgb)
    pics = np.zeros(rgb.shape[:2], bool)
    for (px, py, pw, ph) in (picture_boxes(html) if html and Path(html).exists() else []):
        pics[max(0, int(py)):max(0, int(py + ph)), max(0, int(px)):max(0, int(px + pw))] = True
    m.update(surfaces(rgb, pics if pics.any() else None))
    m.update(texture(rgb))
    m.update(marks_shape(rgb))
    m.update(mottle_scale(rgb))
    m.update(speck_depth(rgb))
    m.update(photo_mid(rgb, html))
    m.update(edge_wobble(rgb, [wd['box'] for wd in (placed or []) if wd.get('kind') == 'word']))
    notes, extra = [], []
    g = rgb @ LUMA
    lab = lab_of(rgb)
    L = lab[..., 0]
    words = placed or []
    caps = []
    for wd in words:
        if wd.get('kind') != 'word':
            continue
        x, y, w, h = wd['box']
        turn = wd.get('turn')
        cap = (w if turn else h) / 1080 * 100
        caps.append(cap)
        x0, y0, x1, y1 = int(x), int(y), int(x + w), int(y + h)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(W, x1), min(rgb.shape[0], y1)
        if x1 - x0 < 30 or y1 - y0 < 30:
            continue
        sub = L[y0:y1, x0:x1]
        thr = (np.percentile(sub, 10) + np.percentile(sub, 90)) / 2
        hp = (g - box_blur(g, 3))[y0:y1, x0:x1]
        # the letters and the ground between them, each deep inside (5 px in from every edge at 1080): both carry
        # their colour's grain in the set, so the weaker of the two is the one that counts
        for part, sel, key in (('dark', sub < thr, 'grain_black'), ('light', sub > thr, 'grain_cream')):
            core = box_blur(sel.astype(float), 15) > 0.999
            gr = m.get(key) if (m.get(key) or 0) >= 2.0 else None
            tone0 = float(np.median(sub[sel])) if sel.any() else 0.5
            if core.sum() > 400 and (tone0 < 0.35 if part == 'dark' else tone0 > 0.75):
                extra.append(('letter_grain', float(hp[core].std()), f'"{wd["text"]}", its {part} strokes and gaps'))
            # a part counts when it is the black or the cream (not a picture or an ink seen through the box)
            tone = float(np.median(sub[sel])) if sel.any() else 0.5
            right_tone = tone < 0.35 if part == 'dark' else tone > 0.75
            if core.sum() > 400 and gr and right_tone:
                inside = float(hp[core].std())
                extra.append(('letter_vs_ground', inside / gr, f'"{wd["text"]}": noise {inside:.1f} in its {part} '
                              f'strokes and gaps, {gr:.1f} on the flat {"black" if part == "dark" else "cream"} ground'))
        e = edge_rise(g[y0:y1, x0:x1])
        if e:
            extra.append(('edge_display', e, f'"{wd["text"]}"'))
        # the black inside the letters: the core of what prints black (smoothed, so a pinhole does not cut it). Only
        # for a black word: inside a cream or ink word's box the black is the ground between its letters, and a black
        # sheet's ground prints lighter (15 to 19), as the set's do (proof 3's maker laid a second black under STRIKE)
        gs = g[y0:y1, x0:x1]
        core = box_blur((box_blur(gs, 5) < 70).astype(float), 25) > 0.999
        if core.sum() > 2000 and wd.get('black', True):
            extra.append(('letter_black', float(np.median(gs[core])), f'"{wd["text"]}"'))
        trim = min(x, y, 1080 - (x + w), rgb.shape[0] - (y + h)) / 1080 * 100
        wd['_trim'] = trim
    if caps:
        m['cap_max'] = max(caps)
        big = max((wd for wd in words if wd.get('kind') == 'word'), key=lambda q: (q['box'][2] if q.get('turn') else q['box'][3]))
        m['trim'] = max(0.0, big.get('_trim', 0.0))
    jps = [wd for wd in words if wd.get('kind') in ('jp', 'jp-v')]
    if jps:
        m['jp'] = max((wd['box'][3] if wd['kind'] == 'jp' else wd['box'][2]) for wd in jps) / 1080 * 100
    small = None
    if render_log and Path(render_log).exists():
        t = Path(render_log).read_text()
        mm = re.search(r'its cap height is ([\d.]+)px = ([\d.]+)%', t)
        if mm:
            small = float(mm.group(2))
            m['small_cap'] = small
    if caps and small:
        m['ratio'] = max(caps) / small
    return m, extra


def letters_touch(path, placed, html_path=None):
    """Giant letters that touch (rule 1: the set's gaps are 0.4 to 5.5% of the cap, 10 of 10; round 3's maker found
    type-collage.js's old default track, -0.01 em, leaving 0 to 0.9%, and KERN's K and E, R and N joined). Counted on
    the render itself at 2x, before the blind set's JPEG closes a hairline: the pieces of the letters' ink, each over
    1% of the word's box, against its letters. A picture block over the word (a cut-out crossing it) is left out, and
    only black or cream words are read."""
    img = Image.open(path).convert('L')
    s = img.width / 1080.0
    a_all = np.asarray(img, np.float64)
    pics = picture_boxes(html_path) if html_path and Path(html_path).exists() else []
    probs = []
    for wd in placed or []:
        if wd.get('kind') != 'word':
            continue
        text = re.sub(r'\s', '', wd.get('text') or '')
        tone = wd.get('tone')
        if len(text) < 2 or tone not in ('black', 'cream'):
            continue
        x, y, w, h = wd['box']
        x0, y0 = max(0, int(x * s)), max(0, int(y * s))
        x1, y1 = min(a_all.shape[1], int((x + w) * s)), min(a_all.shape[0], int((y + h) * s))
        if x1 - x0 < 40 or y1 - y0 < 40:
            continue
        a = a_all[y0:y1, x0:x1]
        thr = (np.percentile(a, 5) + np.percentile(a, 95)) / 2
        let = a < thr if tone == 'black' else a > thr
        for (px, py, pw, ph) in pics:
            let[max(0, int(py * s) - y0):max(0, int((py + ph) * s) - y0), max(0, int(px * s) - x0):max(0, int((px + pw) * s) - x0)] = False
        n = sum(1 for c in components(let) if c[0] > 0.01 * let.size)
        if 0 < n < len(text):
            probs.append(f'"{wd["text"]}": its {len(text)} letters print as {n} pieces of ink, so some touch: the set\'s '
                         f'gaps are 0.4 to 5.5% of the cap (rule 1). Open data-track (type-collage.js\'s default is 0; '
                         f'+0.01 em adds about 1.4% of the cap)')
    return probs


def word_is_black(style):
    """A giant word prints black unless its style gives it the cream, an ink or a light colour."""
    m = re.search(r'(?<![-\w])color\s*:\s*([^;]+)', style)
    if not m:
        return True
    c = m.group(1).strip().lower()
    if 'var(--black' in c:
        return True
    if c.startswith('#') and len(c) in (4, 7):
        h = c[1:] if len(c) == 7 else ''.join(ch * 2 for ch in c[1:])
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        return 0.299 * r + 0.587 * g + 0.114 * b < 60
    return False


def canvas_scale(html_path):
    """1080 over the page's canvas width (<print-canvas w>). The page gives every box in its canvas's CSS px, and this
    script measures the sheet shrunk to 1080 px wide, so a canvas of any other width maps its boxes by this factor.
    Without it, a piece on a 1214-wide canvas had its words' caps read 1.12 times too large and every box read in the
    wrong place (the 18 Dec sample poster)."""
    if not html_path or not Path(html_path).exists():
        return 1.0
    m = re.search(r'<print-canvas\b[^>]*\bw="([\d.]+)"', Path(html_path).read_text())
    return 1080.0 / float(m.group(1)) if m and float(m.group(1)) > 0 else 1.0


def picture_boxes(html_path):
    """The page's pictures: (left, top, width, height) of each block holding an img.tc-pic, from the CSS px of the
    canvas onto the 1080-wide copy (canvas_scale)."""
    scale = canvas_scale(html_path)
    s = re.sub(r'<!--.*?-->', '', Path(html_path).read_text(), flags=re.S)
    out = []
    for m in re.finditer(r'<div[^>]*style="([^"]*)"[^>]*>\s*<img[^>]*class="[^"]*tc-pic', s):
        st = m.group(1)
        d = {k: float(v) for k, v in re.findall(r'(left|top|width|height)\s*:\s*(-?[\d.]+)px', st)}
        for k in ('left', 'top'):
            if k not in d and re.search(k + r'\s*:\s*0\b', st):
                d[k] = 0.0
        if len(d) == 4:
            out.append((d['left'] * scale, d['top'] * scale, d['width'] * scale, d['height'] * scale))
    return out


def photo_mid(rgb, html_path=None, box=None):
    """The main photograph's middle greys (proof 3's critic: "smooth grey plus noise", where the set's photographs are
    "pushed to photocopy or halftone contrast"): the share of its neutral pixels at L 0.35 to 0.65, 2% in from its
    block's edges (or inside box, px, for an original)."""
    H, W = rgb.shape[:2]
    if box is None:
        boxes = picture_boxes(html_path) if html_path and Path(html_path).exists() else []
        if not boxes:
            return {}
        x, y, w, h = max(boxes, key=lambda b: b[2] * b[3])
        box = (x + 0.02 * W, y + 0.02 * H, x + w - 0.02 * W, y + h - 0.02 * H)
    x0, y0, x1, y1 = max(0, int(box[0])), max(0, int(box[1])), min(W, int(box[2])), min(H, int(box[3]))
    if x1 - x0 < 60 or y1 - y0 < 60:
        return {}
    lab = lab_of(rgb[y0:y1, x0:x1])
    L, Cc = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    l = L[Cc < 0.04]
    return {'photo_mid': float(((l > 0.35) & (l < 0.65)).mean())} if l.size > 5000 else {}


def components(mk):
    """8-connected components of a boolean mask, as (px, the bbox's longer side in px)."""
    ys, xs = np.nonzero(mk)
    idx = {(a, b): i for i, (a, b) in enumerate(zip(ys.tolist(), xs.tolist()))}
    parent = list(range(len(idx)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for (a, b), i in idx.items():
        for dy, dx in ((0, 1), (1, -1), (1, 0), (1, 1)):
            j = idx.get((a + dy, b + dx))
            if j is not None:
                r1, r2 = find(i), find(j)
                if r1 != r2:
                    parent[r1] = r2
    comp = {}
    for (a, b), i in idx.items():
        c = comp.setdefault(find(i), [a, a, b, b, 0])
        c[0], c[1], c[2], c[3], c[4] = min(c[0], a), max(c[1], a), min(c[2], b), max(c[3], b), c[4] + 1
    return [(c[4], max(c[1] - c[0], c[3] - c[2]) + 1) for c in comp.values()]


def marks_shape(rgb):
    """Proof 3's critic: "The same small curly hairs are scattered at one density over cream, black and orange. It's a
    tiled overlay". On the black (17 px in from anything else): marks_long, the share of its mark px (beyond 3 std of
    the 1-3 px band) in marks 6 px or longer; marks_spread, the coefficient of variation of their count per 32 px
    tile (one even density gives a low one). And mottle_ink: the 15-31 px band on the spot ink's flats, 16 px in
    ("the orange strike bar is a flat rectangle")."""
    g = rgb @ LUMA
    sm = np.stack([box_blur(rgb[..., i], 5) for i in range(3)], -1)
    lab = lab_of(sm)
    L, Cc = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    fine = g - box_blur(g, 3)
    res = {}
    inner = box_blur(((L < 0.30) & (Cc < 0.045)).astype(np.float64), 17) > 0.999
    if inner.sum() >= 3000:
        x = fine[inner]
        mk = (np.abs(fine - x.mean()) > 3 * x.std()) & inner
        if mk.sum() >= 20:
            comps = components(mk)
            n = np.array([c[0] for c in comps], float); e = np.array([c[1] for c in comps], float)
            res['marks_long'] = float(n[e >= 6].sum() / n.sum())
            T = 32
            counts = [mk[a:a + T, b:b + T].sum() for a in range(0, g.shape[0] - T + 1, T)
                      for b in range(0, g.shape[1] - T + 1, T) if inner[a:a + T, b:b + T].all()]
            if len(counts) >= 12:
                counts = np.array(counts, float)
                res['marks_spread'] = float(counts.std() / max(counts.mean(), 1e-6))
    ink = box_blur(((Cc > 0.12) & ~small_type(rgb)).astype(np.float64), 33) > 0.999
    if ink.sum() >= 4 * 48 * 48:
        res['mottle_ink'] = float((box_blur(g, 15) - box_blur(g, 31))[ink].std())
    return res


def speck_depth(rgb):
    """Round 2: every same-hand critic caught ours on the stock's specks, "an even digital noise with black specks
    sprinkled across", "a uniform digital speckle of black and white dots [that] sits on top of everything instead of
    the ink sinking into the paper". The set's flats carry many faint marks and few deep ones; round 2's stock.py drew
    fewer, deeper ones. On the cream and the black (17 px in from anything else): the marks (8-connected) at least 60
    luma off their 9 px neighbourhood (darker on the cream, lighter on the black) over those at least 25 off, where the
    flat holds 40 or more of the latter."""
    g = rgb @ LUMA
    sm = np.stack([box_blur(rgb[..., i], 5) for i in range(3)], -1)
    lab = lab_of(sm)
    L, Cc = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    loc = box_blur(g, 9)
    res = {}
    for k, m, sign in (('cream', (L > 0.78) & (Cc < 0.06), 1), ('black', (L < 0.30) & (Cc < 0.045), -1)):
        inner = box_blur(m.astype(np.float64), 17) > 0.999
        if inner.sum() < 20000:
            continue
        d = sign * (loc - g)
        n25 = len(components((d > 25) & inner))
        if n25 >= 40:
            res['speck_deep_' + k] = len(components((d > 60) & inner)) / n25
    return res


def small_type(rgb):
    """Where cream or black marks sit on a saturated ink (small type, rules, a diagram), widened 4 px: kept out of the
    ink's flats. Round 1's maker: cream labels on a cobalt block read as mottle (the label cell alone 8.28, the
    halftone beside it 1.79), because the 5 px smoothing that finds the ink keeps a small letter inside it."""
    lab = lab_of(rgb)
    L, Cr = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    mark = (Cr < 0.06) & ((L > 0.75) | (L < 0.25))
    return box_blur(mark.astype(np.float64), 9) > 0.02


def mottle_scale(rgb):
    """Round 1: every same-hand critic caught ours on a "cloudy mottle ... laid over everything as a filter" (the pink
    ground, the cream letters, the yellow), and the ranking critics on "a Photoshop Clouds filter". The set's mottle
    falls off with size, a cloud's rises: on each flat (cream, black, ink; 33 px in from anything else) the std of the
    31-63 px band over the std of the 15-31 px band, averaged over the flats of 10,000 px or more by their size. The
    set 0.68 to 0.91 (median 0.80), round 1's three 1.24 to 1.35)."""
    g = rgb @ LUMA
    sm = np.stack([box_blur(rgb[..., i], 5) for i in range(3)], -1)
    lab = lab_of(sm)
    L, Cc = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    b15, b31, b63 = box_blur(g, 15), box_blur(g, 31), box_blur(g, 63)
    mid, broad = b15 - b31, b31 - b63
    ratios, weights = [], []
    for m in ((L > 0.78) & (Cc < 0.06), (L < 0.30) & (Cc < 0.045), (Cc > 0.11) & ~small_type(rgb)):
        inner = box_blur(m.astype(np.float64), 67) > 0.999
        if inner.sum() >= 10000:              # a smaller flat is mostly edge: the set's 3k to 7k scraps read 1.1 to 1.2
            ratios.append(float(broad[inner].std() / max(mid[inner].std(), 1e-6)))
            weights.append(float(inner.sum()))
    return {'mottle_scale': float(np.average(ratios, weights=weights))} if ratios else {}


def edge_wobble(rgb, boxes):
    """Proof 3's critic: "clean, unworn letters", where the set's are "printed unevenly, with ... ink-starved or chipped
    edges". Inside each giant word's box (on the 1080-wide copy), every straight run of a letter's edge, linked row to row: the std of
    its subpixel position after a quadratic fit over 32 px windows, the median over all, in px at 1080."""
    g = rgb @ LUMA
    H, W = g.shape
    res = []
    for (x, y, w, h) in boxes:
        X0, Y0, X1, Y1 = max(0, int(x)), max(0, int(y)), min(W, int(x + w)), min(H, int(y + h))
        sub = box_blur(g[Y0:Y1, X0:X1], 3)
        if sub.shape[0] < 60 or sub.shape[1] < 60:
            continue
        thr = (np.percentile(sub, 10) + np.percentile(sub, 90)) / 2
        for a in (sub, sub.T):
            b = a > thr
            pts = []
            for r in range(a.shape[0]):
                row = a[r]
                xs = []
                for i in np.nonzero(b[r, 1:] != b[r, :-1])[0]:
                    v0, v1 = row[i], row[i + 1]
                    if abs(v1 - v0) >= 25:
                        xs.append(i + (thr - v0) / (v1 - v0))
                pts.append(xs)
            runs, active = [], []
            for r in range(a.shape[0]):
                nxt, used = [], set()
                for run in active:
                    lx, best = run[-1][1], None
                    for j, xx in enumerate(pts[r]):
                        if j not in used and abs(xx - lx) < 1.6 and (best is None or abs(xx - lx) < abs(pts[r][best] - lx)):
                            best = j
                    if best is None:
                        if len(run) >= 32:
                            runs.append(run)
                    else:
                        used.add(best); run.append((r, pts[r][best])); nxt.append(run)
                nxt += [[(r, xx)] for j, xx in enumerate(pts[r]) if j not in used]
                active = nxt
            runs += [run for run in active if len(run) >= 32]
            for run in runs:
                arr = np.array(run)
                for s0 in range(0, len(arr) - 31, 32):
                    wv = arr[s0:s0 + 32]
                    if abs(wv[-1, 1] - wv[0, 1]) > 6:
                        continue
                    c = np.polyfit(wv[:, 0], wv[:, 1], 2)
                    res.append(float((wv[:, 1] - np.polyval(c, wv[:, 0])).std()))
    return {'edge_wobble': float(np.median(res))} if len(res) >= 20 else {}


def measure_original(path, boxes=None):
    """boxes: the original's giant words ("w") and main photograph ("photo") as fractions of the sheet (x0, y0, x1, y1),
    read off it by eye (--boxes): the page gives them for ours."""
    im = at1080(Image.open(path).convert('RGB'))
    rgb = np.asarray(im, np.float64)
    m = grade(rgb)
    m.update(surfaces(rgb))
    m.update(texture(rgb))
    m.update(marks_shape(rgb))
    m.update(mottle_scale(rgb))
    m.update(speck_depth(rgb))
    if boxes:
        H, W = rgb.shape[:2]
        if boxes.get('photo'):
            b = boxes['photo']
            m.update(photo_mid(rgb, box=(b[0] * W, b[1] * H, b[2] * W, b[3] * H)))
        m.update(edge_wobble(rgb, [(b[0] * W, b[1] * H, (b[2] - b[0]) * W, (b[3] - b[1]) * H) for b in boxes.get('w', [])]))
    return m


def report(m, extra, label):
    probs = 0
    for k, v in m.items():
        if k not in LIMITS:
            continue
        lo, hi, what, fix = LIMITS[k]
        ok = lo <= v <= hi
        print(f'{"check:" if ok else "PROBLEM"} {k} {v:.3f} ({what}; the set {lo} to {hi})' + ('' if ok else f': {fix}'))
        probs += not ok
    for k, v, where in extra:
        lo, hi, what, fix = LIMITS[k]
        ok = lo <= v <= hi
        print(f'{"check:" if ok else "PROBLEM"} {k} {v:.2f} {where} ({what}; the set {lo} to {hi})' + ('' if ok else f': {fix}'))
        probs += not ok
    for k in ('grain_cream', 'grain_black', 'grain_ink'):
        if k not in m:
            print(f'check: no flat {k[6:]} found to measure (fine when the sheet has none, or when type, dots or a '
                  f'picture cover every 24 px of it{": mottle_ink measures the ink" if k == "grain_ink" else ""})')
    return probs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('piece', nargs='*')
    ap.add_argument('--original', nargs='*', help='originals to measure as they are')
    ap.add_argument('--table', action='store_true')
    ap.add_argument('--html')
    ap.add_argument('--render-log')
    ap.add_argument('--painting', nargs='*', default=[],
                    help='originals whose picture is a painting in its own colour (04): their neutrality is not measured')
    ap.add_argument('--boxes', help='a JSON file: each original\'s two-digit number -> {"w": [its giant words\' boxes], '
                    '"photo": its main photograph\'s box}, fractions of the sheet, for photo_mid and edge_wobble')
    a = ap.parse_args()
    if a.original:
        rows = []
        bad = 0
        allboxes = json.loads(Path(a.boxes).read_text()) if a.boxes else {}
        for p in a.original:
            m = measure_original(p, allboxes.get(Path(p).name[:2]))
            if any(Path(p).name.startswith(q) or p == q for q in a.painting):
                m.pop('C_neutral', None)
            rows.append((Path(p).name, m))
            if not a.table:
                print(f'== {Path(p).name}')
                bad += report(m, [], p)
        if a.table:
            keys = ['L_p1', 'L_p5', 'L_p95', 'C_light', 'white', 'black', 'flat', 'ink_share', 'hues', 'C_neutral',
                    'grain_cream', 'grain_black', 'grain_ink', 'r_grain', 'marks_cream', 'marks_black', 'mottle_cream',
                    'mottle_black', 'marks_long', 'marks_spread', 'mottle_ink', 'mottle_scale', 'speck_deep_cream',
                    'speck_deep_black', 'photo_mid', 'edge_wobble']
            print('piece'.ljust(26) + ''.join(k[:11].rjust(12) for k in keys))
            for n, m in rows:
                print(n[:25].ljust(26) + ''.join((f'{m[k]:.3f}' if k in m else '-').rjust(12) for k in keys))
            for n, m in rows:
                fails = [k for k in keys if k in m and k in LIMITS and not (LIMITS[k][0] <= m[k] <= LIMITS[k][1])]
                if fails:
                    print('OUTSIDE', n, fails)
                    bad += 1
        print(f'{len(rows)} originals, {bad} {"with numbers outside the ranges" if a.table else "PROBLEM lines"}')
        return
    for p in a.piece:
        d = Path(p).resolve().parent.parent
        html = Path(a.html) if a.html else d / 'piece.html'
        log = Path(a.render_log) if a.render_log else d / 'work' / 'render.txt'
        placed = None
        tc = d / 'out' / 'tc.json'
        if tc.exists():
            placed = json.loads(tc.read_text())
        else:
            words, jps, _ = page_facts(html) if html.exists() else ([], [], [])
            placed = [{'text': t, 'kind': 'word', 'box': [num(x, 'data-x'), num(x, 'data-y'), num(x, 'data-w'), num(x, 'data-h')],
                       'turn': x.get('data-turn') == 'up', 'black': word_is_black(x.get('style') or ''),
                       'tone': 'black' if word_is_black(x.get('style') or '') else
                               ('cream' if 'var(--cream' in (x.get('style') or '') else None)}
                      for t, x in words if num(x, 'data-w')]
            placed += [{'text': t, 'kind': 'jp-v' if x.get('data-v') == '1' else 'jp',
                        'box': [num(x, 'data-x'), num(x, 'data-y'), num(x, 'data-w'), num(x, 'data-h')]} for t, x in jps if num(x, 'data-w')]
        # the boxes are in the canvas's CSS px: map them onto the 1080-wide copy every measure reads (canvas_scale)
        k = canvas_scale(html)
        for wd in placed:
            wd['box'] = [v * k if v is not None else None for v in wd['box']]
        m, extra = measure_piece(p, html, log, placed)
        print(f'== {p} (as the blind set stores it, measured at 1080 px wide)')
        n = report(m, extra, p)
        if html.exists():
            for msg in (page_facts(html)[2] + small_voice(html) + counter(html) + jp_kit(html) + cut_rims(html)
                        + letters_touch(p, placed, html)):
                print('PROBLEM ' + msg)
                n += 1
        # a margin of plain stock all round: the outer 1% on every side carries nothing but ground
        im = np.asarray(at1080(as_blind(Image.open(p))), np.float64) @ LUMA
        k = 11
        sides = [im[:k], im[-k:], im[:, :k], im[:, -k:]]
        plain = [float(box_blur(s, 9)[4:-4, 4:-4].std()) < 3.0 for s in sides]
        if all(plain):
            print('PROBLEM an even margin of plain stock on all four sides: in the set something runs off the trim on '
                  'every sheet (pictures, blocks, giant words): bleed at least two blocks off the trims')
            n += 1
        print(f'{n} PROBLEM lines' if n else 'no PROBLEM lines')


if __name__ == '__main__':
    main()
