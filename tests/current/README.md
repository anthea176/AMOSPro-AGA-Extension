# M21-G5C1a — alpha.61G5C1A TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 277044 o, SHA256 `1dd83f629b5ff580071df691f68d60fe3edcbb22c8a6e08041bcf25c192b94da`, MC68020+.
- ASC unique [M21_G5C1A_AGSP_BANK.asc](M21_G5C1A_AGSP_BANK.asc), SHA256 `6fd6a21ce00fa22a7d84d2d402f630c7ee04bed1d07fadba9579b9f5227b7430`.
- [Gate A native CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53188442756), [reçu exact PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53191716483). LAST_GOOD alpha.28 inchangée.
- Ancien banc validé : [G5B4](../passed/M21_G5B4_BANK_EDIT.asc).

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 28 et 29 libres, aucune ressource externe.
2. Project -> Merge ASCII, lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5C1A_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5C1A_COMPILED.TXT`.
4. Attendus : RESULT 1, ERR 0, VERDICT PASS, 4 cas, 20 éditions, 20 refus, 4 closes.
5. Contrôler PF1 jaune et PF2 bleu sans corruption, relever Chip/Fast et anomalies éventuelles. Pas de Get/Show matériel ; Gate D séparée.

**B/C auteur PASS, visuel RAS (01/01/2027)** : 4 cas, 20 éditions, 20 refus, 4 closes, deltas Chip/Fast 0 dans les deux modes. [Journaux et limites](../../docs/M21_G5C1A_AGSP_METADATA_2027-01-01.md#validation-gate-bc-auteur--01012027). Gate D non testée.
