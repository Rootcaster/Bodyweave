<p align="center"><img src="bodyweave/bodyweave.svg" width="96" alt=""></p>

# Bodyweave

**English** · [Français](README.fr.md) · [Deutsch](README.de.md)

Bodyweave moves Final Fantasy XIV outfits **from one female body to another**: Bibo+, Rue+, YAB+, Tre+, LavaBod+ and many rarer ones. It works for every race that uses these bodies, so all of them except Lalafell. It reads a Penumbra pack (`.pmp`), fits the outfit to the body you choose, and creates a new pack. You do not need Blender or any 3D knowledge.

> [!WARNING]
> **This is an alpha.** Conversions have been checked on screen and by automatic tests, but **not yet in game**. Expect defects, and look at the result in motion before using it.
>
> If an outfit does not convert, or converts badly, [send me the link to the mod](https://github.com/Rootcaster/Bodyweave/issues/new?template=mod.yml). Please send the link to the mod page, not the mod file.

![The list of bodies](images/bodies-en.png)

## What you need

- Final Fantasy XIV and [Penumbra](https://github.com/xivdev/Penumbra).
- The body you want to convert to, installed in Penumbra or available as a file.
- The body the outfit was made for, preferably. If it is missing, Bodyweave learns its shape from the skin contained in the outfit, which is less precise.

Bodyweave contains no body, no mod and no game file.

## The bodies

The **Bodies** page lists 51 female bodies with a coloured dot:

| Dot | Meaning |
|---|---|
| 🟢 Ready | Installed and read: you can convert to it. |
| 🟡 To download | Not on your computer. **Open its page** takes you to its author’s page. |
| 🔴 Not found | Some outfits name it, but no page was found. |

A body that is not in the list can work too: install it in Penumbra, then click **Read my bodies again**, or use **Add a body from a file…**.

Conversions to these bodies have been tried so far: Rue+, YAB+, Tre+, Bibo+, LavaBod+ (with LaRue), Neolithe, Muse+, Dionys, Pythia 3, Rox+, Citrus+, Rosehip+, Rosaline and Uranus Redux.

## Convert an outfit

1. **First start.** Check the two folders Bodyweave found (Penumbra mods and the game), then click **Read the bodies**.
2. **Open a mod.** Pick it in the library, click **Open a mod**, or drop a `.pmp` or `.zip` file into the window. Then click **Set up conversion**.
3. **Choose the version to start from**, if the mod offers several. The recommended one is already selected. **Find the best body** compares up to four of them for you; it takes a few minutes.
4. **Choose the new body** and tick one or more chest sizes. The legs follow the variant of the chest (LaRue, Yiggle).
5. **Convert.** The original is on the left, the result on the right. Doubtful spots are pointed out.
6. **Export the pack** and import it into Penumbra. The new body must be enabled there too, and its chest size must match the one of the outfit.

If you see a problem in game, open **My projects** and click **I saw a problem in game**: your work resumes where you left it.

## Fix a problem

**Simple mode.** Click **Something is wrong**, click the spot, then choose the sentence that describes it. Bodyweave shows several versions and you pick the best picture.

**Advanced mode.** Fifteen tools, each with a drawing of what it does. You can undo everything, and your corrections apply to every chest size.

## How it works

1. **Recognise the body.** The skin contained in the outfit is compared, point by point, with the bodies you have.
2. **Match the two bodies.** Bodies that share the same skin layout are matched exactly; the others are matched by their shape.
3. **Move the fabric.** Close-fitting fabric follows the body and stays stretched over the chest. Loose fabric, such as a skirt, keeps its fall. Jewels and buckles stay rigid.
4. **Check and repair.** Bodyweave looks for skin showing through, garments clipping, crumpled fabric and hems below the feet, and fixes what it can.
5. **Write a new pack.** The original mod is never changed, and an existing pack is never overwritten.

Races for which the author uses the same model receive the converted one. Races with a model of their own go back to the common, converted model.

Everything runs on your computer. Bodyweave sends nothing over the internet; the links only open your browser.

## Limits

- Female bodies only. Male bodies and Lalafell are not covered.
- Nothing has been validated in game yet, and the Windows version has only been checked automatically.
- Earrings are not converted. Necklaces, bracelets and rings are.
- The check uses a resting pose. Problems that appear during movement can only be seen in game.
- Under a large chest, fabric may look a little tighter than in a version made by hand. Very layered outfits often need corrections.

## Install

Python is the simplest way for now: see below. GitHub also builds `Bodyweave.exe` (Windows), an AppImage and a Flatpak (Linux) for each version, on the [releases page](https://github.com/Rootcaster/Bodyweave/releases). The Windows program is not signed, so SmartScreen may warn you.

<details>
<summary>Run from source, or from the command line</summary>

Python 3.12 or newer:

```bash
pip install -r requirements.txt
python -m bodyweave
```

Without a window:

```bash
python -m bodyweave --prepare --mods "path/to/penumbra mods" --game "path/to/FINAL FANTASY XIV"
python -m bodyweave --list-bodies
python -m bodyweave --convert outfit.pmp --body "LavaBod+" --chest "Teardrop,Omoi" --output "outfit LavaBod.pmp"
```

</details>

## Respect the authors

A converted outfit is still the work of its author. Keep it for yourself unless the author allows sharing. The same goes for the bodies: download them from their authors’ pages.

## Transparency

Bodyweave is made by vibe coding, with Claude and Codex.

## Licence

[MIT](LICENSE), © 2026 RootCaster. The packages include Python, NumPy, PyOpenGL, Pillow and Qt for Python (LGPL), each under its own licence.

Fan project, not affiliated with Square Enix, Penumbra or the authors of the bodies. FINAL FANTASY XIV © SQUARE ENIX.
