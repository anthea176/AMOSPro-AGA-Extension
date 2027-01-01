# M21-G5B3c1 — alpha.58G5B3C1 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 271948 o, SHA256 `ba19b344ad0b7af4e2207c14d8380c6cb735cd13e978c2674d461f7f2495c319`, MC68020+.
- ASC unique [M21_G5B3C1_COLLISION.asc](M21_G5B3C1_COLLISION.asc), SHA256 `241a3b0b571bc4dfe2152446ce15e9615a0e7d702c5056e56e81e3637371125a`.
- [Gate A native CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53120921114), LAST_GOOD alpha.28 inchangée.
- Ancien banc validé : [G5B3b2](../passed/M21_G5B3B2_FLIP.asc).

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 26 à 29 libres, aucune ressource externe.
2. Project -> Merge ASCII, lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5B3C1_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5B3C1_COMPILED.TXT`.
4. Attendus : RESULT 1, ERR 0, VERDICT PASS, 4 cas, 8 slots, 24 refus, 64 modes, 400 requêtes, 16 swaps, 4 closes ; relever les deltas Chip/Fast et tout défaut graphique.
5. Communiquer les deux journaux et le résultat visuel. D et mesures de performance séparées.
