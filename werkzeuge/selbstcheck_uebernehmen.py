"""Übernimmt einen Selbstcheck aus dem Vault (MasterBrain) in die Website.

Der Selbstcheck wird im Vault gebaut (Selbstcheck_und_Raetsel/Quellen/app.py). Dieses Skript macht daraus die
öffentliche Fassung: interne Hinweise für Michael und die Zeile „automatisch aus …“ fallen weg, die Kapitelnummer
steht nicht in der Seite (sie verschiebt sich vor dem Druck noch – Adressen laufen über das Themenkürzel).

Aufruf:  python werkzeuge/selbstcheck_uebernehmen.py <Vault-HTML> <buch> <themenkuerzel>
Beispiel: python werkzeuge/selbstcheck_uebernehmen.py Selbstcheck_Prototyp_Ohmsches_Gesetz.html b1 ohm
Ergebnis: seite/selbstcheck/<buch>/<themenkuerzel>/index.html  →  https://elektrofit.at/selbstcheck/b1/ohm/#d1

Die Kurzadressen für die QR-Codes (b1/ohm-q1 …) stehen in links.csv und zeigen auf diese Seite mit Sprungmarke #d<Nr>.
"""
import re
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent

INFO_NEU = '<div class="info">Tippe ein Spiel an. Dein Fortschritt wird nur auf diesem Gerät gespeichert.</div>'


def oeffentlich(t):
    # interner Hinweis oben auf der Übersicht
    t, n = re.subn(r'<div class="info"><b>Prototyp für Michael:</b>.*?</div>', INFO_NEU, t, flags=re.S)
    if n != 1:
        sys.exit('Hinweis „Prototyp für Michael“ nicht gefunden – Vorlage geändert? Skript anpassen.')
    # Zeile „D1 · automatisch aus: …“ unter jedem Spiel ausblenden
    t = t.replace('</style>', '.meta{display:none}\n</style>', 1)
    # CSS-Kommentar mit Verweis auf die Vault-Regeln entfernen
    t = re.sub(r'/\* Farbschema.*?\*/\s*', '', t, count=1, flags=re.S)
    # Kapitelnummer weg (z. B. „2.5 Ohmsches Gesetz“ → „Ohmsches Gesetz“)
    t = re.sub(r'(Selbstcheck · |<div class="k">)\d+\.\d+ ', r'\1', t)
    t = re.sub(r"fillText\('\d+\.\d+ ", "fillText('", t)
    t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex">', 1)
    for rest in ('Prototyp', 'Michael', 'Ideenliste', 'Regeln_'):
        if rest in t:
            sys.exit(f'„{rest}“ steht noch in der Seite – bitte prüfen.')
    return t


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    quelle, buch, kuerzel = sys.argv[1:]
    if not re.fullmatch(r'b\d+', buch) or not re.fullmatch(r'[a-z0-9-]+', kuerzel):
        sys.exit('Buch wie „b1“, Themenkürzel nur a–z, 0–9, -')
    t = oeffentlich(Path(quelle).read_text(encoding='utf-8'))
    ziel = WURZEL / 'seite' / 'selbstcheck' / buch / kuerzel / 'index.html'
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(t, encoding='utf-8')
    print(f'{ziel.relative_to(WURZEL)} geschrieben ({len(t)} Zeichen).')
