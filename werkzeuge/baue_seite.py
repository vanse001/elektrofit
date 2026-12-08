"""Baut die Website für elektrofit.at aus dem Ordner `seite/` und der Liste `links.csv`.

Für jede Zeile in links.csv entsteht `_site/<kurzadresse>/index.html`, die sofort
zum Ziel weiterleitet. Aufruf: python werkzeuge/baue_seite.py
"""
import csv
import html
import re
import shutil
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
ZIEL = WURZEL / "_site"
DOMAIN = "elektrofit.at"
MAX_LAENGE = 62  # QR B10: höchstens 62 Zeichen samt Domain

MUSTER = re.compile(r"^b[0-9]+(/[a-z0-9-]+)+$")

VORLAGE = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>Weiterleitung …</title>
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={ziel}">
<link rel="canonical" href="{ziel}">
<script>var z={ziel_js};if(location.hash&&z.indexOf("#")<0)z+=location.hash;location.replace(z);</script>
</head>
<body>
<p>Du wirst weitergeleitet. Falls nicht: <a href="{ziel}">hier tippen</a>.</p>
</body>
</html>
"""


def lies_links():
    with open(WURZEL / "links.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pruefe(links):
    fehler = []
    gesehen = set()
    for nr, z in enumerate(links, start=2):
        k = z["kurzadresse"].strip().strip("/")
        if not MUSTER.match(k):
            fehler.append(f"Zeile {nr}: '{k}' passt nicht zum Schema b<Buch>/… (nur a–z, 0–9, -)")
        if k in gesehen:
            fehler.append(f"Zeile {nr}: '{k}' kommt doppelt vor")
        gesehen.add(k)
        laenge = len(f"https://{DOMAIN}/{k}")
        if laenge > MAX_LAENGE:
            fehler.append(f"Zeile {nr}: '{k}' ergibt {laenge} Zeichen (höchstens {MAX_LAENGE})")
        if not z["ziel"].strip().startswith("https://"):
            fehler.append(f"Zeile {nr}: Ziel muss mit https:// beginnen")
    return fehler


def baue(links):
    if ZIEL.exists():
        shutil.rmtree(ZIEL)
    shutil.copytree(WURZEL / "seite", ZIEL)
    (ZIEL / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    for z in links:
        k = z["kurzadresse"].strip().strip("/")
        ziel = z["ziel"].strip()
        ordner = ZIEL / k
        ordner.mkdir(parents=True, exist_ok=True)
        (ordner / "index.html").write_text(
            VORLAGE.format(ziel=html.escape(ziel, quote=True),
                           ziel_js='"' + ziel.replace("\\", "\\\\").replace('"', '\\"') + '"'),
            encoding="utf-8",
        )
    print(f"{len(links)} Weiterleitungen gebaut.")


if __name__ == "__main__":
    links = lies_links()
    fehler = pruefe(links)
    if fehler:
        print("\n".join(fehler))
        sys.exit(1)
    baue(links)
