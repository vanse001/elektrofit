"""Prüft, ob alle Ziele in links.csv erreichbar sind. Schlägt fehl, wenn ein Link tot ist.

Aufruf: python werkzeuge/pruefe_links.py
"""
import csv
import sys
import urllib.request
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent


def erreichbar(url):
    for methode in ("HEAD", "GET"):
        try:
            anfrage = urllib.request.Request(url, method=methode,
                                             headers={"User-Agent": "elektrofit-linkpruefung"})
            with urllib.request.urlopen(anfrage, timeout=20) as antwort:
                if antwort.status < 400:
                    return True, antwort.status
        except Exception as e:  # noqa: BLE001
            letzter = e
    return False, letzter


with open(WURZEL / "links.csv", newline="", encoding="utf-8") as f:
    links = list(csv.DictReader(f))

tote = []
for z in links:
    ok, info = erreichbar(z["ziel"].strip())
    print(("OK   " if ok else "TOT  ") + z["kurzadresse"] + " -> " + z["ziel"] + ("" if ok else f"  ({info})"))
    if not ok:
        tote.append(z["kurzadresse"])

if tote:
    print(f"\n{len(tote)} tote Links: " + ", ".join(tote))
    sys.exit(1)
print(f"\nAlle {len(links)} Links erreichbar.")
