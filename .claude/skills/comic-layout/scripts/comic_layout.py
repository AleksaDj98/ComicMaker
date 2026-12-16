"""Prelom stripa: slaže kadrove u table 17x24 cm @300dpi, dodaje okvire, brojeve strana i balončiće (ćirilica).

Radni folder (BASE) = env COMIC_BASE ili tekući folder. Očekuje:
    BASE/kadrovi/   slike kadrova (T01-K1.jpeg, ...)
    BASE/prelom/    izlaz (T01.png ... + T01_preview.png)
Font sa ćirilicom (ђ ћ љ њ џ!) mora da bude proveren: Comic Sans (comic.ttf) radi, Comic Neue NE.
"""
import os, re, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.stdout.reconfigure(encoding="utf-8")

DPI = 300
PAGE_W, PAGE_H = 2008, 2835          # 17 x 24 cm @ 300 dpi
MARGIN = 118                          # 10 mm sigurna zona
GUTTER = 45
BORDER = 7

BASE = os.environ.get("COMIC_BASE", os.getcwd())
KADROVI = os.path.join(BASE, os.environ.get("COMIC_PANELS", "kadrovi"))
OUT = os.path.join(BASE, os.environ.get("COMIC_OUT", "prelom"))

FONTS_DIR = os.environ.get("COMIC_FONTS", r"C:\Windows\Fonts")
FONT_REG = os.environ.get("COMIC_FONT_REG", os.path.join(FONTS_DIR, "comic.ttf"))
FONT_BOLD = os.environ.get("COMIC_FONT_BOLD", os.path.join(FONTS_DIR, "comicbd.ttf"))
SRB_TEST = "ЂЋЉЊЏЖШЧ"


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def font_has_serbian(path):
    """True ako font crta sva srpska ćirilična slova (inače se pojavljuju prazni kvadrati)."""
    f = ImageFont.truetype(path, 60)
    def sig(ch):
        im = Image.new("L", (120, 120), 0)
        ImageDraw.Draw(im).text((10, 10), ch, font=f, fill=255)
        return im.tobytes()
    nd = sig("\uffff")
    return all(sig(c) != nd for c in SRB_TEST)


def ink(img):
    """Ujednači kadar u čist tuš: sive svede ka beloj/crnoj, zadrži liniju."""
    g = ImageOps.autocontrast(ImageOps.grayscale(img), cutoff=1)
    lut = [0 if v < 70 else 255 if v > 185 else int((v - 70) / 115 * 255) for v in range(256)]
    return g.point(lut).convert("RGB")


def _norm(n):
    n = os.path.splitext(n)[0].lower()
    return re.sub(r"(?<=[tk])0+(?=\d)", "", n)      # T05-K01 == T5-K1


def find_image(name):
    key = _norm(name)
    if not os.path.isdir(KADROVI):
        return None
    for f in os.listdir(KADROVI):
        if _norm(f) == key:
            return os.path.join(KADROVI, f)
    return None


def placeholder(w, h, label):
    im = Image.new("RGB", (w, h), (235, 235, 235))
    d = ImageDraw.Draw(im)
    d.line((0, 0, w, h), fill=(150, 150, 150), width=4)
    d.line((0, h, w, 0), fill=(150, 150, 150), width=4)
    d.text((w // 2, h // 2), f"ČEKA: {label}", font=font(60, True), fill=(60, 60, 60), anchor="mm")
    return im


def fit(img, w, h, crop=None, focus=(0.5, 0.5)):
    W, H = img.size
    if crop:
        img = img.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
        W, H = img.size
    s = max(w / W, h / H)
    img = img.resize((int(W * s + .5), int(H * s + .5)), Image.LANCZOS)
    ox = int((img.width - w) * focus[0]); oy = int((img.height - h) * focus[1])
    return img.crop((ox, oy, ox + w, oy + h))


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for wd in text.split():
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = wd
    if cur: lines.append(cur)
    return lines


def balloon(page, center, text, tail=None, kind="speech", size=40, max_w=520):
    """kind: speech | shout | thought | caption. center/tail u pikselima table."""
    d = ImageDraw.Draw(page)
    fnt = font(size, bold=(kind == "shout"))
    lines = wrap(d, text, fnt, max_w)
    lh = int(size * 1.25)
    tw = max(d.textlength(l, font=fnt) for l in lines)
    th = lh * len(lines)
    cx, cy = center
    if kind == "caption":
        pad = 22
        d.rectangle((cx - tw / 2 - pad, cy - th / 2 - pad, cx + tw / 2 + pad, cy + th / 2 + pad),
                    fill="white", outline="black", width=5)
    else:
        rx, ry = tw / 2 * 1.30 + 28, th / 2 * 1.35 + 24
        ell = (cx - rx, cy - ry, cx + rx, cy + ry)
        if kind == "thought":
            d.ellipse((ell[0] - 5, ell[1] - 5, ell[2] + 5, ell[3] + 5), fill="black")
            d.ellipse(ell, fill="white")
            if tail:
                tx, ty = tail
                for i, r in enumerate((16, 11, 7)):
                    t = 0.55 + 0.17 * i
                    px_, py_ = cx + (tx - cx) * t, cy + (ty - cy) * t
                    d.ellipse((px_ - r - 4, py_ - r - 4, px_ + r + 4, py_ + r + 4), fill="black")
                    d.ellipse((px_ - r, py_ - r, px_ + r, py_ + r), fill="white")
        else:
            if tail:
                tx, ty = tail
                a = math.atan2(ty - cy, tx - cx)
                bx, by = cx + rx * 0.7 * math.cos(a), cy + ry * 0.7 * math.sin(a)
                px, py = -math.sin(a) * 30, math.cos(a) * 30
                d.polygon([(bx + px, by + py), (tx, ty), (bx - px, by - py)], fill="black")
                d.ellipse((ell[0] - 5, ell[1] - 5, ell[2] + 5, ell[3] + 5), fill="black")
                d.polygon([(bx + px * .7, by + py * .7), (tx - (tx - bx) * .07, ty - (ty - by) * .07),
                           (bx - px * .7, by - py * .7)], fill="white")
                d.ellipse(ell, fill="white")
            else:
                d.ellipse((ell[0] - 5, ell[1] - 5, ell[2] + 5, ell[3] + 5), fill="black")
                d.ellipse(ell, fill="white")
    y = cy - th / 2
    for l in lines:
        d.text((cx, y + lh / 2), l, font=fnt, fill="black", anchor="mm")
        y += lh


def build_page(spec, out_name):
    """spec = {'rows':[{'h':frakcija,'cells':[{'w':frakcija,'img':'T01-K1','crop':..,'focus':..}]}],
               'balloons':[{'img'|'cell','text','at','tail','kind','size','max_w','n'}], 'number': int}"""
    page = Image.new("RGB", (PAGE_W, PAGE_H), "white")
    inner_w, inner_h = PAGE_W - 2 * MARGIN, PAGE_H - 2 * MARGIN
    rows = spec["rows"]
    total_h = inner_h - GUTTER * (len(rows) - 1)
    d = ImageDraw.Draw(page)
    y = MARGIN
    rects, by_img = {}, {}
    for ri, row in enumerate(rows):
        rh = int(total_h * row["h"])
        cells = row["cells"]
        total_w = inner_w - GUTTER * (len(cells) - 1)
        x = MARGIN
        for ci, cell in enumerate(cells):
            cw = int(total_w * cell["w"])
            p = find_image(cell["img"]) if cell.get("img") else None
            if p:
                im = fit(Image.open(p).convert("RGB"), cw, rh, cell.get("crop"), cell.get("focus", (0.5, 0.5)))
                if spec.get("ink", True):
                    im = ink(im)
            else:
                im = placeholder(cw, rh, cell.get("img") or "?")
            page.paste(im, (x, y))
            d.rectangle((x, y, x + cw, y + rh), outline="black", width=BORDER)
            rects[(ri, ci)] = (x, y, cw, rh)
            by_img.setdefault(cell.get("img"), []).append((ri, ci))
            x += cw + GUTTER
        y += rh + GUTTER
    for b in spec.get("balloons", []):
        key = b["cell"] if "cell" in b else by_img[b["img"]][b.get("n", 0)]
        x, yy, cw, rh = rects[key]
        c = (x + b["at"][0] * cw, yy + b["at"][1] * rh)
        t = (x + b["tail"][0] * cw, yy + b["tail"][1] * rh) if b.get("tail") else None
        balloon(page, c, b["text"], t, b.get("kind", "speech"), b.get("size", 40), b.get("max_w", 520))
    if spec.get("number"):
        d.text((PAGE_W // 2, PAGE_H - MARGIN // 2 - 5), str(spec["number"]), font=font(34, True), fill="black", anchor="mm")
    os.makedirs(OUT, exist_ok=True)
    full = os.path.join(OUT, out_name + ".png")
    page.save(full, dpi=(DPI, DPI))
    page.resize((PAGE_W // 3, PAGE_H // 3), Image.LANCZOS).save(os.path.join(OUT, out_name + "_preview.png"))
    return full
