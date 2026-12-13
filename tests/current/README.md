# G6 alpha.25 V2 — témoin mémoire corrigé sous WinUAE

[AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) · 199216 octets · SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. [CI MC68020](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49127475459) sur fusion simulée. [Gates B/C fonctionnelles de V1 PASS et relevés Copper validés le 13/12/2026](../../docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) ; [endurance mémoire préparée, non exécutée](../../docs/M19_G6_ALPHA25_MEMORY_ENDURANCE_2026-12-13.md). **V2 Runtime sous WinUAE PASS** le 13/12/2026 : deux modes, 6 Swaps, `RESULT 1 ERR 0 CLEAN_ERR 0`, variation Chip/Fast **0 octet** après fermeture du journal. **Le Compiler V2 et l'endurance ne sont pas demandés** ; V1 B/C restent historiquement PASS. La Lib alpha.25 et les tests graphiques restent inchangés. Les anciens journaux V1 et leur validation historique sont préservés. Gate D physique non testée. Les [résultats alpha.22](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/cc49de61251023e3e3d961caf7fe603ee39efda2/tests/current/README.md) concernent le RGB4.

Vérifier en priorité le STAGE 305 (Aga Copper On, RC 1) puis le STAGE 311. Le [relevé alpha.24](../../docs/evidence/M19_G6_ALPHA24_RUNTIME_2026-12-13.TXT) s’arrêtait à 305. La copie privée D24 a été retirée. Le banc D25 conserve les lectures des listes actives.

## Mesures V2 et journal persistant

Le banc écrit sur `SYS:` par défaut, **volume disque accessible en écriture et NON adossé à `RAM:`**. Si `SYS:` est protégé ou est un disque RAM, modifier uniquement `_LOGROOT$="SYS:"` en tête du source pour viser un volume persistant accessible (`DH0:`, `WORK:`, etc.). L'échec `LOG OPEN FAILED` est bloquant. Les fichiers sont écrasés au prochain passage du même mode.

Quatre points séparés : `MEM PRE_LOG_OPEN` (P0 : avant le journal), `MEM PRE_AGA LOG_OPEN` (P1 : après contrôles et ouverture du journal, avant le premier écran AGA), `MEM POST_AGA LOG_OPEN` (P2 : après les deux Close et le nettoyage AGA, journal toujours ouvert) et `MEM POST_LOG_CLOSE` (P3 : journal fermé, avant sa réouverture `Append` pour enregistrer la valeur capturée). `MEM TOTAL_DELTA` = P3-P0 ; `MEM AGA_WINDOW_DELTA` = P2-P1 uniquement si `MEM AGA_WINDOW_VALID 1`. Une valeur négative indique moins de mémoire libre. L'observation P3 est prise **avant** `Append`, pas après la fermeture finale de l'appendice. Ces écarts incluent encore les allocations éventuelles d'AMOS et du système de fichiers : une exécution n'établit pas une fuite.

## Préparation

1. Installer la Lib dans le répertoire des extensions de la configuration AMOS Pro habituelle et relancer AMOS. Le SHA imprimé par le banc indique la version attendue. Il ne mesure pas la Lib chargée.
2. WinUAE AGA PAL, 68030, cycle exact, JIT désactivé. Démarrer avec un programme vide, banques 24 et 29 libres. Placer [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) dans le répertoire courant du programme et du futur exécutable.
3. Project → Merge ASCII → [G6_TRANSVERSAL.asc](G6_TRANSVERSAL.asc). Lancer en Runtime (Prg State 1). Relever `SYS:G6_A25M_RUNTIME.TXT` (ou le volume choisi) et le retour console. Ne pas le confondre avec l'archive V1 `RAM:G6_A25_RUNTIME.TXT`. Conserver une capture de chaque mode, bas de l’écran inclus.
4. **Campagne V2 terminée au Runtime.** Sur décision de l'auteur, ne demander ni nouvel essai AMOS Compiler V2 ni les 50 cycles d'endurance. Conserver la campagne V1 B/C et le journal Runtime V2 comme preuves distinctes. Si la qualification est rouverte ultérieurement, le mode compilé nécessitera sa propre exécution ; il n'est pas couvert par le Runtime V2.

## Ce qui doit apparaître

Deux ouvertures successives en 256 couleurs, 320×256 puis 352×288. Deux Sprites classiques 17 et 18 et un Bob blanc 16×16 se déplacent en trois étapes de 60 VBL. Contrôler les couleurs des Sprites, les traînées, le scintillement, la restauration du pointeur et le retour à AMOS. Les lignes sont relatives au ViewPort.

| Première ligne | COLOR00 | Couleur |
|---:|---|---|
| 20 | $E72539 | Rouge |
| 80 | $36D872 | Vert |
| 140 | $274BEB | Bleu |
| 200 | $FF9A27 | Orange |
| 230 | $9835D2 | Violet |
| 255 | $FEFCEA | Blanc cassé sur une ligne |
| 256 | $16CADE | Turquoise en 352×288 uniquement |

La ligne locale 256 est distincte du passage physique 255 → 256. Avec une origine de 44, celui-ci survient entre les lignes locales 211 et 212, dans la zone orange. Vérifier la transition suivante vers le violet et l’absence de retour prématuré de couleur en haut. Le cadrage WinUAE peut masquer les dernières lignes.

## Relevés

En Runtime, rechercher `D25 LOCATE 1` et les trois blocs `D25 FIELD MODE` par géométrie. Phase 0 avant ajout, 1 après On, 2 après le troisième Swap. Les valeurs `D25 LOF` sont des LONG signés en décimal, à relire sur 32 bits. Le diagnostic s’arrête à CEND et vérifie les pointeurs avant et après lecture. La prise de vue n’est pas atomique. Un bloc incomplet ou absent rend le relevé insuffisant même si le scénario affiche PASS. Le Compiler ne lit pas les structures Runtime.

Le premier Sprite doit rendre 1 au STAGE 311. Curseur stable attendu à 216 ou 222 octets pour 37 entrées, puis 252 ou 258 octets pour 43 entrées. Le refus de Copper Off avec les Sprites actifs (RC 0) est voulu. Après retrait, Off doit rendre 1. Par exécution, attendre deux MODE PASS, OPENED 2, CLOSED 2, CLOSE_RETURNED 2, SWAPS 6, OFF_REFUSED 2, RESULT 1, ERR 0, CLEAN_ERR 0, VERDICT PASS.

En cas d’erreur, suspendre la campagne. Conserver le journal même partiel, le dernier STAGE/RC, la capture et la configuration WinUAE. En particulier, un refus de On au STAGE 305 peut retirer immédiatement la liste. La phase 0 ne prouve alors pas la séquence fusionnée. Éviter toute conclusion sur le rendu à partir du seul verdict automatique.

## Identités

- **Banc actif V2** : `G6_ALPHA25_RGB24_V2`, 16929 octets ASCII/LF, SHA256 `bad72da5dc8ac53c69c13e6b594bf41df4505d9e73554816ae77d867d89b2f7f`. Runtime V2 PASS ; Compiler V2 et endurance non demandés.
- **Référence V1 B/C PASS** : `G6_ALPHA25_RGB24_V1`, 15740 octets, SHA256 `0a7ddebd346c982fe619f6622a506134bb66a5e490ad99dbe520e4b97abeca3c` ([commit V1](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d281c8d5da41870752109589ad6252dbc54cc17d/tests/current/G6_TRANSVERSAL.asc)).
- ABK inchangée, 8308 octets, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`.
