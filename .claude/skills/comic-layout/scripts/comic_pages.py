"""Automatski raspored kadrova na tabli + pomoćne funkcije za definiciju strana.

U radnom folderu napravi  prelom/pages_def.py :

    import sys; sys.path.insert(0, r"<putanja do skripti>")
    from comic_pages import I, B, CAP, run
    PAGES = {
        "T01": ([I("T01-K1"), I("T01-K2")], [B("T01-K1", "Tekst", (0.3, 0.1), kind=CAP)]),
        ...
    }
    if __name__ == "__main__":
        run(PAGES)            # sve table;  python pages_def.py T06 T09  samo te

Balončić: B(slika, tekst, centar(x,y), rep(x,y), kind="speech|shout|thought|caption", size=40, max_w=520)
Koordinate su RAZLOMCI kadra (0..1). Negativan y izvlači balončić iznad kadra (preko susednog).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import comic_layout as L

W_IN = L.PAGE_W - 2 * L.MARGIN
H_IN = L.PAGE_H - 2 * L.MARGIN
G = L.GUTTER
CAP = "caption"


def ratio_of(item):
    if "ratio" in item:
        return item["ratio"]
    p = L.find_image(item["img"])
    if not p:
        return item.get("ph", 4 / 3)
    w, h = Image.open(p).size
    c = item.get("crop")
    if c:
        return (w * (c[2] - c[0])) / (h * (c[3] - c[1]))
    return w / h


def _compositions(n, maxrow=3):
    if n == 0:
        yield []
        return
    for k in range(1, min(maxrow, n) + 1):
        for rest in _compositions(n - k, maxrow):
            yield [k] + rest


def auto_layout(items):
    """Bira grupisanje kadrova u redove (očuvan redosled) tako da se tabla popuni uz najmanje sečenja."""
    rs = [ratio_of(i) for i in items]
    best = None
    for comp in _compositions(len(items)):
        idx, rows, nat = 0, [], []
        for k in comp:
            grp = list(range(idx, idx + k)); idx += k
            rows.append(grp)
            nat.append((W_IN - G * (k - 1)) / sum(rs[i] for i in grp))
        avail = H_IN - G * (len(rows) - 1)
        f = avail / sum(nat)
        score = abs(math.log(f))
        if best is None or score < best[0]:
            best = (score, rows, nat, f)
    _, rows, nat, f = best
    avail = H_IN - G * (len(rows) - 1)
    out = []
    for grp, hn in zip(rows, nat):
        tot = sum(rs[i] for i in grp)
        cells = []
        for i in grp:
            c = {"w": rs[i] / tot, "img": items[i]["img"]}
            for k in ("crop", "focus"):
                if k in items[i]:
                    c[k] = items[i][k]
            cells.append(c)
        out.append({"h": hn * f / avail, "cells": cells})
    return {"rows": out}


def page(name, items, balloons, **kw):
    spec = auto_layout(items)
    spec["balloons"] = balloons
    spec["number"] = int(name[1:]) if name[0] == "T" and name[1:].isdigit() else None
    spec.update(kw)
    return L.build_page(spec, name)


def I(img, **kw):
    d = {"img": img}; d.update(kw); return d


def B(img, text, at, tail=None, kind="speech", **kw):
    d = {"img": img, "text": text, "at": at, "kind": kind}
    if tail:
        d["tail"] = tail
    d.update(kw)
    return d


def run(PAGES, argv=None):
    names = (argv if argv is not None else sys.argv[1:]) or list(PAGES)
    for k in names:
        items, bal = PAGES[k]
        print(k, page(k, items, bal))


def dpi_report(PAGES):
    """Efektivna rezolucija po tabli (najgori kadar). < 180 dpi = slab izvor (npr. 1K slika u velikom kadru)."""
    rows = []
    for name, (items, _) in PAGES.items():
        spec = auto_layout(items)
        total_h = H_IN - G * (len(spec["rows"]) - 1)
        worst, src = 9999, None
        for row in spec["rows"]:
            rh = int(total_h * row["h"])
            total_w = W_IN - G * (len(row["cells"]) - 1)
            for c in row["cells"]:
                cw = int(total_w * c["w"])
                p = L.find_image(c["img"])
                if not p:
                    worst, src = 0, c["img"]
                    continue
                w, h = Image.open(p).size
                cr = c.get("crop")
                if cr:
                    w, h = w * (cr[2] - cr[0]), h * (cr[3] - cr[1])
                dpi = 300 / max(cw / w, rh / h)
                if dpi < worst:
                    worst, src = dpi, c["img"]
        rows.append((name, int(worst), src))
    return rows
