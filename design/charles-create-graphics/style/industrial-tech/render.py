#!/usr/bin/env python3
"""Industrial sci-fi's picture treatment: brings a render from the image model onto the look's one hue. Every render
goes through it before it is placed, and it adds nothing else (no grain, no blur, no tint: the set's renders are
clean).

    python3 -I render.py <render.png> --out <dir>/pic/<name>.png [--hue 57] [--lift 0.05] [--cool 0.025] [--chroma 0.15]

- The painted orange parts (hues 20 to 95, chroma over 0.04) turn to the set's carrot orange, hue 57, their chroma
  held to 0.17 at most and lifted --lift in lightness, keeping the render's own light and shade on them: models
  paint a redder, darker safety orange (hue 40 to 48), and the set's orange is lighter and yellower.
- Every other colour keeps at most --cool chroma (0.025: a skylight is a cool grey at 0.012 to 0.025), so no blue,
  teal or neon light survives: orange is the only hue on 11 of 11.
- A dull painted orange is lifted to --chroma (0.15, the set's 0.138 to 0.176) where it is lit, less in its shade (the
  floor scales with lightness under L 0.55), so a take whose orange came back greyish still reads as the set's carrot
  (one take's orange measured chroma 0.127 and failed check.py on that alone).
Prints how much of the picture was orange before and after. Needs Pillow and NumPy.
"""
import argparse

import numpy as np
from PIL import Image

M1 = np.array([[0.4122214708, 0.2119034982, 0.0883024619],
               [0.5363325363, 0.6806995451, 0.2817188376],
               [0.0514459929, 0.1073969566, 0.6299787005]])
M2 = np.array([[0.2104542553, 1.9779984951, 0.0259040371],
               [0.7936177850, -2.4285922050, 0.7827717662],
               [-0.0040720468, 0.4505937099, -0.8086757660]])


def to_lab(rgb):
    c = rgb / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.cbrt(lin @ M1) @ M2


def to_rgb(lab):
    lms = (lab @ np.linalg.inv(M2)) ** 3
    lin = np.clip(lms @ np.linalg.inv(M1), 0, 1)
    c = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    return np.clip(np.round(c * 255), 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('--out', required=True)
    ap.add_argument('--hue', type=float, default=57.0)
    ap.add_argument('--cool', type=float, default=0.025)
    ap.add_argument('--lift', type=float, default=0.05)
    ap.add_argument('--chroma', type=float, default=0.15)
    a = ap.parse_args()
    im = Image.open(a.src).convert('RGB')
    lab = to_lab(np.asarray(im, np.float64))
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(A, B)
    h = np.degrees(np.arctan2(B, A)) % 360
    before = float(((C > 0.09) & (h > 35) & (h < 80)).mean())
    band = (h > 20) & (h < 95)
    w = np.clip((C - 0.04) / 0.04, 0, 1) * band            # how much of each pixel is a painted orange
    hn = np.where(band, h + (a.hue - h) * w, h)
    Cn = np.where(band, np.where(C > 0.04, np.minimum(C, 0.17), C), np.minimum(C, a.cool))
    floor = a.chroma * np.clip(L / 0.55, 0, 1)               # lit paint reaches the set's chroma, shade less
    Cn = np.where(band & (C > 0.04), np.maximum(Cn, Cn + (floor - Cn) * w * (Cn < floor)), Cn)
    r = np.radians(hn)
    Ln = np.where(band, np.minimum(L + a.lift * w, np.maximum(L, 0.86)), L)
    out = np.stack([Ln, Cn * np.cos(r), Cn * np.sin(r)], -1)
    rgb = to_rgb(out)
    Image.fromarray(rgb).save(a.out)
    lab2 = to_lab(rgb.astype(np.float64))
    C2 = np.hypot(lab2[..., 1], lab2[..., 2])
    h2 = np.degrees(np.arctan2(lab2[..., 2], lab2[..., 1])) % 360
    after = float(((C2 > 0.09) & (h2 > 35) & (h2 < 80)).mean())
    print(f'{a.out}: {im.width} x {im.height}, orange {100 * before:.1f}% of it before, {100 * after:.1f}% after, '
          f'its hue now {float(np.median(h2[(C2 > 0.09) & (h2 > 35) & (h2 < 80)])) if after else 0:.0f}')


if __name__ == '__main__':
    main()
