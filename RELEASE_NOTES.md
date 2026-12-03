## Nové v 0.8.0

- Pri odpočte je tlačidlo Splniť so symbolom bodov konkrétneho účastníka.
- Rodič prihlásený ako správca HA môže priamo z odpočtu ospravedlniť nesplnenú úlohu,
  uznať plné body po termíne a schváliť alebo vrátiť čakajúce splnenie.
  Čakajúce splnenie zostáva v rodičovskom odpočte viditeľné s textom Čaká na rodiča.
  Deti rodičovské tlačidlá nevidia; oprávnenia naďalej overuje server.
- Odmeny za úlohy a body + úlohy možno prepojiť s viacerými úlohami:
  **Všetky vybrané (AND)** alebo **Stačí jedna (OR)**.
- Na detskej karte odmeny vidno názvy podmienok aj to, ktoré sú už splnené.
- Existujúca odmena s jednou úlohou zostáva platná. Nové žiadosti uchovajú presné
  splnenia, na ktoré sú naviazané; pri ich vrátení sa žiadosť zruší a rezervácia vráti.
- Opakované vyžiadanie tej istej odmeny pre rovnaké splnenia je blokované, aj keď
  dieťa pri OR dodatočne splní druhú alternatívu v rovnakom aktívnom intervale.

Aktualizácia: HACS → 0.8.0 → reštart HA → obnovenie dashboardu (pätička 0.8.0).
Notifikačnú automatizáciu ani konfiguráciu odpočítavacej karty netreba meniť.
Podmienky odmeny sa upravujú cez Rodič → Odmeny → Upraviť → Súvisiace úlohy.

Overenie: 163 Python testov, test logiky karty, syntax JS a ZIP; vydanie je podmienené
aj testami v Chromiu s maketou HA vrátane tlačidiel odpočtu, rodičovských oprávnení,
editora odmien a zachovania posunu. Fyzický M2 a živý HA nie sú súčasťou testov.
