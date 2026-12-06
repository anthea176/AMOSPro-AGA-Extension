# S3a.3 P1b — prototype autonome Copper, 16 px

## P3c — sprite1 rouge → jaune → neutralisé, deux handoffs Intuition (06/12/2026)

[**S3A3_P3C_RETIRE_PROBE**](S3A3_P3C_RETIRE_PROBE) — **3568 octets**, SHA256 **96d80d137566b348ab073e957faf36eda8a1a6d413cf147efb89068198049d4c**, [source MC68020](S3A3_P3C_RETIRE_PROBE_MC68020.s), [CI 47637772397 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47637772397) : 36 cas CPU/OS mock sur deux relocations, 52 tests du parseur, double HUNK identique.

**WinUAE RÉEL PASS : RC64, rendu des trois phases OK rapporté par l'auteur et [trace de 320 octets analysée PASS](../../../docs/evidence/M19_S3A3_P3C_WINUAE_NEUTRAL_RECEIPT_2026-12-06.json)** (SHA256 `bf0aca5b8a5911cec1b546f95786f894d2205b2b94fe9db15488720715478459`). Trois phases : **A rouge/bleu ≈10s**, **B jaune/magenta ≈20s**, **C sprite disparu/vert ≈20s**, puis **RC64**. Relevé attendu **RAM:M19_P3C_RETIRE.BIN**, 320 octets. Chaque UCL publiée passe par Intuition, chaque génération Chip reste détenue, aucune libération DMA autorisée. **UNE SEULE EXÉCUTION PAR SESSION, copier le reçu puis reset WinUAE.** Un second lancement contrôlé avec débogueur WinUAE doit vérifier les fetch DMA réellement effectués.

[Notice P3c et commandes de débogage](../../../docs/M19_S3A3_HANDOFF_P3C_NEUTRAL_DMA_2026-12-06.md). Les prototypes P3b et P3a validés WinUAE restent intacts.

## P3b — vrai sprite1, bascule de deux streams Chip via Intuition (06/12/2026)

[**S3A3_P3B_SPRITE_HANDOFF**](S3A3_P3B_SPRITE_HANDOFF) — **3120 octets**, SHA256 **216ae5c67b9783ccf778728e70233d3ea95b1e32ca0830d11fe1c80ab05cb1c2**, [source MC68020](S3A3_P3B_SPRITE_HANDOFF_MC68020.s), [CI 47636236127 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47636236127) : 28 tests CPU sur deux relocations, 31 tests du parseur, double HUNK identique.

**WinUAE RÉEL : RC=62 et rendu OK rapportés par l'auteur ; [reçu binaire 192 octets PASS](../../../docs/evidence/M19_S3A3_P3B_WINUAE_SPRITE_HANDOFF_RECEIPT_2026-12-06.json)** (SHA256 `555be6d87047b0ba89ca3ef66eff551f24f7a0c539269e6cd06c2417722ce9a0`). P3b acquiert par l'OS le canal **1** (jamais 0) et publie deux User Copper Lists : sprite rouge + fond bleu environ 3 s, puis sprite jaune + fond magenta environ 12 s. **RC62 attendu**, trace **RAM:M19_P3B_SPRITE.BIN** de 192 octets. Pas de libération des anciens streams, pas de certification fin DMA. **UN SEUL ESSAI PAR SESSION PUIS RESET WINUAE** après sauvegarde de la trace.

[Notice P3b détaillée](../../../docs/M19_S3A3_HANDOFF_P3B_SPRITE_WINUAE_PROBE_2026-12-06.md). Les tests historiques P3a/P1b ci-dessous sont inchangés.

## P3a — handoff Intuition de deux UCL, sonde WinUAE indépendante (06/12/2026)

[**S3A3_P3A_OS_HANDOFF**](S3A3_P3A_OS_HANDOFF) — **2064 octets**, SHA256 `777f3679593d7024e98c73419bc7f97233a87f4f31b8acdd89a447477d98e6bf`, [source MC68020](S3A3_P3A_OS_HANDOFF_MC68020.s), [CI 47634361092 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47634361092) (**16 CPU mocks et 18 contrôles de trace**). **WinUAE réel P3a : RC=60, rendu OK rapportés par l'auteur ; [reçu binaire PASS](../../../docs/evidence/M19_S3A3_P3A_WINUAE_HANDOFF_RECEIPT_2026-12-06.json)**. Aucun fetch DMA sprite testé.

Cette sonde **n'utilise pas les sprites DMA** : elle ouvre son propre écran, présente une UCL bleue ~3 s puis une UCL magenta ~12 s par P2_OS/MakeScreen/RethinkDisplay, et exige **RC60** pour distinguer l'acceptation OS d'une preuve matérielle inexistante. Fichier de relevé : **RAM:M19_P3A_HANDOFF.BIN**. **Ne la lancer qu'une seule fois avant réinitialisation de WinUAE** : les buffers témoins restent volontairement retenus.

[Instructions détaillées, code retour et limites](../../../docs/M19_S3A3_HANDOFF_P3A_WINUAE_PROBE_2026-12-06.md). Les prototypes historiques ci-dessous restent intacts.

**Exécutable P1b de TEST livré après CI ciblée PASS.** [SPRITE0_PROBE](SPRITE0_PROBE) — 2800 octets, SHA256 `de1e20674999b00cf6ca27570b86fed93414096443d75eaed194a068b7d3bd86`, blob `70ee620b87020a5de4aef1b0bf0c61c166517be0`. [CI 46951857189](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46951857189), source `3954fc5dedb4445a0965408388fade9a46b4ddc4` : double assemblage VASM MC68020, 258 cas CPU et 5904 transitions abstraites PASS. Reçu recomposé, SHA256, structure HUNK et payload CPU vérifiés. **Rendu WinUAE P1b : retour auteur positif (« nickel et bien propre en plus :) RC=0 »), visuel PASS.** Aucun défaut graphique signalé après correction ; détails du balayage souris, restitution du pointeur et répétitions non relevés séparément. Amiga physique et intégration AMOS non testés.

## P2a — 32 pixels (CI et visuel WinUAE PASS)

**[SPRITE0_PROBE32](SPRITE0_PROBE32)** — 3164 octets, SHA256 `0b0b2904e265641c30e3d5910ee7d77b49203b779531a4f59663b023ae7c6c95`, blob `efcfc52b76dbf791a8a72a7adf2200a0a4f45203`. [CI 46955060937](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46955060937), source `811090ecea907d94b7917bdf19ea272ff966c987` : P1b reconstruit à l'identique, 354 cas CPU et 11808 transitions abstraites P2a PASS. Reçu, HUNK et flux CPU vérifiés (padding NOP de 2 octets conservé). **Rendu WinUAE P2a : retour auteur positif (« perfect RC=0 aussi »), visuel PASS, aucun défaut signalé.** Détails des mouvements souris, restitution du pointeur et répétitions non relevés séparément. Matériel physique et intégration AMOS non testés.

Source : [S3A3_COPPER_PROBE32.s](S3A3_COPPER_PROBE32.s). Huit sprites 32x16 sur une rangée (x=20+36*n, y=96), deux moitiés visuellement distinctes. Format DMA 8+128+8 octets, alignement 4, flux privé 4096o, largeur globale négociée par GetExtSpriteA 1..7. Vérification largeur/FMODE et CTL DMA, aucune écriture brute FMODE, protection du fallback CloseScreen.

Après synchronisation du dépôt, dans le Shell :

```text
SPRITE0_PROBE32
Echo $RC
```

Même protocole 7/8/7 (75/250/100 trames), balayage souris pendant les huit sprites, vérifier les deux moitiés de chaque sprite, pointeur restauré, retour système, RC0. Le P1b `SPRITE0_PROBE` 16px est intact. [Détails](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md).

## P2b — 64 pixels (CI et visuel WinUAE PASS)

**[SPRITE0_PROBE64](SPRITE0_PROBE64)** — 3332 octets, SHA256 `ee0fe1b59fa6b261a94d31f5fea361a22f10ff925565041dccac83c493aa001c`, blob `b1dbe672f7ec36d1a10d03c4753d59ff1f218a88`. [CI 46957048335](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46957048335), source `2b0f60f3c953c08dc0a84602bc05ec4071db7891` : P1b/P2a reconstruits à l'identique, 414 cas CPU et 17712 transitions abstraites P2b PASS. Reçu, HUNK et flux CPU vérifiés. **Rendu WinUAE P2b : retour auteur positif (« perfect RC=0 !!! »), visuel PASS, aucun défaut signalé.** Détails des mouvements souris, restitution du pointeur et répétitions non relevés séparément. Matériel physique et intégration AMOS non testés.

Source : [S3A3_COPPER_PROBE64.s](S3A3_COPPER_PROBE64.s). Huit sprites 64x16 sur deux rangées de quatre, x=20+72*(n mod 4), y=96+48*(n div 4), quatre motifs différents par sprite. Format DMA 16+256+16 octets, alignement 8, flux privé 8192o, MemType=3 et largeur globale 4 mots/FMODE $c négociés par l'OS.

Après synchronisation du dépôt, dans le Shell :

```text
SPRITE0_PROBE64
Echo $RC
```

Même protocole 7/8/7 (75/250/100 trames), balayage souris pendant les huit sprites, vérifier les quatre quarts de chaque sprite, pointeur restauré, retour système, RC0. Les références 16/32px sont intactes. [Détails](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md).

## P3a — ATTACH 16 pixels (CI PASS, visuel FAIL)

**[SPRITE0_ATTACH16](SPRITE0_ATTACH16)** — 3312 octets, SHA256 `b2235a517a1b5322b532c5a31e4a89cd29ba4a7f3bf6159d6f408a18ea49836d`, blob `4b632ce26ed6ed21a3f7f12e49e4cb4d2964f9c0`. [CI 46961645150](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46961645150), source `45d18a9c727a893158ff033c931a3c8717527923` : trois références simples reconstruites à l'identique, 352 cas CPU et 5904 transitions abstraites P3a PASS. Reçu, HUNK et flux CPU vérifiés (padding NOP de 2o conservé). **Visuel FAIL :** le canal 1 suit les mouvements souris et complète la mire 0 uniquement lorsqu'on les superpose. Les trois autres mires sont correctes. RC non communiqué. Cause corroborée par le chemin récursif MoveSprite du voisin impair ATTACH dans V40. Ne pas considérer ce binaire comme validé.

Source : [S3A3_COPPER_ATTACH16.s](S3A3_COPPER_ATTACH16.s). Quatre sprites attachés 16x16, quatre paires physiques, mire 4x4 de 15 couleurs opaques + transparence. Trois paires OS, puis quatre avec le canal 0 Copper, puis trois avec pointeur visible (libération préalable du canal 1). Même WAIT et flux 72o aligné 2 ; correction ATTACH V39 documentée sur données détachées uniquement.

Après synchronisation du dépôt, dans le Shell :

```text
SPRITE0_ATTACH16
Echo $RC
```

Observer trois, quatre puis trois mires (75/250/100 trames), balayage souris pendant les quatre, contrôler les quinze couleurs + transparence et surtout la paire 0/1, pointeur restauré, retour système, RC0. Les références simples restent intactes. [Détails](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md).

## P3a.1 — ATTACH 16px, correction souris (CI et visuel WinUAE PASS)

**[SPRITE0_ATTACH16B](SPRITE0_ATTACH16B)** — 3664 octets, SHA256 `d3b70cef14ea3dfc13261888097b4946387da631f8d4e69c7871de8cb30fbd69`, blob `44b8e25f3898afb7c8b528115ed64ddde252a732`. [CI 46963349052](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46963349052), source `42d792b279ec670e731bffbcf11e995fd21c1446` : quatre références reconstruites à l'identique, 382 cas CPU et 11808 transitions abstraites PASS ; simulation de la propagation du mouvement de souris par MoveSprite(0). Reçu et HUNK vérifiés, padding NOP de 2o conservé.

[Source S3A3_COPPER_ATTACH16B.s](S3A3_COPPER_ATTACH16B.s). Canal 1 OS neutre transparent non attaché, deux flux DMA privés pilotés par le Copper, huit MOVE au même WAIT, trois autres paires via OS. Vérification du descripteur neutre et des deux flux. **Retour auteur WinUAE : « tout est bon ! », visuel PASS, aucun défaut signalé.** La séparation des plans liée à la souris n'est plus signalée. RC numérique, restitution du pointeur et répétitions non détaillés séparément. Le test ne prouve pas la sûreté DMA exhaustive ni le matériel physique.

Après synchronisation du dépôt, dans le Shell :

```text
SPRITE0_ATTACH16B
Echo $RC
```

Même protocole 3/4/3 ; vérifier que la première mire reste complète, que rien ne suit la souris, et que le pointeur revient. RC0 attendu et contrôle visuel indispensable. [Contrat et preuve](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md).


## P3b — ATTACH 32px (CI et visuel WinUAE PASS)

**[SPRITE0_ATTACH32](SPRITE0_ATTACH32)** — 3972 octets, SHA256 `7b3e634f27cc9eb4fdeaae448fd10fd4a98107a1ff89ba044b1b3226e767f0d7`, blob `0507dcf82837406ff848e72f66181172d9865872`. [CI 46965503879](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46965503879) : 440 cas CPU et 23616 transitions abstraites PASS ; cinq références reconstruites à l'identique. [Source](S3A3_COPPER_ATTACH32.s), [banc CPU](../../../tools/test_m19_s3a3_copper_attach32.py). Deux flux CHIP privés de 4096o, format 8+128+8, alignement 4 ; CTL historique +2, DMA +4, ATTACH cohérent, réparation V39 détachée seulement. OS négocie largeur 2 mots, FMODE $4/$8 ; canal1 neutre non attaché. Quatre mires 32x16, moitié gauche indices 0..15, moitié droite 15..0, contrôle pixel indépendant. Reçu exact et padding vérifiés. **WinUAE visuel PASS** selon l'auteur (« ca passe sans pb next »). RC numérique et détails de répétition/restauration non relevés séparément. Amiga physique non testé, aucune intégration AMOS.

Après synchronisation main, depuis le Shell :

```text
SPRITE0_ATTACH32
Echo $RC
```

Observer trois, quatre puis trois mires (75/250/100 trames), vérifier les deux moitiés et la transparence, balayer la souris, aucun fragment mobile sur 0/1, restitution du pointeur et retour système. Répéter ; RC0 attendu et visuel indispensable. [Contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md).

## P3c — ATTACH 64px (CI et visuel WinUAE PASS)

**[SPRITE0_ATTACH64](SPRITE0_ATTACH64)** — 4336 octets, SHA256 `abed1f4881f4ef31307dfde352b647101c516103a2b33fde7f81fcc8bde80b3f`, blob `e74412fd4c0899cd18bedcb41bcaadff56d11bdc`. [CI 46968071093](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46968071093) : 500 cas CPU et 35424 transitions abstraites PASS ; six références reconstruites bit-identiques. [Source](S3A3_COPPER_ATTACH64.s), [banc CPU](../../../tools/test_m19_s3a3_copper_attach64.py). Deux flux CHIP privés de 8192o, format 16+256+16, alignement 8 ; CTL historique +2, DMA +8, réparation V39 détachée +3/+9 seulement. Quatre mires 64x16, x=20/92/164/236, quatre quarts distincts (XOR des indices 0/15/5/10), chacun avec 15 couleurs opaques + transparence. MemType=3, largeur 4 mots/FMODE $c négociés par OS ; canal1 neutre. Reçu, SHA256, structure HUNK et flux CPU contrôlés indépendamment. **WinUAE visuel PASS** selon l'auteur (« parfait aussi »). RC et détails de restitution/répétitions non relevés séparément. Amiga physique non testé, aucune intégration AMOS.

Après synchronisation main, depuis le Shell :

```text
SPRITE0_ATTACH64
Echo $RC
```

Observer trois, quatre puis trois mires (75/250/100 trames), vérifier les quatre quarts et la transparence, balayer la souris, aucun fragment mobile sur 0/1, restitution du pointeur et retour système. Répéter ; RC0 attendu et visuel indispensable. [Contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md).

## P4a — Mouvement 16px attaché (CI et WinUAE PASS, RC0)

**[SPRITE0_MOVE16](SPRITE0_MOVE16)** — 4104 octets, SHA256 `e3d2d42ea9779fc40e8c52f0b393ba576cbb6843a3b168da3e847e91972451ca`, blob `c82fa066b44ed64ea08dda6b63bc3ae253f3b3ff`. [CI 46971876003](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46971876003) : 466 cas CPU, 229600 transitions abstraites PASS, sept références reconstruites bit-identiques. [Source](S3A3_COPPER_MOVE16.s), [banc CPU](../../../tools/test_m19_s3a3_copper_move16.py). Trois références fixes, paire 0/1 sur carré 64 positions par côté, x20..83/y112..175. Pixels et Copper immuables, seulement deux en-têtes DMA privés modifiés. WaitTOF puis garde VBeamPos (ligne <= WAIT-16), Disable/Enable très bref, aucune attente sous masque ; 32 essais au maximum par position si tardif. Calibration OS neutre 1 et identité LOF/UCL. Reçu, SHA256 et HUNK/payload CPU contrôlés indépendamment. **WinUAE PASS le 02/12/2026, RC DOS 0** selon retour auteur exact « ca passe creme RC=0 » sur la sonde livrée au commit `d37719cdd07b7e221dc0dbccf2c3121af23b62ce`. Aucun défaut signalé ; détail souris/restitution, répétitions et configuration non relevés séparément. Amiga physique non testé ; durée IRQ réelle, DMA cycle-exact et intégration AMOS non qualifiés.

Après synchronisation main, depuis le Shell :

```text
SPRITE0_MOVE16
Echo $RC
```

75 trames à trois mires, 256 positions acceptées à quatre mires (0/1 fait un tour de carré, environ 5.12s sans retards), 100 trames à trois mires et pointeur normal. Observer mouvement horizontal et vertical fluide, aucune séparation de la paire, aucune perturbation par la souris, trois références fixes, restitution du pointeur et retour système. Répéter ; RC0 attendu et visuel indispensable. RC22 deadline, RC23 calibration, RC24 identité LOF/UCL, autres RC comme P3a.1. P4a limité à la paire 0/1 attachée 16px ; 32/64 et autres mouvements non qualifiés dynamiquement. [Contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md).

## P4b — Animation ATTACH 16px (CI et visuel WinUAE PASS)

Paire 0/1 fixe, trois mires fixes, quatre orientations du damier ; 32 transitions, huit trames par image. Même fenêtre raster et identité LOF/UCL que P4a ; seuls les 128 octets des corps DMA privés changent (32 MOVE.L déroulés), POS/CTL, terminaison et Copper immuables. Deuxième VBeamPos avant Enable : RC25 si dépassement de WAIT-1 ou recul du compteur ; la copie a alors déjà eu lieu. RC22 si retards persistants, RC24 identité. [Source](S3A3_COPPER_ANIM16.s), [banc CPU](../../../tools/test_m19_s3a3_copper_anim16.py), [contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md). **[SPRITE0_ANIM16](SPRITE0_ANIM16)** — 4516 octets, SHA256 `fc0893bbe12bf2112646dd84b9961c28197bfde2d72c4ef4ac56c19798799df7`, blob `a558b380cafce2518032790e772d9c8450d21b58`. [CI 46974148495](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46974148495) : 448 cas CPU, 2532 publications, 13120 transitions abstraites PASS, huit références reconstruites bit-identiques. Trois blocs vérifiés indépendamment, HUNK/payload exact, padding $4e71 (2o). **Visuel WinUAE PASS le 02/12/2026** selon retour auteur exact « c nickel oui » après livraison `bf16e09ecf0655de517f32a244660e7500337e86`. Aucun défaut signalé ; RC DOS numérique, détails souris/restitution, répétitions et configuration non relevés séparément. Durée IRQ, DMA réel, Amiga physique et intégration AMOS non qualifiés.

Après synchronisation main, depuis le Shell :

```text
SPRITE0_ANIM16
Echo $RC
```

Observer trois mires, puis quatrième fixe animée (quatre orientations successives, 32 transitions, huit trames par image, environ 5.12s sans retards à 50Hz), aucun mélange des deux membres et aucun déplacement lié à la souris. Puis trois mires et pointeur normal, retour Shell. Répéter ; RC0 attendu. RC22 deadline, RC24 identité, RC25 post-copie ; autres RC comme P4a.

## P4c — Déplacement + animation ATTACH 16px (CI et WinUAE PASS, RC0)

Même carré que P4a (256 positions), mêmes quatre images que P4b. Changement aux positions d'indice 0,8,...,248 ; 32 changements, cadence nominale PAL 50Hz mouvement/6.25Hz animation. Même publication dans les flux privés, 8 octets d'en-têtes à chaque position, 128 octets de corps supplémentaires uniquement au changement d'image. WaitTOF, garde raster et identité, seconde lecture VBeamPos, Enable. RC22 si retard persistant sans écriture/avance, RC23 calibration, RC24 identité, RC25 post-copie (données déjà écrites, pas de rollback). Copper/terminateurs/gardes/nettoyage inchangés. [Source](S3A3_COPPER_MOVEANIM16.s), [banc CPU](../../../tools/test_m19_s3a3_copper_moveanim16.py), [contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md). **[SPRITE0_MOVEANIM16](SPRITE0_MOVEANIM16)** — 4764 octets, SHA256 `b3774d746b38d6a88888712bf628f11a1120680667bfa50d6a2e9f8b91380756`, blob `c5068aeafbd7dfbf095c09db7d414534bf88f3bd`. [CI 46976483158](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46976483158) : 514 cas CPU, 23358 publications d'en-têtes, 2940 publications de corps, 229600 transitions abstraites PASS, neuf références reconstruites bit-identiques. Quatre blocs vérifiés indépendamment, HUNK/payload exact, sans padding. **WinUAE PASS le 02/12/2026, RC DOS 0** selon retour auteur exact « tous est bon , pas de bug et 0 » après livraison `777ffc7f61d2d5ca752992eb2d1355452fd255d7`. Aucun défaut signalé ; détails souris/restitution, répétitions et configuration non relevés séparément. Durée IRQ, DMA réel, Amiga physique et intégration AMOS non qualifiés.

Après synchronisation main, depuis le Shell :

```text
SPRITE0_MOVEANIM16
Echo $RC
```

Observer trois mires fixes et la quatrième qui parcourt un carré en changeant d'image (256 positions, 32 transitions, environ 5.12s à 50Hz hors retards) sans séparation des deux membres ni perturbation de la souris. Puis trois mires et pointeur normal, retour Shell. Répéter ; RC0 attendu. RC22 deadline, RC23 calibration, RC24 identité, RC25 post-copie ; autres RC comme P4a/P4b.

## P5a — Activation/désactivation ATTACH 16px (CI et WinUAE PASS, RC0)

Huit cycles, même écran et trois paires fixes 2..7. 30 trames quatre mires, 25 trames trois mires + pointeur normal. Réservation/libération de 1 et nouvelle UCL chaque cycle ; buffers privés et données ExtSprite conservés, pixels et en-têtes immuables. Vérification LOF/UCL/front active ; détacher/reconstruire/deux TOF/libérer UCL et 1/deux TOF/ClearPointer, vérifier état off puis recalibrer 1 à l'identique. RC24 identité, RC26 réacquisition, RC27 recalibration, RC28 état off ; nettoyage et refus historiques. [Source](S3A3_COPPER_CYCLE16.s), [banc CPU](../../../tools/test_m19_s3a3_copper_cycle16.py), [contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md). **[SPRITE0_CYCLE16](SPRITE0_CYCLE16)** — 4160 octets, SHA256 `25fdd6a854f430a5aecf42e5f48fd739062e8fc3340bccc553a7deac5bcdeb1a`, blob `69d6ccce400bd838698195b0d07ee6a31d9226a5`. [CI 46978813304](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46978813304) : 478 cas CPU, 360 cycles achevés dans le modèle, 310944 transitions abstraites, dix références reconstruites bit-identiques. Trois blocs vérifiés indépendamment, HUNK/payload exact, sans padding. **WinUAE PASS le 03/12/2026, RC DOS 0** selon retour auteur exact « tous marche nickel RC=0 » après livraison `465043e925d05ce79ff18f8b5d8a91e671845f10`. Aucun défaut signalé ; détails souris/restitution, répétitions et configuration non relevés séparément. DMA réel, Amiga physique et intégration AMOS non qualifiés.

Après synchronisation main, depuis le Shell :

```text
SPRITE0_CYCLE16
Echo $RC
```

Observer huit alternances quatre mires fixes/pointeur masqué puis trois mires fixes/pointeur normal, environ 12s à 50Hz hors coût des reconstructions. Bouger la souris pendant les phases off/on ; aucune corruption ni perturbation attendue. Retour Shell RC0. RC24 identité active, RC26 réacquisition, RC27 recalibration, RC28 état off ; autres RC hérités.

## P5b — Changements de largeur ATTACH 16/32/64px (CI et WinUAE PASS, RC0)

Un écran/fenêtre, 16→32→64→32→16. Chaque phase : trois mires 75 trames, quatre 50 trames, trois + pointeur 25 trames, pointeur seul 20 trames. Formats P3 et contrôles FMODE/LOF conservés. Détachement et clôture DMA, libération de 1 puis 2..7, reconstruction et clôture, restitution du pointeur et vérification masque/soft/table/largeur/FMODE initiaux avant nouvelle réservation. Cinq ensembles de données distincts conservés jusqu'à fermeture finale clôturée ; flux privés gardés 8192o par membre quelle que soit largeur (80Kio au total). RC29 frontière/retirement, autres RC et nettoyage historiques. [Source](S3A3_COPPER_WIDTHS.s), [banc CPU](../../../tools/test_m19_s3a3_copper_widths.py), [contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md). **[SPRITE0_WIDTHS](SPRITE0_WIDTHS)** — 11048 octets, SHA256 `dc81a99d85e4badb4afbf4170a0f5da4dc27f9a7bacedc46ace10b568b324750`, blob `bfc5eacf68d2e9038681766d1d6ab2714a33f119`. [CI 47209641436](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47209641436) : 156 cas CPU, 431 frontières de retrait observées, 304384 transitions abstraites, onze références reconstruites bit-identiques. Huit blocs vérifiés indépendamment, HUNK/payload exact, sans padding. **WinUAE PASS le 03/12/2026, RC DOS 0** selon retour auteur exact « c tous bon RC0 » après livraison `5be02caa53b6863dd15539587f3a6114fa351651`. Aucun défaut signalé ; détails pointeur, répétitions et configuration non relevés séparément. DMA réel, Amiga physique et intégration AMOS non qualifiés.

Après synchronisation main, depuis le Shell :

```text
SPRITE0_WIDTHS
Echo $RC
```

Observer les cinq phases 16→32→64→32→16 sur un seul écran : trois mires, quatre mires, trois + pointeur puis pointeur seul. Bouger la souris, vérifier absence de déformation ou de corruption lors du changement de largeur. Retour Shell RC0 attendu, environ 18s à 50Hz hors reconstructions. RC29 frontière/retrait/restauration du mode initial ; autres RC hérités.

## P5c — Ouvertures/fermetures ATTACH 16/32/64px (CI et WinUAE PASS, RC0)

Douze cycles complets (16→32→64 quatre fois), nouvel écran/fenêtre/allocations à chaque cycle. Trois mires 75 trames, quatre 40, trois + pointeur 25. État réinitialisé uniquement après succès précédent, formats et nettoyage P3 conservés. Avant ouverture et après fermeture + deux TOF : vérification masque/soft/table et mode sprite initial, VP fermé plus en tête active. RC31 témoin frontière, conservation prudente si doute ; arrêt au premier RC non nul. Log Shell via AvailMem/VPrintf (cycle, largeur, RC, CHIP/FAST libres) avant premier cycle et après chaque cycle ; RC30 erreur DOS/log. Mesures globales indicatives, pas de preuve de fuite réelle. [Source](S3A3_COPPER_REOPEN.s), [banc CPU](../../../tools/test_m19_s3a3_copper_reopen.py), [contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md). **[SPRITE0_REOPEN](SPRITE0_REOPEN)** — 12528 octets, SHA256 `51d449b138b5cc9f61d4138541a7ad5daad2b328e4154ef80fd7896ad560c101`, blob `9234caa1d0ada45727dd76ad48e90ba491e3ed0b`. [CI 47212646861](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47212646861) : 154 cas CPU, 729 cycles achevés dans le modèle, 501184 transitions abstraites, douze références reconstruites bit-identiques. Neuf blocs vérifiés indépendamment, HUNK/payload exact, sans padding. **WinUAE PASS le 03/12/2026, RC DOS 0.** Retour auteur « tous est ok RC=0 » et capture Shell sur le binaire livré au commit `5d618947eb65513bc58659ab138d1f330632616c` (SHA installé non relevé). Cycle 0 et cycles 1..12 : RC0 partout, CHIP libre 1967960o, FAST libre 140855728o à chaque relevé ; delta 0o dans les deux mémoires. Largeurs 16/32/64 répétées quatre fois. Aucun défaut signalé, détail visuel par phase et configuration non relevés séparément ; aucune fuite de mémoire libre observée sur ce scénario, sans preuve universelle. DMA cycle-exact, Amiga physique et intégration AMOS non qualifiés.

Après synchronisation main, depuis le Shell :

```text
SPRITE0_REOPEN
Echo $RC
```

Observer douze ouvertures/fermetures (16→32→64 quatre fois), pointeur restauré et retour au Shell. Environ 37s à 50Hz hors reconstructions et coût d'ouverture/fermeture. Le programme écrit treize relevés (cycle 0 avant test, cycles 1..12) avec largeur, RC, mémoire CHIP et FAST libres en octets ; transmettre les lignes pour analyse. RC0 attendu ; RC30 DOS/log, RC31 frontière, autres RC hérités. Une variation globale ne démontre pas à elle seule une fuite.

## Principe et périmètre

Écran PAL 320x256x256 privé, exclusif, non draggable via Intuition, pointeur transparent et sept ExtSprites de 16 pixels (GetExtSpriteA 1..7). P1b utilise CWAIT relatif (32,$40), PTH/PTL du flux Chip privé complet, puis POS/CTL égaux à la ligne suivante (VSTART=VSTOP), afin de provoquer la lecture de l'en-tête par DMA. Flux Chip 4096o, 72 utiles (contrôle, pixels, terminateur), queue zéro ; vérification du WAIT et de l'ordre des quatre MOVE dans la LOF sélectionnée. La stabilité graphique a été observée sur WinUAE ; la sûreté DMA exhaustive et le matériel physique restent à qualifier. Pas de FreeSprite(0), écriture privée GfxBase/IntuitionBase, CPU poke de registre custom, patch de liste vivante ou arrêt multitâche permanent. Détachement, reconstruction, deux TOF avant libération, retour du pointeur puis fermeture ; en cas de nettoyage incertain, préserver les allocations potentiellement référencées. Aucune nouvelle bibliothèque, API, ABK ou modification du test AMOS.

## Essai WinUAE P1b

Synchroniser main, puis depuis le Shell, dans le répertoire du prototype :

```text
SPRITE0_PROBE
Echo $RC
```

- AGA PAL, MC68020 minimum. Le programme ne nécessite pas AMOS.
- Phase 1 : 75 trames à sept sprites ; phase 2 : 250 trames à huit sprites ; phase 3 : 100 trames à sept sprites avec pointeur visible.
- Pendant la phase 2, déplacer la souris horizontalement et verticalement, y compris au niveau de la rangée de sprites. Vérifier les huit sprites, particulièrement le canal 0. Vérifier ensuite la restitution du pointeur, le retour au Shell/Workbench et répéter le test.
- RC attendu : 0 ; ce résultat ne vaut PASS qu'avec contrôle visuel. RC 10..21 indique l'étape, 90..92 nettoyage incertain. Relever tout défaut et la configuration réelle.

## Historique P1

Essai auteur du 02/12/2026 : RC 0, huit sprites visibles, défaut graphique du huitième pendant les mouvements de souris ; visuel FAIL. Restitution visuelle du pointeur non explicitement confirmée. Ancien [exécutable P1](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/265e973ce26acdd1d4c856e01e1338ce073b0bb9/tests/proto/sprite_s3a3_copper/SPRITE0_PROBE) (2576o, SHA256 `0054bd9f906bb88840014fd88e63435f605c18825b971a8fcbe36bd8c7d25622`, blob `4d84b7b9b09086dbb9d2a8a1a80234b6adabc09a`) : [CI P1](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46942612574), 198 cas CPU PASS. Ne pas utiliser P1 pour qualifier P1b.

[Audit et contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md). Aucun transfert des Gates A/B/C de l'alpha.14. P1b/P2a/P2b 16/32/64px sont les références WinUAE validées. P3a.1 ATTACH 16px est la référence attachée validée visuellement ; P3b ATTACH 32px est également validé visuellement. P3c ATTACH 64px est également validé visuellement. Les six modes statiques sont validés visuellement sous WinUAE ; P4a dynamique attaché 16px est également PASS sous WinUAE (RC0), sans qualification des mouvements 32/64 ni intégration AMOS. P4b animation distincte CI/visuel WinUAE PASS (RC numérique non relevé). P4c déplacement et animation simultanés CI/WinUAE PASS RC0. P5a activation/désactivation répétées CI/WinUAE PASS RC0. P5b changements de largeur 16/32/64px CI/WinUAE PASS RC0. P5c ouvertures/fermetures répétées CI/WinUAE PASS RC0, 12/12 cycles et delta CHIP/FAST 0o ; bilan autonome positif, intégration AMOS sur accord explicite.