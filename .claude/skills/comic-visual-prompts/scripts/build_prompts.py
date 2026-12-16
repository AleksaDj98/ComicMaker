"""Generiše fajl sa samostalnim promptovima (copy-paste) za sve kadrove iz panels.json.

    python build_prompts.py panels.json [izlaz.md]

panels.json:
{
  "title": "Promptovi za sve table",
  "style": "Black and white comic book panel in the style of Hugo Pratt ... PURE black ink ... no text ...",
  "ratios": {"w": "4:3 (landscape)", "p": "3:4 (portrait)", "x": "16:9 (wide)"},
  "characters": {
     "G": {"name": "Gagi", "desc": "late 30s, short dark hair ...; wearing ...",
           "sheet": ["kadrovi/L1- gagi.jpeg"], "photos": ["slike/gagi-1.jpg"]}
  },
  "locations": {"club": "a narrow brick-wall building front ... heavy dark steel door ..."},
  "done": ["T01-K1"],
  "panels": [
     {"id": "T02-K1", "ratio": "w", "chars": ["G"], "scene": "CEX office ... {club}"}
  ]
}
Varijante odeće = zasebni ključevi (npr. G_office, G_night). {ime} u sceni se zamenjuje iz "locations".
"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")


def build(panel, cfg):
    chars = panel.get("chars", [])
    refs, parts, desc, idx = [], [], [], 1
    for key in chars:
        c = cfg["characters"][key]
        for s in c.get("sheet", []):
            if s not in refs:
                refs.append(s)
            parts.append(f"image {idx} = character sheet of {c['name']}"); idx += 1
        for p in c.get("photos", []):
            if p not in refs:
                refs.append(p)
            parts.append(f"image {idx} = reference photo of {c['name']}"); idx += 1
        desc.append(f"{c['name']}: {c['desc']}.")
    ref_sentence = ""
    if refs:
        ref_sentence = ("Reference images attached in this order: " + "; ".join(parts) +
                        ". Keep the faces and hairstyles of the characters exactly as in the character sheets; "
                        "outfits as described below. ")
    scene = panel["scene"].format_map(_Safe(cfg.get("locations", {})))
    prompt = f"{ref_sentence}{cfg['style']} {' '.join(desc)} Scene: {scene}".replace("  ", " ")
    return refs, prompt


class _Safe(dict):
    def __missing__(self, k):
        return "{" + k + "}"


def main():
    cfg = json.load(open(sys.argv[1], encoding="utf-8-sig"))
    out = sys.argv[2] if len(sys.argv) > 2 else "promptovi.md"
    done = set(cfg.get("done", []))
    lines = [f"# {cfg.get('title', 'Promptovi')}\n",
             "Svaki prompt je samostalan (stil, likovi i scena u njemu). Generiši po 1 sliku, sačuvaj pod imenom iz naslova.\n",
             "Razmera i prilozi (reference) su navedeni ispod naslova.\n---\n"]
    n = 0
    for p in cfg["panels"]:
        if p["id"] in done:
            continue
        refs, prompt = build(p, cfg)
        n += 1
        lines += [f"### {p['id']}",
                  f"Razmera: {cfg['ratios'][p['ratio']]}  |  Priloži: " + (", ".join(f"`{r}`" for r in refs) if refs else "ništa"),
                  "```", prompt, "```\n"]
    lines.append(f"\nUkupno slika: {n}\n")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print(n, "promptova ->", out)


if __name__ == "__main__":
    main()
