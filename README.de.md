<p align="center"><img src="bodyweave/bodyweave.svg" width="96" alt=""></p>

# Bodyweave

[English](README.md) · [Français](README.fr.md) · **Deutsch**

[Website](https://rootcaster.github.io/Bodyweave/) · [Herunterladen](https://github.com/Rootcaster/Bodyweave/releases)

Bodyweave überträgt Final-Fantasy-XIV-Outfits **von einem Körper auf einen anderen**. Für Frauen: Bibo+, Rue+, YAB+, Tre+, LavaBod+ und viele seltenere. Für Männer: TBSE, TBSE-X, TBSE-Q, Bara und andere. Für männliche Roegadyn und Hrothgar: die Formen von HR3. Es funktioniert für alle Völker außer Lalafell. Es liest ein Penumbra-Paket (`.pmp`), passt das Outfit an den gewählten Körper an und erstellt ein neues Paket. Blender oder 3D-Kenntnisse sind nicht nötig.

> [!WARNING]
> **Noch in Entwicklung.** Rechne mit Fehlern und sieh dir das Ergebnis in Bewegung an, bevor du es verwendest.
>
> Wenn sich ein Outfit nicht oder nur schlecht umwandeln lässt, [schick mir den Link zum Mod](https://github.com/Rootcaster/Bodyweave/issues/new?template=mod.yml). Bitte den Link zur Mod-Seite, nicht die Datei.

![Die Liste der Körper](images/bodies-de.png)

## Was du brauchst

- Final Fantasy XIV und [Penumbra](https://github.com/xivdev/Penumbra).
- Den Zielkörper, in Penumbra installiert oder als Datei.
- Am besten auch den Körper, für den das Outfit gemacht wurde. Fehlt er, lernt Bodyweave seine Form aus der Haut im Outfit, was weniger genau ist.

Bodyweave enthält keine Körper, keine Mods und keine Spieldateien.

## Die Körper

Die Seite **Körper** listet 62 Körper mit einem farbigen Punkt auf:

| Punkt | Bedeutung |
|---|---|
| 🟢 Bereit | Installiert und eingelesen: Du kannst darauf umwandeln. |
| 🟡 Zum Herunterladen | Nicht auf deinem Computer. **Seite öffnen** führt zur Seite des Autors. |
| 🔴 Nicht gefunden | Manche Outfits nennen ihn, aber es wurde keine Seite gefunden. |

Auch ein Körper, der nicht in der Liste steht, kann funktionieren: Installiere ihn in Penumbra und klicke auf **Meine Körper neu einlesen**, oder nutze **Körper aus Datei hinzufügen…**.

## Ein Outfit umwandeln

1. **Erster Start.** Prüfe die beiden gefundenen Ordner (Penumbra-Mods und Spiel) und klicke auf **Körper einlesen**.
2. **Mod öffnen.** Wähle ihn in der Bibliothek, klicke auf **Mod öffnen** oder ziehe eine `.pmp`-, `.ttmp2`- oder `.zip`-Datei ins Fenster. Ein in Penumbra installierter Mod geht auch: Klicke auf **In Penumbra installierte Mods** oder zieh seinen Ordner hinein. Er wird nur gelesen. Klicke dann auf **Konvertierung vorbereiten**.
3. **Ausgangsversion wählen**, falls der Mod mehrere anbietet. Die empfohlene ist schon ausgewählt.
4. **Neuen Körper wählen** und eine oder mehrere Größen für Brust und Beine ankreuzen. Ein Kleid oder ein langer Mantel hängt von beidem ab: Penumbra zeigt dann ein einziges Menü mit den Kombinationen, und die Umwandlung dauert länger. Die Beine folgen der Variante der Brust (LaRue, Yiggle).
5. **Umwandeln.** Links ist das Original, rechts das Ergebnis.
6. **Paket exportieren** und in Penumbra importieren. Auch der neue Körper muss dort aktiv sein, mit derselben Brust und denselben Beinen wie das Outfit.

Wenn du im Spiel einen Fehler siehst, öffne **Meine Projekte** und klicke auf **Ich habe im Spiel einen Fehler gesehen**: Du machst dort weiter, wo du aufgehört hast.

## Das Outfit anpassen

**Mod-Optionen**, links: Aktiviere oder deaktiviere die Optionen, die der Autor eingebaut hat. Das ändert nur die Vorschau; in Penumbra bleiben alle verfügbar.

**Werkstatt**, rechts: Klicke auf ein Teil des Outfits oder wähle es in der Liste und nimm dann eines der 28 Werkzeuge. Sie sind in vier Gruppen sortiert (Transformieren, Schnitt, Modellieren, Passform und Lagen), dazu gibt es ein Suchfeld. Sieh dir die Vorschau an und übernimm sie. Alles lässt sich rückgängig machen, und deine Anpassungen gelten für alle gewählten Brustgrößen, außer du setzt das Häkchen „Nur …“ für die angezeigte.

## So funktioniert es

1. **Körper erkennen.** Die Haut im Outfit wird Punkt für Punkt mit deinen Körpern verglichen.
2. **Beide Körper zuordnen.** Körper mit gleich aufgebauter Haut werden exakt zugeordnet, die anderen anhand ihrer Form.
3. **Stoff bewegen.** Enger Stoff folgt dem Körper und bleibt über der Brust gespannt. Weiter Stoff wie ein Rock behält seinen Fall. Schmuck und Schnallen bleiben starr.
4. **Neues Paket schreiben.** Der ursprüngliche Mod wird nie verändert und ein vorhandenes Paket nie überschrieben.

Völker, für die der Autor dasselbe Modell verwendet, erhalten das umgewandelte. Völker mit eigenem Modell kehren zum gemeinsamen, umgewandelten Modell zurück.

Alles läuft auf deinem Computer. Keine deiner Dateien verlässt ihn. Einmal am Tag fragt Bodyweave bei GitHub nach, ob es eine neue Version gibt: Das lässt sich in den Einstellungen abschalten. Das Flatpak hat keinen Internetzugang und fragt deshalb nie nach.

## Grenzen

- Du kannst jeden installierten Körper außer Lalafell wählen. Prüfe die Passform beim Wechsel zwischen Körperarten im Spiel.
- Ohrringe werden nicht umgewandelt. Halsketten, Armbänder und Ringe schon.
- Die Vorschau kann einige Animationen des Spiels abspielen, lange Stoffe schwingen dort aber nicht mit. Prüfe das Ergebnis auch im Spiel.
- Unter einer großen Brust kann der Stoff etwas enger wirken als in einer von Hand gemachten Version. Outfits mit vielen Schichten brauchen oft Korrekturen.

## Installieren

Am einfachsten geht es im Moment mit Python: siehe unten. GitHub baut außerdem für jede Version `Bodyweave.exe` (Windows), ein AppImage und ein Flatpak (Linux), zu finden auf der [Seite der Versionen](https://github.com/Rootcaster/Bodyweave/releases). Das Windows-Programm ist nicht signiert, daher kann SmartScreen warnen.

<details>
<summary>Aus dem Quellcode oder über die Befehlszeile starten</summary>

Python 3.12 oder neuer:

```bash
pip install -r requirements.txt
python -m bodyweave
```

Ohne Fenster:

```bash
python -m bodyweave --prepare --mods "path/to/penumbra mods" --game "path/to/FINAL FANTASY XIV"
python -m bodyweave --list-bodies
python -m bodyweave --convert outfit.pmp --body "LavaBod+" --chest "Teardrop,Omoi" --legs "Gen A,Small - Gen A" --output "outfit LavaBod.pmp"
```

</details>

## Autoren respektieren

Ein umgewandeltes Outfit bleibt das Werk seines Autors. Behalte es für dich, außer der Autor erlaubt das Teilen. Dasselbe gilt für die Körper: Lade sie von den Seiten ihrer Autoren herunter.

## Transparenz

Bodyweave entsteht durch Vibe Coding mit Claude und Codex.

## Lizenz

[MIT](LICENSE), © 2026 RootCaster. Die Pakete enthalten Python, NumPy, PyOpenGL, Pillow und Qt for Python (LGPL), jeweils unter eigener Lizenz.

Fan-Projekt ohne Verbindung zu Square Enix, Penumbra oder den Autoren der Körper. FINAL FANTASY XIV © SQUARE ENIX.
