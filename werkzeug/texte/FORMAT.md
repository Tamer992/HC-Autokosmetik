# Textdateien der Unterseiten

Jede Seite beginnt mit `=== pfad/ | Name aus Cans Liste`. Darunter Kopfzeilen (Feld, Leerzeichen, Wert), dann Abschnitte mit `## Abschnitt | Überschrift | Dachzeile`.

- `titel` höchstens 60 Zeichen, `text` höchstens 160, `worte` fünf Suchwörter für Rank Math, `h1` 5 bis 10 Wörter, `*betont*`
- `motiv`: `schieber schaden schwarz [x y vergrößerung]`, `karte` oder `Pexels-ID | Bildtext | Lage`
- `objekt`: `ID | Bildtext | x y, x y, x y, x y` (Punkte in % des 4:5-Ausschnitts), `nah`: `ID | Bildtext | Lage`, `bilder`: fünf IDs für den Ablauf
- Ortsseiten: Feld `ort`, `objekt` ohne Punkte oder weglassen (dann Lupe mit drei Schäden)
- `+ Titel: Text` = Punkt oder Schritt, `+ (Ort) Titel: Text` = Schritt auf Ortsseiten, `? Frage` und Antwort in der nächsten Zeile
- `[[Name]]` oder `[[Name|Text]]` = Link
- `aufbau`: Reihenfolge der Bausteine aus `werkzeug/aufbauten.py` (Start zuerst, `fragen_*` zuletzt). Felder dazu: `start`, `bild`, `breit` (`ID | Bildtext | Lage`), `bilder` (fünf IDs), `drei` (drei IDs), `rolle` (drei Felgenfarben), `regler` (vorher nachher), `bogen` und `nabe` (Felgenfarbe), `platten`, `ortsfoto`. Felgenfarben sind die Namen in `bilder/felge-*.webp`
- Jedes Foto zeigt das, was die Überschrift nennt, und der Bildtext beschreibt das Foto

Textregeln: kurz und direkt, keine Weichmacher, keine Gedankenstriche, keine künstlichen Gegensätze, nichts erfinden, Fehlendes als `[ERGÄNZEN: …]`. Keine Preise, Jahre, Fahrzeiten, Garantien. Abholung nur für Felgen. Pkw-Felgen: Abdrehen, Pulver über 100 °C, Strahlen, thermisches Entlacken, Schweißen und Richten sind laut Richtlinie nicht vorgesehen, das steht in den Fragen der betroffenen Seiten.

Wörter je Abschnitt prüft `bauen.py`: Einleitung 35–60, Beschreibung 115–170, Vorteile 85–130, Ablauf 115–170, Kosten 55–100, Warum 55–85, Einzugsgebiet 45–70, Fragen 170–285, Kontakt 20–35, zusammen 770–1230.
