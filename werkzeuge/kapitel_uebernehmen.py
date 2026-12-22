"""Übernimmt die Online-Teile eines Kapitels aus dem Vault in die Website.

Aufruf: python werkzeuge/kapitel_uebernehmen.py <Ordner Musterkapitel> <Version> <Buch> <Themenkürzel>
Beispiel: python werkzeuge/kapitel_uebernehmen.py ".../Musterkapitel_Ohmsches_Gesetz" 2.3 b1 ohm

Legt an bzw. ersetzt:
- seite/dateien/<Buch>/<Kürzel>/OHM_Training_1-4.pdf      (Ziel von <Kürzel>-t: alle Trainings in einem PDF, seit v2.3)
- seite/loesungen/<Buch>/<Kürzel>/index.html          (Ziel von <Kürzel>-l1, Sprungmarken #buch, #t1-2-3-3 …)
- seite/grafik/<Buch>/<Kürzel>/<Name>/index.html      (Ziel von <Kürzel>-g<n> bzw. -t<n>-g<n>: Grafik groß, zoombar)
Die Grafiken werden aus dem fertigen Buch- bzw. Trainings-HTML geschnitten (Links mit data-grafik="1"),
damit online genau dieselbe Grafik erscheint wie im Buch.
"""
import html
import re
import shutil
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
SEITE = WURZEL / "seite"

GRAFIK_SEITE = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=8, user-scalable=yes">
<meta name="robots" content="noindex">
<title>{titel} – Grafik groß</title>
<style>
  body {{ margin:0; font-family:Inter, system-ui, -apple-system, "Segoe UI", sans-serif; color:#2b2f36; background:#fff; }}
  header {{ background:#0e5d66; color:#fff; padding:12px 16px 10px; }}
  header .k {{ font-size:12px; font-weight:800; color:#f4c400; }}
  header h1 {{ font-size:18px; margin:2px 0 0; line-height:1.25; }}
  .bild {{ padding:12px; }}
  .bild svg {{ width:100%; height:auto; display:block; max-width:1100px; margin:0 auto; }}
  p {{ font-size:13px; color:#4a5465; padding:0 16px; }}
</style>
</head>
<body>
<header><div class="k">GRAFIK GROSS</div><h1>{titel}</h1></header>
<div class="bild">{svg}</div>
<p>Mit zwei Fingern kannst du die Grafik vergrößern.</p>
</body>
</html>
"""


def grafiken(datei):
    """Liefert (Name, Titel, SVG) für jede antippbare Grafik in einem fertigen Kapitel- oder Trainings-HTML."""
    h = datei.read_text(encoding="utf-8")
    for m in re.finditer(r'<a href="(?P<href>[^"]+)"(?P<attr>[^>]*data-grafik="1"[^>]*)>(?P<inner><svg.*?</svg>)\s*</a>', h, flags=re.S):
        name = m.group("href").rstrip("/").rsplit("/", 1)[-1]
        # Text vor der Grafik ohne SVG/Bilder, Elemente durch „|“ getrennt; der letzte Beispieltitel davor gilt
        # (seit Layout v2.0 steht die Grafik rechts neben dem Text, also nach dem Titel).
        vor = re.sub(r"<svg.*?</svg>|<img[^>]*>", " ", h[:m.start()], flags=re.S)
        vor = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "|", vor)))
        vor = re.sub(r"[| ]*\|[| ]*", "|", vor)
        t = re.findall(r"(Beispiel OHM (?:T\d-)?\d+)\|· ?([^|]{2,60})", vor)
        mb = max(vor.rfind("Musterbeispiel"), vor.rfind("Rechenbeispiel"))
        if t and vor.rfind(t[-1][0]) > mb:
            titel = f"{t[-1][0]} · {t[-1][1].strip()}"
        else:
            titel = "Rechenbeispiel" if mb >= 0 else "Grafik"
        yield name, titel, m.group("inner")


def main(ordner, version, buch, kuerzel):
    ordner = Path(ordner)
    ziel_dateien = SEITE / "dateien" / buch / kuerzel
    ziel_dateien.mkdir(parents=True, exist_ok=True)
    tr = next((ordner / "Trainings").glob(f"{kuerzel.upper()}_Training_1-*_v{version}.pdf"))
    ziel_tr = ziel_dateien / tr.name.replace(f"_v{version}", "")
    shutil.copy(tr, ziel_tr)
    print("Trainings ->", ziel_tr)

    loes = next((ordner / "Loesungen").glob(f"Loesungen_*_v{version}.html"))
    ziel_loes = SEITE / "loesungen" / buch / kuerzel
    ziel_loes.mkdir(parents=True, exist_ok=True)
    h = loes.read_text(encoding="utf-8")
    if 'name="viewport"' not in h:
        h = h.replace("<head>", '<head>\n<meta name="viewport" content="width=820">\n<meta name="robots" content="noindex">', 1)
    (ziel_loes / "index.html").write_text(h, encoding="utf-8")
    print("Lösungen ->", ziel_loes)

    quellen = sorted(ordner.glob(f"*_v{version}.html")) + sorted((ordner / "Trainings").glob(f"{kuerzel.upper()}_Training_*_v{version}.html"))
    n = 0
    for q in quellen:
        for name, titel, svg in grafiken(q):
            zg = SEITE / "grafik" / buch / kuerzel / name.split("-", 1)[1]
            zg.mkdir(parents=True, exist_ok=True)
            svg = re.sub(r'(<svg[^>]*?)\swidth="[^"]*"', r"\1", svg, count=1)
            svg = re.sub(r'(<svg[^>]*?)\sheight="[^"]*"', r"\1", svg, count=1)
            (zg / "index.html").write_text(GRAFIK_SEITE.format(titel=html.escape(titel), svg=svg), encoding="utf-8")
            n += 1
            print("Grafik", name, "·", titel)
    print(n, "Grafiken übernommen.")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(1)
    main(*sys.argv[1:])
