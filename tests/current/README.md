# M21-G5B3c2 — alpha.59G5B3C2 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 272340 o, SHA256 `fd0775cf134623001756c5fbd77d53d940d3c3e7d7b71323a6fb109b4f935481`, MC68020+.
- ASC unique [M21_G5B3C2_AUTO_UPDATE.asc](M21_G5B3C2_AUTO_UPDATE.asc), SHA256 `15a9d3c4faf30bb58bd52d05f82bb55cdebce4739479c31e083b19771641c7d9`.
- [Gate A native CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53126596808), LAST_GOOD alpha.28 inchangée.
- Ancien banc validé : [G5B3c1](../passed/M21_G5B3C1_COLLISION.asc).

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 26 à 29 libres, aucune ressource externe.
2. Project -> Merge ASCII, lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5B3C2_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5B3C2_COMPILED.TXT`.
4. Attendus : RESULT 1, ERR 0, VERDICT PASS, 4 cas, 4 slots, 24 refus, 32 swaps animation, 8 pixels fond rétabli, 64 swaps totaux, 4 closes.
5. Contrôler le déplacement du Bob jaune sur les deux fonds alternés, PF2 bleu fixe, image explicitement préparée préservée, fond restauré après Off. Communiquer les deux journaux, deltas Chip/Fast et tout défaut graphique. D et mesures de performance séparées.
