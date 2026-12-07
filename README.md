# elektrofit.at

Öffentliche Website und Kurzadressen für die Elektrotechnik-Bücher.
Jeder QR-Code im Buch zeigt auf eine Kurzadresse dieser Domain, z. B. `https://elektrofit.at/b1/test`.
Die Kurzadresse leitet zum eigentlichen Ziel weiter (Video, PDF, Quiz). Ändert sich ein Ziel,
wird nur die Liste geändert – der gedruckte QR-Code bleibt gültig.

## Aufbau
| Datei / Ordner | Zweck |
|---|---|
| `links.csv` | **Weiterleitungsliste** – eine Zeile je Kurzadresse: `kurzadresse,ziel,beschreibung` |
| `seite/` | Startseite und Fehlerseite |
| `werkzeuge/baue_seite.py` | baut aus `seite/` und `links.csv` die Website (`_site/`) und prüft das Schema |
| `seite/selbstcheck/b<Buch>/<Kürzel>/` | digitale Selbstchecks je Thema (statisch, laufen nur im Browser) |
| `werkzeuge/selbstcheck_uebernehmen.py` | übernimmt einen Selbstcheck aus dem Vault als öffentliche Fassung |
| `werkzeuge/pruefe_links.py` | prüft, ob alle Ziele erreichbar sind |
| `.github/workflows/seite.yml` | baut und veröffentlicht die Seite bei jeder Änderung auf `main` |
| `.github/workflows/linkpruefung.yml` | prüft jeden Montag alle Ziele; tote Links → E-Mail von GitHub |

## Regeln für Kurzadressen
- Jedes Buch hat einen eigenen Bereich: `b1/…` für Buch 1, `b2/…` für Buch 2 usw.
- Nur Kleinbuchstaben, Ziffern und Bindestriche.
- Samt `https://elektrofit.at/` höchstens 62 Zeichen (QR-Größe B10).
- Eine Kurzadresse, die einmal gedruckt wurde, wird **nie** gelöscht oder neu vergeben – nur ihr Ziel darf sich ändern.

## Selbstchecks
- Je Thema eine Seite `selbstcheck/b<Buch>/<Themenkürzel>/`; jedes Spiel ist per Sprungmarke `#d<Nr>` direkt erreichbar.
- Kurzadressen nach dem Schema `b<Buch>/<Kürzel>-q<Nr>` (Buch) bzw. `b<Buch>/<Kürzel>-t<Training>-q<Nr>` (Training), durchnummeriert in der Reihenfolge im Kapitel bzw. Training.
- Kein Server, kein Konto: Fortschritt (z. B. Stempel) speichert nur der Browser des Geräts.
