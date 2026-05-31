# Volební scraper 2017

## Popis projektu

Tento projekt obsahuje Python skript, který stahuje výsledky voleb do Poslanecké sněmovny Parlamentu České republiky z roku 2017 z webu `volby.cz`.

Program načte zadaný územní celek, projde všechny jeho obce a uloží výsledky hlasování do CSV souboru.

Výstup obsahuje pro každou obec:

- kód obce,
- název obce,
- počet voličů v seznamu,
- počet vydaných obálek,
- počet platných hlasů,
- počet hlasů pro jednotlivé kandidující strany.

## Instalace

Nejdříve si vytvořte virtuální prostředí:

```bash
python -m venv venv
```

Aktivace virtuálního prostředí ve Windows PowerShellu:

```bash
.\venv\Scripts\Activate.ps1
```

Instalace potřebných knihoven:

```bash
python -m pip install -r requirements.txt
```

## Spuštění

Program se spouští pomocí dvou argumentů:

```bash
python projekt_3.py <odkaz_na_uzemni_celek> <vystupni_soubor.csv>
```

První argument je odkaz na územní celek z webu `volby.cz`.
Druhý argument je název výstupního CSV souboru.

## Ukázka použití

Stáhnutí výsledků pro okres Prostějov:

```bash
python projekt_3.py "https://volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=12&xnumnuts=7103" vysledky_prostejov.csv
```

Ukázka průběhu programu:

```text
STAHUJI DATA Z VYBRANEHO URL: https://volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=12&xnumnuts=7103
ZPRACOVAVAM OBEC 1/97: Alojzov
ZPRACOVAVAM OBEC 2/97: Bedihošť
...
UKLADAM DATA DO SOUBORU: vysledky_prostejov.csv
UKONCUJI PROGRAM
```

Ukázka začátku CSV souboru:

```csv
kód obce,název obce,voliči v seznamu,vydané obálky,platné hlasy,Občanská demokratická strana,...
506761,Alojzov,205,145,144,29,...
589268,Bedihošť,834,527,524,51,...
```

## Kontrola argumentů

Pokud uživatel nezadá přesně dva argumenty, zadá špatný odkaz nebo výstupní soubor bez přípony `.csv`, program vypíše chybovou hlášku a nepokračuje.
