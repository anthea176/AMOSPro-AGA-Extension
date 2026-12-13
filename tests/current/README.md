# G6 alpha.25 V1 — Copper RGB24 sous WinUAE

[AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) · 199216 octets · SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. [CI MC68020](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49127475459) sur fusion simulée. [Gates B/C fonctionnelles PASS et relevés Copper validés le 13/12/2026](../../docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) ; [endurance mémoire préparée, non exécutée](../../docs/M19_G6_ALPHA25_MEMORY_ENDURANCE_2026-12-13.md). Les étapes ci-dessous restent le protocole de reproduction sur la même Lib. Gate D physique non testée. Les [résultats alpha.22](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/cc49de61251023e3e3d961caf7fe603ee39efda2/tests/current/README.md) concernent le RGB4.

Vérifier en priorité le STAGE 305 (Aga Copper On, RC 1) puis le STAGE 311. Le [relevé alpha.24](../../docs/evidence/M19_G6_ALPHA24_RUNTIME_2026-12-13.TXT) s’arrêtait à 305. La copie privée D24 a été retirée. Le banc D25 conserve les lectures des listes actives.

## Préparation

1. Installer la Lib dans le répertoire des extensions de la configuration AMOS Pro habituelle et relancer AMOS. Le SHA imprimé par le banc indique la version attendue. Il ne mesure pas la Lib chargée.
2. WinUAE AGA PAL, 68030, cycle exact, JIT désactivé. Démarrer avec un programme vide, banques 24 et 29 libres. Placer [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) dans le répertoire courant du programme et du futur exécutable.
3. Project → Merge ASCII → [G6_TRANSVERSAL.asc](G6_TRANSVERSAL.asc). Lancer en Runtime (Prg State 1). Sauvegarder `RAM:G6_A25_RUNTIME.TXT` avant relance ou reset. Conserver une capture de chaque mode, bas de l’écran inclus.
4. Si le Runtime, le relevé et le visuel sont conformes, compiler ce même ASC avec AMOS Compiler relancé. Exécuter le nouveau binaire (Prg State −1) et sauvegarder `RAM:G6_A25_COMPILED.TXT`. Le mode interprété ne valide aucune de ces étapes.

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

- G6_ALPHA25_RGB24_V1, 15740 octets, SHA256 `0a7ddebd346c982fe619f6622a506134bb66a5e490ad99dbe520e4b97abeca3c`.
- ABK inchangée, 8308 octets, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`.
