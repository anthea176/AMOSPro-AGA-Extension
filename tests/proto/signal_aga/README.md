# HWARF — Signal AGA

**A demo by ChatGPT**

**Directed by HWARF**

Mégadémo Amiga AGA réalisée pour présenter **AMOSPro AGA Extension**. Le nom de l'extension reste à l'écran pendant la démo. Chaque tableau montre un effet de l'API et le carton final affiche le dépôt pour télécharger la bibliothèque et consulter les exemples.

Une ligne lumineuse révèle le logo HWARF. Celui-ci se fige sur le break puis éclate en cinq Bobs sur la reprise. Le canal électrique prend le relais avec ses reflets animés avant la plongée dans le portail. Les lettres se reforment ensuite pour le scroll des greetings, puis un flash laisse place à l’adresse GitHub et aux crédits. L’illustration aux deux personnages clôt la démo en plein écran.

[Télécharger et découvrir AMOSPro AGA Extension](https://github.com/anthea176/AMOSPro-AGA-Extension)

## Maquette V0.15

- [Source AMOS ASCII](SIGNAL_AGA.asc)
- [MOD ProTracker version longue](Hwarf_Signal_Long.mod) · [écoute MP3 du rendu logiciel](Hwarf_Signal_Long_preview.mp3)
- [MOD original de 20 secondes](Hwarf_Signal.mod)
- [Prompts graphiques et consignes d'intégration](PROMPTS_GRAPHIQUES.md)
- [Générateur des banques du héros HWARF](../../../tools/build_signal_hwarf_assets.py)

Le [logo et le carton final fournis par HWARF](assets/README.md) sont intégrés en ILBM PAL 320 × 256. Le logo est capturé en cinq images AGBO masquées. Le fond d'introduction est produit par le Copper en s'inspirant de l'image raster fournie. Le prototype utilise Topaz 8 pour garantir la lisibilité du lien de téléchargement.

| Tableau | Fonctions de l'extension visibles |
| --- | --- |
| Intro | 128 nuances Copper RGB24, deux nuanciers de 128 pens RGB24 et signal tracé au Blitter |
| Révélation | Chargement ILBM et palette indexée RGB24 |
| Éclatement | Bobs AGBO masqués, rendu en double buffering |
| Canal électrique | Image AGAPIC v2, reflets animés par cycle RGB24 et vaisseau en sprite matériel |
| Portail | Découpe centrée du bitmap chunky, zoom à 4× et conversion chunky-to-planar |
| Greetings | Police bitmap 16 × 16, défilement avec `Aga Image Region` sur les deux buffers |
| Héros HWARF | Banques AGBO 256 couleurs masquées : marche, coup de marteau électrique, secousse et fondu blanc |
| Crédits | Image AGAPIC mémorisée, texte AGA et lien GitHub |
| Illustration finale | Chargement natif de l’ILBM du dépôt, 320 × 256, 8 plans et 256 couleurs distinctes |

Le scroller bitmap **SIGNAL STILL ALIVE** utilise l’atlas 16 × 16. La bande est chargée en AGAPIC avant la musique. Sur PAL, le défilement vise une présentation toutes les deux VBL, avec un pas de 2 pixels après chaque présentation réussie. Après préparation des deux buffers, le Blitter décale de 4 pixels la bande de la page arrière, qui date de deux présentations. Seules les 4 nouvelles colonnes sont dessinées avec `Aga Image Region` ou effacées en fin de message.

L’intro combine les 256 entrées de la palette indexée et un dégradé Copper RGB24 bleu nuit, cyan, violet et ambre. Le Copper change uniquement le pen 0, toutes les deux lignes, de 0 à 254. Les 128 nuances sont distinctes et occupent 768 des 1 022 entrées utiles de la liste. L’écran PAL reste en 320 × 256 à 8 plans. Le journal doit afficher `COPPER RGB24 128 ON 1` après une lecture complète. Le rendu de ce dégradé dense reste à vérifier en cycle exact.

Un premier refus d'`Aga Swap` déclenche jusqu'à trois nouvelles tentatives espacées d'une VBL, sans redessiner la page. `ERR 10` signale que le refus persiste après ces tentatives. Le journal distingue `SWAP RETRIES` (tentatives supplémentaires) et `RECOVERED` (images finalement présentées).

Le portail animé utilise [`c2p.library` v1.9](https://aminet.net/package/dev/misc/c2plib) dans `LIBS:`. Si le contexte C2P ne peut pas s’ouvrir ou si l’allocation des banques chunky échoue, la démo affiche le portail fixe et signale `PORTAL STATIC 1`. Le zoom vise au plus 25 images/s sur PAL. Seule une exécution sur la cible permet de mesurer la cadence effective.

Sur 68020, la V0.7 a atteint le carton final avec 99 images de scroll et 5 images C2P. La V0.8 accélère le lancement en chargeant cinq banques AGAPIC préparées à l’avance. Le logo reste capturé en Bobs et la préparation chunky reste nécessaire au zoom. Si une banque préconstruite manque ou ne passe pas les contrôles de format, la démo recrée la banque depuis son ILBM.

Le journal affiche `BOOT VBL` (temps de préparation avant la musique, à 50 VBL/s en PAL) et `PACKED` (banques préconstruites chargées, 5 attendues). Pour comparer sur le même profil, lancer avec puis sans les cinq ABK du dossier `assets/` et relever ces deux valeurs.

La ligne de l’intro démarre après la préparation des deux pages, attend 0,3 s et s’élargit sur environ 3 s. `LINE WIDTH 152` confirme qu’elle a atteint sa largeur maximale.

Le cycle des pens 128–143 est limité aux reflets à l’intérieur du lit du canal. Le vaisseau est un sprite matériel de 16 × 12 à trois couleurs. Il avance de 2 pixels par déplacement réussi et vise une mise à jour toutes les deux VBL. `SHIP FRAMES` compte ces déplacements et `GAP` indique l’intervalle maximal entre eux. Il apparaît entier entre les piliers, de x=48 à x=256, puis est retiré en un seul appel. La traversée conserve la même image DMA jusque dans les bords. Le Copper est retiré pendant ce passage pour respecter le contexte Sprite classique.

## Repères musicaux

Le MOD long comporte 8 patterns de 64 lignes, à 144 BPM et 6 ticks par ligne. La musique dure 53,33 s. Les scènes sont calées sur l’ordre et la ligne lus via `Pt Cpattern` et `Pt Cpos` en mode CIA. Les temps sont nominaux.

| Ordre / ligne (hex) | Temps nominal | Effet |
| --- | ---: | --- |
| 00 / 00 | 0,00 s | Intro Copper. |
| 01 / 00 | 6,67 s | Révélation du logo HWARF. |
| 01 / 3E | 13,13 s | Break. Logo suspendu. |
| 02 / 00 | 13,33 s | Impact. Éclatement du logo en Bobs. |
| 03 / 00 | 20,00 s | Canal électrique. Le cycle de palette continue pendant deux patterns. |
| 04 / 00 | 26,67 s | Traversée du vaisseau, découpée aux limites de l’ouverture. |
| 05 / 00 | 33,33 s | Portail. Le zoom s’étend sur un pattern. |
| 06 / 00 | 40,00 s | Départ des greetings. La bande bitmap peut traverser l’écran. |
| 07 / 00 | 46,67 s | Héros HWARF : marche puis préparation du coup (si banques présentes). |
| 07 / 26 | ≈ 50,67 s | Décharge électrique et secousse de la composition. |
| 07 / 3C | 52,92 s | Fin du fondu blanc, palette restaurée et carton GitHub. |
| Fin du MOD | 53,33 s | Arrêt de la musique et maintien du carton pendant 5 s. |
| Après le carton | ≈ 58,33 s | Illustration aux deux personnages, affichée 4 s après présentation réussie. |

Le morceau reprend les échantillons et le thème de la maquette de HWARF, avec cinq patterns supplémentaires. SHA-256 `bf720ed5dc8c985709bc3402f51e9b663e63080c618f872548240d10f7c58249`. Le MP3 provient du rendu de contrôle logiciel à 44,1 kHz.

## Lancer sous WinUAE

1. Utiliser un profil A1200 PAL, MC68EC020 ou mieux, Workbench/AmigaOS avec `graphics.library` V39/V40 et la police `topaz.font`. Commencer avec JIT désactivé pour le relevé de cadence.
2. Installer [AMOSPro AGA Extension 0.15.0-alpha.25](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/3616086e437722cd43391bed01c686b45b6b7e85/dist/AMOSPro_AGA.Lib) comme `AMOSPro_AGA.Lib`. SHA-256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. Installer AMCAF 1.40 pour le MOD. Pour l’alpha.14, utiliser la [V0.13](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/9af5bb5637187fd2a088f97cb8dd802e6d13168e/tests/proto/signal_aga).
3. Mettre le MOD, l'ASC et le sous-dossier `assets/` dans le même répertoire et choisir ce répertoire courant AMOS. Le programme charge `Hwarf_Signal_Long.mod`. Ouvrir un programme vierge, puis **Project → Merge ASCII**. Les banques 24 (logo), 26 (MOD), 27 (carton AGAPIC), 28 (intro AGAPIC), 29 (canal AGAPIC), 30 (portail AGAPIC), 31 et 32 (chunky), 33 (scroller AGAPIC), 34 (sprite AGSP), **35 (marche AGBO) et 36 (marteau AGBO)** doivent être libres.
4. Exécuter en Runtime. Attendre la fin ou cliquer/appuyer sur une touche pour quitter. Le parcours complet doit afficher `ERR 0`, `CLOSE 1`, `STAGE 9`, `DONE 1`, `QUIT 0`, `FINAL IFF 1`, `CANAL 1` ainsi que des compteurs `PALETTE CYCLES` et `SHIP FRAMES` positifs. Avec les nouveaux assets présents, attendre `HERO READY 1`, `HERO FRAMES > 0`, `IMPACT 1`, `FADE 1`. Sinon, `HERO READY 0` : scroller maintenu jusqu'au carton, sans interrompre la démo. Avec C2P actif, `C2P ZOOM` doit dépasser 1 et `PORTAL STATIC` rester à 0. Refaire un lancement et vérifier que le module repart du début.
5. Compiler à partir du même ASC importé et relancer le binaire avec le MOD dans le répertoire courant. Vérifier séparément les résultats du Compiler, le son, l'ordre des scènes et le calage du flash sur le dernier impact, la lisibilité du lien sur le carton et l’illustration 256 couleurs qui le suit.

| ERR | Étape |
| ---: | --- |
| 1–3 | AGA absent, banque déjà occupée, ou MOD absent/incompatible |
| 4–7 | Écran, double buffer, police/palette ou Copper |
| 8–10 | Construction/dessin, dessin Bob ou présentation du buffer |
| 11–12 | Fin du MOD trop tôt/délai de sécurité, ou retrait du Copper |
| 13 | Chargement des ILBM ou capture/restitution du carton AGAPIC ou de l’intro |
| 14 | Préparation, affichage ou cycle de palette du canal |
| 15 | Chargement du portail, zoom, conversion ou nettoyage C2P |
| 16 | Chargement, capture ou dessin du scroller bitmap |
| 17 | Buffer arrière indisponible ou chargement de l’ILBM final |
| 18 | Chargement de la banque du vaisseau, affichage, déplacement ou retrait du sprite. `RC` donne le retour Sprite. |
| 19 | Chargement de la palette, tracé, Bob AGBO ou fondu blanc du héros. |

Préflight ASCII strict passé. Le MOD a été contrôlé et rendu avec libopenmpt. L'exécution de la maquette, la cadence sur A1200, l'enchaînement audio/vidéo et la compilation AMOS restent à vérifier.

Pour diagnostiquer le scroll, relever `SCROLL`, `SAFE SKIPS` et `MAX VBL GAP` après une lecture complète. La cible est `MAX VBL GAP 2` et `LATE 0`. `LATE` compte les intervalles dépassant deux VBL. `SAFE SKIPS` indique les refus d'accès au buffer arrière. La V0.3 a atteint le carton final sous WinUAE avec `ERR 0`, `SCROLL 207`, `SAFE SKIPS 0`, `MAX VBL GAP 2` et 104 reprises de Swap récupérées sur la démo. La V0.6 a atteint le carton final avec `ERR 0`, `DONE 1`, 20 images C2P animées, 0 saut de conversion et un seul intervalle de 3 VBL au scroll. La cadence de la V0.12 reste à vérifier sous WinUAE en cycle exact.

## Boîte à idées pour la démo complète

- **Montage d’environ une minute**, illustration finale comprise. La synchro sur la cible reste à valider.
- **Rivière de lumière**. Vérifier visuellement le découpage du vaisseau sur les deux piliers et l’immobilité des pierres pendant le cycle de palette.
- **Plongée dans le portail**. Mesurer la cadence du zoom C2P sur A1200 réel.
- **Variantes visuelles** fantasy nocturne avec des runes et des reflets, ou électronique Amiga avec pistes et impulsions lumineuses.

[Manuel AMCAF ProTracker](https://www.ultimateamiga.com/HostedProjects/AMOSFactory/AMCAFguide/manual/protracker.html) · [Manuel AMCAF Wload](https://www.ultimateamiga.com/HostedProjects/AMOSFactory/AMCAFguide/manual/diskprimary.html)

## Séquence HWARF — Bobs AGA (V0.15)

La nouvelle scène vient **après le scroller** et **avant le carton GitHub**, au dernier pattern du MOD. Le nain marche de la gauche au centre, brandit son marteau et déclenche une frappe électrique. Pendant environ 29 VBL, la **composition** (personnage, titre et fragments du sol) est décalée de quelques pixels : c'est un shake visuel, **pas** un déplacement des registres matériels de l'écran. Aga Fade To White(22) achève la scène, puis la palette du carton est restaurée.

La scène utilise deux banques **AGBO v1** 8 bitplanes, **25 images masquées chacune**, avec hotspot recadré et offsets fixes. Les Bobs sont dessinés avec Aga Bob Blit sur la page arrière puis présentés par Aga Swap. Aucun sprite matériel supplémentaire, changement natif, C2P ou nouveau MOD. L'extension requise est **alpha.25**, pas LAST_GOOD.

### Génération des trois assets

Les deux PNG 5×5 sont les **sources originales remises par HWARF** ; elles ne sont pas enregistrées dans le dépôt. À la racine du dépôt, installer Pillow et numpy, puis exécuter :

1. python -m pip install Pillow numpy
2. python tools/build_signal_hwarf_assets.py --walk "hwarf-walk.png" --slam "hwarf-asm_hammer_thunder_slam.png" --out tests/proto/signal_aga/assets

Le générateur refuse les images modifiées (SHA des deux originaux contrôlés), car les offsets d'ancrage ont été validés pour ces sources exactes. Il crée :

- **HWARF_WALK.ABK** : banque 35, 25 images, 52 172 octets, SHA-256 5d8c05090a1534ef1a5e1590922240bf222f391d3529e3a1e1bd7bc9ae943030.
- **HWARF_SLAM.ABK** : banque 36, 25 images, 96 758 octets, SHA-256 39eaef11dcb299a7bc4908f34cab028b4dd3a1775605177b08494971ed4165.
- **HWARF_HERO_PALETTE.IFF** : FORM ILBM / CMAP, 256 entrées RGB24, 816 octets, SHA-256 362ae4ad8e131fa521c1cc2c5a16eda98cf35d9a810a4896c3d5c5eff713e0d8.
- **HWARF_HERO_FRAMES.json** : offsets et dimensions des 50 images ; sert à vérifier les tables de l'ASC.

Le générateur quantifie les deux planches sur **la même palette**, avec l'index 0 transparent et un masque 1 bit indépendant par frame. Ne pas importer le PNG vert directement comme une banque opaque. Les IFF originaux de la démo, les ABK existants et la Lib restent inchangés.

**Validation actuelle** : 50 images décodées par un contrôle hôte indépendant ; en-têtes AGBO/AMOS, dimensions, masques, offset, palette RGB24 et hashes vérifiés. **NON TESTÉ sous WinUAE** pour cette scène exacte : attendre Gate B Runtime, puis Gate C vrai Compiler sur le même ASC. Test 68020/JIT OFF en priorité ; surveiller fluidité, premier Blit, Swap, flash, fermeture et mémoire Chip/Fast. La démo fonctionne aussi **sans** ces assets, mais montre l'ancienne transition des greetings.
