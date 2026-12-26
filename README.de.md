<p align="center"><img src="bodyweave/bodyweave.svg" width="96" alt=""></p>

# Bodyweave

[English](README.md) · [Français](README.fr.md) · **Deutsch**

Bodyweave überträgt Final-Fantasy-XIV-Outfits **von einem weiblichen Körper auf einen anderen**: Bibo+, Rue+, YAB+, Tre+, LavaBod+ und viele seltenere. Es funktioniert für alle Völker, die diese Körper verwenden, also für alle außer Lalafell. Es liest ein Penumbra-Paket (`.pmp`), passt das Outfit an den gewählten Körper an und erstellt ein neues Paket. Blender oder 3D-Kenntnisse sind nicht nötig.

> [!WARNING]
> **Dies ist eine Alpha-Version.** Die Umwandlungen wurden am Bildschirm und durch automatische Tests geprüft, aber **noch nicht im Spiel**. Rechne mit Fehlern und sieh dir das Ergebnis in Bewegung an, bevor du es verwendest.
>
> Wenn sich ein Outfit nicht oder nur schlecht umwandeln lässt, [schick mir den Link zum Mod](https://github.com/Rootcaster/Bodyweave/issues/new?template=mod.yml). Bitte den Link zur Mod-Seite, nicht die Datei.

![Die Liste der Körper](images/bodies-de.png)

## Was du brauchst

- Final Fantasy XIV und [Penumbra](https://github.com/xivdev/Penumbra).
- Den Zielkörper, in Penumbra installiert oder als Datei.
- Am besten auch den Körper, für den das Outfit gemacht wurde. Fehlt er, lernt Bodyweave seine Form aus der Haut im Outfit, was weniger genau ist.

Bodyweave enthält keine Körper, keine Mods und keine Spieldateien.

## Die Körper

Die Seite **Körper** listet 51 weibliche Körper mit einem farbigen Punkt auf:

| Punkt | Bedeutung |
|---|---|
| 🟢 Bereit | Installiert und eingelesen: Du kannst darauf umwandeln. |
| 🟡 Zum Herunterladen | Nicht auf deinem Computer. **Seite öffnen** führt zur Seite des Autors. |
| 🔴 Nicht gefunden | Manche Outfits nennen ihn, aber es wurde keine Seite gefunden. |

Auch ein Körper, der nicht in der Liste steht, kann funktionieren: Installiere ihn in Penumbra und klicke auf **Meine Körper neu einlesen**, oder nutze **Körper aus Datei hinzufügen…**.

Umwandlungen auf diese Körper wurden bereits ausprobiert: Rue+, YAB+, Tre+, Bibo+, LavaBod+ (mit LaRue), Neolithe, Muse+, Dionys, Pythia 3, Rox+, Citrus+, Rosehip+, Rosaline und Uranus Redux.

## Ein Outfit umwandeln

1. **Erster Start.** Prüfe die beiden gefundenen Ordner (Penumbra-Mods und Spiel) und klicke auf **Körper einlesen**.
2. **Mod öffnen.** Wähle ihn in der Bibliothek, klicke auf **Mod öffnen** oder ziehe eine `.pmp`- oder `.zip`-Datei ins Fenster. Klicke dann auf **Konvertierung vorbereiten**.
3. **Ausgangsversion wählen**, falls der Mod mehrere anbietet. Die empfohlene ist schon ausgewählt. **Besten Körper finden** vergleicht bis zu vier davon; das dauert einige Minuten.
4. **Neuen Körper wählen** und eine oder mehrere Brustgrößen ankreuzen. Die Beine folgen der Variante der Brust (LaRue, Yiggle).
5. **Umwandeln.** Links ist das Original, rechts das Ergebnis. Zweifelhafte Stellen werden angezeigt.
6. **Paket exportieren** und in Penumbra importieren. Auch der neue Körper muss dort aktiv sein, mit derselben Brustgröße wie das Outfit.

Wenn du im Spiel einen Fehler siehst, öffne **Meine Projekte** und klicke auf **Ich habe im Spiel einen Fehler gesehen**: Du machst dort weiter, wo du aufgehört hast.

## Einen Fehler beheben

**Einfacher Modus.** Klicke auf **Etwas stimmt nicht**, dann auf die Stelle, und wähle den passenden Satz. Bodyweave zeigt mehrere Versionen und du behältst das beste Bild.

**Erweiterter Modus.** Fünfzehn Werkzeuge, jedes mit einer Zeichnung seiner Wirkung. Alles lässt sich rückgängig machen, und deine Korrekturen gelten für alle Brustgrößen.

## So funktioniert es

1. **Körper erkennen.** Die Haut im Outfit wird Punkt für Punkt mit deinen Körpern verglichen.
2. **Beide Körper zuordnen.** Körper mit gleich aufgebauter Haut werden exakt zugeordnet, die anderen anhand ihrer Form.
3. **Stoff bewegen.** Enger Stoff folgt dem Körper und bleibt über der Brust gespannt. Weiter Stoff wie ein Rock behält seinen Fall. Schmuck und Schnallen bleiben starr.
4. **Prüfen und reparieren.** Bodyweave sucht nach durchscheinender Haut, sich durchdringenden Kleidungsstücken, zerknittertem Stoff und Säumen unter den Füßen und behebt, was es kann.
5. **Neues Paket schreiben.** Der ursprüngliche Mod wird nie verändert und ein vorhandenes Paket nie überschrieben.

Völker, für die der Autor dasselbe Modell verwendet, erhalten das umgewandelte. Völker mit eigenem Modell kehren zum gemeinsamen, umgewandelten Modell zurück.

Alles läuft auf deinem Computer. Bodyweave sendet nichts ins Internet; die Links öffnen nur deinen Browser.

## Grenzen

- Nur weibliche Körper. Männliche Körper und Lalafell werden nicht unterstützt.
- Noch nichts wurde im Spiel bestätigt, und die Windows-Version wurde nur automatisch geprüft.
- Ohrringe werden nicht umgewandelt. Halsketten, Armbänder und Ringe schon.
- Die Prüfung verwendet eine Ruhepose. Fehler in Bewegung sieht man nur im Spiel.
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
python -m bodyweave --convert outfit.pmp --body "LavaBod+" --chest "Teardrop,Omoi" --output "outfit LavaBod.pmp"
```

</details>

## Autoren respektieren

Ein umgewandeltes Outfit bleibt das Werk seines Autors. Behalte es für dich, außer der Autor erlaubt das Teilen. Dasselbe gilt für die Körper: Lade sie von den Seiten ihrer Autoren herunter.

## Transparenz

Bodyweave entsteht durch Vibe Coding mit Claude und Codex.

## Lizenz

[MIT](LICENSE), © 2026 RootCaster. Die Pakete enthalten Python, NumPy, PyOpenGL, Pillow und Qt for Python (LGPL), jeweils unter eigener Lizenz.

Fan-Projekt ohne Verbindung zu Square Enix, Penumbra oder den Autoren der Körper. FINAL FANTASY XIV © SQUARE ENIX.
