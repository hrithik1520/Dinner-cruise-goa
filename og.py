"""Per-page social preview cards (1200x630 JPG) for og:image / twitter:image.

Called from build.py. Each card = page photo + brand logo + headline + detail line + domain pill.
"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont

W, H = 1200, 630
INK = (9, 8, 13)
ORANGE = (254, 104, 7)
WHITE = (255, 255, 255)


def _font(root, name, size, weight=None):
    f = ImageFont.truetype(os.path.join(root, "assets/fonts", name), size)
    if weight:
        try:
            f.set_variation_by_axes([min(size, 96), weight])
        except Exception:
            pass
    return f


def _cover(src):
    im = Image.open(src).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def _shade(im):
    # left-to-right dark wash so text reads on any photo, plus a soft bottom fade
    g = Image.new("L", (W, 1))
    for x in range(W):
        t = x / W
        g.putpixel((x, 0), int(235 * max(0.0, 1 - t / 0.78) ** 1.15 + 50))
    mask = g.resize((W, H))
    b = Image.new("L", (1, H))
    for y in range(H):
        b.putpixel((0, y), int(150 * max(0.0, (y - H * 0.55) / (H * 0.45)) ** 1.6))
    mask = ImageChops.lighter(mask, b.resize((W, H)))
    return Image.composite(Image.new("RGB", (W, H), INK), im, mask)


def _wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def card(root, photo, out, title, accent, detail, domain):
    """title: headline in white; accent: italic orange second line; detail: small caps line."""
    im = _shade(_cover(photo))
    d = ImageDraw.Draw(im)
    x = 72

    # full wordmark has black text, so it sits on a white plate to read on any photo
    logo = Image.open(os.path.join(root, "img/brand/logo-full.png")).convert("RGBA")
    lh = 76
    logo = logo.resize((round(logo.width * lh / logo.height), lh), Image.LANCZOS)
    px, py = 22, 14
    d.rounded_rectangle((x, 52, x + logo.width + 2 * px, 52 + lh + 2 * py), radius=20, fill=WHITE)
    im.paste(logo, (x + px, 52 + py), logo)

    size = 76
    while True:
        hf = _font(root, "bricolage.woff2", size, 800)
        lines = _wrap(d, title, hf, 780)
        if len(lines) <= 1 or size <= 60:
            break
        size -= 4
    af = _font(root, "instrument-italic.woff2", int(size * 1.08))
    lh = int(size * 1.08)
    block = lh * len(lines) + (lh if accent else 0)
    y = 330 - block // 2 + 20
    for ln in lines:
        d.text((x, y), ln, font=hf, fill=WHITE)
        y += lh
    if accent:
        d.text((x, y - 6), accent, font=af, fill=ORANGE)
        y += lh

    df = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", 25)  # has the ₹ glyph
    try:
        df.set_variation_by_axes([650])
    except Exception:
        pass
    d.text((x, 478), detail.upper(), font=df, fill=(236, 234, 244))

    pf = _font(root, "bricolage.woff2", 28, 700)
    tw = d.textlength(domain, font=pf)
    d.rounded_rectangle((x, 530, x + tw + 64, 584), radius=27, fill=ORANGE)
    d.text((x + 32, 557), domain, font=pf, fill=INK, anchor="lm")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, "JPEG", quality=82, optimize=True, progressive=True)
