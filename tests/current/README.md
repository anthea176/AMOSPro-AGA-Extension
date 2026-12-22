# Banc unique alpha.34 — WinUAE

B/C fonctionnelles PASS auteur le 22/12/2026, sur le banc corrigé `MIXED_DEPTH_ALPHA34b.asc`, conservé octet pour octet sous le nom canonique `MIXED_DEPTH_ALPHA34.asc`. Lib de test alpha.34 inchangée, MC68020 minimum ; LAST_GOOD alpha.28 protégée.

Importer l'ASC dans un programme AMOS neuf, banques 20–23 libres ; aucune ABK externe. Exécuter en interprété puis compilé avec la même extension.

- [Runtime](../../docs/evidence/MIXED_A34_RUNTIME_2026-12-22.TXT) (Prg State 1), [Compiler](../../docs/evidence/MIXED_A34_COMPILED_2026-12-22.TXT) (Prg State -1).
- Attendu et observé pour les deux : RESULT 1, ERR 0, STAGE 2, PIXELS 18, OPENED 6 CLOSED 6, VERDICT PASS.
- [Clôture et limites](../../docs/MIXED_DEPTH_ALPHA34_BC_2026-12-22.md).
- Gate D non testée. Pas de promotion LAST_GOOD.
