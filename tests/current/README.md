# M21-G4B1 — alpha.49G4B1 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 261576 octets, SHA256 `35013fab64ecf37dabbaea549fa673a5fc40e326ecb3725d2ee0393e84d45e3d`, MC68020+.
- ASC unique [M21_G4B1_FONT.asc](M21_G4B1_FONT.asc), SHA256 `f2040798f008c4c9324eaceb444b73a22a1c29a11a67bb5f98ff4d1c33cb1fb1`.
- Gate A locale et [CI native PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52867047154). B Runtime/C Compiler et visuel PASS auteur le 31/12/2026 ; D non testée. [Journaux et clôture](../../docs/M21_G4B1_FONT_2026-12-30.md#clôture-bc-et-visuelle--31122026). ASC conservé jusqu'à autorisation distincte de bascule G4B2. LAST_GOOD alpha.28 inchangée.

## WinUAE / Amiga

1. Installer la Lib TEST, redémarrer AMOS et vérifier que topaz.font est accessible ; banques 22 à 25 libres. Aucun fichier ABK/IFF requis.
2. Project -> Merge ASCII. Lancer en Runtime (Prg State 1), récupérer `RAM:M21_G4B1_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G4B1_COMPILED.TXT`.
4. Vérifier les affichages sur les trois combinaisons de profondeur, les changements de police, la restauration et l'absence de corruption graphique.

Attendu : SELECTS=24, TEXTS=24, REFUSALS=25, SWAPS=6, MASKS=12, CLOSE_RETURNED=3, aucune erreur inattendue. SIZE_DIFFS (0 à 3) informatif : diskfont peut retourner la taille bitmap la plus proche.

[Rapport G4B1](../../docs/M21_G4B1_FONT_2026-12-30.md) ; [G4A validé archivé](../passed/M21_G4A_TEXT.asc).
