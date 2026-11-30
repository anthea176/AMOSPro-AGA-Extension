# HWARF — Signal AGA

**A demo by ChatGPT**

**Directed by HWARF**

Mégadémo Amiga AGA dans l'esprit demoscene 1994. Une ligne lumineuse révèle le logo HWARF. Celui-ci se fige sur le break puis éclate en cinq Bobs sur la reprise. Les lettres se reforment pour le scroll des greetings, puis un flash laisse place à la signature finale.

## Maquette V0

- [Source AMOS ASCII](SIGNAL_AGA.asc)
- [MOD ProTracker original](Hwarf_Signal_AGA_V0.mod) · [écoute MP3 du rendu logiciel](Hwarf_Signal_AGA_V0_preview.mp3)
- [Prompts graphiques et consignes d'intégration](PROMPTS_GRAPHIQUES.md)

Le logo de la V0 est dessiné dans le programme puis capturé en cinq images AGBO masquées. Le fond est produit par le Copper. Le prototype utilise une police Topaz 8 et le double buffering de l'extension pour dessiner le logo, les Bobs et le scroll. Les visuels décrits dans les prompts serviront à habiller la maquette.

## Repères musicaux

Le MOD comporte 3 patterns de 64 lignes, à 144 BPM avec une vitesse de 6 ticks par ligne. Les temps en secondes sont indicatifs. La démo interroge la position de lecture de l'AMCAF en mode CIA avec `Pt Cpattern` et `Pt Cpos`. La durée d'un effet en cours peut varier si le dessin prend plusieurs VBL. Les changements de scène restent attachés à la position du MOD.

| Ordre / ligne (hex) | Temps nominal | Effet |
| --- | ---: | --- |
| 00 / 00 | 0,00 s | Kick et balayage. La ligne s'élargit devant les bandes raster. |
| 00 / 20 | 3,33 s | Deuxième balayage. Révélation du logo HWARF. |
| 00 / 3E | 6,46 s | Break. Logo suspendu. |
| 01 / 00 | 6,67 s | Impact. Le logo éclate en cinq Bobs. |
| 01 / 3E | 13,13 s | Deuxième break. Les lettres reviennent vers leur position. |
| 02 / 00 | 13,33 s | Impact. Le scroll des greetings démarre. |
| 02 / 3C | 19,58 s | Coup final. Copper coupé, flash et crédits. |
| Fin du MOD | ≈ 20 s | Arrêt de la musique, crédits tenus 3 s puis retour à AMOS. |

Le MOD est identique à la maquette validée à l'écoute par HWARF. SHA-256 `5da630f0d2e8c7acd0b8f30c5b74d554038d9dd127b37a315dad49ee0a28ede6`. Le MP3 provient du rendu de contrôle à 44,1 kHz.

## Lancer sous WinUAE

1. Utiliser un profil A1200 PAL, MC68EC020 ou mieux, Workbench/AmigaOS avec `graphics.library` V39/V40 et la police `topaz.font`. Commencer avec JIT désactivé pour le relevé de cadence.
2. Installer [P2d-L2b LAST_GOOD](../../../dist/AMOSPro_AGA_LAST_GOOD.Lib) comme `AMOSPro_AGA.Lib` dans l'environnement AMOS Professional. SHA-256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`. Installer également AMCAF 1.40 pour la lecture du MOD en mémoire Chip.
3. Mettre le MOD et l'ASC dans le même répertoire et choisir ce répertoire courant AMOS. Ouvrir un programme vierge, puis **Project → Merge ASCII**. Les banques 24 (Bobs) et 26 (MOD) doivent être libres.
4. Exécuter en Runtime. Attendre la fin ou cliquer/appuyer sur une touche pour quitter. Le parcours complet doit afficher `ERR 0`, `CLOSE 1`, `STAGE 6`, `DONE 1`, `QUIT 0`. Refaire un lancement et vérifier que le module repart du début.
5. Compiler à partir du même ASC importé et relancer le binaire avec le MOD dans le répertoire courant. Vérifier séparément les résultats du Compiler, le son, l'ordre des scènes et le calage du flash sur le dernier impact.

| ERR | Étape |
| ---: | --- |
| 1–3 | AGA absent, banque déjà occupée, ou MOD absent/incompatible |
| 4–7 | Écran, double buffer, police/palette ou Copper |
| 8–10 | Construction/dessin, dessin Bob ou présentation du buffer |
| 11–12 | Fin du MOD trop tôt/délai de sécurité, ou retrait du Copper |

Préflight ASCII strict passé. Le MOD a été contrôlé et rendu avec libopenmpt. L'exécution de la maquette, la cadence sur A1200, l'enchaînement audio/vidéo et la compilation AMOS restent à vérifier.

## Boîte à idées pour la démo complète

- **Montage cible initial** de 60 à 90 secondes avec MOD continu, identité chrome/bleu électrique et enchaînement Copper → Bobs → greetings.
- **Rivière de lumière** entre l'intro et le ballet. Décor ILBM indexé avec plages réservées au cycle de l'eau, des témoins ou des reflets. Une variante peut mettre en scène un Sprite matériel passant derrière une arche sur une version 0.15 qualifiée.
- **Plongée dans le portail** avant les greetings. Zoom chunky via C2P avec `c2p.library` v1.9, à évaluer sur la cible physique.
- **Variantes visuelles** fantasy nocturne avec des runes et des reflets, ou électronique Amiga avec pistes et impulsions lumineuses.

[Manuel AMCAF ProTracker](https://www.ultimateamiga.com/HostedProjects/AMOSFactory/AMCAFguide/manual/protracker.html) · [Manuel AMCAF Wload](https://www.ultimateamiga.com/HostedProjects/AMOSFactory/AMCAFguide/manual/diskprimary.html)
