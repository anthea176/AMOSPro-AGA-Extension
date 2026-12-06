# M19 S3a.3 — P12 : compatibilité source des consommateurs du root v15

**06/12/2026 — SOURCE ONLY / CI à constater.** Continuation de [P11](M19_S3A3_P11_ROOT_V15_ENTER_LEAVE_2026-12-06.md) après qualification MC68020. Base main `7b4b6fc2226f05114decd5ab9e490f1f5cd41fb7`. Aucune activation, aucun nouveau `AP20`, aucune nouvelle Lib, aucune modification du `LAST_GOOD`.

## Pourquoi bloquer le raccord

Le root v15 et son propriétaire P5 (anchor 2136 octets, root 2080 octets, pointeur +2076, tag `$000f0858`) ont leurs gardes, ainsi que l'Enter/Leave de P11, qualifiés en tests MC68020. Pourtant, la voie d'émission historique reste **v14** :

- [`m19_s3a3_v14_checkpoint.py`](../tools/m19_s3a3_v14_checkpoint.py) importe directement `m19_s3a3_slot0_source as v14` et appelle `v14.check_source()`, puis `v14.transform()` pour la routine root.
- [`m19_s3a3_dispatch_source.py`](../tools/m19_s3a3_dispatch_source.py) importe `with_schema` du checkpoint v14. Ce chemin n'est **pas migré** et ne sait pas instancier un propriétaire P5 persistant au-delà de root+2075.
- Les sources P4/P5/P7/P8 sont encore des prototypes indépendants. Elles ne sont raccordées ni aux tokens publics ni à la bibliothèque active. Les réponses `P2/P5_RETIRE=0` restent obligatoires, car aucune fin de DMA matériel n'a été démontrée.

**Il serait dangereux de simplement coller P5 dans la voie v14 : les accès à root+2076 liraient hors du root nommé et le protocole de fermeture ne verrait pas le reçu.**

## Livrable de contrôle

- [Garde source P12](../tools/m19_s3a3_v15_consumer_gate.py) : lit les **12 sources exactes** (SHA Git) de l'émission v15, la voie v14 historique, les sources privées P4/P5/P7/P8/P2 et les fragments racine. Génère à partir des emitters réels les six fragments v15 ROOT, REG, CHECK, TAIL, GUARD, PLAN ; vérifie les tailles/tags/scans/contrats, incluant la fermeture sur 507 LONGs et le propriétaire P5 à +2076.
- [Autotests P12](../tools/test_m19_s3a3_v15_consumer_gate.py) : détérioration de chaque source exacte (SHA invalide) et mutations sémantiques de l'owner, de la version, des includes P4/P7/P8, du checkpoint v14, du dispatch et de P2. Le test doit démontrer un **refus** des combinaisons incompatibles, pas tenter de les intégrer.
- [Workflow partagé P4–P12](../.github/workflows/m19-s3a3-first-low-os-bridge.yml) : passe le contrôle P12 après les qualifications précédentes, sans modifier la chaîne VASM ou la politique CPU.

## Verdict imposé

Un **PASS** P12 veut dire « les sources exactes sont auditées et le blocage a été reconnu » ; il ne signifie PAS « v15 prêt à linker ». Le fichier JSON contient obligatoirement :

| Témoin | Valeur |
| --- | --- |
| `private_owner_fragment_consistent` | `true` |
| `v14_checkpoint_still_linked_in_historical_dispatch` | `true` |
| `active_ap20_migration_completed` | `false` |
| `v15_safe_to_link_ap20` | **`false`** |
| `v15_safe_to_release_dma_resources` | **`false`** |

Cela constitue un point d'arrêt technique explicite, et empêche qu'une réussite de tests P4–P11 soit interprétée comme une autorisation de créer une nouvelle candidate installable.

## Qualification CI du 06/12/2026

[**Run 47646165072 — PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47646165072/job/146071491472), commit source exact `318ebc32cacaf7e695434e44588ede90e5fb12de`. **21/21 contrôles P12 PASS** (1 audit complet, 12 mutations d'empreinte Git et 8 mutations sémantiques), six fragments v15 vérifiés et **liaison AP20 correctement bloquée**. Régressions P4 64, P5 60, P6 32, P7 108, P8 152, P9 synthétique 60, P10 synthétique 30, P11 CPU36 et P3c parseur 52 : PASS. [Politique CPU/chemins PASS 47646165195](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47646165195), [documentation/API PASS 47646165107](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47646165107). Ceci ne valide aucune nouvelle Lib ni une adoption Copper/DMA réelle.

## Suite

La prochaine modification de source doit viser le **raccord v15 de l'émetteur de root et de ses consommateurs** dans un builder uniquement *in memory*, puis un contrôle AP20 complet : identité des tokens, offsets, ABI, relocation, sources natives, préflight et retour à l'ancienne image. Ce raccord ne devra pas activer P2_RETIRE ni publier un nouveau binaire, et il ne peut pas démontrer le DMA hardware en lui-même. La première publication alpha.17 reste **B FAIL -206**, C/D non exécutées. Les preuves P3a/P3b/P3c existantes ne sont pas à redemander.
