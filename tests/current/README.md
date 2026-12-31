# M21-G4B2 — alpha.50G4B2 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 262676 octets, SHA256 `7c2d8931d94b88237d8a87a2fafc3176d2c131f74f5a44b26d397cc950fc04b0`, MC68020+.
- ASC unique [M21_G4B2_BANKFONT.asc](M21_G4B2_BANKFONT.asc), SHA256 `68856b123a727f139fd320a3cd9e70322f2b1172f0eb2b0812e237469be34609`.
- Gate A [CI post-bascule PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52907732676) (18/18 workflows). B Runtime/C Compiler et visuel auteur PASS le 31/12/2026 ; D non testée. ASC conservé jusqu'à autorisation distincte de bascule suivante ; LAST_GOOD alpha.28 inchangée.

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS et vérifier que topaz.font est accessible ; banques 22 à 25 libres. Copier [Hwarf1252S.abk](Hwarf1252S.abk) (SHA256 `f47218c4cec07ac342a3f85a3fc112a8e35754201a20ec6b7650cf9d01c16308`) dans RAM:. AMCAF non requise.
2. Project -> Merge ASCII. Lancer en Runtime (Prg State 1), récupérer `RAM:M21_G4B2_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G4B2_COMPILED.TXT`.
4. Vérifier les affichages sur trois couples de profondeurs, les deux routes BankFont, Erase après sélection, refus sans changement de masque, remplacement OS/défaut/BankFont, fermeture et réouverture ; absence de corruption graphique.

Attendu : SELECTS=15, TEXTS=24, REFUSALS=13, SWAPS=6, MASKS=9, CLOSE_RETURNED=3, ERR=0, VERDICT PASS. Deltas Chip/Fast à relever (diagnostic, pas de seuil arbitraire). B/C et visuel PASS, deltas Chip/Fast 0 dans les deux modes. [Journaux et clôture](../../docs/M21_G4B2_BANKFONT_2026-12-31.md#clôture-bc-et-visuelle--31122026).

[Rapport G4B2](../../docs/M21_G4B2_BANKFONT_2026-12-31.md) ; [G4B1 validé archivé](../passed/M21_G4B1_FONT.asc).
