# M21 — natif Dual Playfield (réservation documentaire P0)

15/12/2026 — répertoire source réservé sur `main` pour le futur M21. **Aucun code assembleur**, aucun nouveau token, aucun builder M21, aucune bibliothèque M21, aucun essai natif ni Gate A/B/C/D DPF.

## Sources de conception

- [M21-P0 — audit architecture/NDK/OS/ABI](../../../docs/M21_P0_DUAL_PLAYFIELD_2026-12-15.md).
- [M21-P0 — matrice complète de l'API alpha.28](../../../docs/M21_P0_ROUTE_MATRIX_2026-12-15.md).
- [Règles sources du projet](../../../EXTENSION_SOURCE_RULES.md), autorité supérieure.

## Limites d'intégration

- Rester sur `main` ; `dist/AMOSPro_AGA.Lib` alpha.28 demeure le seul binaire installable, `dist/AMOSPro_AGA_LAST_GOOD.Lib` est protégée.
- Cible obligatoire pour tout nouveau `.s` : commentaire `AGA_NATIVE_MIN_CPU: MC68020`, VASM et AP20 V2 source validé.
- Aucun choix de numéro d'unité AP20, de token, d'offset State, de signature ou de route RBSR/relocation avant preuve du raccordement.
- L'Open/Close single-PF et tous les chemins jusqu'à 256 couleurs restent intacts ; ne pas ôter la garde DPF du legacy Open.
- Les deux surfaces devront avoir bitmap, largeur/hauteur, stride réel, profondeur effective, clip, scroll, palette et ownership indépendants.
- Le prototype P1 doit valider DisplayInfo/ModeID 32 bits, seconde RasInfo et publication coopérative MakeScreen/RethinkDisplay avant de considérer 4+4 AGA comme acquis.
- Aucun `FreeBitMap` tant que Copper/DMA ou Blitter peut encore lire la surface ; rollback symétrique, échec de Close conservé.
- Le double buffering de deux PF, Sprite/Bob/Copper/IFF/C2P et la synchronisation Safe/Disp demeurent des lots postérieurs à P1 et exigent leurs propres preuves.

Ce README est uniquement une préparation du rangement des **futurs** sources natifs et n'est pas une autorisation d'implémenter P1. Une instruction explicite distincte est requise pour tout nouveau code ou campagne.
