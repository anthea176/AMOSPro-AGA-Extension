# G5-P4a — Augmentation contrôlée de la capacité Batch BOB1

## État et preuve — 8 décembre 2026

**Gate A CPU ciblée : PASS** sur le commit [57839418](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/57839418e7a9877ffa7d2eb65d76712e68c80bcb), [CI 48012248433](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48012248433), job [147292729576](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48012248433/job/147292729576).

| Identité | Résultat |
| --- | --- |
| Parent P3 exact | 194956 octets, SHA256 `ce66eac9a0e3be62b678260a59408aa178663668a6b967d5ba0a65d454c3399e` |
| Nouvelle candidate P4a en RAM | **194956 octets**, SHA256 `c692e10f0288c7334254b139efd376e31c503b4130e4cb70c031947c3bfe2573` |
| Delta | **1 octet** modifié dans la garde du nombre Batch |
| API/AP20 | 257 entrées, 118 commandes/119 signatures et offsets préservés |
| Groupe affecté | **Bob 248**, préambule public Batch seulement |
| Format BOB1 | Version 1, en-tête 16 octets, descripteur 20 octets, nombre LONG |
| Capacité vérifiée | 256, **257** et **512** acceptés ; **513** refusé proprement |
| Distribuable | **Non**, candidate en RAM, alpha.14 et LAST_GOOD inchangées |

## Source exacte et contrat

Le [builder source P4a](../tools/m19_g5_batch_capacity_source.py) part de la candidate P3 authentifiée et du fichier historique [m19_bob_batch_emit.py](../tools/m19_bob_batch_emit.py), épinglé par son blob Git. Les deux versions sont réémises depuis cette source. La partie native avant les backends AGAPIC/FICON doit être identique aux octets groupés P3, hormis le contrôle `CMPI.L #256,D0` remplacé par `CMPI.L #512,D0`. L'ensemble du reste de l'image, du backend AGAPIC et des pointeurs de service est conservé octet pour octet ; aucun changement de format ni de signature.

Ce correctif augmente seulement une **capacité logicielle**. Le calcul `16 + 20 × Count` utilise encore un `MULU.W` et doit donc être requalifié avant de dépasser le domaine UWORD. Le budget réel du DATA bank et sa validation exacte avant la première écriture restent actifs. En cas d'échec sur une image source tardive, les pixels écrits précédemment dans le BACK restent présents et il ne faut pas effectuer de Swap : comportement historique inchangé.

## Tests réels

Le [banc CPU public](../tools/test_m19_g5_batch_capacity_cpu.py) utilise le **vrai stub Batch AP20 de la candidate P4a et ses peintres natifs**, dans les placements mémoire nommés runtime/direct. AMOS, Exec, graphics.library et Blitter sont **modélisés** ; ce n'est pas une Gate B ou C.

**10 scénarios PASS** : 256/257/512 descripteurs × 2 placements, avec oracle des pixels, padding, FRONT/BACK, banques et canaris ; refus de 513 et refus d'une discordance Count/en-tête × 2 placements. En CI, les régressions CBlock historiques ont aussi passé **69 cas positifs, 19 refus et 48 scénarios R68**. Les dossiers dist/, tests/current/ et tests/passed/ sont inchangés.

Le premier run [48011875837](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48011875837) a échoué sur une assertion de comparaison qui incluait le dispatcher AP20 dans le préambule. L'assertion a été rectifiée dans 57839418, sans changement du delta natif, et le run final a passé.

## Ce qui reste ouvert

**512 n'est pas l'objectif final** : c'est un jalon de non-régression avant une capacité réellement fondée sur la taille du DATA bank, les bornes de compteur et le coût mémoire, sans plafond arbitraire. Il reste à auditer et corriger conjointement :
- les **64 Bobs persistants**, avec leurs tables et l'état de restauration sur deux pages ;
- les **4096 images AGBO**, les tables de 40 octets, les IDs, les formats compatibles et tous les consommateurs ;
- les budgets séparés : **4 Mio pixels/image, 16 Mio par banque/stage, 2 Mio par page**, et la banque AGACBLK1 (1 Mio), sans retirer aveuglément les contrôles de mémoire.

Gate A intégrale, B AMOS Runtime, C véritable Compiler, D matériel physique : **non qualifiées pour P4a**. Ne pas promouvoir ni installer cette candidate avant campagne regroupée et décision explicite.
