# M21 — Dual Playfield (P0 ; P1a-P1f sources isolées)

**16/12/2026 — Retour WinUAE P1f : FAIL `0100 000F` (Exec AN_BadFreeAddr), après 192 frames et CLEAN.** La Gate A CPU reste PASS mais le banc 4+4 animé n'est **pas sûr à relancer**. Test de séparation : `M21E44` statique après reset et snapshot ; voir [diagnostic](../../../docs/M21_P1F_ORTHOGONAL_SCROLL_2026-12-16.md). Aucune Lib modifiée.

**16/12/2026 — P1f Gate A ciblée [PASS CI 49874796569](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49874796569) :** HUNK CLI MC68020 isolé `M21F44`, PF1 défilement X et PF2 bandes Y (pen local 0 transparent), écriture directe des plans Chip visibles. `WaitTOF` ne valide ni absence de tearing ni double buffering. [Source](M21_P1F_SCROLLTEST_MC68020.s) · [helper](M21_P1F_SCROLL_MC68020.s) · [protocole](../../../docs/M21_P1F_ORTHOGONAL_SCROLL_2026-12-16.md). Aucune Lib/AP20/ASC modifiée.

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

- Rester sur `main` ; `dist/AMOSPro_AGA.Lib` alpha.28 demeure le seul binaire installable, `dist/AMOSPro_AGA_LAST_GOOD.Lib` est protégée.
- Cible obligatoire pour tout nouveau `.s` : commentaire `AGA_NATIVE_MIN_CPU: MC68020`, VASM et AP20 V2 source validé.
- Aucun choix de numéro d'unité AP20, de token, d'offset State, de signature ou de route RBSR/relocation avant preuve du raccordement.
- L'Open/Close single-PF et tous les chemins jusqu'à 256 couleurs restent intacts ; ne pas ôter la garde DPF du legacy Open.
- Les deux surfaces devront avoir bitmap, largeur/hauteur, stride réel, profondeur effective, clip, scroll, palette et ownership indépendants.
- Le prototype P1 doit valider DisplayInfo/ModeID 32 bits, seconde RasInfo et publication coopérative MakeScreen/RethinkDisplay avant de considérer 4+4 AGA comme acquis.
- Aucun `FreeBitMap` tant que Copper/DMA ou Blitter peut encore lire la surface ; rollback symétrique, échec de Close conservé.
- Le double buffering de deux PF, Sprite/Bob/Copper/IFF/C2P et la synchronisation Safe/Disp demeurent des lots postérieurs à P1 et exigent leurs propres preuves.

**Étape actuelle : qualifier les trois HUNK P1e sous WinUAE, séquentiellement 2+2 → 3+3 → 4+4**, en exigeant à chaque essai les deux motifs, le rapport de base des palettes, `DETACH/CLOSE/CLEAN`, retour Shell et Chip stable. Le 1+1 P1d a déjà été observé visuellement. Les modes AGA étendus, l'intégration AP20, Runtime B et Compiler C restent bloqués tant que le 4+4 réel et sa fermeture ne sont pas prouvés. **Lib alpha.28, LAST_GOOD et banc ASC actif inchangés.**
