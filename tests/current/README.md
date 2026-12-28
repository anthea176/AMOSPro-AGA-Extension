# Banc unique M21-G2 — WinUAE

Lib active de TEST **0.15.0-alpha.40G2B**, Gate A 9/9 CI, B Runtime et C Compiler sans Include Error Messages PASS, visuel OK auteur ; D non documentée. Banc qualifié conservé pour régression jusqu'à bascule G3 autorisée.
[ASC actif M21_G2_PALETTE.asc](M21_G2_PALETTE.asc), source tag M21_G2B_V1.
[Rapport et protocole complet](../../docs/M21_G2_PALETTE_2026-12-28.md).

- AMOS Pro, programme neuf, banque 20 libre, aucune ABK externe ; Merge ASCII.
- A1200 PAL AGA 68020 cycle-exact sans JIT (configuration à relever).
- Runtime puis vrai AMOS Compiler sans Include Error Messages (décision auteur ; pas d'essai manuel Yes requis).
- Observer les fondus indépendants PF1/PF2, le pointeur et le retour AMOS.
- Attendu : RESULT 1, ERR 0, STAGE 50, CLOSED 3, VERDICT PASS.
- Journaux RAM:M21_G2_RUNTIME.TXT, RAM:M21_G2_COMPILED.TXT, RAM:M21_G2_INTERPRETED.TXT (mode strict).
- Le test écrase RAM:M21_G2_PALETTE.IFF ; aucune ressource externe.
- G2B SHA256 d27ef301884dba8148b7057601abfd134adecd5a26070c6618ae69d758f33194.

Ancien banc [Mixed Depth alpha.34](../passed/MIXED_DEPTH_ALPHA34.asc) archivé sans modification, B/C fonctionnelles historiques PASS. [Preuves](../../docs/MIXED_DEPTH_ALPHA34_BC_2026-12-22.md).
[Audit G3 et contrat proposé](../../docs/M21_G3_IMAGES_AUDIT_2026-12-28.md). LAST_GOOD alpha.28 et archives existantes protégées. Aucune promotion.
