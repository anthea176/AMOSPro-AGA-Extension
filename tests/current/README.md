# M21-G5B3a — alpha.55G5B3A TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 269788 o, SHA256 `dd42281c4325c442d2d16820fbc13ea575d12e194986be79e87a0031c3f1204d`, MC68020+.
- ASC unique [M21_G5B3A_ORDER_CLIP.asc](M21_G5B3A_ORDER_CLIP.asc), SHA256 `be42269fece63aba837426afc77fd6c5a2c7b2806c83641d270cc03086fda6b8`.
- [Gate A native CI PASS (18/18 workflows)](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53027445986), LAST_GOOD alpha.28 inchangée.
- Ancien banc validé : [G5B2](../passed/M21_G5B2_RENDER.asc).

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 26 à 29 libres, aucune ressource externe.
2. Project -> Merge ASCII, lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5B3A_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5B3A_COMPILED.TXT`.
4. Attendus : RESULT 1, ERR 0, VERDICT PASS, 4 cas, 256 slots, 16 modes, 12 refus, 40 swaps, 4 closes ; relever les deltas Chip/Fast et tout défaut graphique (ordre, limites, fond restauré, scintillement/corruption).
5. Communiquer les deux journaux et le résultat visuel. D et mesures de performance séparées.
