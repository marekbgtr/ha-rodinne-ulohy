## Nové v 0.7.1

Oprava obnovovania všetkých režimov karty: detský, rodičovský, štatistiky a odpočet.

- Pravidelné načítanie údajov každých 30 sekúnd už nevymieňa celú kartu.
  Aktualizujú sa iba zmenené časti; hodiny zostávajú pripojené a zachovajú veľkosť.
- Zachováva sa pozícia posunu stránky aj vnorených kontajnerov dashboardu.
- Rozbalené/zbalené zoznamy zostávajú pri obnovení zachované.
- Dokončenie načítania na pozadí neprepíše práve rozpracovaný formulár.
- Body, harmonogramy, notifikácie a nastavenia kariet sa nemenia.

Aktualizácia: HACS → 0.7.1 → reštart HA → úplne obnoviť dashboard na každom zariadení.
V pätičke karty musí byť 0.7.1. Notifikačnú automatizáciu netreba meniť.

Regresné testy v Chromiu overujú opakované obnovenie všetkých štyroch režimov,
identitu a veľkosť hodín, posun dokumentu aj vnoreného kontajnera, rozbalené zoznamy,
skutočnú zmenu bodov a zachovanie rozpísaného formulára. Fyzický M2 nie je súčasťou testov.
