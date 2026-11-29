## Nové v 0.6.2

Prehľadnejšia správa v **Rodič → Úlohy**:

- Predvolený zoznam podľa skupín s rozbalením/zbalením a počtom úloh.
- Skupiny rešpektujú poradie z rodičovských nastavení; úlohy v skupine sú abecedne.
- Prepínač **Abecedne A–Z** zobrazí všetky úlohy v jednom zozname.
- Rovnaké názvy sú pri sebe; pri zhode názvu sú denné varianty pred víkendovými.
- Pod názvom vidno konkrétne dni a termín alebo označenie víkendu. Zostáva viditeľná
  skupina, spôsob plnenia a aktívnosť.
- Zbalenie a zvolený pohľad sa zachovajú pri obnovení dát a návrate do zoznamu počas
  otvorenia karty. Po úplnom načítaní stránky sa použije predvolený skupinový pohľad.

Pravidlá úloh, body, detské karty a notifikačné automatizácie sa nemenia.
Aktualizácia cez HACS → reštart HA → obnovenie dashboardu. Automatizácie netreba meniť.

Overenie: test logiky karty pokrýva rovnaké názvy, harmonogramy, zbalenie, prepínanie
pohľadov a otvorenie správnej úlohy na úpravu. Živý HA a fyzický tablet neboli dostupné.
