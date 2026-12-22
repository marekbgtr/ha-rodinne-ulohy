## 0.9.0

V Nastaveniach zapni prázdninový režim. Pri školských úlohách zruš voľbu Plniť aj cez prázdniny. Už odovzdané splnenia zostávajú zachované. Neodovzdané úlohy s uzávierkou počas prázdnin sú bez postihu. Termíny sa neposúvajú.

Po termíne môže správca uznať neskoré splnenie aj po uzávierke alebo priznať plné body.

# História verzií

## Nové v 0.8.1

- Pri každej úlohe v odpočítavacej karte sa zobrazujú body rovnako ako na detskej karte:
  načas / neskôr / nesplnené, so symbolom bodov konkrétneho účastníka.
- Aktuálna hodnota je zvýraznená rovnakou farbou a písmom ako na detskej karte.
  Platí aj pre rodičovský prehľad všetkých účastníkov a čakajúce splnenia.

Aktualizácia: HACS → 0.8.1 → reštart HA → obnovenie dashboardu (pätička 0.8.1).
Nastavenia karty ani notifikačnú automatizáciu netreba meniť.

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


## Nové v 0.6.1

- Rodič → Nastavenia → Upozornenia v HA: zapnutie/vypnutie súhrnu čakajúcich žiadostí.
  Vypnutie ihneď odstráni súhrn, zapnutie zobrazí stále čakajúce žiadosti.
  Mobilné automatizácie zostávajú nezávislé.
- Aktualizovaný príklad mobilnej automatizácie pridáva **Schváliť** a **Otvoriť rodičovskú kartu**.
  Kliknutie na samotnú správu tiež otvorí rodičovský dashboard.
- Nová administrátorská akcia `family_quests.approve_notification` overí konkrétnu
  čakajúcu žiadosť. Staré upozornenie nemôže schváliť nové splnenie po vrátení úlohy.

Po aktualizácii cez HACS reštartujte HA a obnovte dashboard. Pre mobil nahraďte starú
notifikačnú automatizáciu súborom examples/parent-notifications.yaml a doplňte akciu
mobilu a cestu rodičovského dashboardu. Samotná aktualizácia integrácie nemení automatizácie.

Tlačidlo Schváliť platí počas behu automatizácie, najviac 24 hodín; reštart HA alebo
znovunačítanie automatizácií čakanie zruší. Otvorenie karty zostáva dostupné.
Schválenie úlohy zachová body podľa času splnenia; plné body navyše uznajte v karte.

Overenie: 135 Python testov, test logiky karty, syntax Python/JavaScript a YAML.
Živý HA a doručenie na fyzický mobil neboli dostupné na overenie.


## Nové v 0.6.0

- **Raz za víkend:** jedna úloha od piatka do nedele. Termín aj uzávierka platia
  v nedeľu; ďalší piatok vznikne nová úloha. Podporuje plné/neskoré body aj postih.
- **Vrátiť odmenu:** Rodič → Odmeny → Potvrdené odmeny. Zruší potvrdenú odmenu
  a vráti zaplatené body, pri spoločnej odmene každému presne jeho podiel.
- **Upozornenia v HA:** súhrn čakajúcich úloh a odmien sa vytvorí automaticky,
  aktualizuje pri zmenách a po vybavení zmizne.
- **Mobilné upozornenia:** príklad `examples/parent-notifications.yaml` pre oba typy
  žiadostí. Doplňte akciu svojho telefónu. Existujúce upozornenia na odmeny fungujú ďalej.
- **Rodič na detskej karte:** správca HA vidí aj tlačidlá Schváliť a Uznať za plné body.
  Bežný účet ich nevidí a server rodičovské operácie odmietne.
- Spoločná bodová odmena naďalej podporuje ľubovoľné príspevky, napríklad 6 + 4 bodov.

Pred aktualizáciou záloha HA. Aktualizovať cez HACS, reštart HA a obnovenie dashboardu.
Existujúcu integráciu neodstraňujte. Dáta sa zachovávajú; staré harmonogramy sa nemenia.

Overenie: 129 Python testov, kontrola syntaxe a test logiky karty s náhradou DOM.
Živý HA a fyzický tablet neboli pri vydávaní dostupné.


## 0.5.0

- Spoločné bodové odmeny, príspevky, schválenie a presné refundácie.
- Väčší priestor pre symbol splnenia a samostatná fajka.
- 118 testov serverovej logiky, kontrola syntaxe a test logiky karty.
- Príprava distribúcie cez GitHub, slovenského návodu a automatizovaného vydávania.

## 0.4.0

- Zrušenie ospravedlnenia a uznanie plných bodov po termíne.
- Opakované úlohy viackrát denne, voliteľné štatistiky a symboly splnenia.

## 0.3.0

- Týždenné a dlhodobé úlohy, štatistiky, poradie skupín a reset testovacej histórie.

## Staršie vydania

Profily, samostatné karty, režimy spoločných úloh, rodičovská správa, vrátenie bodov,
odmeny naviazané na úlohu a udalosť žiadosti o odmenu.
