---
name: comic-print
description: Prepare a finished comic for printing in Serbia: build the two print-ready PDFs (OMOT with spine + endpaper, UNUTRASNJOST interior) with bleed, cover title/blurb/price/decorative barcode, preflight checks, paper and binding recommendations, research Belgrade printers for 1 copy with hardcover, and draft emails. Use when comic pages are done and the user asks for priprema za štampu, korice/omot/hrbat, koji papir, štamparije, or mejl štampariji.
---

# Priprema za štampu

## Specifikacija (iz projekta, potvrđeno)
- Strana **17 × 24 cm** + **3 mm bleed** = 2078×2905 px @ 300 dpi, **grayscale** (unutrašnjost crno-bela, tuš). Sigurna zona 10 mm od ivice sečenja. Broj strana unutrašnjosti **deljiv sa 4** (28; sa naslovnom i impresumom 32).
- Omot ravan = zadnja (170) + **hrbat (procena 8 mm, tačnu daje štamparija)** + prednja (170) + 3 mm bleed sa svake strane (≈354×246 mm). Za tvrdi povez štamparija obično traži još „turn-in" margine po svom šablonu.
- **Dva konačna PDF-a** (korisnik to traži): `<ime>_OMOT.pdf` (str.1 omot, str.2 forzak) i `<ime>_UNUTRASNJOST_<n>str.pdf`.

## Alat: `scripts/make_print.py`
1. Kopiraj `book.example.json` u `<projekat>/book.json` i popuni: naslov, podnaslov, serija, izdavač (IZMIŠLJEN, ne stvaran), cena, tagline, blurb, poslednja rečenica, `spine_mm`, `pages`, putanje slika korica (`kadrovi/COVER FRONT.jpeg` itd.), `out`.
2. `COMIC_BASE=<projekat> python make_print.py [hrbat_mm]` → piše PDF-ove u `<projekat>/<out>`. Bar-kod: EAN-13 sa prefiksom **200** (interna upotreba), dekorativan, NIJE ISBN; reci to korisniku.
3. Vizuelno proveri omot (pregled PNG): naslov ne sme da zalazi u crnu masu crteža, blurb ne sme da pokriva zgrade/lik, kutija sa cenom/bar-kodom ne prekriva ključni deo. Ako treba, podesi pozicije u skripti.
4. Kad štamparija javi tačan hrbat: `python make_print.py <mm>` pa ponovo pošalji OMOT.

## Preflight (proveri i prijavi)
- Broj strana PDF-a unutrašnjosti = `pages`; omot 2 strane; dimenzije omota = 2×(170+3)+hrbat+... (≈ 353.9 mm za hrbat 8 mm).
- Efektivni dpi (`comic_pages.dpi_report`): 143–165 dpi na izvorima iz 1K je mekše; ponudi regenerisanje u 2K tih kadrova.
- Fontovi su u slici (nema ugrađivanja). Ćirilica proverena.
- Veliki PDF (~46 MB) ne ide mejlom (>25 MB) i **ne prolazi kroz Drive konektor** (413 iznad nekoliko MB; 2,5 MB prošlo, 7,3 MB ne). Korisnik sam otprema folder na Drive/WeTransfer i šalje link. Ne obećavaj otpremu.

## Papir i uvez (preporuka)
- **Korice:** print na 150–170 g, **mat plastifikacija**, tvrdi povez (kaširane korice na kartonu).
- **Unutrašnjost:** mat kunstdruk 115–130 g ili beli ofset 100–120 g. Kopir papir 80 g NE (crni tuš prosijava i „pije" toner). Pitaj štampariju šta ima i šta preporučuje.
- **Forzak:** 120–150 g, neobložen. Uvez: šivenje ili lepljenje po preporuci.
- Štamparija potvrđuje: da li radi **1 primerak sa tvrdim koricama**, cenu, rok, **hrbat**, probni otisak.

## Štamparije (Beograd, 2026-12, proveri ponovo)
Vidi `references/printers-belgrade.md` (kontakti i šta sajtovi tvrde; cene nigde nisu objavljene). Redosled za 1 primerak sa tvrdim povezom: Knjiga na zahtev, Štamparija Beograd (Pressia), Fotokopirnica Skripta, Elite Print, Flash Copy, Copy Land, Copy Studio; Librum PRINT poslednji (digitalno od 10 kom). Upozori na neslaganja između sajtova i dvosmislene mejlove (npr. Copy Studio ima dva zapisa).

## Mejlovi
`references/email-template.md`: kratak, ljudski, tehnički jasan. Svaki ide posebnom štampariji; link na fajlove umesto priloga; traži cenu, rok, papir, hrbat, potvrdu za 1 primerak u tvrdom povezu. **Ne šalji mejl umesto korisnika.** Popunjava ime, telefon, datum, link.

## Zaključak za korisnika (obavezno)
Daj: gde su dva PDF-a, šta je procena (hrbat), šta je tek treba (odgovor štamparije, otprema linka), i da štampu ne puste pre potvrde hrbata.
