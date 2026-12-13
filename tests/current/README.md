# G6 alpha.22 V1 — test simultané sous WinUAE

**0.15.0-alpha.22 en test** · 196696 octets · SHA256 `30a0588a20c3f4c947134e5e4d231fcc6b86bcf22927eacb32acd87f1bc10f9b`. [CI MC68020](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49088288214) validée sur 43 contrôles et 16 scénarios. Runtime et Compiler PASS sur le scénario G6. Visuel partiel, matériel non testé. LAST_GOOD P2d-L2b protégée.

Le [relevé Runtime alpha.21 V2](../../docs/evidence/M19_G6_ALPHA21_RUNTIME_V2_2026-12-13.TXT) est rejoué en CI. Sur cette configuration, le premier Sprite doit maintenant rendre 1 au STAGE 311. En Runtime, vérifier `D22 READY 1` et les deux positions enregistrées dans `D22 SAVED CURSOR OFFSET`. Attendu pour neuf entrées, 48 avant et après le Sprite (CEND) ou 54 avant et après (fin exclusive). Le diagnostic est en lecture seule. Si READY vaut 0 ou si −115 revient, conserver le relevé complet même sans STOP 20 et suspendre le Compiler.

## Résultats du 13/12/2026

[Runtime](../../docs/evidence/M19_G6_ALPHA22_RUNTIME_2026-12-13.TXT) et [Compiler](../../docs/evidence/M19_G6_ALPHA22_COMPILED_2026-12-13.TXT) sur 68030 donnent chacun deux MODE PASS, six Swaps, deux refus attendus de Copper Off, deux fermetures et aucune erreur. STAGE 311 revient à 1. En Runtime le curseur reste à +48 dans les deux modes vidéo. La capture confirme les bandes, les deux Sprites et le Bob blanc sur une image. Le mouvement et le retour du pointeur restent à confirmer.

## Préparation

1. Installer uniquement [AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) dans le répertoire des extensions de la configuration AMOS Pro habituelle. Relancer AMOS et le Compiler après remplacement. Le SHA imprimé par le programme est attendu, pas mesuré en RAM.
2. WinUAE AGA PAL, 68030 JIT activé. Démarrer avec un programme vide, banques 24 et 29 libres. Placer [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) dans le répertoire courant du programme et du futur exécutable. Aucune ressource IFF ou commande C2P utilisée.
3. Project → Merge ASCII → [G6_TRANSVERSAL.asc](G6_TRANSVERSAL.asc). Lancer en Runtime. Sauvegarder `RAM:G6_A22_RUNTIME.TXT` (Prg State 1) avant relance ou reset.
4. Si le Runtime et le visuel sont conformes, compiler ce même ASC avec AMOS Compiler, lancer le nouvel exécutable et sauvegarder `RAM:G6_A22_COMPILED.TXT` (Prg State −1) avant reset. Le mode interprété ne valide aucune de ces deux étapes.

## Contrôle

Deux ouvertures successives en 256 couleurs, 320×256 puis 352×288. Bandes COLOR00 rouge, verte, bleue puis noire. Deux Sprites classiques (17 et 18) et un Bob blanc 16×16 se déplacent en trois étapes, 60 VBL par position. Vérifier la coexistence, les couleurs des Sprites, l’absence de traînées ou de scintillement, la restauration du pointeur et le retour à AMOS. Le test ne mesure pas les FPS.

Le refus de Copper Off avec les Sprites actifs (RC 0) est voulu. Après leur retrait, Off doit rendre 1. Attendus par exécution : deux MODE PASS, OPENED 2, CLOSED 2, CLOSE_RETURNED 2, SWAPS 6, OFF_REFUSED 2, RESULT 1, ERR 0, CLEAN_ERR 0, VERDICT PASS. La mémoire finale inclut le journal encore ouvert. Le verdict automatique ne valide pas le rendu.

En cas d’erreur, arrêter la campagne et conserver le journal même partiel, le dernier STAGE/RC, la capture et la configuration WinUAE. En cas de blocage, relever le dernier affichage ou le Guru avant reset. Ne pas remplacer la Lib automatiquement.

## Identités

- G6_ALPHA22_CONCURRENT_V1, 14420 octets, SHA256 `1b7850c087aa300671ddc62bcdc49eee6e9d5fa31ec70f473ab3a998b7888806`.
- ABK inchangée, 8308 octets, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`.
- [Protocole et résultats alpha.20 V3](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d0c57f51a4b960d356d0de82a7bdc5d63937ea36/tests/current/README.md). Les essais précédents séparaient Sprite et Copper.
