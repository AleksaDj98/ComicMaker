"""Priprema za štampu: unutrašnjost (PDF), omot (prednja/zadnja/hrbat), forzak, preflight izveštaj.
Pokretanje:  python make_print.py [širina_hrbata_mm]    (default 8)
"""
import os, sys, textwrap
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont
import layout as L
import pages as P

MM = 300 / 25.4
def mm(v): return int(round(v * MM))

TRIM_W, TRIM_H, BLEED = mm(170), mm(240), mm(3)   # 17 x 24 cm
FULL_W, FULL_H = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED
SAFE = mm(10) + BLEED                                          # 10 mm od ivice sečenja
OUT = os.path.join(L.BASE, "za-stampu")
os.makedirs(OUT, exist_ok=True)
FONTS = r"C:\Windows\Fonts"

def f(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size)
IMPACT, COMICB, COMIC = "impact.ttf", "comicbd.ttf", "comic.ttf"

def cover_fit(path, w, h, focus=(0.5, 0.5)):
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + .5), int(im.height * s + .5)), Image.LANCZOS)
    ox = int((im.width - w) * focus[0]); oy = int((im.height - h) * focus[1])
    return im.crop((ox, oy, ox + w, oy + h))

# ---------- EAN-13 (dekorativan, interni prefiks 200) ----------
L_ = ["0001101","0011001","0010011","0111101","0100011","0110001","0101111","0111011","0110111","0001011"]
G_ = ["0100111","0110011","0011011","0100001","0011101","0111001","0000101","0010001","0001001","0010111"]
R_ = ["".join("1" if c == "0" else "0" for c in x) for x in L_]
PAR = ["LLLLLL","LLGLGG","LLGGLG","LLGGGL","LGLLGG","LGGLLG","LGGGLL","LGLGLG","LGLGGL","LGGLGL"]

def ean13(num12):
    d = [int(c) for c in num12]
    chk = (10 - (sum(d[0::2]) + 3 * sum(d[1::2])) % 10) % 10
    d.append(chk)
    bits = "101"
    for i, dig in enumerate(d[1:7]):
        bits += (L_ if PAR[d[0]][i] == "L" else G_)[dig]
    bits += "01010"
    for dig in d[7:]:
        bits += R_[dig]
    bits += "101"
    return "".join(map(str, d)), bits

def barcode(w, h, num12="200000000001"):
    digits, bits = ean13(num12)
    im = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(im)
    mod = (w - 40) / len(bits)
    x0 = 20
    for i, b in enumerate(bits):
        if b == "1":
            guard = i < 3 or 45 <= i < 50 or i >= 92
            d.rectangle((x0 + i * mod, 18, x0 + (i + 1) * mod, (h - 30) if guard else (h - 48)), fill="black")
    ft = f(COMIC, 26)
    d.text((x0 - 14, h - 22), digits[0], font=ft, fill="black", anchor="lm")
    d.text((x0 + 3 * mod + 21 * mod, h - 22), digits[1:7], font=ft, fill="black", anchor="mm")
    d.text((x0 + 50 * mod + 21 * mod, h - 22), digits[7:], font=ft, fill="black", anchor="mm")
    return im

def centered(d, text, y, font, fill, W=FULL_W, spacing=0):
    d.text((W // 2, y), text, font=font, fill=fill, anchor="mm")

# ---------- korice ----------
def build_front():
    im = cover_fit(os.path.join(L.KADROVI, "COVER FRONT.jpeg"), FULL_W, FULL_H, focus=(0.5, 1.0))
    d = ImageDraw.Draw(im)
    d.text((SAFE, SAFE + 5), "ЦЕКС ЕДИЦИЈА  ·  СВЕСКА 1", font=f(COMICB, 38), fill="black", anchor="lm")
    d.text((FULL_W // 2, SAFE + 160), "РОЂЕН ДА ТРЧИ", font=f(IMPACT, 215), fill="black", anchor="mm")
    d.text((FULL_W // 2, SAFE + 312), "Гаги и последњи воз до концерта", font=f(COMICB, 58), fill="black", anchor="mm")
    return im

def build_back():
    im = cover_fit(os.path.join(L.KADROVI, "COVER BACK.jpeg"), FULL_W, FULL_H, focus=(0.5, 1.0))
    d = ImageDraw.Draw(im)
    y = SAFE - 40
    for line in ["Једна ноћ. Један концерт.", "Милион ствари које иду по злу."]:
        d.text((FULL_W // 2, y + 55), line, font=f(IMPACT, 104), fill="white", anchor="mm")
        y += 130
    blurb = ("Петак увече. Гаги завршава најважнију презентацију године, а карта за концерт "
             "Партибрејкерса чека у најгорој апликацији на свету. До клуба: аутобус кроз маглу, "
             "чамац преко реке, стари шевролеј и сви чудни људи успут.")
    ft = f(COMIC, 46)
    lines, cur = [], ""
    for w in blurb.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=ft) <= FULL_W - 2 * SAFE - 20: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    y += 50
    for ln in lines:
        d.text((FULL_W // 2, y), ln, font=ft, fill="white", anchor="mm"); y += 66
    d.text((FULL_W // 2, y + 40), "Хоће да зна само једно: да ли ће стићи.", font=f(COMICB, 50), fill="white", anchor="mm")
    # kutija: cena + bar-kod
    bw, bh = 560, 330
    bx0, by0 = FULL_W - SAFE - bw, FULL_H - SAFE - bh
    d.rectangle((bx0, by0, bx0 + bw, by0 + bh), fill="white", outline="black", width=4)
    d.text((bx0 + bw // 2, by0 + 38), "ЦЕНА: 890 РСД", font=f(COMICB, 42), fill="black", anchor="mm")
    bc = barcode(bw - 60, bh - 90)
    im.paste(bc, (bx0 + 30, by0 + 70))
    d.rectangle((SAFE, FULL_H - SAFE - 150, SAFE + 520, FULL_H - SAFE), fill="white", outline="black", width=4)
    d.text((SAFE + 260, FULL_H - SAFE - 108), "ЦЕКС ЕДИЦИЈА", font=f(IMPACT, 54), fill="black", anchor="mm")
    d.text((SAFE + 260, FULL_H - SAFE - 52), "Свеска 1 · Београд 2026", font=f(COMIC, 32), fill="black", anchor="mm")
    return im

def build_wrap(front, back, spine_mm):
    sp = mm(spine_mm)
    W = (FULL_W - BLEED) * 2 + sp
    wrap = Image.new("RGB", (W, FULL_H), "black")
    wrap.paste(back.crop((0, 0, FULL_W - BLEED, FULL_H)), (0, 0))
    wrap.paste(front.crop((BLEED, 0, FULL_W, FULL_H)), (FULL_W - BLEED + sp, 0))
    d = ImageDraw.Draw(wrap)
    x0 = FULL_W - BLEED
    d.rectangle((x0, 0, x0 + sp, FULL_H), fill="black")
    if spine_mm >= 5:
        t = Image.new("RGBA", (FULL_H, sp), (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        size = max(30, int(sp * 0.55))
        td.text((FULL_H // 2, sp // 2), "РОЂЕН ДА ТРЧИ", font=f(IMPACT, size), fill="white", anchor="mm")
        td.text((SAFE + 120, sp // 2), "ЦЕКС", font=f(COMICB, max(24, size // 2)), fill="white", anchor="lm")
        t = t.rotate(-90, expand=True)
        wrap.paste(t, (x0, 0), t)
    return wrap

def to_pdf(imgs, path, res=300, q=95):
    imgs = [i.convert("L") for i in imgs]
    imgs[0].save(path, save_all=True, append_images=imgs[1:], resolution=res, quality=q)

def interior():
    pages = []
    for i in range(1, 29):
        im = Image.open(os.path.join(L.OUT, f"T{i:02d}.png")).convert("RGB")
        full = Image.new("RGB", (FULL_W, FULL_H), "white")
        full.paste(im, ((FULL_W - im.width) // 2, (FULL_H - im.height) // 2))
        pages.append(full)
    return pages

def dpi_report():
    rows = []
    for name, (items, _) in P.PAGES.items():
        spec = P.auto_layout(items)
        total_h = P.H_IN - P.G * (len(spec["rows"]) - 1)
        worst = 9999
        for row in spec["rows"]:
            rh = int(total_h * row["h"])
            total_w = P.W_IN - P.G * (len(row["cells"]) - 1)
            for c in row["cells"]:
                cw = int(total_w * c["w"])
                p = L.find_image(c["img"])
                if not p: worst = 0; continue
                w, h = Image.open(p).size
                cr = c.get("crop")
                if cr: w, h = w * (cr[2] - cr[0]), h * (cr[3] - cr[1])
                s = max(cw / w, rh / h)
                worst = min(worst, 300 / s)
        rows.append((name, int(worst)))
    return rows

if __name__ == "__main__":
    spine = float(sys.argv[1]) if len(sys.argv) > 1 else 8
    front, back = build_front(), build_back()
    front.save(os.path.join(OUT, "omot_prednja.png"), dpi=(300, 300))
    back.save(os.path.join(OUT, "omot_zadnja.png"), dpi=(300, 300))
    wrap = build_wrap(front, back, spine)
    wrap.save(os.path.join(OUT, f"omot_ravan_hrbat{spine:g}mm.png"), dpi=(300, 300))
    wrap.resize((wrap.width // 4, wrap.height // 4), Image.LANCZOS).save(os.path.join(OUT, "omot_ravan_pregled.png"))
    forz = cover_fit(os.path.join(L.KADROVI, "INNER-COVER.jpeg"), FULL_W, FULL_H)
    forz.save(os.path.join(OUT, "forzak.png"), dpi=(300, 300))
    pgs = interior()
    to_pdf(pgs, os.path.join(OUT, "unutrasnjost_28str.pdf"))
    for n, v in dpi_report():
        pass
    rep = dpi_report()
    with open(os.path.join(OUT, "dpi_izvestaj.txt"), "w", encoding="utf-8") as fh:
        for n, v in rep:
            fh.write(f"{n}\t{v} dpi\n")
    low = [(n, v) for n, v in rep if v < 180]
    print("pages:", len(pgs), "page px:", FULL_W, FULL_H)
    print("low dpi pages (<180):", low)
    print("min dpi:", min(v for _, v in rep))
