---
name: comic-pipeline
description: Master workflow for making a complete printed comic book (strip) from a short brief, e.g. a personal gift comic about a friend. Use whenever the user asks for a strip/comic/stripa, a story about a person told as a comic, "napravi strip", scenario + tabla + vizuali + priprema za štampu, or wants to repeat the Gagi/"Rođen da trči" workflow. Coordinates the comic-story, comic-visual-prompts, comic-layout and comic-print skills and the comic-writer, comic-prompt-engineer, comic-layout-artist and comic-print-producer agents. Covers intake questions, concept, scenario, style test, prompts, page layout with Cyrillic lettering, print-ready PDFs and printer outreach.
---

# Comic pipeline: od ideje do štampe

Rezultat: gotov strip (npr. 17×24 cm, 28 strana, tvrde korice) sa dva PDF-a za štampariju (OMOT i UNUTRASNJOST), plus promptovi za slike, mejlovi štamparijama i spisak za odobrenje. Ovo je potvrđen tok iz projekta „Рођен да трчи" (strip o prijatelju Gagiju).

## Šta mi treba od korisnika (minimalni brief)
Ako brief nije potpun, postavi SVA pitanja odjednom (vidi `comic-story/references/question-bank.md`), ne jedno po jedno:
1. Junak (ime/nadimak, posao, karakter, 3–5 fotografija) i ko je za koga poklon / povod / rok
2. Priča: 3–5 anegdota ili ideja, sporedni likovi, omiljene reference (strip, muzika), ton (šala/sentiment/akcija)
3. Izgled: stil crteža (referenca), crno-belo ili boja, pismo (ćirilica/latinica), jezik
4. Obim i štampa: broj strana (preporuka 28 = deljivo sa 4), tiraž (1 primerak), tvrde/meke korice, grad za preuzimanje, budžet kredita za slike
5. Ko crta? (vidi „Slike" dole)

## Faze i kapije (ne preskači kapije)
| # | Faza | Skill / agent | Izlaz | Kapija |
|---|---|---|---|---|
| 0 | Prikupljanje brief-a | comic-story | `00-brief.md` | |
| 1 | Koncept + likovi | comic-story / **comic-writer** | `01-koncept.md`, `02-likovi.md` | korisnik odobrava koncept |
| 2 | Scenario po tablama | comic-story / **comic-writer** | `03-scenario.md` (28 tabli, dijalozi na ciljnom pismu) | |
| 3 | Izbor izvora slika + test stila | comic-visual-prompts / **comic-prompt-engineer** | prompt za likove (L1–L4) + 3–7 probnih kadrova | korisnik generiše, ti oceniš lice/stil; zaključaš stil |
| 4 | Svi promptovi | comic-visual-prompts / **comic-prompt-engineer** | `06-promptovi-*.md`, dodatni kadrovi, brief za korice, procena troška | korisnik generiše |
| 5 | Prelom | comic-layout / **comic-layout-artist** | `prelom/T01..T28.png` sa balončićima | pregled kontaktnih listova, ispravke balončića |
| 6 | Priprema za štampu | comic-print / **comic-print-producer** | `FINALNO/*_OMOT.pdf`, `*_UNUTRASNJOST_*.pdf` | korisnik odobrava sadržaj |
| 7 | Štamparije i mejlovi | comic-print / **comic-print-producer** | shortlist + mejlovi | korisnik šalje; hrbat potvrđuje štamparija |

Radi sa podagentima paralelno samo kad su zadaci nezavisni (npr. promptovi za table 1–14 i 15–28). Faze 5–6 čekaju slike.

## Folder projekta
```
<projekat>/
  00-brief.md 01-koncept.md 02-likovi.md 03-scenario.md
  05-promptovi-likovi.md 06-promptovi-sve-table.md 07-dodatni-kadrovi.md 08-brief-korice.md
  09-stamparije.md 10-mejl.md 11-mejlovi-spremni.md
  slike/      fotografije likova (referenca)
  kadrovi/    generisane slike (T02-K1.jpeg, L1-gagi.jpeg, COVER FRONT.jpeg ...)
  prelom/     pages_def.py + T01.png...  (skripte iz comic-layout)
  book.json   podaci za omot (comic-print/book.example.json)
  FINALNO/    dva konačna PDF-a
```
Skripte rade iz `COMIC_BASE` (env) ili tekućeg foldera.

## Slike: izvor (OBAVEZAN izbor na početku, pre promptova)
Pre faze 3 utvrdi **ko pravi slike** i zapiši u `comic.config.json` (primer u korenu repoa / `projects/_template`):
| `image_source` | Ko generiše | Kako |
|---|---|---|
| `manual` (podrazumevano) | korisnik, u svom alatu (ChatGPT, Gemini, Midjourney, ElevenLabs, Creative Claw UI...) | ti pišeš samostalne prompte (`comic-visual-prompts`), korisnik čuva slike u `kadrovi/`; `check_images.py` javlja šta još fali |
| `connector` | Claude, preko povezanog konektora/plugina za slike | prvo proveri da konektor ZAISTA generiše (vidi dole), pa cena/estimate, pa 1 slika po promptu |
| `api` | skripta `generate_images.py` sa ključem u env varijabli | šablon (netestiran bez ključa); traži `--yes` zbog troška |

**Kako utvrditi opcije (uradi, ne pretpostavljaj):**
1. Pitaj korisnika: „Slike generišeš ručno, preko konektora ili preko API ključa?" Ako ne zna: `manual`.
2. Za `connector`: `ToolSearch` upit „image generate" / „generate image" i pogledaj dostupne alate. Naučeno: „restricted" ElevenLabs konektor odbija slike (treba puni konektor na `https://api.elevenlabs.io/v1/mcp`); Creative Claw konektor bez uključenog plugina samo čita katalog/kredite (nema alata za generisanje); proveri `list_models` i kredite pre svega. Ako alat ima `estimate_only`/cenu, prvo to.
3. Za `api`: proveri da env varijabla postoji (npr. `OPENAI_API_KEY`) komandom koja NE ispisuje vrednost (`if ($env:OPENAI_API_KEY) {"set"}`); nikad ne traži ni ne ispisuj ključ u čet.
4. Rezultat upiši u `comic.config.json` i javi korisniku šta je izabrano i koliki je procenjeni trošak (`broj slika × cena × 2–3 pokušaja`).

**Pravila za sve režime**
- Slike u `kadrovi/` pod imenom kadra (`T08-K2.jpeg/.png`). Posle svake isporuke pokreni `check_images.py` (nedostaju, pogrešna razmera, mala rezolucija).
- Prvo test (likovi + 3–7 kadrova), tek posle potvrde stila ostalo. Generiši po 1 sliku po promptu.
- **Connector/API: nikad automatski ponavljanje** (svaki poziv se naplaćuje); troškovi se odobravaju unapred, a velike serije u grupama po 10–15 tabli.
- Krediti/cena: ne nagađaj; korisnik čita cenu iz alata. Planiraj ~55–65 slika za 28 strana + opcioni dodatni kadrovi.

## Pravila saradnje (naučeno)
- Odgovaraj kratko, jasno, na jeziku korisnika (ovde srpski). Ne troši pažnju na mutne opcije: daj preporuku.
- Ništa ne šalji spolja (mejlovi, objave) umesto korisnika. Pripremi tekst; šalje korisnik.
- Brisanje: samo u Recycle Bin (PowerShell `Microsoft.VisualBasic.FileIO.FileSystem.DeleteFile(..., 'SendToRecycleBin')`), i tek kad je jasno šta je duplikat/stara verzija.
- Ako je komanda prekinuta usred pisanja (npr. veliki PDF), proveri veličinu fajla i ponovo generiši.
- Svaku izmenu koju korisnik traži na jednoj tabli primeni, ponovo sklopi samo tu tablu, pogledaj rezultat (crop), pa tek onda ponovo izvezi PDF.
- Autorska prava: stihove pesama ne prepisuj (naslovi i parafraza su ok); stvarni likovi u ličnom poklonu su ok, ali izmišljeni izdavač, bar-kod prefiks 200 (nije ISBN), bez prodaje.
- Privatnost: ne stavljaj lične podatke korisnika u upite spoljnim servisima.

## Kad korisnik kaže samo „napravi strip o X"
1. Postavi pitanja iz question-bank (odjednom). 2. Posle odgovora napiši koncept i čekaj odobrenje. 3. Nastavi po tabeli faza.
