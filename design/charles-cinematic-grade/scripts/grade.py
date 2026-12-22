"""Gives a photo a cinematic grade in five moves, in this order, each one added on top of the last:

  1 prism      the light splits into a rainbow edge: colour fringes toward the frame's edges, a soft mirrored
               ghost inside the glass, and a thin spectrum where the glass ends
  2 grain      film's specks, drawn at the size the picture will be seen, most in the mid-tones
  3 halation   a red-orange halo round the bright parts (halation) and a soft glow over them (bloom)
  4 exposure   brighter, as if more light came in, with a soft shoulder so the highlights don't clip
  5 shadows    darker and a little blue below the mid-tones; skin and everything brighter stays as it was

    uv run --with numpy --with pillow --with scipy python grade.py photo.jpg out/ [settings]

Writes out/0-before.jpg to out/5-shadows.jpg (each state is the one before it plus one move), out/<photo>-cinematic.jpg
(the finished photo), out/before-after.jpg, out/steps.jpg and out/settings.json, and prints every move's settings.

Settings, with their defaults ("auto" reads the photo):
  --view 1080         the width in px the picture will be seen at (a phone: 1080); grain and fringes are sized for it
  --long-side 4096    shrink the photo first when its long side is bigger (0 keeps every pixel)
  --side auto         the edge the prism sits on: left, right, top or bottom. auto: the edge with the most bright light
  --span auto         where along that edge the spectrum runs, as two fractions (top to bottom, or left to right),
                      like 0.05,0.55. auto: 0.6 of the edge, centred on its brightest part
  --reach 0.18        how far in from the edge the glass reaches, as a fraction of the frame across
  --band 0.12         the spectrum's width, as a fraction of the frame across (it widens along its length)
  --tilt 8            the spectrum's tilt, in degrees
  --spectrum 0.7      the spectrum's strength (0 turns it off)
  --ghost 0.35        the mirrored ghost's strength (0 turns it off)
  --fringe 1.2        the colour fringe at the prism-side corners, in px at the viewing size (0 turns it off)
  --grain 1.0         grain strength: 1 is clearly visible at the viewing size, 0.5 is subtle
  --grain-size 1.0    grain size in px at the viewing size
  --threshold auto    the brightness (0-1) where the glow starts. auto: the frame's brightest 2%, kept within 0.8-0.9
  --halation 1.0      the red-orange halo's strength
  --bloom 0.08        the soft glow's strength
  --exposure auto     how many stops brighter. auto: lifts the mean brightness toward 0.5, within +0.15 and +0.6,
                      held back so no more than 2% of the frame turns white
  --shadows 16        how much darker the shadows get at most, in levels out of 255
  --cool 10           how much bluer the shadows get at most, in levels out of 255
  --seed 7            the grain's random seed

HEIC: run with --with pillow-heif as well, or convert to JPEG first (on a Mac: sips -s format jpeg in.heic --out in.jpg).
RAW files (DNG, CR3, NEF...): export a JPEG, PNG or TIFF first."""
import argparse
import io
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy import ndimage

try:  # HEIC photos, when the caller adds --with pillow-heif
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

F32 = np.float32


# ---- colour ---------------------------------------------------------------------------------------------------------

def to_linear(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4).astype(F32)


def to_srgb(v):
    v = np.maximum(v, 0)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * np.power(v, 1 / 2.4) - 0.055).astype(F32)


def luminance(lin):
    return (lin[..., 0] * 0.2126 + lin[..., 1] * 0.7152 + lin[..., 2] * 0.0722).astype(F32)


def brightness(img):
    """Perceived brightness 0-1 of an sRGB picture: its luminance, encoded the way the eye reads it."""
    return to_srgb(luminance(to_linear(img)))


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return (t * t * (3 - 2 * t)).astype(F32)


def screen(lin, light):
    """Adds light the way light adds: never past white, and white stays white."""
    return 1 - (1 - np.clip(lin, 0, 1)) * (1 - np.clip(light, 0, 1))


def spectrum_rgb(nm):
    """Linear sRGB of pure spectral light (CIE 1931 observer, Wyman, Sloan and Shirley's 2013 fit), out-of-gamut
    colours pulled in with white, dimmer toward deep red and violet as the eye sees them."""
    def g(x, mu, s1, s2):
        s = np.where(x < mu, s1, s2)
        return np.exp(-0.5 * ((x - mu) / s) ** 2)
    X = 1.056 * g(nm, 599.8, 37.9, 31.0) + 0.362 * g(nm, 442.0, 16.0, 26.7) - 0.065 * g(nm, 501.1, 20.4, 26.2)
    Y = 0.821 * g(nm, 568.8, 46.9, 40.5) + 0.286 * g(nm, 530.9, 16.3, 31.1)
    Z = 1.217 * g(nm, 437.0, 11.8, 36.0) + 0.681 * g(nm, 459.0, 26.0, 13.8)
    M = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])
    rgb = np.stack([X, Y, Z], -1) @ M.T
    rgb = rgb - np.minimum(rgb.min(-1, keepdims=True), 0)
    rgb = rgb / rgb.max(-1, keepdims=True)
    return (rgb * (0.5 + 0.5 * Y / Y.max())[..., None]).astype(F32)  # the eye sees the middle of a spectrum brightest


# ---- resampling -----------------------------------------------------------------------------------------------------

def resize(a, h, w, method=Image.Resampling.BILINEAR):
    """Resizes a float picture (2D, or 3D with channels last) channel by channel, in float."""
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a.astype(F32), 'F').resize((w, h), method), F32)
    return np.stack([resize(a[..., c], h, w, method) for c in range(a.shape[2])], -1)


def blur(a, sigma):
    """Gaussian blur. A wide blur runs on a smaller copy: a glow is smooth, so nothing is lost, and it's fast."""
    if sigma < 0.3:
        return a
    f = int(sigma // 6) if sigma > 12 else 1
    if f > 1:
        h, w = a.shape[:2]
        small = resize(a, max(2, round(h / f)), max(2, round(w / f)), Image.Resampling.BOX)
        s = (sigma / f, sigma / f) + (0,) * (a.ndim - 2)
        return resize(ndimage.gaussian_filter(small, s, mode='reflect'), h, w)
    return ndimage.gaussian_filter(a, (sigma, sigma) + (0,) * (a.ndim - 2), mode='reflect')


# ---- reading and writing --------------------------------------------------------------------------------------------

def srgb_profile():
    from PIL import ImageCms
    return ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()


def read(path, long_side):
    im = ImageOps.exif_transpose(Image.open(path))
    notes = []
    if im.mode in ('I;16', 'I;16B', 'I;16L', 'I'):
        a = np.asarray(im, F32)
        im = Image.fromarray((np.clip(a / (65535 if a.max() > 255 else 255), 0, 1) * 255 + 0.5).astype(np.uint8))
    if im.mode in ('RGBA', 'LA', 'PA') or (im.mode == 'P' and 'transparency' in im.info):
        notes.append('transparency dropped: the graded photo is opaque')
    icc = im.info.get('icc_profile')
    if icc:  # a phone's Display P3, Adobe RGB...: convert to sRGB, or the colours come out dull
        try:
            from PIL import ImageCms
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            im = ImageCms.profileToProfile(im if im.mode in ('RGB', 'CMYK') else im.convert('RGB'), src,
                                           ImageCms.createProfile('sRGB'), outputMode='RGB')
            name = ImageCms.getProfileDescription(src).strip()
            if name and 'srgb' not in name.lower() and name.lower() != 'c2':  # c2: a compact sRGB
                notes.append(f'converted from {name} to sRGB')
        except Exception as e:  # a broken profile: read the pixels as sRGB
            notes.append(f'colour profile ignored ({e.__class__.__name__})')
    im = im.convert('RGB')
    size0 = im.size
    if long_side and max(im.size) > long_side:
        s = long_side / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.Resampling.LANCZOS)
        notes.append(f'shrunk from {size0[0]} x {size0[1]} to {im.width} x {im.height} (--long-side 0 keeps it)')
    return np.asarray(im, F32) / 255, notes


RNG_DITHER = np.random.default_rng(0)


def to_image(img):
    """8-bit picture with a half-level dither, so smooth glows don't band."""
    d = (RNG_DITHER.random(img.shape[:2], dtype=F32) - RNG_DITHER.random(img.shape[:2], dtype=F32))[..., None] / 255
    return Image.fromarray((np.clip(img + d, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB')


def save(img, path, icc):
    """JPEG at quality 95 and full colour resolution (4:4:4): the usual 4:2:0 smears the fringes and colour grain."""
    im = img if isinstance(img, Image.Image) else to_image(img)
    if path.lower().endswith('.png'):
        im.save(path, icc_profile=icc)
    else:
        im.save(path, quality=95, subsampling=0, icc_profile=icc)


# ---- move 1: prism --------------------------------------------------------------------------------------------------
# Everything is worked out with the prism on the left edge: the picture is turned so its edge is on the left, and
# turned back after.

def to_left(a, side):
    return {'left': a, 'right': a[:, ::-1], 'top': a.swapaxes(0, 1), 'bottom': a[::-1].swapaxes(0, 1)}[side]


def from_left(a, side):
    return {'left': a, 'right': a[:, ::-1], 'top': a.swapaxes(0, 1), 'bottom': a.swapaxes(0, 1)[::-1]}[side]


def pick_side(img):
    """The edge with the most bright light in its outer quarter, and how much each edge has."""
    b = brightness(img)
    lit = smoothstep(0.7, 0.95, b)
    score = {}
    for side in ('left', 'right', 'top', 'bottom'):
        e = to_left(lit, side)
        score[side] = float(e[:, : max(1, e.shape[1] // 4)].mean())
    return max(score, key=score.get), score


def pick_span(img, side, length=0.6):
    """0.6 of the edge, centred on the brightest part of its outer quarter."""
    e = to_left(smoothstep(0.55, 0.95, brightness(img)), side)
    prof = ndimage.gaussian_filter1d(e[:, : max(1, e.shape[1] // 4)].mean(1), e.shape[0] * 0.08)
    c = (int(prof.argmax()) + 0.5) / e.shape[0]
    a = min(max(c - length / 2, 0.0), 1 - length)
    return round(a, 2), round(a + length, 2)


def prism(img, side, span, reach, band, tilt, spectrum, ghost, fringe, scale):
    lin = to_left(to_linear(img), side)
    H, W = lin.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    u, v = xx / W, yy / H  # u: 0 at the prism's edge, 1 at the far edge; v: 0-1 along the edge
    near = 1 - smoothstep(0, reach, u)  # 1 at the edge, 0 where the glass ends

    # Dispersion: red drawn slightly larger and blue slightly smaller, growing from nothing in the middle third to the
    # most at the corners on the prism's side, plus a sideways split inside the glass itself.
    if fringe > 0:
        cx, cy = (W - 1) / 2, (H - 1) / 2
        dx, dy = xx - cx, yy - cy
        half = math.hypot(cx, cy)
        r = np.sqrt(dx * dx + dy * dy) / half
        k = fringe * scale / half
        w = smoothstep(0.33, 1.0, r) * (0.55 + 0.45 * (1 - u))
        sx, sy = k * w * dx, k * w * dy
        sx = sx - fringe * scale * 0.6 * near  # inside the glass, the colours part sideways too
        lin = np.stack([
            ndimage.map_coordinates(lin[..., 0], [yy - sy, xx - sx], order=1, mode='nearest'),
            lin[..., 1],
            ndimage.map_coordinates(lin[..., 2], [yy + sy, xx + sx], order=1, mode='nearest'),
        ], -1).astype(F32)

    b = to_srgb(luminance(lin))
    # The ghost: the glass's face mirrors what's just past its end back over itself, out of focus. Only bright things
    # show in a reflection, so it takes the picture's brighter half, and it shows over darker parts, not over white.
    if ghost > 0:
        R = reach * W
        cols = np.clip(np.round(2 * R - np.arange(W)), 0, W - 1).astype(int)
        src = (lin * smoothstep(0.45, 0.95, b)[..., None])[:, cols]
        g = blur(src, 0.022 * math.hypot(W, H))
        mask = ((1 - smoothstep(reach * 0.55, reach * 1.08, u)) * 0.35 + near * 0.65) * (1 - b)
        lin = screen(lin, ghost * g * mask[..., None])

    # The spectrum: a soft band of split light where the glass ends. It widens along its length, as split light
    # spreads, carries a faint glow round it and a tenth of white, and is brightest where the photo has light to split:
    # a hard, pure, even stripe reads as paint on the photo, not light in the room.
    if spectrum > 0:
        t_rad = math.radians(tilt)
        xc = reach * W + math.tan(t_rad) * (yy - H / 2)
        s0, s1 = span
        pos = np.clip((v - s0) / (s1 - s0), 0, 1)
        bw = max(2.0, band * W) * (0.7 + 0.6 * pos)
        xc = xc + 0.02 * W * 4 * pos * (1 - pos)  # a slight bow: light bent by glass doesn't rule straight lines
        t = (xx - xc) * math.cos(t_rad) / bw + 0.5  # 0 on the edge's side of the band, 1 on the far side
        lut = 0.9 * spectrum_rgb(690 - 280 * np.linspace(0, 1, 512)) + 0.1  # red nearest the edge, violet furthest in
        idx = np.clip(np.round(t * 511), 0, 511).astype(int)
        core = np.exp(-0.5 * ((t - 0.5) / 0.55) ** 2)[..., None]
        glow = 0.25 * np.exp(-0.5 * ((t - 0.5) / 1.6) ** 2)[..., None]  # a faint, near-white glow round the band
        ramp = max(0.02, 0.3 * (s1 - s0))
        along = smoothstep(s0, s0 + ramp, v) * (1 - smoothstep(s1 - ramp, s1, v))
        light = blur(luminance(lin), 0.02 * math.hypot(W, H))  # the light near each point, so it fades away from lamps
        light = np.clip(light / max(float(np.percentile(light, 99.5)), 0.3), 0, 1)  # a dim photo has little to split
        amount = (spectrum * along * (0.05 + 0.95 * light))[..., None]
        colour = lut[idx]
        lin = screen(lin, amount * (core * colour + glow * (0.3 * colour + 0.7 * colour.mean(-1, keepdims=True))))

    return np.clip(to_srgb(from_left(lin, side)), 0, 1)


# ---- move 2: grain --------------------------------------------------------------------------------------------------

def grain(img, amount, size, view, seed):
    """Drawn at the viewing size, then scaled to the photo: grain drawn at the photo's own size averages away when a
    big photo is shown small."""
    H, W = img.shape[:2]
    per = max(1.0, W / view)  # photo px per viewing px
    h, w = max(2, round(H / per)), max(2, round(W / per))
    rng = np.random.default_rng(seed)

    def field(sigma):
        n = rng.standard_normal((h, w), dtype=F32)
        n = ndimage.gaussian_filter(n, sigma) if sigma >= 0.3 else n
        return n / (n.std() + 1e-8)

    s = 0.5 * size
    mono = 0.8 * field(s) + 0.45 * field(s * 2.4)  # fine specks and their clumps
    mono /= mono.std() + 1e-8
    colour = np.stack([field(s) for _ in range(3)], -1)
    noise = mono[..., None] + 0.08 * colour
    if (h, w) != (H, W):
        noise = resize(noise, H, W, Image.Resampling.BICUBIC)
    b = brightness(img)
    weight = 0.06 + 0.94 * np.clip(4 * b * (1 - b), 0, 1) ** 1.4  # most in the mid-tones, little in black or white
    return np.clip(img + (0.018 * amount * weight)[..., None] * noise, 0, 1), per


# ---- move 3: halation and bloom -------------------------------------------------------------------------------------

HALO = np.array([1.0, 0.22, 0.06], F32)  # linear red-orange: film's red layer sits nearest the base
BLOOM = np.array([1.0, 0.96, 0.9], F32)  # a touch warm


def pick_threshold(img):
    return float(np.clip(np.quantile(brightness(img), 0.98), 0.8, 0.9))  # at night, the lamps glow, not the walls they light


def halation(img, threshold, halo, bloom):
    lin = to_linear(img)
    H, W = lin.shape[:2]
    D = math.hypot(W, H)
    b = to_srgb(luminance(lin))
    core = smoothstep(threshold, min(1.0, threshold + 0.1), b)
    ring = 0.7 * blur(core, 0.005 * D) + 0.3 * blur(core, 0.014 * D)  # a rim of light more than a wash
    # The halo shows round the bright parts, not on them: inside, they're already near white.
    lin = screen(lin, (halo * ring * (1 - core))[..., None] * HALO)
    src = lin * smoothstep(0.7, 1.0, b)[..., None]  # only the light itself glows, so the shadows keep their depth
    lin = screen(lin, bloom * blur(src, 0.03 * D) * (1 - core)[..., None] * BLOOM)  # round the light, keeping its detail
    return np.clip(to_srgb(lin), 0, 1), float((b >= threshold).mean())


# ---- move 4: exposure -----------------------------------------------------------------------------------------------

KNEE = 0.8


def pick_exposure(img):
    """Lifts the mean brightness toward 0.5, within +0.15 and +0.6 stops, but stops before more than 2% of the frame
    turns white that wasn't: a window's or a sky's detail is worth more than the extra light."""
    b = brightness(img)
    m = float(b.mean())
    want = float(np.clip(math.log2(float(to_linear(np.float32(0.5))) / max(float(to_linear(np.float32(m))), 1e-4)),
                         0.15, 0.6))
    small = b[::4, ::4]
    white = float((small > 0.97).mean())
    stops = want
    while stops > 0.15 and float((exposure(small[..., None].repeat(3, -1), stops)[..., 0] > 0.97).mean()) - white > 0.02:
        stops = round(stops - 0.05, 2)
    return max(stops, 0.15), m, want


def exposure(img, stops):
    """More light in (a gain in linear light), then a shoulder that keeps the slope at the knee and lands white on
    white, as film rolls off instead of clipping."""
    if abs(stops) < 0.005:
        return img
    v = to_srgb(to_linear(img) * 2 ** stops)
    top = float(to_srgb(np.float32(2 ** stops)))
    if stops > 0:  # darker needs no shoulder: nothing reaches white
        t = np.clip((v - KNEE) / (top - KNEE), 0, 1)
        m0 = min(3.0, (top - KNEE) / (1 - KNEE))  # 3 at most, so the curve never turns back (reached at +1.3 stops)
        f = m0 * (t - 2 * t ** 2 + t ** 3) + (3 * t ** 2 - 2 * t ** 3)
        v = np.where(v > KNEE, KNEE + (1 - KNEE) * f, v)
    return np.clip(v, 0, 1).astype(F32)


# ---- move 5: shadows ------------------------------------------------------------------------------------------------

PIVOT = 0.5  # brightness where the shadows end; skin and everything brighter stays


def skin(img):
    """How much each pixel looks like skin (0-1), from its Cb and Cr, the usual skin box widened for skin in shade."""
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    cb = 0.5 - 0.1687 * r - 0.3313 * g + 0.5 * b
    cr = 0.5 + 0.5 * r - 0.4187 * g - 0.0813 * b
    return (smoothstep(0.28, 0.31, cb) * (1 - smoothstep(0.49, 0.52, cb)) *
            smoothstep(0.515, 0.535, cr) * (1 - smoothstep(0.67, 0.70, cr)))


def shadows(img, darker, cool):
    b = brightness(img)
    lo = np.clip(b, 0, PIVOT)
    f = lo * (1 - lo / PIVOT) ** 2 / (4 * PIVOT / 27)  # 0 at black and at the pivot, 1 at a third of the pivot
    f = f * smoothstep(0, 0.12, b)  # the near-blacks keep their edges
    target = b - np.minimum(darker / 255 * f, 0.3 * b)  # never more than 30% darker, so the deep shadows keep their shapes
    out = img * (target / np.maximum(b, 1e-4))[..., None]  # darker by scaling, so each colour keeps its hue
    x = b / 0.12  # the blue peaks in the shadows you can see into, and pure black stays black
    c = cool / 255 * x * np.exp(1 - x) * (1 - smoothstep(0.35, PIVOT, b)) * (1 - 0.8 * skin(img))  # skin stays warm
    out = out + c[..., None] * np.array([-0.55, -0.1, 1.0], F32)
    return np.clip(out, 0, 1).astype(F32), float((b < PIVOT).mean())


# ---- sheets ---------------------------------------------------------------------------------------------------------

def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow before 10.1
        return ImageFont.load_default()


def sheet(states, labels, cols, tile_w, path, icc):
    tiles = []
    for s in states:
        im = to_image(s)
        tiles.append(im.resize((tile_w, round(im.height * tile_w / im.width)), Image.Resampling.LANCZOS))
    th, gap, cap = tiles[0].height, max(8, tile_w // 60), max(28, tile_w // 14)
    rows = math.ceil(len(tiles) / cols)
    S = Image.new('RGB', (cols * tile_w + (cols + 1) * gap, rows * (th + cap) + (rows + 1) * gap - gap // 2), (14, 14, 16))
    d, ft = ImageDraw.Draw(S), font(round(cap * 0.55))
    for i, (im, label) in enumerate(zip(tiles, labels)):
        x, y = gap + (i % cols) * (tile_w + gap), gap + (i // cols) * (th + cap + gap)
        S.paste(im, (x, y))
        d.text((x + 2, y + th + cap * 0.2), label, fill=(236, 236, 236), font=ft)
    save(S, path, icc)


# ---- run ------------------------------------------------------------------------------------------------------------

def floats(s):
    a, b = (float(x) for x in s.split(','))
    if not 0 <= a < b <= 1:
        raise argparse.ArgumentTypeError('two fractions, smaller first, like 0.05,0.55')
    return a, b


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('photo')
    p.add_argument('out')
    p.add_argument('--view', type=int, default=1080)
    p.add_argument('--long-side', type=int, default=4096)
    p.add_argument('--side', default='auto', choices=['auto', 'left', 'right', 'top', 'bottom'])
    p.add_argument('--span', default='auto')
    p.add_argument('--reach', type=float, default=0.18)
    p.add_argument('--band', type=float, default=0.12)
    p.add_argument('--tilt', type=float, default=8)
    p.add_argument('--spectrum', type=float, default=0.7)
    p.add_argument('--ghost', type=float, default=0.35)
    p.add_argument('--fringe', type=float, default=1.2)
    p.add_argument('--grain', type=float, default=1.0)
    p.add_argument('--grain-size', type=float, default=1.0)
    p.add_argument('--threshold', default='auto')
    p.add_argument('--halation', type=float, default=1.0)
    p.add_argument('--bloom', type=float, default=0.08)
    p.add_argument('--exposure', default='auto')
    p.add_argument('--shadows', type=float, default=16)
    p.add_argument('--cool', type=float, default=10)
    p.add_argument('--seed', type=int, default=7)
    a = p.parse_args()

    img, notes = read(a.photo, a.long_side)
    H, W = img.shape[:2]
    os.makedirs(a.out, exist_ok=True)
    icc = srgb_profile()
    stem = os.path.splitext(os.path.basename(a.photo))[0]
    scale = max(1.0, W / a.view)
    report = {'photo': os.path.basename(a.photo), 'size': [W, H], 'view': a.view, 'notes': notes, 'moves': {}}
    states = [img]

    side, light = (pick_side(img) if a.side == 'auto' else (a.side, None))
    span = pick_span(img, side) if a.span == 'auto' else floats(a.span)
    img = prism(img, side, span, a.reach, a.band, a.tilt, a.spectrum, a.ghost, a.fringe, scale)
    states.append(img)
    report['moves']['1 prism'] = {
        'side': side, 'side_chosen_by': 'light in each edge\'s outer quarter: ' + ', '.join(
            f'{k} {v * 100:.1f}%' for k, v in light.items()) if light else 'set',
        'span': list(span), 'reach': a.reach, 'band': a.band, 'tilt': a.tilt, 'spectrum': a.spectrum,
        'ghost': a.ghost, 'fringe_px_at_view': a.fringe}

    img, per = grain(img, a.grain, a.grain_size, a.view, a.seed)
    states.append(img)
    report['moves']['2 grain'] = {'strength': a.grain, 'size_px_at_view': a.grain_size, 'photo_px_per_view_px':
                                  round(per, 2), 'seed': a.seed}

    th = pick_threshold(img) if a.threshold == 'auto' else float(a.threshold)
    img, above = halation(img, th, a.halation, a.bloom)
    states.append(img)
    report['moves']['3 halation and bloom'] = {'threshold': round(th, 3), 'frame_above_threshold': round(above, 4),
                                               'halation': a.halation, 'bloom': a.bloom}

    if a.exposure == 'auto':
        stops, med, want = pick_exposure(img)
    else:
        stops, med = float(a.exposure), float(brightness(img).mean())
        want = stops
    img = exposure(img, stops)
    states.append(img)
    report['moves']['4 exposure'] = {'stops': round(stops, 2), 'capped_from': round(want, 2) if want > stops else None,
                                     'mean_brightness_before': round(med, 3),
                                     'mean_brightness_after': round(float(brightness(img).mean()), 3), 'knee': KNEE}

    img, dark = shadows(img, a.shadows, a.cool)
    states.append(img)
    report['moves']['5 shadows'] = {'darker_levels': a.shadows, 'cool_levels': a.cool, 'pivot': PIVOT,
                                    'frame_in_shadow': round(dark, 3)}

    names = ['0-before', '1-prism', '2-grain', '3-halation', '4-exposure', '5-shadows']
    for s, n in zip(states, names):
        save(s, os.path.join(a.out, n + '.jpg'), icc)
    save(states[-1], os.path.join(a.out, f'{stem}-cinematic.jpg'), icc)
    tile = min(W, a.view)
    landscape = W > H * 1.15
    sheet([states[0], states[-1]], ['Before', 'After'], 1 if landscape else 2, tile,
          os.path.join(a.out, 'before-after.jpg'), icc)
    sheet(states, ['0  Before', '1  Prism', '2  Grain', '3  Halation and bloom', '4  Exposure', '5  Shadows'],
          2 if landscape else 3, max(320, tile // 2), os.path.join(a.out, 'steps.jpg'), icc)
    with open(os.path.join(a.out, 'settings.json'), 'w') as fh:
        json.dump(report, fh, indent=2)

    m = report['moves']
    pr, gr, ha, ex, sh = (m[k] for k in m)
    print(f'{os.path.basename(a.photo)}: {W} x {H}, seen {a.view} px wide' + ''.join(f'\n  note: {n}' for n in notes))
    print(f'1 prism     {side} edge ({pr["side_chosen_by"]}); glass reaches {a.reach:.0%} in; spectrum {a.band:.0%} wide '
          f'at {a.tilt:g} deg along {span[0]:.0%}-{span[1]:.0%} of the edge, strength {a.spectrum:g}; ghost {a.ghost:g}; '
          f'fringe {a.fringe:g} px at the corners')
    print(f'2 grain     strength {a.grain:g}, {a.grain_size:g} px at {a.view} px wide ({per:.2f} photo px each), seed {a.seed}')
    print(f'3 halation  glow from brightness {th:.2f} up ({above:.1%} of the frame); halo {a.halation:g}; bloom {a.bloom:g}'
          + ('  [nothing bright enough to glow]' if above < 0.0005 else ''))
    print(f'4 exposure  {stops:+.2f} stops (mean brightness {med:.2f} -> {ex["mean_brightness_after"]:.2f}), shoulder from {KNEE}'
          + (f'  [held back from {want:+.2f} so the brightest parts keep their detail]' if want > stops else ''))
    print(f'5 shadows   up to {a.shadows:g} levels darker and {a.cool:g} bluer below brightness {PIVOT} '
          f'({dark:.0%} of the frame); skin kept warm')
    print(f'wrote {a.out}/: {", ".join(n + ".jpg" for n in names)}, {stem}-cinematic.jpg, before-after.jpg, steps.jpg, '
          f'settings.json')


if __name__ == '__main__':
    main()
