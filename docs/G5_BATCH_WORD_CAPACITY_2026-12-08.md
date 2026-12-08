# G5-P4b — Capacité Batch liée au calcul sûr MULU.W

## Preuve du 8 décembre 2026

**Gate A CPU ciblée : PASS** sur le commit [d69af66a](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/d69af66a39ffcabff8e50a5cd6be90b59b438dbc), [CI native 48018582747](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48018582747), [job 147313684782](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48018582747/job/147313684782).

| Élément | Résultat exact |
| --- | --- |
| Parent G5-P4a | 194956 octets, SHA256 c692e10f0288c7334254b139efd376e31c503b4130e4cb70c031947c3bfe2573 |
| Candidate G5-P4b | **194956 octets**, SHA256 **f7390a306a685eb0d032ebb345ebeff4aedf6af8680a2d6d49a7cc7f3659ded1** |
| Groupe | **Bob 248 seulement**, préambule public Aga Bob Batch |
| Changement | **2 octets** de l'immédiat du contrôle de Count, 512 → 65535 |
| API/AP20 | 257 entrées, 118 commandes, 119 signatures ; tokens, tailles, offsets et relocalisations inchangés |
| Format BOB1 | Version 1, en-tête **16 octets**, record **20 octets**, Count et champ d'en-tête LONG |
| Allocation | Payload exact **16 + 20 × Count**, vérifié contre la longueur du DATA bank AMOS, allocation et résidence contrôlées |
| Livraison | **Candidate RAM uniquement**, aucune modification de l'alpha.14 / LAST_GOOD / ASC / ABK |

## Pourquoi 65535, et pas une valeur arbitraire

Le code natif historique calcule la taille avec **MULU.W D1,D0** : il multiplie les **16 bits bas** de Count par 20 et produit un résultat **32 bits**. Le calcul est donc exact pour un Count **compris entre 1 et 65535**, mais tronquerait silencieusement le Count de 65536 ou davantage. Cette limite provient de **l'implémentation actuelle du calcul**, pas du format BOB1 (dont le champ est LONG). Le nouveau contrôle rejette ces valeurs avant toute lecture de la banque.

Dans le domaine autorisé, la taille maximale possible est **1 310 716 octets**, soit 16 + 20 × 65535. Le contrat ne garantit pas la disponibilité mémoire : la banque doit avoir **exactement** la longueur calculée, être accessible dans la mémoire requise et passer les validations historiques, avant tout pixel. Le nombre d'éléments effectivement utilisable dépend donc de la banque fournie, dans cette limite arithmétique.

[Builder G5-P4b](../tools/m19_g5_batch_word_capacity_source.py) : repart du parent G5-P4a intégralement authentifié et des émetteurs Batch historiques épinglés par empreinte de blob Git. Les nouvelles émissions natives doivent conserver taille, étiquettes et backends AGAPIC/FICON privés, et ne différer du préambule P4a que sur les **deux octets** attendus de **CMPI.L #512,D0 → #65535,D0**. Aucune construction depuis un désassemblage de la Lib installée.

## Qualification ciblée

Le [banc CPU public](../tools/test_m19_g5_batch_word_capacity_cpu.py) exécute les **octets réels du stub AP20 et du Batch natif** sur MC68020, avec services AMOS/Exec/graphics et mémoire de test **modélisés**, dans les deux placements mémoire runtime et direct (noms du banc, pas un vrai AMOS Runtime/Compiler).

**14 scénarios PASS (7 par placement)** :
- **513 et 1024** descripteurs : rendu effectif et oracle indépendant des pixels, padding, FRONT/BACK et intégrité des banques.
- **4097** : dernier descripteur invalide, refus avant le premier dessin ; démontre que le précontrôle parcourt bien le descripteur d'index 4097, au-delà de l'ancien plafond 4096.
- **65535** avec banque intentionnellement trop courte : le contrôle de Count laisse passer la valeur et le contrôle d'enveloppe la refuse, sans aucun dessin. **Ce scénario ne valide pas 65535 dessins réussis.**
- **65536**, **0** et **-1** : refus avant consultation de la banque, sans lecture des 16 bits tronqués.

La même CI a exécuté les régressions CBlock historiques : **69 tests positifs + 19 refus**, ainsi que **48 scénarios R68**. Vérification finale des dossiers protégés **PASS**.

## Limites et suite

Ce lot clôt le **plafond Batch arbitraire à 512** mais **ne libère pas la totalité du champ LONG Count**. Un passage au-delà de 65535 nécessiterait de modifier l'arithmétique et le contrôle des débordements en 32 bits MC68020, avec requalification des accès, temps de traitement et budgets réels. Éviter de confondre une borne démontrée avec une promesse de performances.

Restent dans G5 : **64 Bobs persistants**, **4096 images AGBO**, contrôles de budget par image et par page, stage/banques et budgets mémoire. Les 64 Bobs constituent une **table privée de 24 octets par entrée**, utilisée par les routines de mise à jour et remise à zéro ; ne pas augmenter son compte sans revoir toutes les tailles et accès.

**Qualification actuelle : Gate A CPU ciblée uniquement.** Gate A intégrale, B AMOS Runtime/WinUAE, C vrai AMOS Compiler et D matériel/DMA restent **NON EXÉCUTÉES** pour cette candidate. Aucune promotion ni installation de Lib.
