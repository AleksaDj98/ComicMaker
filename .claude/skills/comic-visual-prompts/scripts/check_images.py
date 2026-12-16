"""Proverava koji kadrovi iz panels.json postoje u kadrovi/ i da li su upotrebljivi.

    python check_images.py panels.json [kadrovi_folder] [--md status.md]

Javlja: NEDOSTAJE, razmera različita od tražene, mala rezolucija (kratka ivica < 1000 px ili duga < 1400 px),
i kadrove koji postoje u folderu, a nisu u panels.json. Radi za sva tri izvora slika (manual/connector/api).
"""
import json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
try:
    from PIL import Image
except ImportError:
    Image = None

RATIO = {"w": 4 / 3, "p": 3 / 4, "x": 16 / 9}


def norm(n):
    n = os.path.splitext(n)[0].lower().replace(" ", "-")
    return re.sub(r"(?<=[tk])0+(?=\d)", "", n)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cfg = json.load(open(args[0], encoding="utf-8-sig"))
    folder = args[1] if len(args) > 1 else "kadrovi"
    files = {norm(f): f for f in os.listdir(folder)} if os.path.isdir(folder) else {}
    done = set(cfg.get("done", []))
    missing, ok, odd, low = [], [], [], []
    wanted = set()
    for p in cfg["panels"]:
        key = norm(p["id"]); wanted.add(key)
        f = files.get(key)
        if not f:
            (ok if p["id"] in done else missing).append(p["id"]); continue
        info = ""
        if Image:
            w, h = Image.open(os.path.join(folder, f)).size
            r = w / h
            if abs(r - RATIO.get(p["ratio"], r)) > 0.15:
                odd.append(f"{p['id']} ({w}x{h}, tražena {p['ratio']})")
            if max(w, h) < 1400 or min(w, h) < 1000:
                low.append(f"{p['id']} ({w}x{h})")
        ok.append(p["id"])
    extra = [f for k, f in files.items() if k not in wanted and not k.startswith("l")]
    lines = [f"# Status kadrova ({len(ok)}/{len(cfg['panels'])} postoji)", ""]
    lines += [f"## NEDOSTAJE ({len(missing)})"] + [f"- {m}" for m in missing] + [""]
    lines += [f"## Druga razmera ({len(odd)})"] + [f"- {m}" for m in odd] + [""]
    lines += [f"## Mala rezolucija ({len(low)}), razmisli o 2K" ] + [f"- {m}" for m in low] + [""]
    lines += [f"## Postoje, a nisu u panels.json ({len(extra)})"] + [f"- {m}" for m in extra]
    out = "\n".join(lines)
    print(out)
    if "--md" in sys.argv:
        path = sys.argv[sys.argv.index("--md") + 1]
        open(path, "w", encoding="utf-8").write(out)


if __name__ == "__main__":
    main()
