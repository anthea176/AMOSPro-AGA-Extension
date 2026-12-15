# M21 — Dual Playfield (P0 ; P1a/P1b sources isolées)

15/12/2026 — **P1a/P1b qualifiés en Gate A ciblée : assemblage VASM reproductible et instructions MC68020 exécutées sous Unicorn avec OS simulé**. Aucun raccordement AP20, aucune API publique, aucune nouvelle Lib, aucun essai WinUAE/AmigaOS réel, aucune preuve d'affichage Dual Playfield.

## Sources P1a/P1b isolées

- [M21_P1A_DPF_MODE_SCAN_MC68020.s](M21_P1A_DPF_MODE_SCAN_MC68020.s) : lecture `NextDisplayInfo` et `GetDisplayInfoData` uniquement ; retourne ModeID, flags et profondeur maximale annoncée par la Display Database. **Ne crée aucun écran et ne démontre pas 4+4.**
- [Contrat et limites P1a](../../../docs/M21_P1A_MODE_DISCOVERY_2026-12-15.md), [tests statiques/modèle hôte](../../../tools/test_m21_p1a_source.py) (7/7 PASS), [tests CPU MC68020](../../../tools/test_m21_p1a_native_cpu.py) (6/6 PASS, OS simulé).
- [M21_P1B_DPF_PREPARE_MC68020.s](M21_P1B_DPF_PREPARE_MC68020.s) : ouvre un écran Intuition **standard**, alloue un BitMap PF2 indépendant et prépare son `RasInfo` **détaché**, sans affichage DPF. La fermeture attend `CloseScreen` avant de libérer PF2 ; refus OS = contexte et allocations conservés pour réessai. [Tests CPU P1b](../../../tools/test_m21_p1b_native_cpu.py) : 6/6 PASS sous OS simulé.
- [Rapport P1a/P1b Gate A](../../../docs/M21_P1B_NATIVE_SOURCE_GATE_A_2026-12-15.md) · [CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49609516202) : P1a 360 octets, P1b 932 octets, VASM deux passes reproductibles.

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

P1a/P1b ne constituent ni une ouverture **DPF**, ni une nouvelle commande AMOS. **P1c** exige les ModeID réellement offerts par AmigaOS, l'étude du mot haut des ModeID étendus, puis l'attachement effectif de `RasInfo2`, les bases palettes, `MakeScreen`/`RethinkDisplay`, les mires visibles et un rollback OS confirmé. **La Lib alpha.28, LAST_GOOD et le banc ASC actif restent inchangés.**
