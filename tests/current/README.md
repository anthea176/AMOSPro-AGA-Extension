# M21-G5B1 — alpha.53G5B1 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 264280 o, SHA256 `00bd6d09820cba97784adb3537dbc696ff02f37b70d0a133486c0d084676d57e`, MC68020+.
- ASC unique [M21_G5B1_OBJECTS.asc](M21_G5B1_OBJECTS.asc), SHA256 `e5e92ad533cffdb3a9ec15d71d53efcf0738f56834972ee1c68db49ad2718d52`.
- [Gate A native CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52963239596), LAST_GOOD alpha.28 inchangée.

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 26 à 29 libres, aucune ressource externe.
2. Project -> Merge ASCII. Lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5B1_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5B1_COMPILED.TXT`.
4. Vérifier l'absence de corruption graphique : rectangle jaune PF1 et fond bleu sur moitié basse PF2 ; aucun Bob persistant dessiné à ce stade.

Attendu : CASES=4, SLOTS=256, REFUSALS=36, SWAPS=4, CLOSE_RETURNED=4, ERR=0, VERDICT PASS. Relever Chip/Fast delta (attendu 0). B/C PASS auteur, D/strict0 non testés. Chip/Fast delta 0 dans les deux modes. CI historique Mixed Depth corrigée et PASS ; banc conservé.

[Rapport G5B1](../../docs/M21_G5B1_BOB_OBJECTS_2026-12-31.md) ; [G5A2 validé archivé](../passed/M21_G5A2_BOB_BANK_FREE.asc).
