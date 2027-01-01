# M21-G5B3b2 — alpha.57G5B3B2 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 271268 o, SHA256 `355fac7362e4f639ff9435fdd3bbf5d155746631c4cc2dfaa5348e04f1dbd6bd`, MC68020+.
- ASC unique [M21_G5B3B2_FLIP.asc](M21_G5B3B2_FLIP.asc), SHA256 `695a04d486f105b7bd6a0569fd2857c60b1288b33acaa94368f98744a2f0f04a`.
- [Gate A native CI PASS (20/20 workflows)](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53056216208), LAST_GOOD alpha.28 inchangée.
- Ancien banc validé : [G5B3b1](../passed/M21_G5B3B1_PLANES.asc).

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 26 à 29 libres, aucune ressource externe.
2. Project -> Merge ASCII, lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5B3B2_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5B3B2_COMPILED.TXT`.
4. Attendus : RESULT 1, ERR 0, VERDICT PASS, 4 cas, 256 slots, 24 refus, 16 modes, 40 swaps, 4 closes ; relever les deltas Chip/Fast et tout défaut graphique (retournements, ancrage X/Y, plans préservés, opacité, fond restauré, scintillement/corruption).
5. Communiquer les deux journaux et le résultat visuel. D et mesures de performance séparées.
