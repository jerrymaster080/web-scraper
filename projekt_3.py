"""
projekt_3.py

Web scraper výsledků voleb do Poslanecké sněmovny 2017.

autor: Jaroslav Tykal
email: tykal87619@mot.sps-dopravni.cz
"""
import csv
import sys
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


HLAVICKA = [
    "kód obce",
    "název obce",
    "voliči v seznamu",
    "vydané obálky",
    "platné hlasy",
]


def stahni_stranku(url):
    """Stáhne stránku a vrátí ji připravenou pro hledání v HTML."""
    url = url.strip()
    url = url.replace("https://volby.cz", "https://www.volby.cz")

    hlavicky = {"User-Agent": "Mozilla/5.0"}

    for pokus in range(3):
        try:
            time.sleep(0.5)
            odpoved = requests.get(url, headers=hlavicky, timeout=20)
            odpoved.raise_for_status()
            odpoved.encoding = "utf-8"
            return BeautifulSoup(odpoved.text, "html.parser")
        except requests.exceptions.RequestException:
            print("Stránka se nestáhla, zkouším to znovu...")
            time.sleep(2)

    print("CHYBA: Nepodařilo se stáhnout stránku: " + url)
    sys.exit()


def uprav_cislo(text):
    """Odstraní mezery z čísla z webu volby.cz."""
    return text.replace("\xa0", "").replace(" ", "").strip()


def najdi_obce(url):
    """Najde všechny obce na stránce územního celku."""
    soup = stahni_stranku(url)
    obce = []

    for radek in soup.find_all("tr"):
        bunky = radek.find_all("td")

        if len(bunky) < 2:
            continue

        kod = bunky[0].get_text(strip=True)
        nazev = bunky[1].get_text(strip=True)

        if not kod.isdigit():
            continue

        odkaz = None
        for a in radek.find_all("a"):
            href = a.get("href", "")
            if "ps311" in href:
                odkaz = urljoin(url, href)

        if odkaz is not None:
            obce.append([kod, nazev, odkaz])

    return obce


def nacti_vysledky_obce(url):
    """Načte souhrn a výsledky stran pro jednu obec."""
    soup = stahni_stranku(url)
    tabulky = soup.find_all("table")

    souhrn = ["", "", ""]
    strany = []
    hlasy = []

    # první tabulka obsahuje souhrn obce
    bunky = tabulky[0].find_all("td")
    if len(bunky) >= 8:
        souhrn = [
            uprav_cislo(bunky[3].get_text()),
            uprav_cislo(bunky[4].get_text()),
            uprav_cislo(bunky[7].get_text()),
        ]

    # další tabulky obsahují kandidující strany
    for tabulka in tabulky[1:]:
        for radek in tabulka.find_all("tr"):
            bunky = radek.find_all("td")

            if len(bunky) < 3:
                continue

            cislo_strany = bunky[0].get_text(strip=True)
            nazev_strany = bunky[1].get_text(strip=True)
            pocet_hlasu = uprav_cislo(bunky[2].get_text())

            if cislo_strany.isdigit() and nazev_strany != "":
                strany.append(nazev_strany)
                hlasy.append(pocet_hlasu)

    return souhrn, strany, hlasy


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("CHYBA: Musíš zadat odkaz a název výstupního csv souboru.")
        print("Příklad: python projekt_3.py \"https://volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=12&xnumnuts=7103\" vysledky_prostejov.csv")
        sys.exit()

    vstupni_url = sys.argv[1].strip()
    vystupni_soubor = sys.argv[2].strip()

    if "volby.cz" not in vstupni_url or "ps32" not in vstupni_url:
        print("CHYBA: První argument musí být odkaz na územní celek z volby.cz.")
        sys.exit()

    if not vystupni_soubor.endswith(".csv"):
        print("CHYBA: Druhý argument musí být název souboru s příponou .csv.")
        sys.exit()

    print("STAHUJI DATA Z VYBRANEHO URL: " + vstupni_url)

    obce = najdi_obce(vstupni_url)

    if len(obce) == 0:
        print("CHYBA: Nenašel jsem žádné obce.")
        sys.exit()

    vysledky = []
    nazvy_stran = []

    for poradi, obec in enumerate(obce, start=1):
        print("ZPRACOVAVAM OBEC " + str(poradi) + "/" + str(len(obce)) + ": " + obec[1])

        souhrn, strany, hlasy = nacti_vysledky_obce(obec[2])

        if len(nazvy_stran) == 0:
            nazvy_stran = strany

        radek_csv = [obec[0], obec[1]] + souhrn + hlasy
        vysledky.append(radek_csv)

    print("UKLADAM DATA DO SOUBORU: " + vystupni_soubor)

    with open(vystupni_soubor, mode="w", newline="", encoding="utf-8-sig") as soubor:
        zapisovac = csv.writer(soubor)
        zapisovac.writerow(HLAVICKA + nazvy_stran)
        zapisovac.writerows(vysledky)

    print("UKONCUJI PROGRAM")
