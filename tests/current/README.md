# M21-G5B2 — alpha.54G5B2 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 266480 o, SHA256 `8d360bd430d751e0f7c53232c95fd2b2be5d0763185687af633cf0d1984c46f2`, MC68020+.
- ASC unique [M21_G5B2_RENDER.asc](M21_G5B2_RENDER.asc), SHA256 `32c3730197dddd246c67805f80c780342f953376733abb980dff74ad36744107`.
- [Gate A native CI PASS (18/18 workflows)](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53014666183), LAST_GOOD alpha.28 inchangée.

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 26 à 29 libres, aucune ressource externe.
2. Project -> Merge ASCII. Lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5B2_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5B2_COMPILED.TXT`.
4. Vérifier le mouvement des Bobs sur PF1, l'absence de traînées/corruption et le PF2 stable.

Attendu : RESULT=1, ERR=0, CASES=4, SLOTS=256, REFUSALS=24, SWAPS=256, CLOSE_RETURNED=4, VERDICT PASS. Relever Chip/Fast delta ; D, strict0, chronométrage et B/C réelles non testés.

[Rapport G5B2](../../docs/M21_G5B2_BOB_RENDER_2026-12-31.md) ; [G5B1 validé archivé](../passed/M21_G5B1_OBJECTS.asc).
