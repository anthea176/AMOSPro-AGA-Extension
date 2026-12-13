# G6 alpha.24 V1 — diagnostic de Copper On

[AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) · 199336 octets · SHA256 `ef8600ae2475fc6433084aa150355f9613a25960d49d17cd2b65b4ae7a39f460`. [CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49124142698) sur MC68020 avec fusion simulée. [Échec Runtime alpha.23](../../docs/evidence/M19_G6_ALPHA23_RUNTIME_2026-12-13.TXT) au STAGE 305 après les six couleurs du premier écran.

**Runtime uniquement.** Reprendre la configuration WinUAE du refus, sans modifier CPU, JIT, ROM ni affichage entre les deux versions. Le but est d’obtenir la première comparaison en échec. Aucun passage Compiler demandé. Le résultat peut encore être FAIL.

## Préparation

1. Installer la Lib dans le répertoire des extensions de la configuration AMOS Pro habituelle et relancer AMOS. Le SHA imprimé par le banc indique la version attendue. Il ne mesure pas la Lib chargée.
2. WinUAE AGA PAL, 68030. Conserver les réglages précédents et les noter. Démarrer avec un programme vide, banques 24 et 29 libres. Placer [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) dans le répertoire courant du programme et du futur exécutable.
3. Project → Merge ASCII → [G6_TRANSVERSAL.asc](G6_TRANSVERSAL.asc). Lancer en Runtime (Prg State 1). Sauvegarder `RAM:G6_A24_RUNTIME.TXT` avant relance ou reset. Conserver une capture de chaque mode, bas de l’écran inclus.
4. Sauvegarder le journal même en cas de FAIL. En cas de refus au STAGE 305, chercher `D24 REASON`, `CURSOR_BYTES` et `CAP_BYTES`. Si une copie est disponible, conserver toutes les lignes `D24 SNAP` jusqu’à `D24 SNAP END`. [Décodage des motifs](../proto/g6_rgb24/README.md). Une capacité nulle signale l’absence de copie. Ne pas relancer avant d’avoir sauvegardé le fichier.

## Si On réussit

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

En Runtime, rechercher `D24 LOCATE 1` et, si On réussit, les trois blocs `D24 FIELD MODE` par géométrie. Phase 0 avant ajout, 1 après On, 2 après le troisième Swap. Les valeurs `D24 LOF` sont des LONG signés en décimal, à relire sur 32 bits. Le diagnostic s’arrête à CEND et vérifie les pointeurs avant et après lecture. La prise de vue n’est pas atomique. Un bloc incomplet ou absent rend le relevé insuffisant même si le scénario affiche PASS. Le Compiler ne lit pas les structures Runtime.

Le premier Sprite doit rendre 1 au STAGE 311. Curseur stable attendu à 216 ou 222 octets pour 37 entrées, puis 252 ou 258 octets pour 43 entrées. Le refus de Copper Off avec les Sprites actifs (RC 0) est voulu. Après retrait, Off doit rendre 1. Par exécution, attendre deux MODE PASS, OPENED 2, CLOSED 2, CLOSE_RETURNED 2, SWAPS 6, OFF_REFUSED 2, RESULT 1, ERR 0, CLEAN_ERR 0, VERDICT PASS.

En cas d’erreur, suspendre la campagne. Conserver le journal même partiel, le dernier STAGE/RC, la capture et la configuration WinUAE. En particulier, un refus de On au STAGE 305 peut retirer immédiatement la liste. La phase 0 ne prouve alors pas la séquence fusionnée. Éviter toute conclusion sur le rendu à partir du seul verdict automatique.

## Identités

- G6_ALPHA24_RGB24_V1, 16858 octets, SHA256 `4e1b39a70d645af3bf350b6b5396db0b27ad8992ed60751c7984dd6e7d02f630`.
- ABK inchangée, 8308 octets, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`.
