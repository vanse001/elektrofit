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
| `werkzeuge/pruefe_links.py` | prüft, ob alle Ziele erreichbar sind |
| `.github/workflows/seite.yml` | baut und veröffentlicht die Seite bei jeder Änderung auf `main` |
| `.github/workflows/linkpruefung.yml` | prüft jeden Montag alle Ziele; tote Links → E-Mail von GitHub |

## Regeln für Kurzadressen
- Jedes Buch hat einen eigenen Bereich: `b1/…` für Buch 1, `b2/…` für Buch 2 usw.
- Nur Kleinbuchstaben, Ziffern und Bindestriche.
- Samt `https://elektrofit.at/` höchstens 62 Zeichen (QR-Größe B10).
- Eine Kurzadresse, die einmal gedruckt wurde, wird **nie** gelöscht oder neu vergeben – nur ihr Ziel darf sich ändern.
