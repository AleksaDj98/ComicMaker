"""Priprema za štampu: dva PDF-a (OMOT i UNUTRASNJOST) + dpi izveštaj.

Pokretanje (iz radnog foldera, ili COMIC_BASE=...):
    python make_print.py [širina_hrbata_mm]          # default iz book.json (spine_mm)

Ulaz:  BASE/book.json  (primer: ../book.example.json),  BASE/prelom/T01.png ... Tnn.png (gotove table),
       BASE/kadrovi/<front|back|inner> slike korica.
Izlaz: BASE/<out>/<name>_OMOT.pdf  (str.1 = omot ravan: zadnja+hrbat+prednja, str.2 = forzak)
       BASE/<out>/<name>_UNUTRASNJOST_<n>str.pdf   (n strana, 17x24 cm + 3 mm bleed, 300 dpi, grayscale)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "comic-layout", "scripts"))
from PIL import Image, ImageDraw, ImageFont
import comic_layout as L

Image.MAX_IMAGE_PIXELS = None
BASE = L.BASE
cfg = json.load(open(os.path.join(BASE, "book.json"), encoding="utf-8-sig"))

MM = 300 / 25.4
def mm(v): return int(round(v * MM))

TRIM_W, TRIM_H, BLEED = mm(170), mm(240), mm(3)         # 17 x 24 cm
FULL_W, FULL_H = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED
SAFE = mm(10) + BLEED
OUT = os.path.join(BASE, cfg.get("out", "FINALNO"))
os.makedirs(OUT, exist_ok=True)
FD = L.FONTS_DIR
def f(name, size): return ImageFont.truetype(os.path.join(FD, name), size)
IMPACT, COMICB, COMIC = "impact.ttf", "comicbd.ttf", "comic.ttf"


def cover_fit(path, w, h, focus=(0.5, 1.0)):
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + .5), int(im.height * s + .5)), Image.LANCZOS)
    ox = int((im.width - w) * focus[0]); oy = int((im.height - h) * focus[1])
    return im.crop((ox, oy, ox + w, oy + h))


# ---- dekorativan EAN-13 (prefiks 200 = interna upotreba, NIJE pravi ISBN) ----
L_ = ["0001101","0011001","0010011","0111101","0100011","0110001","0101111","0111011","0110111","0001011"]
G_ = ["0100111","0110011","0011011","0100001","0011101","0111001","0000101","0010001","0001001","0010111"]
R_ = ["".join("1" if c == "0" else "0" for c in x) for x in L_]
PAR = ["LLLLLL","LLGLGG","LLGGLG","LLGGGL","LGLLGG","LGGLLG","LGGGLL","LGLGLG","LGLGGL","LGGLGL"]

def ean13(num12):
    d = [int(c) for c in num12]
    d.append((10 - (sum(d[0::2]) + 3 * sum(d[1::2])) % 10) % 10)
    bits = "101"
    for i, dig in enumerate(d[1:7]):
        bits += (L_ if PAR[d[0]][i] == "L" else G_)[dig]
    bits += "01010" + "".join(R_[x] for x in d[7:]) + "101"
    return "".join(map(str, d)), bits

def barcode(w, h, num12):
    digits, bits = ean13(num12)
    im = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(im)
    mod, x0 = (w - 40) / len(bits), 20
    for i, b in enumerate(bits):
        if b == "1":
            guard = i < 3 or 45 <= i < 50 or i >= 92
            d.rectangle((x0 + i * mod, 18, x0 + (i + 1) * mod, (h - 30) if guard else (h - 48)), fill="black")
    ft = f(COMIC, 26)
    d.text((x0 - 14, h - 22), digits[0], font=ft, fill="black", anchor="lm")
    d.text((x0 + 24 * mod, h - 22), digits[1:7], font=ft, fill="black", anchor="mm")
    d.text((x0 + 71 * mod, h - 22), digits[7:], font=ft, fill="black", anchor="mm")
    return im


def fit_text(d, text, fontname, max_w, start):
    size = start
    while size > 30 and d.textlength(text, font=f(fontname, size)) > max_w:
        size -= 4
    return f(fontname, size)


def build_front():
    im = cover_fit(os.path.join(BASE, cfg["files"]["front"]), FULL_W, FULL_H)
    d = ImageDraw.Draw(im)
    d.text((SAFE, SAFE + 5), cfg["series"], font=f(COMICB, 38), fill="black", anchor="lm")
    d.text((FULL_W // 2, SAFE + 160), cfg["title"], font=fit_text(d, cfg["title"], IMPACT, FULL_W - 2 * SAFE, 215), fill="black", anchor="mm")
    d.text((FULL_W // 2, SAFE + 312), cfg["subtitle"], font=fit_text(d, cfg["subtitle"], COMICB, FULL_W - 2 * SAFE, 58), fill="black", anchor="mm")
    return im


def build_back():
    im = cover_fit(os.path.join(BASE, cfg["files"]["back"]), FULL_W, FULL_H)
    d = ImageDraw.Draw(im)
    y = SAFE - 40
    for line in cfg["tagline"]:
        d.text((FULL_W // 2, y + 55), line, font=fit_text(d, line, IMPACT, FULL_W - 2 * SAFE, 104), fill="white", anchor="mm")
        y += 130
    ft = f(COMIC, 46)
    lines, cur = [], ""
    for w in cfg["blurb"].split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=ft) <= FULL_W - 2 * SAFE - 20: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    y += 50
    for ln in lines:
        d.text((FULL_W // 2, y), ln, font=ft, fill="white", anchor="mm"); y += 66
    d.text((FULL_W // 2, y + 40), cfg["last_line"], font=f(COMICB, 50), fill="white", anchor="mm")
    bw, bh = 560, 330
    bx0, by0 = FULL_W - SAFE - bw, FULL_H - SAFE - bh
    d.rectangle((bx0, by0, bx0 + bw, by0 + bh), fill="white", outline="black", width=4)
    d.text((bx0 + bw // 2, by0 + 38), cfg["price"], font=f(COMICB, 42), fill="black", anchor="mm")
    im.paste(barcode(bw - 60, bh - 90, cfg.get("barcode", "200000000001")), (bx0 + 30, by0 + 70))
    d.rectangle((SAFE, FULL_H - SAFE - 150, SAFE + 520, FULL_H - SAFE), fill="white", outline="black", width=4)
    d.text((SAFE + 260, FULL_H - SAFE - 108), cfg["publisher"], font=f(IMPACT, 54), fill="black", anchor="mm")
    d.text((SAFE + 260, FULL_H - SAFE - 52), cfg["imprint"], font=f(COMIC, 32), fill="black", anchor="mm")
    return im


def build_wrap(front, back, spine_mm):
    sp = mm(spine_mm)
    W = (FULL_W - BLEED) * 2 + sp
    wrap = Image.new("RGB", (W, FULL_H), "black")
    wrap.paste(back.crop((0, 0, FULL_W - BLEED, FULL_H)), (0, 0))
    wrap.paste(front.crop((BLEED, 0, FULL_W, FULL_H)), (FULL_W - BLEED + sp, 0))
    if spine_mm >= 5:
        x0 = FULL_W - BLEED
        t = Image.new("RGBA", (FULL_H, sp), (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        size = max(30, int(sp * 0.55))
        td.text((FULL_H // 2, sp // 2), cfg["title"], font=f(IMPACT, size), fill="white", anchor="mm")
        td.text((SAFE + 120, sp // 2), cfg.get("spine_label", ""), font=f(COMICB, max(24, size // 2)), fill="white", anchor="lm")
        t = t.rotate(-90, expand=True)
        wrap.paste(t, (x0, 0), t)
    return wrap


def interior_pages(n):
    pages = []
    for i in range(1, n + 1):
        im = Image.open(os.path.join(L.OUT, f"T{i:02d}.png")).convert("RGB")
        full = Image.new("RGB", (FULL_W, FULL_H), "white")
        full.paste(im, ((FULL_W - im.width) // 2, (FULL_H - im.height) // 2))
        pages.append(full.convert("L"))
    return pages


if __name__ == "__main__":
    spine = float(sys.argv[1]) if len(sys.argv) > 1 else float(cfg.get("spine_mm", 8))
    n = int(cfg.get("pages", 28))
    name = cfg.get("name", "strip")
    assert n % 4 == 0, f"Broj strana unutrašnjosti ({n}) mora biti deljiv sa 4"
    front, back = build_front(), build_back()
    wrap = build_wrap(front, back, spine).convert("L")
    forz = cover_fit(os.path.join(BASE, cfg["files"]["inner"]), FULL_W, FULL_H, focus=(0.5, 0.5)).convert("L")
    wrap.save(os.path.join(OUT, f"{name}_OMOT.pdf"), save_all=True, append_images=[forz], resolution=300, quality=95)
    pgs = interior_pages(n)
    pgs[0].save(os.path.join(OUT, f"{name}_UNUTRASNJOST_{n}str.pdf"), save_all=True, append_images=pgs[1:], resolution=300, quality=95)
    print(f"omot: {wrap.width/MM:.1f} x {wrap.height/MM:.1f} mm (hrbat {spine:g} mm) | unutrasnjost: {n} str, {FULL_W}x{FULL_H}px")
    print("izlaz:", OUT)
