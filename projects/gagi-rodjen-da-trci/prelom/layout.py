"""Alat za prelom stripa: slaže kadrove u table 17x24 cm @300dpi, dodaje okvire i balončiće (ćirilica)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.stdout.reconfigure(encoding="utf-8")

DPI = 300
PAGE_W, PAGE_H = 2008, 2835          # 17 x 24 cm @ 300 dpi
BLEED = 35                            # 3 mm
MARGIN = 118                          # 10 mm od ivice sečenja (bezbedna zona)
GUTTER = 45
BORDER = 7

BASE = r"D:\New folder\strip"
KADROVI = os.path.join(BASE, "kadrovi")
OUT = os.path.join(BASE, "prelom")

FONT_REG = r"C:\Windows\Fonts\comic.ttf"
FONT_BOLD = r"C:\Windows\Fonts\comicbd.ttf"

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

def ink(img):
    """Ujednači kadar u čist tuš: sive svede ka beloj/crnoj, zadržava liniju."""
    g = ImageOps.grayscale(img)
    g = ImageOps.autocontrast(g, cutoff=1)
    lut = []
    for v in range(256):
        if v < 70: o = 0
        elif v > 185: o = 255
        else: o = int((v - 70) / (185 - 70) * 255)
        lut.append(o)
    return g.point(lut).convert("RGB")

def _norm(n):
    n = os.path.splitext(n)[0].lower()
    import re
    return re.sub(r"(?<=[tk])0+(?=\d)", "", n)

def find_image(name):
    key = _norm(name)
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
    """crop = (x0,y0,x1,y1) u razlomcima; zatim 'cover' na w×h."""
    W, H = img.size
    if crop:
        img = img.crop((int(crop[0]*W), int(crop[1]*H), int(crop[2]*W), int(crop[3]*H)))
        W, H = img.size
    s = max(w / W, h / H)
    nw, nh = int(W * s + 0.5), int(H * s + 0.5)
    img = img.resize((nw, nh), Image.LANCZOS)
    ox = int((nw - w) * focus[0]); oy = int((nh - h) * focus[1])
    return img.crop((ox, oy, ox + w, oy + h))

def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=fnt) <= max_w: cur = t
        else:
            if cur: lines.append(cur)
            cur = wd
    if cur: lines.append(cur)
    return lines

def balloon(page, rect, text, tail=None, kind="speech", size=40, max_w=520):
    """rect: (cx, cy) u pikselima table = centar balončića. tail: (tx, ty) ciljna tačka."""
    d = ImageDraw.Draw(page)
    fnt = font(size, bold=(kind == "shout"))
    lines = wrap(d, text, fnt, max_w)
    lh = int(size * 1.25)
    tw = max(d.textlength(l, font=fnt) for l in lines)
    th = lh * len(lines)
    cx, cy = rect
    if kind == "thought":
        rx, ry = tw/2 * 1.30 + 28, th/2 * 1.35 + 24
        d.ellipse((cx - rx - 5, cy - ry - 5, cx + rx + 5, cy + ry + 5), fill="black")
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill="white")
        if tail:
            tx, ty = tail
            for i, r in enumerate((16, 11, 7)):
                k = (i + 1) / 4
                px_, py_ = cx + (tx - cx) * (0.55 + 0.17 * i), cy + (ty - cy) * (0.55 + 0.17 * i)
                d.ellipse((px_ - r - 4, py_ - r - 4, px_ + r + 4, py_ + r + 4), fill="black")
                d.ellipse((px_ - r, py_ - r, px_ + r, py_ + r), fill="white")
    elif kind == "caption":
        pad = 22
        box = (cx - tw/2 - pad, cy - th/2 - pad, cx + tw/2 + pad, cy + th/2 + pad)
        d.rectangle(box, fill="white", outline="black", width=5)
    else:
        rx, ry = tw/2 * 1.30 + 28, th/2 * 1.35 + 24
        ell = (cx - rx, cy - ry, cx + rx, cy + ry)
        if tail:
            tx, ty = tail
            ang_x = cx + (tx - cx) * 0.0
            # osnova repa na rubu elipse, smer prema cilju
            import math
            a = math.atan2(ty - cy, tx - cx)
            bx, by = cx + rx * 0.7 * math.cos(a), cy + ry * 0.7 * math.sin(a)
            px, py = -math.sin(a) * 30, math.cos(a) * 30
            poly = [(bx + px, by + py), (tx, ty), (bx - px, by - py)]
            d.polygon(poly, fill="black")
            d.ellipse((ell[0]-5, ell[1]-5, ell[2]+5, ell[3]+5), fill="black")
            # unutrašnji beli rep
            shrink = 0.86
            poly2 = [(bx + px*0.7, by + py*0.7), (tx - (tx-bx)*0.07, ty - (ty-by)*0.07), (bx - px*0.7, by - py*0.7)]
            d.polygon(poly2, fill="white")
            d.ellipse(ell, fill="white")
        else:
            d.ellipse((ell[0]-5, ell[1]-5, ell[2]+5, ell[3]+5), fill="black")
            d.ellipse(ell, fill="white")
    y = cy - th/2
    for l in lines:
        d.text((cx, y + lh/2), l, font=fnt, fill="black", anchor="mm")
        y += lh

def build_page(spec, out_name, show_guides=False):
    """spec: {'rows': [{'h': frakcija, 'cells':[{'w':frakcija,'img':'T02-K1','crop':(..),'focus':(..)}]}], 'balloons': [...]}"""
    page = Image.new("RGB", (PAGE_W, PAGE_H), "white")
    x0, y0 = BLEED + MARGIN - BLEED, BLEED + MARGIN - BLEED
    x0 = MARGIN; y0 = MARGIN
    inner_w = PAGE_W - 2 * MARGIN
    inner_h = PAGE_H - 2 * MARGIN
    rows = spec["rows"]
    total_h = inner_h - GUTTER * (len(rows) - 1)
    d = ImageDraw.Draw(page)
    y = y0
    cell_rects = {}
    by_img = {}
    for ri, row in enumerate(rows):
        rh = int(total_h * row["h"])
        cells = row["cells"]
        total_w = inner_w - GUTTER * (len(cells) - 1)
        x = x0
        for ci, cell in enumerate(cells):
            cw = int(total_w * cell["w"])
            p = find_image(cell["img"]) if cell.get("img") else None
            if p:
                im = Image.open(p).convert("RGB")
                im = fit(im, cw, rh, cell.get("crop"), cell.get("focus", (0.5, 0.5)))
                if spec.get("ink", True): im = ink(im)
            else:
                im = placeholder(cw, rh, cell.get("img") or "?")
            page.paste(im, (x, y))
            d.rectangle((x, y, x + cw, y + rh), outline="black", width=BORDER)
            cell_rects[(ri, ci)] = (x, y, cw, rh)
            by_img.setdefault(cell.get('img'), []).append((ri, ci))
            x += cw + GUTTER
        y += rh + GUTTER
    for b in spec.get("balloons", []):
        cellkey = b["cell"] if "cell" in b else by_img[b["img"]][b.get("n", 0)]
        x, yy, cw, rh = cell_rects[cellkey]
        c = (x + b["at"][0] * cw, yy + b["at"][1] * rh)
        t = (x + b["tail"][0] * cw, yy + b["tail"][1] * rh) if b.get("tail") else None
        balloon(page, c, b["text"], t, b.get("kind", "speech"), b.get("size", 40), b.get("max_w", 520))
    if spec.get("number"):
        ImageDraw.Draw(page).text((PAGE_W // 2, PAGE_H - MARGIN // 2 - 5), str(spec["number"]), font=font(34, True), fill="black", anchor="mm")
    if show_guides:
        d.rectangle((BLEED, BLEED, PAGE_W - BLEED, PAGE_H - BLEED), outline=(255, 0, 0), width=3)
    os.makedirs(OUT, exist_ok=True)
    full = os.path.join(OUT, out_name + ".png")
    page.save(full, dpi=(DPI, DPI))
    prev = page.resize((PAGE_W // 3, PAGE_H // 3), Image.LANCZOS)
    prev.save(os.path.join(OUT, out_name + "_preview.png"))
    return full

if __name__ == "__main__":
    spec = {
        "rows": [
            {"h": 0.40, "cells": [{"w": 1.0, "img": "T2-K1"}]},
            {"h": 0.28, "cells": [
                {"w": 0.52, "img": "T2-K1", "crop": (0.0, 0.0, 0.55, 1.0), "focus": (0.3, 0.3)},
                {"w": 0.48, "img": "T2-K1", "crop": (0.52, 0.2, 1.0, 1.0), "focus": (0.5, 0.5)},
            ]},
            {"h": 0.32, "cells": [{"w": 1.0, "img": "T2-K2", "focus": (0.5, 0.12)}]},
        ],
        "balloons": [
            {"cell": (0, 0), "at": (0.20, 0.10), "text": "Ако данас прођемо ово,", "tail": (0.37, 0.35), "max_w": 420},
            {"cell": (1, 1), "at": (0.5, 0.25), "text": "Само полако, све је под контролом.", "tail": (0.5, 0.6), "max_w": 420},
            {"cell": (2, 0), "at": (0.74, 0.20), "text": "наши корисници ће први пут осетити да их неко стварно разуме.", "tail": (0.52, 0.40), "max_w": 560},
            {"cell": (0, 0), "at": (0.82, 0.08), "text": "Петак, 17:40. Дан који ће се памтити.", "kind": "caption", "max_w": 420},
        ],
    }
    print(build_page(spec, "T02_test"))
