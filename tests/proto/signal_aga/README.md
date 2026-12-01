# HWARF — Signal AGA

**A demo by ChatGPT**

**Directed by HWARF**

Mégadémo Amiga AGA réalisée pour présenter **AMOSPro AGA Extension**. Le nom de l'extension reste à l'écran pendant la démo. Chaque tableau montre un effet de l'API et le carton final affiche le dépôt pour télécharger la bibliothèque et consulter les exemples.

Une ligne lumineuse révèle le logo HWARF. Celui-ci se fige sur le break puis éclate en cinq Bobs sur la reprise. Le canal électrique prend le relais avec ses reflets animés avant la plongée dans le portail. Les lettres se reforment ensuite pour le scroll des greetings, puis un flash laisse place à l’adresse GitHub et aux crédits. L’illustration aux deux personnages clôt la démo en plein écran.

[Télécharger et découvrir AMOSPro AGA Extension](https://github.com/anthea176/AMOSPro-AGA-Extension)

## Maquette V0.9

- [Source AMOS ASCII](SIGNAL_AGA.asc)
- [MOD ProTracker original](Hwarf_Signal.mod) · [écoute MP3 du rendu logiciel](Hwarf_Signal_AGA_V0_preview.mp3)
- [Prompts graphiques et consignes d'intégration](PROMPTS_GRAPHIQUES.md)

Le [logo et le carton final fournis par HWARF](assets/README.md) sont intégrés en ILBM PAL 320 × 256. Le logo est capturé en cinq images AGBO masquées. Le fond d'introduction est produit par le Copper en s'inspirant de l'image raster fournie. Le prototype utilise Topaz 8 pour garantir la lisibilité du lien de téléchargement.

| Tableau | Fonctions de l'extension visibles |
| --- | --- |
| Intro | 30 bandes Copper RGB4, deux nuanciers de 128 pens RGB24 et signal tracé au Blitter |
| Révélation | Chargement ILBM et palette indexée RGB24 |
| Éclatement | Bobs AGBO masqués, rendu en double buffering |
| Canal électrique | Image IFF capturée en AGAPIC v2, animation des reflets par cycle de la palette RGB24 |
| Portail | Découpe centrée du bitmap chunky, zoom à 4× et conversion chunky-to-planar |
| Greetings | Police bitmap 16 × 16, défilement avec `Aga Image Region` sur les deux buffers |
| Crédits | Image AGAPIC mémorisée, texte AGA et lien GitHub |
| Illustration finale | Chargement natif de l’ILBM du dépôt, 320 × 256, 8 plans et 256 couleurs distinctes |

Le scroller bitmap **SIGNAL STILL ALIVE** utilise l’atlas 16 × 16. La bande est chargée en AGAPIC avant la musique. Sur PAL, le défilement vise une présentation toutes les deux VBL, avec un pas de 2 pixels après chaque présentation réussie. Une fois les décors préparés sur les deux buffers, le programme efface la bande de 320 × 16 pixels et dessine sa partie visible avec un seul `Aga Image Region`.

L'intro affiche les 256 entrées de la palette indexée. Le Copper ajoute des teintes de fond par ligne en modifiant le registre couleur 0 en RGB4. L'écran reste en PAL 320 × 256 à 8 plans. Les 256 entrées sont définies en RGB24.

Un premier refus d'`Aga Swap` déclenche jusqu'à trois nouvelles tentatives espacées d'une VBL, sans redessiner la page. `ERR 10` signale que le refus persiste après ces tentatives. Le journal distingue `SWAP RETRIES` (tentatives supplémentaires) et `RECOVERED` (images finalement présentées).

Le portail animé utilise [`c2p.library` v1.9](https://aminet.net/package/dev/misc/c2plib) dans `LIBS:`. Si le contexte C2P ne peut pas s’ouvrir ou si l’allocation des banques chunky échoue, la démo affiche le portail fixe et signale `PORTAL STATIC 1`. Le zoom vise au plus 25 images/s sur PAL. Seule une exécution sur la cible permet de mesurer la cadence effective.

Sur 68020, la V0.7 a atteint le carton final avec 99 images de scroll et 5 images C2P. La V0.8 accélère le lancement en chargeant cinq banques AGAPIC préparées à l’avance. Le logo reste capturé en Bobs et la préparation chunky reste nécessaire au zoom. Si une banque préconstruite manque ou ne passe pas les contrôles de format, la démo recrée la banque depuis son ILBM.

Le journal affiche `BOOT VBL` (temps de préparation avant la musique, à 50 VBL/s en PAL) et `PACKED` (banques préconstruites chargées, 5 attendues). Pour comparer sur le même profil, lancer avec puis sans les cinq ABK du dossier `assets/` et relever ces deux valeurs.

## Repères musicaux

Le MOD comporte 3 patterns de 64 lignes, à 144 BPM avec une vitesse de 6 ticks par ligne. Les temps en secondes sont indicatifs. La démo interroge la position de lecture de l'AMCAF en mode CIA avec `Pt Cpattern` et `Pt Cpos`. La durée d'un effet en cours peut varier si le dessin prend plusieurs VBL. Les changements de scène restent attachés à la position du MOD.

| Ordre / ligne (hex) | Temps nominal | Effet |
| --- | ---: | --- |
| 00 / 00 | 0,00 s | Kick et balayage. La ligne s'élargit devant les bandes raster. |
| 00 / 20 | 3,33 s | Deuxième balayage. Révélation du logo HWARF. |
| 00 / 3E | 6,46 s | Break. Logo suspendu. |
| 01 / 00 | 6,67 s | Impact. Le logo éclate en cinq Bobs. |
| 01 / 20 | 10,00 s | Canal électrique. Les reflets bleus s’animent par cycle de palette. |
| 01 / 30 | 11,67 s | Portail. La caméra plonge vers le centre du motif. |
| 01 / 3E | 13,13 s | Deuxième break, fin du zoom avant les greetings. |
| 02 / 00 | 13,33 s | Impact. Le scroll des greetings démarre. |
| 02 / 3C | 19,58 s | Coup final. Copper coupé, flash puis carton avec lien GitHub et crédits. |
| Fin du MOD | ≈ 20 s | Arrêt de la musique. Le carton des crédits reste visible 5 s. |
| Après le carton | ≈ 25 s | Chargement de l’illustration aux deux personnages. Elle reste affichée 4 s à partir du swap réussi, puis retour à AMOS. |

Le MOD est identique à la maquette validée à l'écoute par HWARF. SHA-256 `5da630f0d2e8c7acd0b8f30c5b74d554038d9dd127b37a315dad49ee0a28ede6`. Le MP3 provient du rendu de contrôle à 44,1 kHz.

## Lancer sous WinUAE

1. Utiliser un profil A1200 PAL, MC68EC020 ou mieux, Workbench/AmigaOS avec `graphics.library` V39/V40 et la police `topaz.font`. Commencer avec JIT désactivé pour le relevé de cadence.
2. Installer [P2d-L2b LAST_GOOD](../../../dist/AMOSPro_AGA_LAST_GOOD.Lib) comme `AMOSPro_AGA.Lib` dans l'environnement AMOS Professional. SHA-256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`. Installer également AMCAF 1.40 pour la lecture du MOD en mémoire Chip.
3. Mettre le MOD, l'ASC et le sous-dossier `assets/` dans le même répertoire et choisir ce répertoire courant AMOS. Le MOD peut s'appeler `Hwarf_Signal.mod` ou conserver son nom dans le dépôt. Ouvrir un programme vierge, puis **Project → Merge ASCII**. Les banques 24 (Bobs), 26 (MOD), 27 (carton AGAPIC), 28 (intro AGAPIC), 29 (canal AGAPIC), 30 (portail AGAPIC), 31 et 32 (chunky) et 33 (scroller AGAPIC) doivent être libres.
4. Exécuter en Runtime. Attendre la fin ou cliquer/appuyer sur une touche pour quitter. Le parcours complet doit afficher `ERR 0`, `CLOSE 1`, `STAGE 8`, `DONE 1`, `QUIT 0`, `FINAL IFF 1`, `CANAL 1` et un compteur `PALETTE CYCLES` positif. Avec C2P actif, `C2P ZOOM` doit dépasser 1 et `PORTAL STATIC` rester à 0. Refaire un lancement et vérifier que le module repart du début.
5. Compiler à partir du même ASC importé et relancer le binaire avec le MOD dans le répertoire courant. Vérifier séparément les résultats du Compiler, le son, l'ordre des scènes et le calage du flash sur le dernier impact la lisibilité du lien sur le carton et l’illustration 256 couleurs qui le suit.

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

Préflight ASCII strict passé. Le MOD a été contrôlé et rendu avec libopenmpt. L'exécution de la maquette, la cadence sur A1200, l'enchaînement audio/vidéo et la compilation AMOS restent à vérifier.

Pour diagnostiquer le scroll, relever `SCROLL`, `SAFE SKIPS` et `MAX VBL GAP` après une lecture complète. La cible est `MAX VBL GAP 2` et `LATE 0`. `LATE` compte les intervalles dépassant deux VBL. `SAFE SKIPS` indique les refus d'accès au buffer arrière. La V0.3 a atteint le carton final sous WinUAE avec `ERR 0`, `SCROLL 207`, `SAFE SKIPS 0`, `MAX VBL GAP 2` et 104 reprises de Swap récupérées sur la démo. La V0.6 a atteint le carton final avec `ERR 0`, `DONE 1`, 20 images C2P animées, 0 saut de conversion et un seul intervalle de 3 VBL au scroll. La cadence du scroller bitmap V0.7 reste à vérifier.

## Boîte à idées pour la démo complète

- **Montage cible initial** de 60 à 90 secondes avec MOD continu, identité chrome/bleu électrique et enchaînement Copper → Bobs → greetings.
- **Rivière de lumière**. Prolonger le tableau du canal avec un Sprite matériel passant derrière l’arche sur une version 0.15 qualifiée.
- **Plongée dans le portail**. Mesurer la cadence du zoom C2P sur A1200 réel.
- **Variantes visuelles** fantasy nocturne avec des runes et des reflets, ou électronique Amiga avec pistes et impulsions lumineuses.

[Manuel AMCAF ProTracker](https://www.ultimateamiga.com/HostedProjects/AMOSFactory/AMCAFguide/manual/protracker.html) · [Manuel AMCAF Wload](https://www.ultimateamiga.com/HostedProjects/AMOSFactory/AMCAFguide/manual/diskprimary.html)
