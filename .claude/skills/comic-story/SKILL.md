---
name: comic-story
description: Write the story side of a comic book (strip): intake questions, concept, characters and a page-by-page scenario with dialogue and captions, in the user's language and script (Serbian Cyrillic by default for Gagi-style gift comics). Use at the start of any comic project, when the user asks about how comics work (panels, balloons, captions, dialogue styles), or needs a funny/heartfelt story about a real person told in 28 pages.
---

# Priča za strip

## Osnove žanra (kratko znanje)
- **Elementi:** tabla (strana), kadar (panel), žleb (razmak = pauza), balončić (govor / misao / vika), kaiš (caption = pripovedač), onomatopeja, plan kadra (total, polutotal, krupni plan, detalj), ritam (mali kadrovi ubrzavaju, veliki usporavaju), obrt na okretanju strane.
- **Škole:** franko-belgijska (album 44–48 str, tvrde korice, čista linija), američka (sveska 20–32 str), manga, domaća džepna (Zagor, Alan Ford), alternativni/autobiografski, strip-traka (gag u poslednjem kadru). Pratov stil (Corto Maltese): tuš, velike crne mase, tišine, melanholičan pripovedač, susreti „na putu".
- **Dijalog:** kratko (≤15–20 reči po balončiću), poenta u poslednjem balončiću, tišina za dramu, naratorski kaiš kao komentar, razbijanje četvrtog zida, unutrašnji monolog. Reči koje pesma/lik ponavlja (uzrečica) nose humor.

## Postupak
1. **Brief** (pitanja iz `references/question-bank.md`, sva odjednom). Beleži u `00-brief.md`.
2. **Koncept** (`01-koncept.md`): naslov, ton, 3 čina, likovi, format, otvorena pitanja. Odluke korisnika upiši u „Odluke". Čekaj odobrenje.
3. **Likovi** (`02-likovi.md`): izgled iz fotografija (frizura, obrve, brada, građa, stalna odeća), kostimi po situaciji (npr. „kancelarija" i „noć"), kratak opis sporednih likova. Pregledaj SVE fotografije koje je korisnik dao (Read na slike).
4. **Scenario** (`03-scenario.md`): tabla po tabla, format ispod. Dijalozi na ciljnom pismu (ćirilica), opisi radnje na jeziku korisnika.

## Format scenarija (po tabli)
```
**T08** — mesto/vreme. Kadrovi: K1 (širok), K2 (krupan plan), K3 (detalj).
K1: ko, šta, gde (jedna rečenica). Gagi: „Replika." [kaiš: „Tekst pripovedača."]
```
- Broj strana: **28** (deljivo sa 4) + korice i unutrašnje korice. Ako treba „kao iz prodavnice": +4 za naslovnu i impresum = 32.
- 3 čina: polazak (T1–7), put sa čudnim susretima (T8–22), cilj (T23–28). Svaki sporedni lik dobija po jednu scenu. Srećan kraj, osim ako korisnik ne kaže drugačije.
- Vreme i prostor drži konzistentnim (vremenska linija večeri, sat u kadru, isto mesto = isti opis). Nemoj da u jednom kadru piše „tri direktora", a u sledećem „mnogo direktora".
- Planiraj 4–6 kadrova po tabli, ali računaj slike: broj SLIKA po tabli je 2–4 (ostali kadrovi dolaze isecanjem).
- Uzrečice i „unutrašnje šale" koje korisnik zna stavi doslovno (npr. „Сто му громова!"). Pravopis proveri sa korisnikom (npr. „сто", ne „што").
- Stihove pesama NE reprodukuj: naslov pesme kao replika ili parafraza atmosfere. Tačan stih samo ako ga korisnik pošalje (kratak, sa autorom).
- Završni kaiš neka bude poenta cele priče.

## Šta posle scenarija
Predaj `03-scenario.md` + `02-likovi.md` skill-u comic-visual-prompts (agent comic-prompt-engineer).
