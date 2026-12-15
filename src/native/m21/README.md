# M21 — Dual Playfield (P0 documentaire ; P1a source seule)

15/12/2026 — répertoire source réservé sur `main`. **P1a autorisé (« ok continu ») : un seul module assembleur MC68020 en lecture seule pour inventorier les ModeID DPF**, mais aucun assemblage VASM, aucune API publique, aucun raccordement AP20, aucune bibliothèque M21, aucun essai natif WinUAE ni Gate A/B/C/D DPF.

## Livraison P1a isolée

- [M21_P1A_DPF_MODE_SCAN_MC68020.s](M21_P1A_DPF_MODE_SCAN_MC68020.s) : lecture `NextDisplayInfo` et `GetDisplayInfoData` uniquement ; retourne ModeID, flags et profondeur maximale annoncée par la Display Database. **Ne crée aucun écran et ne démontre pas 4+4.**
- [Contrat et limites P1a](../../../docs/M21_P1A_MODE_DISCOVERY_2026-12-15.md), [tests statiques/modèle hôte](../../../tools/test_m21_p1a_source.py) (7 tests PASS hôte, pas CPU/WinUAE).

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

P1a ne constitue ni une ouverture DPF, ni une nouvelle commande. P1b (banc OS ouvert/fermé, mires, deux surfaces) reste à réaliser après preuve d'assemblage et audit des appels. **La Lib alpha.28, LAST_GOOD et le banc ASC actif ne changent pas.**
