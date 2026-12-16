---
name: comic-visual-prompts
description: Turn a comic scenario into copy-paste image-generation prompts (one self-contained prompt per panel) plus character-sheet prompts, test panels, extra panels, a cover brief and a credit/budget estimate. Use after the scenario is approved, when the user must generate images in another tool (ElevenLabs, ChatGPT, Gemini, Midjourney, Creative Claw), or when prompts must be adjusted for consistency (outfit, clock times, locations, crowd counts, gray wash).
---

# Promptovi za vizuale

## Princip
Korisnik generiše slike u svom alatu, a ti mu daješ **gotove, samostalne prompte**: ništa ne sme da se menja ni sklapa. Jedan prompt = jedna slika = jedan kadar (`T08-K2`). Tekst, balončići i okviri se NE crtaju u slici; to radi comic-layout.

## Alat: `scripts/build_prompts.py`
`python build_prompts.py panels.json promptovi.md` generiše markdown iz JSON-a (primer: `panels.example.json`). Svaki prompt sadrži: rečenicu o referencama (redosled priloga), STIL blok, opis likova, scenu. Ispod naslova piše razmera i koje fajlove priložiti. Varijante odeće = zasebni ključevi likova (`G_office`, `G_night`). `{ime}` u sceni se zamenjuje iz `locations` (isti opis mesta u svim kadrovima).

## STIL blok (primer, Prat / crno-beli tuš)
> Black and white comic book panel in the style of Hugo Pratt (Corto Maltese): hand-inked, bold black ink, large solid black areas, minimal line work in backgrounds, dry-brush texture. PURE black ink on white only: no gray wash, no gray gradients, no color, no text, no lettering, no speech bubbles, no captions, no panel frame, no paper border.

Zašto baš tako: prva generacija je davala sivu lavuru, rame i papir; „PURE black ink … no gray wash … no panel frame" to uklanja. Lavirani kadrovi (akvarelski) se ne uklapaju u knjigu i u štampi se slivaju; comic-layout ih još pretvara u čist tuš filterom.

## Izvor slika (proveri PRE pisanja promptova)
Pročitaj `comic.config.json` (`image_source`); ako ga nema, pitaj korisnika i napravi ga (pravila u skillu `comic-pipeline`, odeljak „Slike: izvor").
- **manual**: isporuči prompt fajlove kako je dole opisano; posle svake isporuke korisnika pokreni `scripts/check_images.py panels.json` (šta fali / razmera / rezolucija).
- **connector**: nađi alat koji stvarno generiše slike (ToolSearch „generate image"); pročitaj cenu/`estimate_only`, traži odobrenje troška, generiši 1 sliku po promptu, preuzmi je u `kadrovi/<id>.<ext>`, ne ponavljaj automatski. Reference (character sheet, foto) priloži alatom ako ga podržava; ako ne, koristi opis bez imena.
- **api**: `python scripts/generate_images.py panels.json --dry-run` (plan i broj poziva bez troška), pa uz odobrenje `--yes` (često sa `--only`/`--limit` radi grupa). Skripta je šablon: proveri model i veličine u dokumentaciji provajdera; ključ samo iz env varijable.
U sva tri režima prvo test (likovi + 3–7 kadrova).

## Redosled rada
1. **Likovi** (character sheet, 3:4, bela pozadina): junak (sa fotografijama), idol/pevač, sporedni likovi. Sačuvaj kao `kadrovi/L1-gagi.jpeg` itd. Svaki sledeći prompt prilaže ove sheet-ove kao referencu (lice ostaje isto).
2. **Probni kadrovi** (3–7 slika: 1 establishing, 1–2 sa junakom, 1 sa sporednim likom, 1 finale). Pregledaj ih (Read), proceni: sličnost lica, čist tuš, čitljivost. Izaberi referentni kadar stila i dodaj ga uz buduće prompte.
3. **Svi kadrovi**: ~2–4 slike po tabli (ostalo isecanjem), velike kadrove traži u 2K. Slabije 1K slike u velikom kadru daju ~150 dpi (vidi dpi izveštaj u comic-layout).
4. **Dodatni kadrovi** (opciono, 6–10): detalji (poster, sat, radio, cipele u trku, oči u retrovizoru, pogled na skyline) za table sa samo dva kadra.
5. **Korice**: tri slike (prednja, zadnja, forzak), 3:4, BEZ teksta; naslov/cena/bar-kod dodaje comic-print. Prednja ostavi ~20% praznog prostora gore za naslov; zadnja veliku crnu površinu gore za blurb.

## Pravila konzistentnosti (naučeno)
- **Odeća:** fiksiraj garderobu po situaciji (npr. kancelarija = lanena košulja zavrnutih rukava; noć = ista košulja + teksas jakna sa dva džepa + torba + fascikla). Ako postojeći kadrovi već prikazuju drugačije, uskladi OPIS sa slikama, a ne obrnuto (jeftinije od ponovnog generisanja).
- **Isto mesto = isti opis:** napravi blok `locations` (npr. ulaz u klub: uska zgrada od cigle, pet betonskih stepenica, teška čelična vrata sa okruglim prozorčićem, neon tabla bez teksta) i koristi ga u svim kadrovima; isti lik (npr. ćelavi izbacivač u crnoj jakni) opiši isto svuda.
- **Brojevi:** ako je u jednom kadru „tri direktora", u sledećem „ista tri direktora".
- **Vreme na satu:** napiši rečima i položajem kazaljki („okrugli analogni sat koji pokazuje tačno 6:30: kratka kazaljka na pola između 6 i 7, duga pokazuje pravo dole"); izradi vremensku liniju večeri. Generatori često pogreše kazaljke; ispravi u prelomu ako treba.
- **Znaci i natpisi:** „no readable text" (neon, poster, ekran aplikacije); tekst se ne generiše.
- **Stvarne osobe:** ako alat odbije (pevač, idol), daj verziju „bez imena" (opis po izgledu) uz fotografiju kao referencu; za lični poklon je ok.
- **Razmera:** 4:3 pejzaž, 3:4 portret, 16:9 široko; alat često ignoriše traženu razmeru (provjeri stvarne dimenzije; comic-layout se prilagođava).
- Generiši 1 sliku po promptu dok stil nije potvrđen (krediti).

## Budžet (kredite)
Cena po slici zavisi od modela i rezolucije; ne pretpostavljaj. Računaj: `slika × cena × 2–3 pokušaja`. Primer iz iskustva: ~64 slike + 8 dodatnih + 3 korice; jedan konektor naplaćuje 12 kredita/slika (1K/2K), pa 100 kredita pokriva ~8 slika (dovoljno samo za test). Plan: test sa kreditima koje već ima, pa dopuna.

## Izlazni fajlovi
`05-promptovi-likovi.md`, `06-promptovi-sve-table.md`, `07-dodatni-kadrovi.md`, `08-brief-korice.md` (brief za drugi sistem: format, stil, zabrana teksta, sigurna zona 10%, reference, opisi tri slike).
