# G6 alpha.23 V1 — Copper RGB24 sous WinUAE

[AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) · 199196 octets · SHA256 `755e4bd57488c0b60c8557743b38245941d120e9475da80460f45c82ef06843e`. [CI MC68020](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49118241501) sur fusion simulée. La validation WinUAE et le rendu restent à faire. Les [résultats alpha.22](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/cc49de61251023e3e3d961caf7fe603ee39efda2/tests/current/README.md) concernent le RGB4.

## Préparation

1. Installer la Lib dans le répertoire des extensions de la configuration AMOS Pro habituelle et relancer AMOS. Le SHA imprimé par le banc indique la version attendue. Il ne mesure pas la Lib chargée.
2. WinUAE AGA PAL, 68030, cycle exact, JIT désactivé. Démarrer avec un programme vide, banques 24 et 29 libres. Placer [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) dans le répertoire courant du programme et du futur exécutable.
3. Project → Merge ASCII → [G6_TRANSVERSAL.asc](G6_TRANSVERSAL.asc). Lancer en Runtime (Prg State 1). Sauvegarder `RAM:G6_A23_RUNTIME.TXT` avant relance ou reset. Conserver une capture de chaque mode, bas de l’écran inclus.
4. Si le Runtime, le relevé et le visuel sont conformes, compiler ce même ASC avec AMOS Compiler relancé. Exécuter le nouveau binaire (Prg State −1) et sauvegarder `RAM:G6_A23_COMPILED.TXT`. Le mode interprété ne valide aucune de ces étapes.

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

En Runtime, rechercher `D23 LOCATE 1` et les trois blocs `D23 FIELD MODE` par géométrie. Phase 0 avant ajout, 1 après On, 2 après le troisième Swap. Les valeurs `D23 LOF` sont des LONG signés en décimal, à relire sur 32 bits. Le diagnostic s’arrête à CEND et vérifie les pointeurs avant et après lecture. La prise de vue n’est pas atomique. Un bloc incomplet ou absent rend le relevé insuffisant même si le scénario affiche PASS. Le Compiler ne lit pas les structures Runtime.

Le premier Sprite doit rendre 1 au STAGE 311. Curseur stable attendu à 216 ou 222 octets pour 37 entrées, puis 252 ou 258 octets pour 43 entrées. Le refus de Copper Off avec les Sprites actifs (RC 0) est voulu. Après retrait, Off doit rendre 1. Par exécution, attendre deux MODE PASS, OPENED 2, CLOSED 2, CLOSE_RETURNED 2, SWAPS 6, OFF_REFUSED 2, RESULT 1, ERR 0, CLEAN_ERR 0, VERDICT PASS.

En cas d’erreur, suspendre la campagne. Conserver le journal même partiel, le dernier STAGE/RC, la capture et la configuration WinUAE. En particulier, un refus de On au STAGE 305 peut retirer immédiatement la liste. La phase 0 ne prouve alors pas la séquence fusionnée. Éviter toute conclusion sur le rendu à partir du seul verdict automatique.

## Identités

- G6_ALPHA23_RGB24_V1, 15740 octets, SHA256 `8fe949a91604d442c2314be46e7e64184ec64c149105805c4a13e66613e06034`.
- ABK inchangée, 8308 octets, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`.
