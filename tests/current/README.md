# M21-G5A2 — alpha.52G5A2 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 262848 octets, SHA256 `e4212bd7b673cbce3e34914c4857275c820eb208f4514cafb6d3a5f7e6610100`, MC68020+.
- ASC unique [M21_G5A2_BOB_BANK_FREE.asc](M21_G5A2_BOB_BANK_FREE.asc), SHA256 `cf964cfa8324ef34b75831827d562b091b081e212a83fb451ab23e1d052c1566`.
- [Gate A source CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52947749796), LAST_GOOD alpha.28 inchangée.

**Banc V2 :** premier Swap avant le démarrage du scrolling ; seconde publication avec scrolling actif. Lib inchangée.

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 26 à 29 libres. Aucune banque externe requise.
2. Project -> Merge ASCII. Lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5A2_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5A2_COMPILED.TXT`.
4. Vérifier les Bobs masqués sur PF1/PF2, les fonds, le Swap et le scrolling (première passe). Aucune corruption graphique ; la banque non ciblée reste utilisable, la banque libérée doit être resélectionnée.

Attendu : CASES=6, FREES=10, NOOPS=12, PIXELS=15, REFUSALS=6, SWAPS=4, CLOSE_RETURNED=3, SCROLLS=1, ERR=0, VERDICT PASS. Relever Chip/Fast delta (attendu 0). V1 Runtime : ERR29 avant toute libération ; V2 : B/C et visuel auteur PASS le 31/12/2026, deltas Chip/Fast 0 dans les deux modes. D non testée.

[Rapport G5A2](../../docs/M21_G5A2_BOB_BANK_FREE_2026-12-31.md) ; [G5A1 validé archivé](../passed/M21_G5A1_BOB_MASK.asc).
