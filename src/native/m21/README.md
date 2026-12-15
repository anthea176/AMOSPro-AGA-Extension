# M21 — Dual Playfield (P0 ; P1a-P1d sources isolées)

15/12/2026 — **P1a/P1b/P1c qualifiés en Gate A ciblée : VASM reproductible et instructions MC68020 sous Unicorn/OS simulé**. P1c ajoute attach/detach + rollback coopératif pour seuls ModeID DPF historiques reconnus. Aucun raccordement AP20, aucune API publique, aucune nouvelle Lib, aucun essai WinUAE/AmigaOS réel ni preuve de 4+4 AGA.

## Sources P1a/P1b/P1c isolées

- [M21_P1A_DPF_MODE_SCAN_MC68020.s](M21_P1A_DPF_MODE_SCAN_MC68020.s) : lecture `NextDisplayInfo` et `GetDisplayInfoData` uniquement ; retourne ModeID, flags et profondeur maximale annoncée par la Display Database. **Ne crée aucun écran et ne démontre pas 4+4.**
- [Contrat et limites P1a](../../../docs/M21_P1A_MODE_DISCOVERY_2026-12-15.md), [tests statiques/modèle hôte](../../../tools/test_m21_p1a_source.py) (7/7 PASS), [tests CPU MC68020](../../../tools/test_m21_p1a_native_cpu.py) (6/6 PASS, OS simulé).
- [M21_P1B_DPF_PREPARE_MC68020.s](M21_P1B_DPF_PREPARE_MC68020.s) : ouvre un écran Intuition **standard**, alloue un BitMap PF2 indépendant et prépare son `RasInfo` **détaché**, sans affichage DPF. La fermeture attend `CloseScreen` avant de libérer PF2 ; refus OS = contexte et allocations conservés pour réessai. [Tests CPU P1b](../../../tools/test_m21_p1b_native_cpu.py) : 6/6 PASS sous OS simulé.
- [Rapport P1a/P1b Gate A](../../../docs/M21_P1B_NATIVE_SOURCE_GATE_A_2026-12-15.md) · [CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49609516202) : P1a 360 octets, P1b 932 octets, VASM deux passes reproductibles.
- [M21_P1C_DPF_ATTACH_MC68020.s](M21_P1C_DPF_ATTACH_MC68020.s) : attach/detach de RasInfo2 avec `Forbid/Permit`, `MakeScreen/RethinkDisplay`, refus des ModeID étendus et état incertain empêchant `P1b CLOSE`. [Tests CPU P1c](../../../tools/test_m21_p1c_native_cpu.py) : 8/8 PASS sous OS simulé, VASM 944 octets. [Rapport P1c](../../../docs/M21_P1C_DPF_ATTACH_GATE_A_2026-12-15.md) · [CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49614661645).
- [M21_P1D_OS_CLI_MC68020.s](M21_P1D_OS_CLI_MC68020.s) : deux programmes AmigaOS CLI/HUNK **M21SCAN (aucun écran)** et **M21VIEW (essai DPF 1+1 volontaire si ModeID `$00000400` réellement inventorié)**. Bitmap PF1 320×200 et PF2 352×224, palette bornée à `ColorMap.Count`, sortie Shell journalisée, état incertain conservé sans unload. [Banc et mode d'emploi WinUAE](../../../docs/M21_P1D_WINUAE_CLI_PROBE_2026-12-15.md) · [CI de construction/artifact](../../../.github/workflows/m21-p1a-native-gate-a.yml). **HUNK construit ≠ WinUAE testé.**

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

P1d livre désormais la sonde **autonome CLI/HUNK**, prête à être **exécutée par l'utilisateur dans WinUAE** selon le protocole lié ci-dessus. L'assemblage est vérifié, **aucun résultat visuel/OS réel n'est encore reçu** ; les modes AGA étendus et 4+4 restent refusés. Après observation concluante du mode legacy, étudier VideoControl/palettes, puis AGA étendu avant une éventuelle intégration AP20. **Lib alpha.28, LAST_GOOD et banc ASC actif inchangés.**
