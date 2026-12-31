# M21-G5A1 — alpha.51G5A1 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 262716 octets, SHA256 `7f26ac53097fa657e1190e6507b4c1c701311a868a34eeeb6c89c101f9393de2`, MC68020+.
- ASC unique [M21_G5A1_BOB_MASK.asc](M21_G5A1_BOB_MASK.asc), SHA256 `625a87f979800d0a04e18c62ec022576e6873303629526a6a9d65587ffa9219e`.
- Gate A [CI post-bascule PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52910755397) (19/19 workflows). B/C et visuel auteur PASS. LAST_GOOD alpha.28 inchangée.

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS ; banques 27 à 29 libres. Aucune banque externe requise.
2. Project -> Merge ASCII. Lancer en Runtime (Prg State 1), récupérer `RAM:M21_G5A1_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G5A1_COMPILED.TXT`.
4. Sur trois couples de profondeurs PF1/PF2, vérifier les trois Bobs : à gauche et à droite le masque laisse passer le fond bleu, au centre l'image est opaque. Aucun défaut graphique. PF2 scellé après Swap : retrait de masque autorisé dans la banque, Blit refusé.

Attendu : CASES=6, REMOVALS=9, NOOPS=30, PIXELS=18, REFUSALS=3, SWAPS=3, CLOSE_RETURNED=3, ERR=0, VERDICT PASS. Résultats auteur conformes en B/C, deltas Chip/Fast 0 dans les deux modes, aucun problème graphique signalé. D/strict0 et timing non testés.

[Rapport G5A1](../../docs/M21_G5A1_BOB_MASK_2026-12-31.md) ; [G4B2 validé archivé](../passed/M21_G4B2_BANKFONT.asc).
