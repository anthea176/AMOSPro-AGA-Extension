# M21-G5C1b — alpha.62G5C1B TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 281236 o, SHA256 `a4b4595653733379c96df222d1d4d170488f75031e7cbedfb6d7b0c8cd54c39c`, MC68020+.
- ASC unique [M21_G5C1B_CAPTURE.asc](M21_G5C1B_CAPTURE.asc), SHA256 `fd12ebb795dd517cf88f6132e25d0268d9549f018a4128c6f96e5b9162e390b5`.
- [Gate A native CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53217817789), [reçu exact](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53196893473). LAST_GOOD alpha.28 inchangée.
- Ancien banc validé : [G5C1a](../passed/M21_G5C1A_AGSP_BANK.asc).

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 28 et 29 libres, aucune ressource externe.
2. Project -> Merge ASCII, exécuter en Runtime (Prg State 1), relever `RAM:M21_G5C1B_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), relever `RAM:M21_G5C1B_COMPILED.TXT`.
4. Attendus : RESULT 1, ERR 0, VERDICT PASS, 4 cas, 12 captures (EDITS), 20 refus, 4 closes.
5. Vérifier rendu PF1/PF2 et swaps sans corruption, et deltas Chip/Fast. Pas d'affichage sprite matériel. D à établir.

**02/01/2027 : B Runtime et C Compiler PASS, visuel RAS auteur.** 4 cas, 12 captures, 20 refus, 4 closes, deltas Chip/Fast 0 dans les deux modes. CI post-bascule 30/30 PASS. [Preuves brutes](../../docs/M21_G5C1B_AGSP_CAPTURE_2027-01-01.md#validation-gates-bc--02012027). D non testée. Banc conservé.
