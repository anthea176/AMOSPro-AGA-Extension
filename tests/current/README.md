# Banc unique alpha.34 — WinUAE

Installer `dist/AMOSPro_AGA.Lib` comme extension de test (Runtime et Compiler), MC68020 minimum. Conserver LAST_GOOD alpha.28.

Importer `MIXED_DEPTH_ALPHA34.asc` dans un programme AMOS neuf, banques 20–23 libres. Aucune ABK externe nécessaire.
Exécuter en interprété puis compiler et exécuter le même ASC, sans modification.

- Journaux : `RAM:MIXED_A34_INTERPRETED.TXT`, `RAM:MIXED_A34_COMPILED.TXT` (ou `RAM:MIXED_A34_RUNTIME.TXT` selon Prg State).
- Attendu : RESULT 1, ERR 0, PIXELS 18, OPENED 6 CLOSED 6, VERDICT PASS.
- Envoyer les deux journaux, y compris en cas d'échec, et signaler tout crash ou anomalie visuelle.

Gate A CPU : PASS (modèle, pas WinUAE). B/C/D : non testées. Aucune promotion LAST_GOOD.
