import math, os, sys, itertools
sys.path.insert(0, os.path.dirname(__file__))
import layout as L
from PIL import Image

W_IN = L.PAGE_W - 2 * L.MARGIN
H_IN = L.PAGE_H - 2 * L.MARGIN
G = L.GUTTER

def ratio_of(item):
    if "ratio" in item: return item["ratio"]
    p = L.find_image(item["img"])
    if not p:
        return item.get("ph", 4 / 3)
    w, h = Image.open(p).size
    c = item.get("crop")
    if c: return (w * (c[2] - c[0])) / (h * (c[3] - c[1]))
    return w / h

def compositions(n, maxrow=3):
    if n == 0: yield []; return
    for k in range(1, min(maxrow, n) + 1):
        for rest in compositions(n - k, maxrow):
            yield [k] + rest

def auto_layout(items):
    rs = [ratio_of(i) for i in items]
    best = None
    for comp in compositions(len(items)):
        idx, rows, nat = 0, [], []
        for k in comp:
            grp = list(range(idx, idx + k)); idx += k
            hnat = (W_IN - G * (k - 1)) / sum(rs[i] for i in grp)
            rows.append(grp); nat.append(hnat)
        avail = H_IN - G * (len(rows) - 1)
        f = avail / sum(nat)
        score = abs(math.log(f))
        if best is None or score < best[0]:
            best = (score, rows, nat, f)
    _, rows, nat, f = best
    avail = H_IN - G * (len(rows) - 1)
    spec_rows = []
    for grp, hn in zip(rows, nat):
        tot = sum(rs[i] for i in grp)
        cells = []
        for i in grp:
            c = {"w": rs[i] / tot, "img": items[i]["img"]}
            for k in ("crop", "focus"):
                if k in items[i]: c[k] = items[i][k]
            cells.append(c)
        spec_rows.append({"h": hn * f / avail, "cells": cells})
    return {"rows": spec_rows}

def page(name, items, balloons, **kw):
    spec = auto_layout(items)
    spec["balloons"] = balloons
    spec["number"] = int(name[1:]) if name[0] == "T" and name[1:].isdigit() else None
    return L.build_page(spec, name, **kw)

def I(img, **kw):
    d = {"img": img}; d.update(kw); return d

def B(img, text, at, tail=None, kind="speech", **kw):
    d = {"img": img, "text": text, "at": at, "kind": kind}
    if tail: d["tail"] = tail
    d.update(kw); return d

CAP = "caption"

PAGES = {}

PAGES["T01"] = ([I("T01-K1"), I("T01-K2"), I("T01-K3")], [
    B("T01-K1", "Петак. 17:40. Дан који ће се памтити.", (0.25, 0.14), kind=CAP, max_w=520),
])
PAGES["T02"] = ([I("T2-K1"), I("T2-K2")], [
    B("T2-K1", "Ако данас прођемо ово, наши корисници ће први пут осетити да их неко стварно разуме.", (0.22, 0.17), (0.40, 0.30), max_w=520),
    B("T2-K2", "Зато овај пут не смемо да погрешимо.", (0.78, 0.15), (0.55, 0.30), max_w=480),
])
PAGES["T03"] = ([I("T3-K1"), I("T03-K3"), I("T3-K2")], [
    B("T3-K1", "И једина ствар коју није дизајнирао... била је апликација за карте.", (0.5, 0.93), kind=CAP, max_w=560),
    B("T3-K2", "Партибрејкерси. Девет увече. Стижем.", (0.5, 0.12), (0.5, 0.40), max_w=520),
])
PAGES["T04"] = ([I("T4-K1"), I("T4-K2"), I("T4-K3")], [
    B("T4-K1", "Ово је најважнија одлука ове године.", (0.27, 0.12), (0.56, 0.26), max_w=480),
    B("T4-K1", "Покажите нам бројке.", (0.84, 0.12), (0.93, 0.38), max_w=360),
    B("T4-K3", "Само да стигнем...", (0.75, 0.14), (0.50, 0.40), kind="thought", max_w=360),
])
PAGES["T05"] = ([I("T05-K1"), I("T5-K2"), I("T05-K3")], [
    B("T05-K1", "И још једно питање...", (0.25, 0.14), (0.45, 0.35), max_w=400),
    B("T5-K2", "Хоћу да знам... хоћу да знам да ли ће се ово завршити.", (0.5, 0.10), (0.5, 0.35), kind="thought", max_w=520),
])
PAGES["T06"] = ([I("T06-K1"), I("T06-K2"), I("T06-K3"), I("T06-K4")], [
    B("T06-K1", "20:10.", (0.5, 0.06), kind=CAP, max_w=360),
    B("T06-K2", "Хајде, хајде, лифте! Сто му громова!", (0.50, -0.14), (0.52, 0.25), max_w=380, size=34),
    B("T06-K4", "Само да стигнем!", (0.72, 0.14), (0.55, 0.40), max_w=380),
])
PAGES["T07"] = ([I("T07-K1"), I("T07-K2"), I("T07-K3")], [
    B("T07-K1", "Батерија: 3%.", (0.25, 0.10), kind=CAP, max_w=300),
    B("T07-K2", "Ко је ово дизајнирао?! Седам корака, три су сувишна.", (0.5, 0.10), (0.5, 0.40), max_w=520),
])
PAGES["T08"] = ([I("T08-K1"), I("T08-K2"), I("T08-K3")], [
    B("T08-K1", "Је л' ово иде до клуба?", (0.22, 0.12), (0.68, 0.45), max_w=380),
    B("T08-K2", "Иде тамо где је реч „иде“ најтачнија.", (0.72, 0.12), (0.45, 0.35), max_w=460),
])
PAGES["T09"] = ([I("T09-K1"), I("T09-K2"), I("T09-K3")], [
    B("T09-K1", "Магла је прогутала пола града.", (0.3, 0.10), kind=CAP, max_w=420),
    B("T09-K2", "Корисничко искуство је... како да вам кажем...", (0.36, 0.20), (0.74, 0.35), max_w=360, size=34),
    B("T09-K3", "Да ли је то заиста битно?", (0.26, 0.13), (0.27, 0.42), max_w=420),
])
PAGES["T10"] = ([I("T10-K01"), I("T10-K2"), I("T10-K3")], [
    B("T10-K01", "Мост је био затворен.", (0.3, 0.10), kind=CAP, max_w=360),
    B("T10-K2", "Мостови су за оне који имају времена.", (0.70, 0.12), (0.30, 0.40), max_w=460),
])
PAGES["T11"] = ([I("T11-K1"), I("T11-K2")], [
    B("T11-K1", "Вама је ово нормално?", (0.30, 0.15), (0.37, 0.66), max_w=380),
    B("T11-K2", "Ништа није нормално. Све је само навика.", (0.70, 0.14), (0.45, 0.40), max_w=460),
])
PAGES["T12"] = ([I("T12-K1"), I("T12-K2"), I("T12-K3")], [
    B("T12-K1", "То ми је посао.", (0.86, 0.14), (0.60, 0.30), max_w=300),
    B("T12-K2", "Ти све хоћеш да поправиш.", (0.30, 0.12), (0.45, 0.40), max_w=400),
])
PAGES["T13"] = ([I("T13-K1"), I("T13-K2"), I("T13-K3")], [
    B("T13-K2", "Батерија: 2%.", (0.75, 0.10), kind=CAP, max_w=300),
])
PAGES["T14"] = ([I("T14-K1"), I("T14-K2")], [
    B("T14-K1", "Даље ћеш сам. Или ће те неко повести.", (0.52, 0.09), (0.35, 0.19), max_w=520),
])
PAGES["T15"] = ([I("T15-K1"), I("T15-K3"), I("T15-K2")], [
    B("T15-K1", "Неки људи су рођени да чекају.", (0.72, 0.30), kind=CAP, max_w=330, size=32),
    B("T15-K2", "Гаги није био један од њих.", (0.28, 0.06), kind=CAP, max_w=420),
])
PAGES["T16"] = ([I("T16-K1"), I("T16-K2")], [
    B("T16-K2", "Хеј, имаш ли мало бензина?", (0.25, 0.09), (0.495, 0.32), max_w=420),
    B("T16-K2", "Само лаптоп.", (0.82, 0.09), (0.85, 0.22), max_w=300),
])
PAGES["T17"] = ([I("T17-K1"), I("T17-K2")], [
    B("T17-K1", "Увек сам имао осећај да ћу негде стићи.", (0.20, 0.115), (0.255, 0.215), max_w=360, size=34),
    B("T17-K2", "Само да не касним.", (0.22, 0.08), (0.45, 0.20), max_w=360),
])
PAGES["T18"] = ([I("T18-K1"), I("T18-K3"), I("T18-K2")], [
    B("T18-K2", "Рођен сам да трчим.", (0.50, 0.075), (0.555, 0.22), max_w=360),
    B("T18-K2", "Ја сам рођен да организујем састанке.", (0.30, 0.90), (0.18, 0.38), max_w=480),
])
PAGES["T19"] = ([I("T19-K1"), I("T19-K2")], [
    B("T19-K1", "Ово је дизајнирао неко ко не вози.", (0.58, 0.10), (0.33, 0.28), max_w=460),
    B("T19-K2", "Ево! Коначно неко разуме!", (0.30, 0.10), (0.28, 0.36), max_w=420),
])
PAGES["T20"] = ([I("T20-K1"), I("T20-K2")], [
    B("T20-K1", "Даље иди пешке. Ја морам даље.", (0.70, 0.12), (0.60, 0.40), max_w=420),
])
PAGES["T21"] = ([I("T21-K1"), I("T21-K2"), I("T21-K3")], [
    B("T21-K1", "Сви су ишли у истом правцу.", (0.5, 0.06), kind=CAP, max_w=400),
])
PAGES["T22"] = ([I("T22-K1"), I("T22-K2")], [
    B("T22-K2", "Сада је остало само оно што се не може напунити.", (0.5, 0.12), kind=CAP, max_w=560),
])
PAGES["T23"] = ([I("T23-K1"), I("T23-K2")], [
    B("T23-K2", "Без карте нема улаза.", (0.28, 0.12), (0.52, 0.45), max_w=360),
    B("T23-K2", "Карта је на телефону... који је угашен.", (0.82, 0.12), (0.80, 0.42), max_w=360),
])
PAGES["T24"] = ([I("T24-K1"), I("T24-K2"), I("T24-K3")], [
    B("T24-K1", "Ово је доказ да сам важан човек.", (0.5, 0.10), (0.66, 0.36), max_w=440),
    B("T24-K3", "Не.", (0.84, 0.14), (0.72, 0.32), kind="shout", size=60, max_w=200),
])
PAGES["T25"] = ([I("T25-K1"), I("T25-K2")], [
    B("T25-K2", "Хоћу да знам...", (0.5, 0.08), (0.5, 0.35), kind="thought", max_w=320),
])
PAGES["T26"] = ([I("T26-K1"), I("T26-K2"), I("T26-K3")], [
    B("T26-K1", "Са бине се виде и они који касне.", (0.25, 0.12), kind=CAP, max_w=420),
    B("T26-K3", "Ти, дечаче, испред врата! Дођи у гомилу!", (0.68, 0.11), (0.34, 0.17), max_w=460),
])
PAGES["T27"] = ([I("T27-K1"), I("T27-K2"), I("T27-K3")], [
    B("T27-K1", "Крени према мени.", (0.5, 0.10), kind="shout", max_w=420),
])
PAGES["T28"] = ([I("T28"), I("T28-K2"), I("T28-K3")], [
    B("T28", "Неки људи стижу на време. Други стижу кад треба.", (0.5, 0.06), kind=CAP, max_w=700),
    B("T28-K3", "Дечаче, знао сам да ћеш стићи.", (0.77, 0.50), (0.53, 0.27), max_w=270, size=30),
])

if __name__ == "__main__":
    only = sys.argv[1:] or list(PAGES)
    for k in only:
        items, bal = PAGES[k]
        print(k, page(k, items, bal))
