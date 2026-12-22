#!/usr/bin/env python3
"""Industrial sci-fi's drawing tool: turns a technical line drawing (dark lines on white, as industrial-tech-pictures.md
has the image model make it) into the set's kind: every line one weight, and one part flat orange. It writes two masks
that the CSS colours, both at twice the box's size so the kit's 2x render keeps them crisp:

    python3 -I lines.py <drawing.png> --out <dir>/pic/<name> --box <css px of the box's longer side>
                        [--line 1.5] [--fill "x,y;x,y"] [--trace] [--orange auto|off] [--black 0.55] [--trim]
                        [--pad 0.02]

  <name>-lines.png   white, its alpha the lines: <div class="it-lines" style="--src:url(pic/<name>-lines.png)">,
                     coloured by `color` (grey #8a8a8a or #6a6a6a on the ground, the ink on the pale panel)
  <name>-fill.png    white, its alpha the orange part: <div class="it-fill" style="--src:url(pic/<name>-fill.png)">
  Give both divs the same box, with the drawing's own aspect (the tool prints it).

--line   the line's width in CSS px at the box's size: the set's lines are 1.1 to 2.2 px at 1080 (one weight on
         every line of a drawing). The tool thins every line to its centre and draws it again at this width.
--fill   points inside the closed part(s) to fill orange, as fractions of the drawing (after --trim), read off
         `node <kit>/print.mjs grid`: each is flooded to the lines round it. A point whose flood reaches the
         drawing's edge is not inside a closed part, and is refused.
--trace  draws the orange part's own lines in orange instead of filling it (an inner outline): the
         -fill mask then holds those lines, and -lines the rest.
--orange auto (the default) also takes any orange the drawing already has as the fill; off ignores it. Lines the
         model drew inside the orange part (ribs, seams) are taken into its flat fill, and its pinholes closed.
--black  tones darker than this (0 to 1) are line. Raise it if faint lines drop out; lower it if grey shading
         turns into blobs (the drawing should have no shading: industrial-tech-pictures.md).
--trim   crops to the drawing plus --pad of its size.

It also checks the projection: the set's drawings are axonometric, every edge parallel to its fellows (within
0.75 degrees). It finds the drawing's longest straight edges and prints a PROBLEM when two of the four
longest meet at 1.2 to 12 degrees: a drawing in perspective (one take's cylinder had its edges 5.5 degrees apart,
and a critic named it). That take is a retake (industrial-tech-pictures.md), unless those two edges are a cone's or a taper's.
And it checks the density, the line a drawing carries for its box at the placed size: under 2.0 px per 100 px of box
(the set's 3.0 to 4.2) each form is a single outline, and three critics called a gearbox (1.4) "primitive
boxes". That take is a retake too.
Needs Pillow and NumPy.
"""
import argparse
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter


def lab(rgb):
    c = rgb / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(lin @ np.array([[0.4122214708, 0.2119034982, 0.0883024619],
                                  [0.5363325363, 0.6806995451, 0.2817188376],
                                  [0.0514459929, 0.1073969566, 0.6299787005]]))
    return lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371],
                           [0.7936177850, -2.4285922050, 0.7827717662],
                           [-0.0040720468, 0.4505937099, -0.8086757660]])


def thin(img):
    """Zhang-Suen thinning of a boolean image, vectorised: every line becomes its one-pixel centre."""
    a = np.pad(img.astype(np.uint8), 1)
    while True:
        changed = False
        for step in (0, 1):
            p2, p3, p4 = a[:-2, 1:-1], a[:-2, 2:], a[1:-1, 2:]
            p5, p6, p7 = a[2:, 2:], a[2:, 1:-1], a[2:, :-2]
            p8, p9 = a[1:-1, :-2], a[:-2, :-2]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(n.astype(np.int32) for n in nb)
            seq = nb + [p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.int32) for i in range(8))
            if step == 0:
                c1, c2 = p2 * p4 * p6, p4 * p6 * p8
            else:
                c1, c2 = p2 * p4 * p8, p2 * p6 * p8
            core = a[1:-1, 1:-1]
            kill = (core == 1) & (B >= 2) & (B <= 6) & (A == 1) & (c1 == 0) & (c2 == 0)
            if kill.any():
                core[kill] = 0
                changed = True
        if not changed:
            break
    return a[1:-1, 1:-1].astype(bool)


def disk_dilate(m, r):
    out = m.copy()
    ri = int(np.ceil(r))
    H, W = m.shape
    for dy in range(-ri, ri + 1):
        for dx in range(-ri, ri + 1):
            if dx * dx + dy * dy > r * r + 0.25 or (dx == 0 and dy == 0):
                continue
            ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
            xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
            out[yd, xd] |= m[ys, xs]
    return out


def disk_erode(m, r):
    return ~disk_dilate(~m, r)


def long_lines(skel, min_len, step=0.25, max_lines=24):
    """The longest straight lines in a one-pixel skeleton (a Hough transform): (degrees, rho, pixels on it)."""
    ys, xs = np.nonzero(skel)
    H, W = skel.shape
    diag = int(np.ceil(np.hypot(H, W)))
    th = np.deg2rad(np.arange(0, 180, step))
    nr = 2 * diag + 1
    acc = np.zeros(len(th) * nr, np.int64)
    for i in range(0, len(th), 60):
        t = th[i:i + 60]
        r = np.round(xs[:, None] * np.cos(t)[None] + ys[:, None] * np.sin(t)[None]).astype(np.int64) + diag
        acc += np.bincount((np.arange(i, i + len(t))[None] * nr + r).ravel(), minlength=len(acc))
    a = acc.reshape(len(th), nr)
    found, dt = [], int(3 / step)
    for _ in range(max_lines):
        ti, ri = divmod(int(a.argmax()), nr)
        v = int(a[ti, ri])
        if v < min_len:
            break
        found.append((float(np.rad2deg(th[ti])), ri - diag, v))
        for tj in range(ti - dt, ti + dt + 1):         # clear 3 degrees and 6 px round it (wrapping at 0/180)
            rr = ri if 0 <= tj < len(th) else nr - 1 - ri
            a[tj % len(th), max(0, rr - 6):rr + 7] = 0
    return found


def converging(line, top=4, lo=1.2, hi=12.0):
    """Pairs among the drawing's `top` longest edges (each at least a quarter of its longer side) that meet at lo to
    hi degrees: edges an axonometric drawing keeps parallel. A big mask (a 1024 take traced at 4x) is judged at about
    1024 px: at 4096 its thick, smoothed lines split over 1 px Hough bins and no edge reached a quarter of the side,
    so one gearbox passed with "0 longest edges" judged."""
    if max(line.shape) > 1400:
        f = 1024 / max(line.shape)
        line = np.asarray(Image.fromarray((line * 255).astype(np.uint8)).resize(
            (max(1, round(line.shape[1] * f)), max(1, round(line.shape[0] * f))), Image.LANCZOS)) > 80
    skel = thin(line)
    side = max(line.shape)
    best = sorted(long_lines(skel, int(0.14 * side)), key=lambda f: -f[2])[:top]
    best = [b for b in best if b[2] >= 0.25 * side]
    out = []
    for i in range(len(best)):
        for j in range(i + 1, len(best)):
            d = abs((best[i][0] - best[j][0] + 90) % 180 - 90)
            if lo < d <= hi:
                out.append((best[i][0], best[j][0], d))
    return out, len(best)


def flood(free, y, x):
    """4-connected flood of `free` from (y, x); returns the region and whether it touched the edge."""
    H, W = free.shape
    reg = np.zeros_like(free)
    if not free[y, x]:
        return reg, False
    stack = [(y, x)]
    reg[y, x] = True
    edge = False
    while stack:
        cy, cx = stack.pop()
        if cy in (0, H - 1) or cx in (0, W - 1):
            edge = True
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < H and 0 <= nx < W and free[ny, nx] and not reg[ny, nx]:
                reg[ny, nx] = True
                stack.append((ny, nx))
    return reg, edge


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('--out', required=True, help='<dir>/pic/<name>: writes <name>-lines.png and <name>-fill.png')
    ap.add_argument('--box', type=float, required=True, help="CSS px of the placed box's longer side")
    ap.add_argument('--line', type=float, default=1.5)
    ap.add_argument('--fill', default='')
    ap.add_argument('--trace', action='store_true')
    ap.add_argument('--orange', choices=['auto', 'off'], default='auto')
    ap.add_argument('--black', type=float, default=0.55)
    ap.add_argument('--trim', action='store_true')
    ap.add_argument('--pad', type=float, default=0.02)
    a = ap.parse_args()

    im = Image.open(a.src).convert('RGB')
    if max(im.size) < 2048:
        # a model's 1024 px take traced as it is comes out wobbly; 4x with a 1.6 px blur first gives
        # the thinning smooth edges to follow
        im = im.resize((im.width * 4, im.height * 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6))
    rgb = np.asarray(im, np.float64)
    v = (rgb @ np.array([0.299, 0.587, 0.114])) / 255.0
    L = lab(rgb)
    C = np.hypot(L[..., 1], L[..., 2])
    h = np.degrees(np.arctan2(L[..., 2], L[..., 1])) % 360
    orange = (C > 0.08) & (h > 25) & (h < 95) if a.orange == 'auto' else np.zeros(v.shape, bool)
    line = (v < a.black) & ~orange
    if a.trim:
        ys, xs = np.nonzero(line | orange)
        if not len(xs):
            sys.exit('no drawing found: lower --black?')
        p = int(a.pad * max(xs.max() - xs.min(), ys.max() - ys.min()))
        y0, y1 = max(0, ys.min() - p), min(v.shape[0], ys.max() + p + 1)
        x0, x1 = max(0, xs.min() - p), min(v.shape[1], xs.max() + p + 1)
        line, orange = line[y0:y1, x0:x1], orange[y0:y1, x0:x1]
    if orange.any():
        # the part is one flat fill: lines drawn inside it (ribs, seams) and the pinholes they leave go into the fill
        part = disk_erode(disk_dilate(orange, 3), 3)
        line = line & ~disk_erode(part, 1)
        orange = part
    pairs, nlong = converging(line)
    if pairs:
        a1, a2, d = max(pairs, key=lambda q: q[2])
        print(f'PROBLEM the drawing converges: two of its longest edges run at {a1:.1f} and {a2:.1f} degrees, '
              f'{d:.1f} apart, where an axonometric drawing keeps them parallel (within 0.75). A drawing in '
              'perspective; retake it with industrial-tech-pictures.md\'s words, unless those edges are a cone\'s or a taper\'s')
    elif nlong < 2:
        print(f'unjudged: parallel: only {nlong} edge(s) reach a quarter of the drawing\'s side, so the projection was '
              'not checked; measure its longest edges another way')
    else:
        print(f'check: parallel: no two of its {nlong} longest edges meet at 1.2 to 12 degrees (axonometric, as the set)')
    H, W = line.shape
    # work at twice the output size (the output is twice the box), then average down: anti-aliased, one weight
    out_long = round(2 * a.box)
    s = out_long / max(H, W)
    ow, oh = max(1, round(W * s)), max(1, round(H * s))
    sw, sh = 2 * ow, 2 * oh
    big = np.asarray(Image.fromarray((line * 255).astype(np.uint8)).resize((sw, sh), Image.LANCZOS)) > 110
    fill_big = np.asarray(Image.fromarray((orange * 255).astype(np.uint8)).resize((sw, sh), Image.LANCZOS)) > 128
    skel = thin(big)
    width_px = a.line * 2 * 2                       # CSS px -> output px (2x) -> work px (2x)
    lines_big = disk_dilate(skel, max(0.5, (width_px - 1) / 2))
    for pt in [q for q in a.fill.split(';') if q.strip()]:
        fx, fy = (float(t) for t in pt.split(','))
        y, x = min(sh - 1, int(fy * sh)), min(sw - 1, int(fx * sw))
        reg, edge = flood(~big, y, x)
        if edge:
            print(f'refused --fill {pt}: its flood reaches the edge, so it is not inside a closed part')
            continue
        if not reg.any():
            print(f'refused --fill {pt}: the point is on a line; move it inside the part')
            continue
        fill_big |= disk_dilate(reg, 1.5)            # under the lines round it, so no gap shows
    if a.trace:
        # the part's own outline in orange, no fill
        near = disk_dilate(fill_big, 3)
        fill_big = lines_big & near
        lines_big = lines_big & ~near
    dst = pathlib.Path(a.out)
    dst.parent.mkdir(parents=True, exist_ok=True)
    for name, m in (('lines', lines_big), ('fill', fill_big)):
        # a slight blur before the 2 x 2 average smooths the redrawn lines' pixel steps (0.25 px at 1080)
        soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)),
                          np.float64) / 255.0
        alpha = soft.reshape(oh, 2, ow, 2).mean(axis=(1, 3))
        o = np.zeros((oh, ow, 4), np.uint8)
        o[..., :3] = 255
        o[..., 3] = np.round(alpha * 255).astype(np.uint8)
        Image.fromarray(o, 'RGBA').save(f'{dst}-{name}.png')
    # how much line the drawing carries for its size, at the placed size (1 px = 1 CSS px at 1080): the set draws
    # every form with its thickness, bores and rims (3.0 to 4.2 px of centre
    # line per 100 px of box, off the JPEG sheets); a gearbox of single-outline boxes, 1.4, was called "primitive"
    # by three critics; a magnet, 2.2 at its box, read as "good"
    one = np.asarray(Image.fromarray((lines_big * 255).astype(np.uint8)).resize((ow // 2 or 1, oh // 2 or 1),
                                                                                  Image.LANCZOS)) > 60
    ys_, xs_ = np.nonzero(one)
    if len(xs_):
        bb = one[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1]
        dens = 100.0 * thin(bb).sum() / bb.size
        if dens < 2.0:
            print(f'PROBLEM a sparse drawing: {dens:.1f} px of line per 100 px of box, where the set\'s carry 3.0 to '
                  '4.2 and under 2.0 reads as primitive boxes (a gearbox of 1.4): each form drawn as one outline. Retake it asking for every '
                  'form\'s wall thickness, inner bores, rims and flanges (industrial-tech-pictures.md, A line drawing)')
        else:
            print(f'check: density {dens:.1f} px of line per 100 px of box (the set 3.0 to 4.2)')
    print(f'{dst}-lines.png and {dst}-fill.png: {ow} x {oh} px (aspect {ow / oh:.3f}: give the box '
          f'{ow / 2:.0f} x {oh / 2:.0f} CSS px), lines {a.line} px, fill {100 * fill_big.mean():.1f}% of the box')


if __name__ == '__main__':
    main()
