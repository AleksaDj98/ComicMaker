---
name: comic-layout
description: Assemble generated comic panel images into finished comic pages (17x24 cm, 300 dpi) with frames, gutters, page numbers and Serbian Cyrillic speech balloons, captions, thought bubbles and shouts; review pages, fix balloon tails/positions, check resolution. Use after panel images exist in kadrovi/, when the user reports a balloon pointing at the wrong character or covering a face, wants a line of dialogue added, or asks to rebuild a page.
---

# Prelom: kadrovi → table

## Skripte (u `scripts/`)
- `comic_layout.py`: render table (okviri 7 px, žleb 45 px, margina 10 mm, brojevi strana), balončići (`speech`, `shout`, `thought`, `caption`), „ink" filter (sive → čist tuš), pronalaženje slike po imenu (`T05-K01` = `T5-K1`), placeholder „ČEKA: ime" za kadrove koji još ne postoje, `font_has_serbian()`.
- `comic_pages.py`: **automatski raspored** (bira grupisanje kadrova u redove prema odnosu stranica i popunjava tablu uz najmanje sečenja), `I()` (slika, opciono `crop`, `focus`), `B()` (balončić), `run()`, `dpi_report()`.

## Podešavanje projekta
U `prelom/pages_def.py`:
```python
import os, sys
def _scripts():                      # nalazi .claude/skills/comic-layout/scripts penjući se uz foldere
    p = os.path.abspath(os.path.dirname(__file__))
    for _ in range(8):
        c = os.path.join(p, ".claude", "skills", "comic-layout", "scripts")
        if os.path.isdir(c): return c
        p = os.path.dirname(p)
    return os.path.expanduser("~/.claude/skills/comic-layout/scripts")
sys.path.insert(0, _scripts())
# (isti blok je u examples_pages_def_gagi.py; radi i kad su skill-ovi u repou ili u ~/.claude)
from comic_pages import I, B, CAP, run
PAGES = {
  "T02": ([I("T2-K1"), I("T2-K2")],
          [B("T2-K1", "Ако данас прођемо ово...", (0.22, 0.17), (0.40, 0.30), max_w=520),
           B("T2-K2", "Зато овај пут не смемо да погрешимо.", (0.78, 0.15), (0.55, 0.30))]),
  "T01": ([I("T01-K1"), I("T01-K2")], [B("T01-K1", "Петак. 17:40.", (0.25, 0.14), kind=CAP)]),
}
if __name__ == "__main__": run(PAGES)
```
Pokretanje: `COMIC_BASE=<projekat> python prelom/pages_def.py [T06 T09]`. Zahteva `pip install pillow`. U PowerShell-u: `$env:COMIC_BASE="D:\..."`; za ćirilicu u izlazu `$env:PYTHONIOENCODING="utf-8"`.

## Pravila balončića (naučeno iz ispravki)
- Koordinate su **razlomci kadra** (0..1): `B(slika, tekst, centar(x,y), rep(x,y), kind, size, max_w)`. Negativan y izvlači balončić iznad kadra preko susedne slike (dobro kad bi pokrio lice u malom kadru).
- **Rep pokazuje na glavu govornika** (tik uz lice/kosu/kapu), ne na ruke, prozor, hauba ni telo. Pre postavljanja pogledaj sliku (Read) i izmeri gde je glava (x,y kao razlomak kadra).
- **Nikad ne pokrivaj lice ni glavnog lika.** Ako je kadar mali: smanji `size` (30–34) i `max_w`, pomeri u prazan (tamni) deo, ili podeli rečenicu u dva kaiša/balončića.
- **Redosled čitanja**: levo→desno, gore→dole; replike u redosledu razgovora. Kod dva govornika govornik koji prvi govori ide gore/levo.
- Kaiš (`CAP`) za pripovedača i vreme („20:10."); ne stavljaj ga preko lika u malom kadru (premesti u praznu vodu/nebo ili skrati tekst).
- Dugi rep preko tela izgleda loše; radije premesti balončić.
- Tekst iz scenarija je izvor istine; uzrečice doslovno.

## Font (kritično za srpski)
Mora imati **ђ ћ љ њ џ**. Proveri `font_has_serbian(path)`. Comic Sans MS (`comic.ttf`, `comicbd.ttf`) PROLAZI; **Comic Neue NE prolazi** (prazni kvadrati). Impact i Arial Black prolaze (naslovi). Ako korisnik pošalje drugi font, prvo testiraj.

## Pregled i ispravke (obavezan postupak)
1. Posle `run()` napravi **kontaktni list** (npr. 3–7 `*_preview.png` jedan pored drugog) i pogledaj ga (Read). Proveri za svaku tablu: rep ka govorniku, pokrivena lica, čitljivost, redosled.
2. Ispravke radi po jednoj tabli (sed/Edit na `pages_def.py`), ponovo sklopi samo tu tablu i pogledaj crop (Image.crop → resize → Read).
3. Obriši privremene slike posle provere (ne ostavljaj `_t16.png` i sl.).
4. Tek na kraju (ili na zahtev) ponovo izvezi PDF (comic-print). Prekinuto generisanje velikog PDF-a ostavlja polovičan fajl: proveri veličinu i ponovi.

## Rezolucija
`dpi_report(PAGES)` daje najgori kadar po tabli. Ispod ~180 dpi = slab izvor (1K slika u kadru široko 15 cm). Prijavi korisniku koje slike (ime kadra) vredi regenerisati u 2K. Isecanje (crop) koristi samo od ≥50% slike (manji crop postaje mutan).

## Gustina tabli
Cilj 4–6 vidljivih kadrova po tabli. Raspored automatski mešа velike/male kadrove; dodatne detalje (poster, radio, cipele, oči u retrovizoru) generiši kao posebne slike (vidi comic-visual-prompts), a ne kao jako isečene delove.
