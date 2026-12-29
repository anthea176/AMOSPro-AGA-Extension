# Banc unique M21-G3A — WinUAE

Lib active de TEST **0.15.0-alpha.42G3A2**, 251192 octets, SHA256 `81d6900ace34ac66261d143269897d03ee03a6f015ff88036caff41a1c175612`. Gate A source PASS ; B Runtime et C Compiler fonctionnelles + visuel PASS auteur le 29/12/2026 ; D non testée.
[ASC actif M21_G3A_AGAPIC.asc](M21_G3A_AGAPIC.asc), source tag M21_G3A2_V1.
[Contrat et preuves G3A2](../../docs/M21_G3A2_AGAPIC_2026-12-28.md). Banc conservé à l’identique jusqu’à bascule autorisée de G3B.

- AMOS Pro, programme neuf, banques 20..24 libres, Merge ASCII ; aucune ressource externe.
- A1200 PAL AGA 68020 cycle-exact sans JIT (configuration à relever).
- Runtime puis vrai AMOS Compiler **sans Include Error Messages**.
- Deux écrans DPF 16/4 et 4/16 ; PF2 avant publication, PF1 double-bufferisé. FICON/FICHIP, capture v1/v2 opaque/masquée, métadonnées, RGB24 local, comparaison RLE et roundtrip, Save/Load, draw pointeur v1 et bank, région, collisions de banque, refus PF2 après publication, retour AMOS.
- Observer les motifs des deux PF et le pointeur ; chaque écran est affiché 100 VBL.
- Attendu : RESULT 1, ERR 0, STAGE 60, CASES 4, CLOSE_RETURNED 2, VERDICT PASS.
- Journaux RAM:M21_G3_RUNTIME.TXT, RAM:M21_G3_COMPILED.TXT (mode strict éventuel RAM:M21_G3_INTERPRETED.TXT).
- Le test écrase RAM:M21_G3_V1.ABK et RAM:M21_G3_V2.ABK. Relever les deltas Chip/Fast ; aucun delta n'est présumé.

[G2](../passed/M21_G2_PALETTE.asc) et [Mixed Depth](../passed/MIXED_DEPTH_ALPHA34.asc) archivés byte-exact ; LAST_GOOD alpha.28 et toutes archives existantes protégées. Aucune promotion.
