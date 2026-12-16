# ComicMaker

Tok za izradu štampanog stripa od kratkog opisa: **scenario, table, promptovi za vizuale, prelom sa balončićima na ćirilici i dva PDF-a za štampu** (omot + unutrašnjost). Pravljen uz Claude Code na stvarnom projektu: strip „Рођен да трчи" (poklon o prijatelju), 28 strana, 17×24 cm, tvrde korice.

## Šta je u repou
```
.claude/
  skills/           5 skill-ova (znanje + skripte)
    comic-pipeline/        glavni tok, faze, kapije, izbor izvora slika
    comic-story/           pitanja, koncept, likovi, scenario
    comic-visual-prompts/  promptovi po kadru, build_prompts.py, check_images.py, generate_images.py
    comic-layout/          prelom (comic_layout.py, comic_pages.py), balončići, pregled
    comic-print/           make_print.py (OMOT + UNUTRASNJOST PDF), papir, štamparije, mejlovi
  agents/           4 agenta: comic-writer, comic-prompt-engineer, comic-layout-artist, comic-print-producer
projects/
  _template/               prazan projekat (book.json, panels.json, comic.config.json, prelom/pages_def.py)
  gagi-rodjen-da-trci/     kompletan primer: scenario, promptovi, kadrovi, table, FINALNO/ (2 PDF-a)
scripts/new_project.py     pravi novi projekat iz šablona
comic.config.example.json  izbor izvora slika
```

## Kako se koristi
1. Otvori folder `ComicMaker` u Claude Code (skill-ovi i agenti iz `.claude/` se učitavaju automatski).
2. `python scripts/new_project.py moj-strip`, pa u Claude-u napiši kratak upit, npr.:
   > „Napravi strip od 28 strana o [ime], [posao], voli [reference]. Ideja: [radnja]. Ton: [šala]. Ćirilica, crno-belo, 1 primerak, tvrde korice. Fotografije su u `projects/moj-strip/slike`."
3. Claude pokreće `comic-pipeline`: pita sve odjednom, piše koncept (čeka odobrenje), scenario, promptove, pa prelom i PDF-ove.

## Ko pravi slike? (`comic.config.json` → `image_source`)
| Vrednost | Značenje |
|---|---|
| `manual` | ti generišeš slike u svom alatu po gotovim promptovima i čuvaš u `kadrovi/`; `check_images.py` javlja šta fali |
| `connector` | Claude generiše preko povezanog konektora/plugina koji zaista pravi slike (npr. puni ElevenLabs konektor, Creative Claw plugin); prvo cena, 1 slika po promptu, bez automatskog ponavljanja |
| `api` | `generate_images.py` sa ključem u env varijabli (npr. `OPENAI_API_KEY`); šablon, netestiran bez ključa; traži `--yes` zbog troška |

Cenu po slici uvek čitaš iz alata; ne nagađa se.

## Skripte (Python 3.10+, `pip install pillow`)
Rade iz `COMIC_BASE` (env) ili tekućeg foldera projekta; fontovi iz `C:\Windows\Fonts` (Comic Sans, Impact; **Comic Neue nema ćirilicu**).
```powershell
$env:COMIC_BASE = "D:\ComicMaker\projects\moj-strip"; $env:PYTHONIOENCODING = "utf-8"
python prelom\pages_def.py            # sklopi table (ili: ... T06 T09)
python ..\..\.claude\skills\comic-print\scripts\make_print.py 8   # PDF-ovi u FINALNO/ (hrbat 8 mm = procena)
python ..\..\.claude\skills\comic-visual-prompts\scripts\build_prompts.py panels.json promptovi.md
python ..\..\.claude\skills\comic-visual-prompts\scripts\check_images.py panels.json kadrovi
```

## Važne napomene
- Hrbat (širina) u omotu je **procena** dok štamparija ne potvrdi; bez toga ne puštati štampu.
- Bar-kod je dekorativan (prefiks 200, nije ISBN); izdavač je izmišljen.
- Veliki PDF-ovi (~46 MB) ne idu mejlom; šalje se link.
- Projekat `gagi-rodjen-da-trci` sadrži fotografije stvarnih osoba i slike nastale uz AI; zato je repo namenjen privatnoj upotrebi.
