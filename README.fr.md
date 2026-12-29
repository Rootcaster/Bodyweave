<p align="center"><img src="bodyweave/bodyweave.svg" width="96" alt=""></p>

# Bodyweave

[English](README.md) · **Français** · [Deutsch](README.de.md)

[Site](https://rootcaster.github.io/Bodyweave/) · [Télécharger](https://github.com/Rootcaster/Bodyweave/releases)

Bodyweave fait passer les tenues de Final Fantasy XIV **d’un corps à un autre**. Pour les femmes : Bibo+, Rue+, YAB+, Tre+, LavaBod+ et beaucoup d’autres plus rares. Pour les hommes : TBSE, TBSE-X, TBSE-Q, Bara et d’autres. Pour les Roegadyns et Hrothgars masculins : les carrures de HR3. Il fonctionne pour toutes les races sauf les Lalafells. Il lit un pack Penumbra (`.pmp`), ajuste la tenue au corps que tu choisis et crée un nouveau pack. Pas besoin de Blender ni de connaissances en 3D.

> [!WARNING]
> **Encore en développement.** Attends-toi à des défauts, et regarde le résultat en mouvement avant de l’utiliser.
>
> Si une tenue ne se convertit pas, ou mal, [envoie-moi le lien du mod](https://github.com/Rootcaster/Bodyweave/issues/new?template=mod.yml). Donne le lien de la page du mod, pas le fichier.

![La liste des corps](images/bodies-fr.png)

## Ce qu’il te faut

- Final Fantasy XIV et [Penumbra](https://github.com/xivdev/Penumbra).
- Le corps d’arrivée, installé dans Penumbra ou disponible en fichier.
- De préférence, le corps pour lequel la tenue a été faite. S’il manque, Bodyweave apprend sa forme grâce à la peau contenue dans la tenue, ce qui est moins précis.

Bodyweave ne contient aucun corps, aucun mod et aucun fichier du jeu.

## Les corps

La page **Corps** liste 62 corps avec une pastille :

| Pastille | Signification |
|---|---|
| 🟢 Prêt | Installé et lu : tu peux convertir vers lui. |
| 🟡 À télécharger | Absent de ton ordinateur. **Ouvrir sa page** mène à la page de son auteur. |
| 🔴 Introuvable | Des tenues le citent, mais aucune page n’a été trouvée. |

Un corps absent de la liste peut aussi fonctionner : installe-le dans Penumbra, puis clique sur **Relire mes corps**, ou passe par **Ajouter un corps depuis un fichier…**.

## Convertir une tenue

1. **Premier lancement.** Vérifie les deux dossiers trouvés par Bodyweave (mods Penumbra et jeu), puis clique sur **Lire les corps**.
2. **Ouvrir un mod.** Choisis-le dans la bibliothèque, clique sur **Ouvrir un mod** ou dépose un fichier `.pmp`, `.ttmp2` ou `.zip` dans la fenêtre. Un mod installé dans Penumbra convient aussi : clique sur **Mods installés dans Penumbra** ou dépose son dossier. Il est seulement lu. Clique ensuite sur **Préparer la conversion**.
3. **Choisir la version de départ**, si le mod en propose plusieurs. La version conseillée est déjà choisie.
4. **Choisir le nouveau corps** et cocher une ou plusieurs tailles de poitrine et de jambes. Une robe ou un long manteau dépend des deux : Penumbra affiche alors un seul menu avec les combinaisons, et la conversion prend plus de temps. Les jambes suivent la variante de la poitrine (LaRue, Yiggle).
5. **Convertir.** L’original est à gauche, le résultat à droite.
6. **Exporter le pack** et l’importer dans Penumbra. Le nouveau corps doit y être activé aussi, avec la même poitrine et les mêmes jambes que la tenue.

Si tu vois un défaut en jeu, ouvre **Mes projets** et clique sur **J’ai vu un défaut en jeu** : ton travail reprend où tu l’avais laissé.

## Retoucher la tenue

**Options du mod**, à gauche : coche ou décoche les options prévues par l’auteur. Cela ne change que l’aperçu ; elles restent toutes disponibles dans Penumbra.

**Atelier**, à droite : clique sur une pièce de la tenue ou choisis-la dans la liste, puis prends un des 28 outils. Ils sont rangés en quatre groupes (Transformer, Coupe, Sculpter, Ajustement et couches), avec un champ de recherche. Regarde l’aperçu, puis applique-le. Tout peut être annulé, et tes retouches valent pour toutes les poitrines choisies, sauf si tu coches « … seulement » pour celle qui est affichée.

## Comment ça marche

1. **Reconnaître le corps.** La peau contenue dans la tenue est comparée, point par point, aux corps que tu possèdes.
2. **Faire correspondre les deux corps.** Les corps dont la peau est organisée de la même façon sont reliés exactement ; les autres le sont d’après leur forme.
3. **Déplacer le tissu.** Le tissu moulant suit le corps et reste tendu sur la poitrine. Le tissu ample, comme une jupe, garde son tombé. Les bijoux et les boucles restent rigides.
4. **Écrire un nouveau pack.** Le mod d’origine n’est jamais modifié, et un pack existant n’est jamais écrasé.

Les races pour lesquelles l’auteur utilise le même modèle reçoivent le modèle converti. Celles qui ont leur propre modèle reviennent au modèle commun converti.

Tout se passe sur ton ordinateur. Aucun de tes fichiers n’en sort. Une fois par jour, Bodyweave demande à GitHub s’il existe une nouvelle version : tu peux le désactiver dans les réglages. Le Flatpak n’a pas accès à internet, il ne le demande donc jamais.

## Limites

- Tu peux choisir n’importe quel corps installé hors Lalafells. Vérifie la coupe en jeu si tu changes de morphologie.
- Les boucles d’oreilles ne sont pas converties. Les colliers, bracelets et bagues le sont.
- L’aperçu peut jouer des animations du jeu, mais les tissus longs n’y balancent pas. Vérifie aussi le résultat en jeu.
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
python -m bodyweave --convert outfit.pmp --body "LavaBod+" --chest "Teardrop,Omoi" --legs "Gen A,Small - Gen A" --output "outfit LavaBod.pmp"
```

</details>

## Respecter les auteurs

Une tenue convertie reste l’œuvre de son auteur. Garde-la pour toi, sauf si l’auteur autorise le partage. C’est pareil pour les corps : télécharge-les depuis la page de leur auteur.

## Transparence

Bodyweave est fait en vibe coding, avec Claude et Codex.

## Licence

[MIT](LICENSE), © 2026 RootCaster. Les paquets contiennent Python, NumPy, PyOpenGL, Pillow et Qt for Python (LGPL), chacun sous sa propre licence.

Projet de fan, sans lien avec Square Enix, Penumbra ou les auteurs des corps. FINAL FANTASY XIV © SQUARE ENIX.
