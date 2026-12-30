# M21-G4A — alpha.48G4A TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 260868 octets, SHA256 `a2ae3bcc1cd8954e125c6bf60ae5b03eaba764a752c8268bd4cfb22c74c9ac8e`, MC68020+.
- ASC unique [M21_G4A_TEXT.asc](M21_G4A_TEXT.asc), SHA256 `88cefce636ba83a3780c1f969e0de3c721fb5490af94c48ba129a63e7797ea25`.
- Gate A locale complète PASS, remplacement exceptionnel de la CI bloquée expressément autorisé. B Runtime/C Compiler et visuel PASS auteur le 30/12/2026 ; D non testée. [Journaux et clôture](../../docs/M21_G4A_TEXT_2026-12-30.md#clôture-bc-et-visuelle--30122026). ASC conservé jusqu'à autorisation distincte de bascule G4B. LAST_GOOD alpha.28 intacte.

1. Installer la Lib exacte dans APSystem et redémarrer AMOS. AGA/68020 minimum ; A1200 PAL cycle-exact, sans JIT recommandé. Police bitmap monochrome système standard, banques 22 à 26 libres ; aucun fichier externe.
2. Project -> Merge ASCII. Lancer en Runtime (Prg State 1), récupérer `RAM:M21_G4A_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G4A_COMPILED.TXT`.
4. Vérifier visuellement les textes PF1 à gauche/PF2 à droite, le changement de page PF1, PF2 stable, et le scrolling de bande avec texte hors bande ; absence de corruption et retour AMOS après trois écrans.

Attendu : RESULT 1, ERR 0, VERDICT PASS, TEXTS 22, REFUSALS 49, SWAPS 6, MASKS 21, CASES 6, CLOSE_RETURNED 3, SCROLLS 1. Deltas Chip/Fast mesurés avant journal, zéro souhaité non imposé dans le verdict.

Mire autonome : couples 16/4, 4/16, 4/4 ; masque de glyphes contrôlé par CBlock planaire, pen max puis zéro JAM1 sur fond 1, refus géométriques et pen, isolation PF2, refus après publication et bande IRQ protégée.
[Rapport G4A](../../docs/M21_G4A_TEXT_2026-12-30.md) ; [G3D validé archivé](../passed/M21_G3D_BATCH.asc).
