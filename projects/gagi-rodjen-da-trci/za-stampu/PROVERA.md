# Provera pre konačne pripreme za štampu

Stanje: 15. 12. 2026. Sadržaj je odobren, nema više izmena. Ostaje samo hrbat i odgovor štamparije. Za slanje vidi SPECIFIKACIJA_ZA_STAMPARIJU.md.

## Šta je spremno (folder `za-stampu`)
| Fajl | Šta je |
|---|---|
| `unutrasnjost_28str.pdf` | 28 strana unutrašnjosti, 17×24 cm + 3 mm bleed (2078×2905 px, 300 dpi), grayscale, brojevi strana |
| `omot_prednja.png`, `omot_zadnja.png` | prednja i zadnja korica sa naslovom, blurbom, cenom i bar-kodom (sa 3 mm bleed) |
| `omot_ravan_hrbat8mm.png` | omot u jednom komadu (zadnja + hrbat + prednja). **Širina hrbata 8 mm je procena** |
| `forzak.png` | unutrašnja korica (dijagram puta), za unutrašnje strane tvrdih korica |
| `pregled_strane_*.png`, `omot_ravan_pregled.png` | pregled za brzu proveru |
| `dpi_izvestaj.txt` | efektivna rezolucija po stranici |

## Provera (preflight)
- Format 17×24 cm: ok
- Broj strana unutrašnjosti: 28 (deljivo sa 4): ok
- Bleed 3 mm, tekst i okviri unutar 10 mm od ivice: ok
- Rezolucija: 300 dpi platno, **ali 6 stranica ima izvorne slike slabije rezolucije (143–165 dpi)**: T01, T04, T05, T06, T08, T28. Izvori: `T01-K3`, `T4-K1`, `T05-K1`, `T06-K1`, `T08-K1`, `T28` (generisani u 1K). Crtež linijom izgleda prihvatljivo, ali je mekši nego ostale strane
- Boja: unutrašnjost grayscale, omot crno-beli
- Fontovi: pretvoreni u sliku (nema problema sa ugrađivanjem), Comic Sans za balončiće, Impact za naslov
- Ćirilica (đ, ć, lj, nj, dž): proveravao sam renderovanje, ok

## Odluke koje su tvoje
1. **Slabije slike (6 komada):** ostaviti ovako, ili regenerisati u 2K? Ako regenerišeš, zamena je u jednom koraku (isto ime fajla, ja ponovo sklopim).
2. **Naslov, izdavač, cena:** „РОЂЕН ДА ТРЧИ", „ЦЕКС ЕДИЦИЈА · Свеска 1", cena 890 РСД, dekorativan bar-kod (200… prefiks, nije stvaran ISBN). Menjaš li nešto?
3. **Početak knjige:** sada strip počinje odmah na strani 1. Za izgled „iz prodavnice" mogu da dodam naslovnu stranu i impresum (+ strana posvete i strana „Крај"): to je 32 strane umesto 28.
4. **Font u balončićima:** Comic Sans je privremeno rešenje. Ako želiš drugi font sa srpskom ćirilicom, pošalji naziv.
5. **Širina hrbata** čekamo od štamparije (zavisi od papira i broja strana). Kad je dobijem, ponovo pokrećem omot sa tačnom širinom; tvrdi povez obično traži i dodatne margine za uvijanje (turn-in) koje odredi štamparija.

## Šta još nije urađeno
- Nije poslat mejl nijednoj štampariji.
- Finalni PDF omota u formatu koji traži štamparija (zavisi od njihovog šablona).
