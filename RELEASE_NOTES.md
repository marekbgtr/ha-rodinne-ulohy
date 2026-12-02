## Nové v 0.7.0

- Mobilná notifikácia úlohy: **Schváliť / Plné body / Vrátiť**. Pri odmene:
  **Schváliť / Odmietnuť**. Klepnutie na správu otvára rodičovskú kartu.
  Rozhodnutie sa vzťahuje na konkrétne čakajúce splnenie; stará správa nezmení novšie
  splnenie ani žiadosť vybavenú na inom zariadení. Pri opakovanej úlohe plné body
  schvália iba daný pokus. Schválenú odmenu možno vrátiť z rodičovskej karty.
- Termín vedľa názvu menším netučným písmom. V druhom riadku pravidlá bodov
  načas / neskôr / za nesplnenie; aktuálna možnosť je zvýraznená. Pri hotovej úlohe
  sa riadi časom splnenia, nie časom zobrazenia. Spoločná delená úloha navyše ukazuje
  skutočne získaný podiel. Ostatné stavové popisy zostávajú.
- Rodič môže na detskej karte ospravedlniť nesplnenú úlohu aj ospravedlnenie zrušiť.
- Rodič → Dnes: rozbalovacie skupiny podľa dní, osobitná skupina aktívnych viacdňových
  úloh a prepínač **Vybraný účastník / Všetci**. Každý riadok má vlastné ovládanie.
- Veľké hodiny v hlavičke: automatická veľkosť, ručných 24–160 px alebo vypnutie,
  pre každého účastníka. Nastavenia → Hodiny alebo Účastníci → Upraviť.
- Nový režim karty **Odpočítavanie** s grafickým výberom účastníka, úloh a rozloženia
  na výšku/šírku. Odpočítava do termínu a potom do uzávierky; hotové, odoslané
  na schválenie a ospravedlnené úlohy nezobrazuje. Opakovanie viackrát za deň a úlohy
  bez termínu sa neodpočítavajú. Rozloženie nemení fyzické otočenie obrazovky.

Aktualizácia: HACS → 0.7.0 → reštart HA → obnovenie dashboardu.
Dáta, body a história zostávajú. Pre nové mobilné tlačidlá nahraďte pôvodnú
notifikačnú automatizáciu súborom `examples/parent-notifications.yaml` a vyplňte mobil
na oboch miestach a rodičovskú cestu. Automatizácie nespúšťajte duplicitne.
Pre odpočet pridajte ďalšiu kartu; príklad je `examples/countdown-card.yaml`.

Overenie: 155 Python testov, test logiky karty, syntax JS a zostavenie ZIP.
Vydávací postup navyše spúšťa Chromium s maketou HA a kontrolu typov hodnôt notifikačného YAML.
Živý Home Assistant, Huawei M2 a Samsung S21 nie sú súčasťou automatických testov.
