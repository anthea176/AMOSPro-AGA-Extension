# M21-G5B3b1 — alpha.56G5B3B1 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 269924 o, SHA256 `ea63b6698a48799a608ce3f082a8e28f65379cc9b6b7a59bc45a21522195eb78`, MC68020+.
- ASC unique [M21_G5B3B1_PLANES.asc](M21_G5B3B1_PLANES.asc), SHA256 `a2c6be53ca8fc2d5934f1e51c76d9d88b875238172ac073281c8e99c62e62c5e`.
- [Gate A native CI PASS (21/21 workflows)](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53031220978), LAST_GOOD alpha.28 inchangée.
- Ancien banc validé : [G5B3a](../passed/M21_G5B3A_ORDER_CLIP.asc).

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 26 à 29 libres, aucune ressource externe.
2. Project -> Merge ASCII, lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5B3B1_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5B3B1_COMPILED.TXT`.
4. Attendus : RESULT 1, ERR 0, VERDICT PASS, 4 cas, 256 slots, 24 refus, 24 sélections, 56 swaps, 4 closes ; relever les deltas Chip/Fast et tout défaut graphique (plans préservés, opacité, fond restauré, scintillement/corruption).
5. Communiquer les deux journaux et le résultat visuel. D et mesures de performance séparées.
