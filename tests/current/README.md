# M21-G3C1 — CBlocks Dual Playfield / alpha.45G3C1

Bibliothèque de TEST : [AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), MC68020+, 256596 octets, SHA256 `2271e8b57090111a8dbb29f937f5872f21337972d2c108fcc669d29b1a0de83f`.
ASC unique : [M21_G3C1_CBLOCK.asc](M21_G3C1_CBLOCK.asc), SHA256 `a3d30e3c2490e2a47b30681f239534e2c2a62baa338dac30479774acd9b18808`.
A CI 13/13, Runtime B et Compiler C PASS (18/18 cas, mémoire nette nulle), visuel auteur « ras ». D et strict0 non testés. LAST_GOOD reste alpha.28.

## Test WinUAE

1. Installer la Lib active (pas LAST_GOOD) ; démarrer AMOS et vérifier que les banques 23 et 24 sont libres. Aucune fixture ni autre extension requise. PAL AGA 68020+, cycle-exact, sans JIT, Chip/Fast RAM.
2. Charger l'ASC. Exécuter avec AMOS Runtime (Prg State 1), récupérer `RAM:M21_G3C1_RUNTIME.TXT`.
3. Compiler réellement **sans Include Error Messages** (Prg State -1), exécuter, récupérer `RAM:M21_G3C1_COMPILED.TXT`. Mode interprété distinct, ne remplace pas B/C.
4. Vérifier les écrans aux deux publications de chaque cas (PF1 16/PF2 4, PF1 4/PF2 16, PF1 4/PF2 4). Pas de corruption, clignotement, bavure au bord droit/bas, palette anormale, Guru ou blocage ; retour AMOS normal.

## Attendus par mode

| Compteur | Valeur |
| --- | ---: |
| RESULT / ERR / VERDICT | 1 / 0 / PASS |
| CASES / CLOSE_RETURNED | 18 / 3 |
| CAPTURES / RECAPTURES | 39 / 18 |
| DRAWS / RESTORES | 21 / 19 |
| PIXELS / PALETTE | 477 / 48 |
| PADDING / CROSS_PF | 192 / 1 |
| REFUSALS / SWAPS | 86 / 6 |

Les trois méthodes CPU8/CPU16/Blitter, les largeurs 8/16/24, les bords droit et bas, les recaptures sans réallocation, le padding, l'index 0 opaque, les palettes, les refus d'alignement/géométrie/méthode/profondeur et PF2 publié sont vérifiés. Les pixels sont relus via AGAPIC, pas via les mêmes CBlocks. Le log mesure Chip/Fast net : signaler tout delta, même en cas de PASS. Pas de mesure de performance ni de preuve D.

[Rapport technique G3C1](../../docs/M21_G3C1_CBLOCK_2026-12-29.md) ; [banc G3B précédent et IFF exacts dans Git](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/24e0c6d474a580c2c38b9d7e63a61e6de2870b85/tests/current). Mixed Depth et G2 archivés intacts.
