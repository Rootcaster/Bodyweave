<p align="center"><img src="bodyweave/bodyweave.svg" width="96" alt=""></p>

# Bodyweave

**English** · [Français](README.fr.md) · [Deutsch](README.de.md)

[Website](https://rootcaster.github.io/Bodyweave/) · [Download](https://github.com/Rootcaster/Bodyweave/releases)

Bodyweave moves Final Fantasy XIV outfits **from one body to another**. For women: Bibo+, Rue+, YAB+, Tre+, LavaBod+ and many rarer ones. For men: TBSE, TBSE-X, TBSE-Q, Bara and others. For Roegadyn and Hrothgar men: the shapes of HR3. It works for every race except Lalafell. It reads a Penumbra pack (`.pmp`), fits the outfit to the body you choose, and creates a new pack. You do not need Blender or any 3D knowledge.

> [!WARNING]
> **Still in development.** Expect defects, and look at the result in motion before using it.
>
> If an outfit does not convert, or converts badly, [send me the link to the mod](https://github.com/Rootcaster/Bodyweave/issues/new?template=mod.yml). Please send the link to the mod page, not the mod file.

![The list of bodies](images/bodies-en.png)

## What you need

- Final Fantasy XIV and [Penumbra](https://github.com/xivdev/Penumbra).
- The body you want to convert to, installed in Penumbra or available as a file.
- The body the outfit was made for, preferably. If it is missing, Bodyweave learns its shape from the skin contained in the outfit, which is less precise.

Bodyweave contains no body, no mod and no game file.

## The bodies

The **Bodies** page lists 62 bodies with a coloured dot:

| Dot | Meaning |
|---|---|
| 🟢 Ready | Installed and read: you can convert to it. |
| 🟡 To download | Not on your computer. **Open its page** takes you to its author’s page. |
| 🔴 Not found | Some outfits name it, but no page was found. |

A body that is not in the list can work too: install it in Penumbra, then click **Read my bodies again**, or use **Add a body from a file…**.

## Convert an outfit

1. **First start.** Check the two folders Bodyweave found (Penumbra mods and the game), then click **Read the bodies**.
2. **Open a mod.** Pick it in the library, click **Open a mod**, or drop a `.pmp`, `.ttmp2` or `.zip` file into the window. A mod installed in Penumbra works too: click **Mods installed in Penumbra**, or drop its folder. It is only read. Then click **Set up conversion**.
3. **Choose the version to start from**, if the mod offers several. The recommended one is already selected.
4. **Choose the new body** and tick one or more sizes for the chest and for the legs. A dress or a long coat depends on both: Penumbra then shows a single menu with the pairs, and the conversion takes longer. The legs follow the variant of the chest (LaRue, Yiggle).
5. **Convert.** The original is on the left, the result on the right.
6. **Export the pack** and import it into Penumbra. The new body must be enabled there too, and its chest and legs must match those of the outfit.

If you see a problem in game, open **My projects** and click **I saw a problem in game**: your work resumes where you left it.

## Adjust the outfit

**Mod options**, on the left: tick or untick the options the author built into the outfit. This only changes the preview; they all stay available in Penumbra.

**Workshop**, on the right: click a part of the outfit or pick it in the list, then choose one of the 28 tools. They are sorted in four groups (Transform, Tailoring, Sculpt, Fit and layers) and there is a search box. Look at the preview, then apply it. You can undo everything, and your corrections apply to every size you chose, unless you tick “Only …” for the one you are looking at.

## How it works

1. **Recognise the body.** The skin contained in the outfit is compared, point by point, with the bodies you have.
2. **Match the two bodies.** Bodies that share the same skin layout are matched exactly; the others are matched by their shape.
3. **Move the fabric.** Close-fitting fabric follows the body and stays stretched over the chest. Loose fabric, such as a skirt, keeps its fall. Jewels and buckles stay rigid.
4. **Write a new pack.** The original mod is never changed, and an existing pack is never overwritten.

Races for which the author uses the same model receive the converted one. Races with a model of their own go back to the common, converted model.

Everything runs on your computer. None of your files leave it. Once a day, Bodyweave asks GitHub whether there is a new version: you can turn this off in the settings. The Flatpak has no internet access, so it never asks.

## Limits

- Choose any installed target body except Lalafell. Check the fit in game when switching between body types.
- Earrings are not converted. Necklaces, bracelets and rings are.
- The preview can play some of the game’s animations, but long fabrics do not swing there. Check the result in game too.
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
python -m bodyweave --convert outfit.pmp --body "LavaBod+" --chest "Teardrop,Omoi" --legs "Gen A,Small - Gen A" --output "outfit LavaBod.pmp"
```

</details>

## Respect the authors

A converted outfit is still the work of its author. Keep it for yourself unless the author allows sharing. The same goes for the bodies: download them from their authors’ pages.

## Transparency

Bodyweave is made by vibe coding, with Claude and Codex.

## Licence

[MIT](LICENSE), © 2026 RootCaster. The packages include Python, NumPy, PyOpenGL, Pillow and Qt for Python (LGPL), each under its own licence.

Fan project, not affiliated with Square Enix, Penumbra or the authors of the bodies. FINAL FANTASY XIV © SQUARE ENIX.
