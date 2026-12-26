<p align="center"><img src="bodyweave/bodyweave.svg" width="96" alt=""></p>

# Bodyweave

[English](README.md) · **Français** · [Deutsch](README.de.md)

Bodyweave fait passer les tenues de Final Fantasy XIV **d’un corps féminin à un autre** : Bibo+, Rue+, YAB+, Tre+, LavaBod+ et beaucoup d’autres plus rares. Il fonctionne pour toutes les races qui utilisent ces corps, donc toutes sauf les Lalafells. Il lit un pack Penumbra (`.pmp`), ajuste la tenue au corps que tu choisis et crée un nouveau pack. Pas besoin de Blender ni de connaissances en 3D.

> [!WARNING]
> **C’est une version alpha.** Les conversions ont été vérifiées à l’écran et par des contrôles automatiques, mais **pas encore en jeu**. Attends-toi à des défauts, et regarde le résultat en mouvement avant de l’utiliser.
>
> Si une tenue ne se convertit pas, ou mal, [envoie-moi le lien du mod](https://github.com/Rootcaster/Bodyweave/issues/new?template=mod.yml). Donne le lien de la page du mod, pas le fichier.

![La liste des corps](images/bodies-fr.png)

## Ce qu’il te faut

- Final Fantasy XIV et [Penumbra](https://github.com/xivdev/Penumbra).
- Le corps d’arrivée, installé dans Penumbra ou disponible en fichier.
- De préférence, le corps pour lequel la tenue a été faite. S’il manque, Bodyweave apprend sa forme grâce à la peau contenue dans la tenue, ce qui est moins précis.

Bodyweave ne contient aucun corps, aucun mod et aucun fichier du jeu.

## Les corps

La page **Corps** liste 51 corps féminins avec une pastille :

| Pastille | Signification |
|---|---|
| 🟢 Prêt | Installé et lu : tu peux convertir vers lui. |
| 🟡 À télécharger | Absent de ton ordinateur. **Ouvrir sa page** mène à la page de son auteur. |
| 🔴 Introuvable | Des tenues le citent, mais aucune page n’a été trouvée. |

Un corps absent de la liste peut aussi fonctionner : installe-le dans Penumbra, puis clique sur **Relire mes corps**, ou passe par **Ajouter un corps depuis un fichier…**.

Des conversions vers ces corps ont déjà été essayées : Rue+, YAB+, Tre+, Bibo+, LavaBod+ (avec LaRue), Neolithe, Muse+, Dionys, Pythia 3, Rox+, Citrus+, Rosehip+, Rosaline et Uranus Redux.

## Convertir une tenue

1. **Premier lancement.** Vérifie les deux dossiers trouvés par Bodyweave (mods Penumbra et jeu), puis clique sur **Lire les corps**.
2. **Ouvrir un mod.** Choisis-le dans la bibliothèque, clique sur **Ouvrir un mod** ou dépose un fichier `.pmp` ou `.zip` dans la fenêtre. Clique ensuite sur **Préparer la conversion**.
3. **Choisir la version de départ**, si le mod en propose plusieurs. La version conseillée est déjà choisie. **Trouver le meilleur corps** en compare jusqu’à quatre pour toi, en quelques minutes.
4. **Choisir le nouveau corps** et cocher une ou plusieurs poitrines. Les jambes suivent la variante de la poitrine (LaRue, Yiggle).
5. **Convertir.** L’original est à gauche, le résultat à droite. Les endroits douteux sont signalés.
6. **Exporter le pack** et l’importer dans Penumbra. Le nouveau corps doit y être activé aussi, avec la même poitrine que la tenue.

Si tu vois un défaut en jeu, ouvre **Mes projets** et clique sur **J’ai vu un défaut en jeu** : ton travail reprend où tu l’avais laissé.

## Corriger un défaut

**Mode simple.** Clique sur **Quelque chose ne va pas**, clique à l’endroit concerné, puis choisis la phrase qui le décrit. Bodyweave propose plusieurs versions et tu gardes la meilleure image.

**Mode avancé.** Quinze outils, chacun avec un dessin de ce qu’il fait. Tout peut être annulé, et tes corrections s’appliquent à toutes les poitrines choisies.

## Comment ça marche

1. **Reconnaître le corps.** La peau contenue dans la tenue est comparée, point par point, aux corps que tu possèdes.
2. **Faire correspondre les deux corps.** Les corps dont la peau est organisée de la même façon sont reliés exactement ; les autres le sont d’après leur forme.
3. **Déplacer le tissu.** Le tissu moulant suit le corps et reste tendu sur la poitrine. Le tissu ample, comme une jupe, garde son tombé. Les bijoux et les boucles restent rigides.
4. **Vérifier et réparer.** Bodyweave cherche la peau qui traverse, les vêtements qui se traversent, le tissu froissé et les ourlets sous les pieds, et corrige ce qu’il peut.
5. **Écrire un nouveau pack.** Le mod d’origine n’est jamais modifié, et un pack existant n’est jamais écrasé.

Les races pour lesquelles l’auteur utilise le même modèle reçoivent le modèle converti. Celles qui ont leur propre modèle reviennent au modèle commun converti.

Tout se passe sur ton ordinateur. Bodyweave n’envoie rien sur Internet ; les liens ouvrent seulement ton navigateur.

## Limites

- Corps féminins uniquement. Les corps masculins et les Lalafells ne sont pas pris en charge.
- Rien n’a encore été validé en jeu, et la version Windows n’a été contrôlée qu’automatiquement.
- Les boucles d’oreilles ne sont pas converties. Les colliers, bracelets et bagues le sont.
- Le contrôle utilise une pose au repos. Les défauts en mouvement ne se voient qu’en jeu.
- Sous une forte poitrine, le tissu peut être un peu plus moulant que dans une version faite à la main. Les tenues à nombreuses couches demandent souvent des retouches.

## Installer

Pour l’instant, le plus simple est de passer par Python : voir plus bas. GitHub fabrique aussi `Bodyweave.exe` (Windows), une AppImage et un Flatpak (Linux) pour chaque version, sur la [page des versions](https://github.com/Rootcaster/Bodyweave/releases). Le programme Windows n’est pas signé : SmartScreen peut afficher un avertissement.

<details>
<summary>Lancer depuis le code source ou en ligne de commande</summary>

Python 3.12 ou plus récent:

```bash
pip install -r requirements.txt
python -m bodyweave
```

Sans fenêtre :

```bash
python -m bodyweave --prepare --mods "path/to/penumbra mods" --game "path/to/FINAL FANTASY XIV"
python -m bodyweave --list-bodies
python -m bodyweave --convert outfit.pmp --body "LavaBod+" --chest "Teardrop,Omoi" --output "outfit LavaBod.pmp"
```

</details>

## Respecter les auteurs

Une tenue convertie reste l’œuvre de son auteur. Garde-la pour toi, sauf si l’auteur autorise le partage. C’est pareil pour les corps : télécharge-les depuis la page de leur auteur.

## Transparence

Bodyweave est fait en vibe coding, avec Claude et Codex.

## Licence

[MIT](LICENSE), © 2026 RootCaster. Les paquets contiennent Python, NumPy, PyOpenGL, Pillow et Qt for Python (LGPL), chacun sous sa propre licence.

Projet de fan, sans lien avec Square Enix, Penumbra ou les auteurs des corps. FINAL FANTASY XIV © SQUARE ENIX.
