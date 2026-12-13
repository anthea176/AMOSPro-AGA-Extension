# G6 alpha.21 — test simultané sous WinUAE

**13/12/2026 — G6 0.15.0-alpha.21, bascule de test autorisée après [CI corrigée PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49085416738).** Unique Lib active `dist/AMOSPro_AGA.Lib`, 196656 octets, SHA256 `9d38f38e60e19148b0ceccf2f3675463fc864ddf473e7317e317614a9319859b`. Copper RGB4 et Sprites simultanés avec Bob et Swap. Gate A ciblée MC68020 14/14, AP20/ABI/PC16 PASS. **[Gate B Runtime FAIL](../../docs/evidence/M19_G6_ALPHA21_RUNTIME_2026-12-13.TXT)** au premier Sprite (320×256, STAGE 311, RC −115, ERR 52) après Copper On RC 1. Aucun Swap. Suspendre le Compiler jusqu’au diagnostic. C et D non testées, visuel inconnu. LAST_GOOD P2d-L2b protégée. Ne pas promouvoir. Les mentions antérieures de l’alpha.20 active ou de l’alpha.21 privée sont historiques.

## Préparation

1. Installer uniquement [AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) dans le répertoire des extensions de la configuration AMOS Pro habituelle. Relancer AMOS et le Compiler après remplacement. Le SHA imprimé par le programme est attendu, pas mesuré en RAM.
2. WinUAE AGA PAL, 68030 JIT activé. Démarrer avec un programme vide, banques 24 et 29 libres. Placer [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) dans le répertoire courant du programme et du futur exécutable. Aucune ressource IFF ou commande C2P utilisée.
3. Project → Merge ASCII → [G6_TRANSVERSAL.asc](G6_TRANSVERSAL.asc). Lancer en Runtime. Sauvegarder `RAM:G6_A21_RUNTIME.TXT` (Prg State 1) avant relance ou reset.
4. Si le Runtime et le visuel passent, compiler à neuf le même ASC avec AMOS Compiler, lancer l’exécutable et conserver `RAM:G6_A21_COMPILED.TXT` (−1). Le mode interprété strict (0) écrit `RAM:G6_A21_INTERPRETED.TXT`.

## Contrôle

Deux ouvertures successives en 256 couleurs, 320×256 puis 352×288. Bandes COLOR00 rouge, verte, bleue puis noire. Deux Sprites classiques (17 et 18) et un Bob blanc 16×16 se déplacent en trois étapes, 60 VBL par position. Vérifier la coexistence, les couleurs des Sprites, l’absence de traînées ou de scintillement, la restauration du pointeur et le retour à AMOS. Le test ne mesure pas les FPS.

Le refus de Copper Off avec les Sprites actifs (RC 0) est voulu. Après leur retrait, Off doit rendre 1. Attendus par exécution : deux MODE PASS, OPENED 2, CLOSED 2, CLOSE_RETURNED 2, SWAPS 6, OFF_REFUSED 2, RESULT 1, ERR 0, CLEAN_ERR 0, VERDICT PASS. La mémoire finale inclut le journal encore ouvert. Le verdict automatique ne valide pas le rendu.

En cas d’erreur, arrêter la campagne et conserver le journal même partiel, le dernier STAGE/RC, la capture et la configuration WinUAE. En cas de blocage, relever le dernier affichage ou le Guru avant reset. Ne pas remplacer la Lib automatiquement.

## Identités

- G6_ALPHA21_CONCURRENT_V1, 10048 octets, SHA256 `926f4ae1e9245484c2f51a16a53a59da251039a68e017ae12b1973f28d9b290f`.
- ABK inchangée, 8308 octets, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`.
- [Protocole et résultats alpha.20 V3](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d0c57f51a4b960d356d0de82a7bdc5d63937ea36/tests/current/README.md). Les essais précédents séparaient Sprite et Copper.
