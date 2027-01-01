# M21-G5B4 — alpha.60G5B4 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 273384 o, SHA256 `01e59d6344dbdf820ec3297feda0ef1664d0d65b66110b93e034f724b157eaef`, MC68020+.
- ASC unique [M21_G5B4_BANK_EDIT.asc](M21_G5B4_BANK_EDIT.asc), SHA256 `3db4a8792f7df6e3c0229d8e42e39b74d6a9f3c516e59b7fcfe9efab49ff3a92`.
- [Gate A native CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53156442568), [reçu exact PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53158954174), LAST_GOOD alpha.28 inchangée.
- Ancien banc validé : [G5B3c2](../passed/M21_G5B3C2_AUTO_UPDATE.asc).

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 26 à 29 libres, aucune ressource externe.
2. Project -> Merge ASCII, lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5B4_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5B4_COMPILED.TXT`.
4. Attendus : RESULT 1, ERR 0, VERDICT PASS, 4 cas, 12 éditions, 36 refus, 12 pixels vérifiés, 4 swaps, 4 closes.
5. Contrôler PF2 bleu fixe, Bobs vert/jaune et absence de corruption, rapporter les deux journaux, deltas Chip/Fast et anomalies éventuelles. D et mesures de performance séparées.

**B/C auteur PASS, visuel RAS (01/01/2027)** : 4 cas, 12 éditions, 36 refus, 12 pixels, 4 swaps, 4 closes, deltas Chip/Fast 0 dans chaque mode. [Journaux et limites](../../docs/M21_G5B4_BANK_EDIT_2027-01-01.md#validation-gate-bc-auteur--01012027). D non testée.
