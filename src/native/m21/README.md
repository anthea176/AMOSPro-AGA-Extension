# M21 — Dual Playfield (P0 ; P1a-P1g sources isolées)

**22/12/2026 — P1g repris sur alpha.35.** [Qualification unique M21G44](../../../docs/M21_P1G_QUALIFICATION_2026-12-22.md) : deux cycles de vie, palettes 16/16, contrôle de lecture et mémoire, Gate A et WinUAE ciblé PASS, visuel OK auteur, 2×128 images, delta Chip/Fast nul au cycle 2. Ne relancer aucun ancien HUNK.

**17/12/2026 — [Correctif R2](../../../docs/M21_P1F_ORTHOGONAL_SCROLL_2026-12-16.md).** L'ancien M21F44 a déclenché 0100 000F dans WinUAE. E44 et F44 exigent maintenant une ColorMap de 256 entrées. F44 sélectionne $0440 avec PF2 prioritaire. Les essais locaux VASM et Unicorn passent, dont 192 images du HUNK relogé et cinq refus. La disparition de l'alerte et le rendu restent à vérifier sous WinUAE avec M21F44 R2 uniquement.

**Historique des sondes précédentes, ne pas relancer.** E22 et E33 restent figés pour contrôler leurs SHA. Ils conservent le risque lié à FULLPALETTE.

15/12/2026 — **P1d 1+1 natif WinUAE observé par captures de l'auteur : deux motifs visibles, PREPARE/ATTACH/DETACH/CLOSE PASS et CLEAN, Chip OK déclaré**. **P1e 2+2/3+3/4+4 : Gate A ciblée VASM et instructions MC68020 sous Unicorn/OS simulé PASS**, HUNK prêts à tester en WinUAE ; leurs scènes réelles NON TESTÉES. Aucun AP20, aucune API publique, aucune nouvelle Lib. ModeID étendus non activés.

## Sources P1a–P1e isolées

- [M21_P1A_DPF_MODE_SCAN_MC68020.s](M21_P1A_DPF_MODE_SCAN_MC68020.s) : lecture `NextDisplayInfo` et `GetDisplayInfoData` uniquement ; retourne ModeID, flags et profondeur maximale annoncée par la Display Database. **Ne crée aucun écran et ne démontre pas 4+4.**
- [Contrat et limites P1a](../../../docs/M21_P1A_MODE_DISCOVERY_2026-12-15.md), [tests statiques/modèle hôte](../../../tools/test_m21_p1a_source.py) (7/7 PASS), [tests CPU MC68020](../../../tools/test_m21_p1a_native_cpu.py) (6/6 PASS, OS simulé).
- [M21_P1B_DPF_PREPARE_MC68020.s](M21_P1B_DPF_PREPARE_MC68020.s) : ouvre un écran Intuition **standard**, alloue un BitMap PF2 indépendant et prépare son `RasInfo` **détaché**, sans affichage DPF. La fermeture attend `CloseScreen` avant de libérer PF2 ; refus OS = contexte et allocations conservés pour réessai. [Tests CPU P1b](../../../tools/test_m21_p1b_native_cpu.py) : 6/6 PASS sous OS simulé.
- [Rapport P1a/P1b Gate A](../../../docs/M21_P1B_NATIVE_SOURCE_GATE_A_2026-12-15.md) · [CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49609516202) : P1a 360 octets, P1b 932 octets, VASM deux passes reproductibles.
- [M21_P1C_DPF_ATTACH_MC68020.s](M21_P1C_DPF_ATTACH_MC68020.s) : attach/detach de RasInfo2 avec `Forbid/Permit`, `MakeScreen/RethinkDisplay`, refus des ModeID étendus et état incertain empêchant `P1b CLOSE`. [Tests CPU P1c](../../../tools/test_m21_p1c_native_cpu.py) : 8/8 PASS sous OS simulé, VASM 944 octets. [Rapport P1c](../../../docs/M21_P1C_DPF_ATTACH_GATE_A_2026-12-15.md) · [CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49614661645).
- [M21_P1D_OS_CLI_MC68020.s](M21_P1D_OS_CLI_MC68020.s) : deux programmes AmigaOS CLI/HUNK **M21SCAN (aucun écran)** et **M21VIEW (essai DPF 1+1 volontaire si ModeID `$00000400` réellement inventorié)**. Bitmap PF1 320×200 et PF2 352×224, palette bornée à `ColorMap.Count`, sortie Shell journalisée, état incertain conservé sans unload. [Banc et mode d'emploi WinUAE](../../../docs/M21_P1D_WINUAE_CLI_PROBE_2026-12-15.md) · [CI de construction/artifact](../../../.github/workflows/m21-p1a-native-gate-a.yml). **Son exécution WinUAE 1+1 est maintenant appuyée par les trois captures de l'auteur** (scan 24/68, deux motifs visibles, nettoyage propre ; non transformé en preuve 4+4).
- [M21_P1E_VIDEOTEST_MC68020.s](M21_P1E_VIDEOTEST_MC68020.s) + [helper P1e MC68020](M21_P1E_PLANES_PALETTE_MC68020.s) : trois HUNK isolés `M21E22` (2+2), `M21E33` (3+3) et `M21E44` (4+4), PF1 320×200, PF2 352×224, strides effectifs/Chip vérifiés par plan, palette VideoControl GET/SET/restore, refus si `ColorMap.Count` insuffisant. [Rapport/protocole P1e](../../../docs/M21_P1E_DPF_DEPTH_PROBES_2026-12-15.md), [tests CPU P1e](../../../tools/test_m21_p1e_native_cpu.py) **4/4 PASS**, [tests HUNK/modèle](../../../tools/test_m21_p1e_hunk.py) **4/4 PASS**, [CI 49626065416](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49626065416) et [exécutables HUNK P1e](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49626065416/artifacts/16920991613). **P1e WinUAE non exécuté.**

## Sources de conception

- [M21-P0 — audit architecture/NDK/OS/ABI](../../../docs/M21_P0_DUAL_PLAYFIELD_2026-12-15.md).
- [M21-P0 — matrice complète de l'API alpha.28](../../../docs/M21_P0_ROUTE_MATRIX_2026-12-15.md).
- [Règles sources du projet](../../../EXTENSION_SOURCE_RULES.md), autorité supérieure.

## Limites d'intégration

- Rester sur `main` ; `dist/AMOSPro_AGA.Lib` alpha.35 demeure le seul binaire installable, `dist/AMOSPro_AGA_LAST_GOOD.Lib` est protégée.
- Cible obligatoire pour tout nouveau `.s` : commentaire `AGA_NATIVE_MIN_CPU: MC68020`, VASM et AP20 V2 source validé.
- Aucun choix de numéro d'unité AP20, de token, d'offset State, de signature ou de route RBSR/relocation avant preuve du raccordement.
- L'Open/Close single-PF et tous les chemins jusqu'à 256 couleurs restent intacts ; ne pas ôter la garde DPF du legacy Open.
- Les deux surfaces devront avoir bitmap, largeur/hauteur, stride réel, profondeur effective, clip, scroll, palette et ownership indépendants.
- Le prototype P1 doit valider DisplayInfo/ModeID 32 bits, seconde RasInfo et publication coopérative MakeScreen/RethinkDisplay avant de considérer 4+4 AGA comme acquis.
- Aucun `FreeBitMap` tant que Copper/DMA ou Blitter peut encore lire la surface ; rollback symétrique, échec de Close conservé.
- Le double buffering de deux PF, Sprite/Bob/Copper/IFF/C2P et la synchronisation Safe/Disp demeurent des lots postérieurs à P1 et exigent leurs propres preuves.

**Étape actuelle** — P1g qualifié WinUAE ; signatures approuvées. [P2a privé](M21_P2A_DRAW_TARGET_MC68020.s) : 1378 appels CPU PASS, [contrat et preuve](../../../docs/M21_P2A_DRAW_TARGETS_2026-12-22.md). [P2b propriétaire](../../../docs/M21_P2B_OWNER_2026-12-22.md) : HUNK MC68020 PASS sous OS simulé, PF2 détaché seul writable, retrait droits avant publication. P2b WinUAE PASS (2 cycles). [P4a DB PF1](../../../docs/M21_P4A_DB_PF1_2026-12-23.md) : M21P4A CPU PASS, 64 swaps et 128 messages précis, PF2 fixe. R1 WinUAE visuel FAIL (intermittent) ; [R2](../../../docs/M21_P4A_R2_COPPER_2026-12-23.md) actualisation ScrollVPort et contrôle LOF, WinUAE ciblé PASS (64 swaps, visuel OK, mémoire stable). [P4b](../../../docs/M21_P4B_INDEPENDENT_PF2_2026-12-23.md) : 64 PF1 swaps, 8 PF2 switches seuls, deux pages PF2 immuables ; CPU PASS. NEXT M21P4B WinUAE ; recyclage PF2, FPS et Gates AMOS non qualifiés. Pas de Lib, AP20, ASC ou ABK modifiés.
