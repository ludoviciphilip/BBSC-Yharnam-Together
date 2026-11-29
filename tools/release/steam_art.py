# SPDX-License-Identifier: GPL-2.0-or-later
"""Draws the Steam library pictures for Add to Steam (bbport/launcher/art/steam) from the
project's own art: the website's moon, skylines and fog and its hunter logo, in the launcher's
colours, with the title in Cinzel (SIL Open Font License; the font is only used here, the
pictures are what ships). Rerun when the art changes:

  python3 tools/release/steam_art.py [--font Cinzel.ttf]

Steam's sizes (its "Customization" guide): the portrait capsule 600x900, the wide capsule
920x430 (the library header), the hero 1920x620 behind the game's page, and the logo drawn over
the hero (transparent). The icon is the logo's emblem on the launcher's ground.
"""
import argparse
import hashlib
import io
import urllib.request
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / 'website' / 'public'
OUT = ROOT / 'bbport' / 'launcher' / 'art' / 'steam'
FONT_URL = 'https://github.com/google/fonts/raw/main/ofl/cinzel/Cinzel%5Bwght%5D.ttf'
FONT_SHA256 = 'f4d83d34d1f6c741193e4acf4b3dff9531e5a67b6aa65228d00a7db72a4e0f34'

# bbport_launcher_win.py's colours
BG, PANEL, TEXT, GOLD, GOLD_DIM = (13, 15, 19), (18, 21, 26), (240, 226, 194), (217, 184, 120), (125, 107, 72)
SKY_TOP, SKY_LOW = (10, 13, 20), (38, 48, 64)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def load_font(path):
    if path:
        data = Path(path).read_bytes()
    else:
        with urllib.request.urlopen(FONT_URL, timeout=60) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != FONT_SHA256:
        raise SystemExit('Cinzel: not the expected font file (SHA-256)')
    return data


def font(data, size, weight=700):
    f = ImageFont.truetype(io.BytesIO(data), size)
    try:
        f.set_variation_by_axes([weight])
    except (OSError, ValueError):
        pass
    return f


def art(name):
    return Image.open(WEB / 'art' / name).convert('RGBA')


def cut_logo(side):
    """The hunter logo without its square of ground (as tools/release/setup_art.py cuts it)."""
    logo = Image.open(WEB / 'icon-512.png').convert('RGBA')
    near = Image.eval(ImageChops.difference(logo.convert('RGB'), Image.new('RGB', logo.size, BG)).convert('L'),
                      lambda v: 255 if v < 14 else 0)
    for corner in ((0, 0), (logo.width - 1, 0), (0, logo.height - 1), (logo.width - 1, logo.height - 1)):
        ImageDraw.floodfill(near, corner, 128)
    ground = near.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.GaussianBlur(1.5))
    logo.putalpha(ImageChops.invert(ground))
    return logo.resize((side, side), Image.Resampling.LANCZOS)


def faded(image, alpha):
    image = image.copy()
    image.putalpha(image.getchannel('A').point(lambda v: round(v * alpha)))
    return image


def scene(w, h, moon_at=(0.72, 0.26), moon_size=0.42, horizon=0.78):
    """The night over Yharnam: the sky, the moon with its glow, the far and near skylines, fog."""
    image = Image.new('RGBA', (w, h))
    draw = ImageDraw.Draw(image)
    for y in range(h):
        draw.line([(0, y), (w, y)], fill=mix(SKY_TOP, SKY_LOW, (y / h) ** 1.3) + (255,))
    side = round(min(w, h) * moon_size)
    mx, my = round(w * moon_at[0]), round(h * moon_at[1])
    glow = Image.new('RGBA', (w, h))
    ImageDraw.Draw(glow).ellipse([mx - side, my - side, mx + side, my + side], fill=(200, 200, 185, 70))
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(side * 0.45)))
    moon = art('moon.webp').resize((side, side), Image.Resampling.LANCZOS)
    image.alpha_composite(moon, (mx - side // 2, my - side // 2))
    base = round(h * horizon)
    for name, height, alpha in (('skyline-far.webp', 0.42, 0.8), ('skyline-near.webp', 0.30, 1.0)):
        layer = art(name)
        lh = round(h * height)
        lw = max(w, round(layer.width * lh / layer.height))
        layer = layer.resize((lw, lh), Image.Resampling.LANCZOS)
        image.alpha_composite(faded(layer, alpha), ((w - lw) // 2, base - lh))
    # below the skyline: the near layer's dark, down to the foot
    ImageDraw.Draw(image).rectangle([0, base - 1, w, h], fill=BG + (255,))
    fog = art('fog.webp')
    fh = round(h * 0.22)
    fog = fog.resize((max(w, round(fog.width * fh / fog.height)), fh), Image.Resampling.LANCZOS)
    image.alpha_composite(faded(fog, 0.55), (0, base - fh // 2))
    return image


def shade(image, top, bottom, strength):
    """A dark band from `top` to `bottom` (fractions of the height) so the title reads."""
    w, h = image.size
    band = Image.new('RGBA', (w, h))
    draw = ImageDraw.Draw(band)
    for y in range(h):
        t = (y / h - top) / max(1e-6, bottom - top)
        if 0 <= t <= 1:
            draw.line([(0, y), (w, y)], fill=BG + (round(255 * strength * (1 - abs(2 * t - 1)) ** 0.6),))
    image.alpha_composite(band)


def spaced(draw, xy, text, fnt, fill, spacing, anchor='mm', shadow=True):
    """Text with letter spacing (Pillow has none), centred on xy."""
    widths = [draw.textlength(c, font=fnt) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = xy[0] - total / 2 if anchor[0] == 'm' else xy[0]
    for c, cw in zip(text, widths):
        if shadow:
            draw.text((x + 2, xy[1] + 3), c, font=fnt, fill=(0, 0, 0, 170), anchor='l' + anchor[1])
        draw.text((x, xy[1]), c, font=fnt, fill=fill, anchor='l' + anchor[1])
        x += cw + spacing
    return total


def fit(draw, data, text, size, weight, spacing_em, max_width):
    """The largest size up to `size` at which `text` with its spacing fits in max_width."""
    while size > 8:
        fnt = font(data, size, weight)
        width = sum(draw.textlength(c, font=fnt) for c in text) + size * spacing_em * (len(text) - 1)
        if width <= max_width:
            return size
        size -= 2
    return size


def title(image, data, cx, cy, size, max_width, sub=True):
    """BLOODBORNE in gold, a thin rule, SEAMLESS CO-OP under it; shrunk to fit max_width."""
    draw = ImageDraw.Draw(image)
    size = fit(draw, data, 'BLOODBORNE', size, 800, 0.10, max_width)
    big = font(data, size, 800)
    width = spaced(draw, (cx, cy), 'BLOODBORNE', big, GOLD + (255,), size * 0.10)
    if sub:
        small = font(data, round(size * 0.36), 600)
        rule_y = cy + size * 0.62
        half = width * 0.42
        draw.line([(cx - half, rule_y), (cx + half, rule_y)], fill=GOLD_DIM + (255,), width=max(1, size // 40))
        spaced(draw, (cx, rule_y + size * 0.42), 'SEAMLESS  CO-OP', small, TEXT + (235,), size * 0.07)


def capsule(data):
    w, h = 600, 900
    image = scene(w, h, moon_at=(0.5, 0.26), moon_size=0.58, horizon=0.70)
    shade(image, 0.66, 1.0, 0.5)
    logo = cut_logo(120)
    image.alpha_composite(faded(logo, 0.95), ((w - 120) // 2, 640))
    title(image, data, w / 2, 800, 74, w * 0.86)
    return image


def wide(data):
    w, h = 920, 430
    image = scene(w, h, moon_at=(0.84, 0.30), moon_size=0.56, horizon=0.86)
    shade(image, 0.20, 0.85, 0.55)
    title(image, data, w * 0.37, h * 0.42, 82, w * 0.62)
    return image


def hero(_data):
    w, h = 1920, 620
    image = scene(w, h, moon_at=(0.76, 0.32), moon_size=0.66, horizon=0.86)
    return image


def logo_overlay(data):
    """Drawn by Steam over the hero: the title alone on transparency."""
    w, h = 1280, 400
    image = Image.new('RGBA', (w, h))
    title(image, data, w / 2, h * 0.40, 150, w * 0.95)
    return image.crop(image.getbbox())


def icon():
    image = Image.new('RGBA', (256, 256), BG + (255,))
    logo = cut_logo(240)
    image.alpha_composite(logo, (8, 8))
    return image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--font', help='a local copy of Cinzel[wght].ttf (else it is downloaded)')
    args = parser.parse_args()
    data = load_font(args.font)
    OUT.mkdir(parents=True, exist_ok=True)
    capsule(data).convert('RGB').save(OUT / 'capsule.png', optimize=True)
    wide(data).convert('RGB').save(OUT / 'wide.png', optimize=True)
    hero(data).convert('RGB').save(OUT / 'hero.png', optimize=True)
    logo_overlay(data).save(OUT / 'logo.png', optimize=True)
    icon().save(OUT / 'icon.png', optimize=True)
    for path in sorted(OUT.glob('*.png')):
        print(f'{path.relative_to(ROOT)}: {Image.open(path).size}')


if __name__ == '__main__':
    main()
