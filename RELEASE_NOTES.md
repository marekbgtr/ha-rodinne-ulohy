## Nové v 0.6.3

- **Viacdňové úlohy** nahrádzajú pevný víkend. Vyberte **Od dňa / Do dňa**, napríklad
  streda–piatok alebo sobota–utorok. Stačí jedno splnenie za interval, každý týždeň.
  Termín plných bodov aj uzávierka platia v posledný deň intervalu.
- Existujúce víkendové úlohy zostávajú piatok–nedeľa; história a body sa zachovajú.
  Dni rozpracovaného intervalu nemožno zmeniť, aby nevzniklo duplicitné splnenie.
- Formulár zobrazuje iba nastavenia pre zvolené opakovanie. Pri prepínaní zachová
  rozpísané hodnoty; dátum, dni, časy a limity sa navzájom nepletú.
- Tlačidlo **Uznať za plné body** sa nezobrazuje pri včas splnenej úlohe ani tam,
  kde sú body po termíne rovnaké ako plné body.
- Mobilná automatizácia používa vysokú prioritu a odstráni upozornenie pri vybavení
  žiadosti aj na inom zariadení. Každé splnenie má vlastnú značku upozornenia.

Aktualizácia: **HACS → 0.6.3 → reštart HA → obnovenie dashboardu**.
Pre mobilné zmeny nahraďte pôvodnú automatizáciu súborom
`examples/parent-notifications.yaml` a nastavte mobil na oboch miestach a cestu k rodičovi.
Starú aj novú automatizáciu nespúšťajte súčasne. Samotné HACS automatizáciu nemení.

Vysoká priorita s `ttl: 0` pomáha pri uspávaní Androidu; pri nedostupnom telefóne
sa správa neuchová na neskoršie doručenie. Žiadosti zostávajú v rodičovskej karte.
Odstránenie upozornenia tiež závisí od doručenia telefónu. Už doručené staré správy
z predchádzajúcej verzie odstráňte ručne.

Overené: 146 Python testov, kontrola syntaxe JS, test logiky formulára a karty,
parsovanie YAML a zostavenie ZIP. Živý HA, S21 a M2 neboli dostupné na testovanie.
