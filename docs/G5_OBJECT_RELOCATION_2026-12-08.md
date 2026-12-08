# G5-P5b — Audit de relogement des 128 objets dans la candidate complète

## Résultat du 8 décembre 2026

**Décision technique : REJETER l'agrandissement direct du groupe CORE 145.** Le prototype privé P5a 128 objets est valide, mais **il n'est pas intégrable par simple append** dans la candidate G5-P4b. La vérification utilise le builder authentifié G5-P4b et la source exacte des émetteurs P0e/P0f.

- [Preuve source P5b — CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48031447283) : composition P0d+P0e+relais+signatures isolée : ancien **61 604**, nouveau **64 164**, limite Compiler V2 **65 534**. **Cette estimation isolée est insuffisante** pour qualifier l'intégration.
- [Audit de la candidate complète P4b](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48032083305) : le builder reconstruit **194 956 octets**, SHA256 **f7390a306a685eb0d032ebb345ebeff4aedf6af8680a2d6d49a7cc7f3659ded1**, puis trouve le marqueur natif P0e+relais+P0f dans CORE 145. Le premier run de cet audit [48031675822](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48031675822) a correctement détecté un débordement ; le contrôle a été converti en **refus attendu** pour empêcher toute future tentative de liaison hors limite.

| Grandeur | Octets |
| --- | ---: |
| Groupe AGA CORE 145 réel de P4b | **64 042** |
| Ancien assemblage isolé P0e/P0f | 61 604 |
| Code supplémentaire de la candidate réelle | **1 438** |
| Table privée P0e 64 → 128 | **+1 536** |
| Signatures d'identité 64 → 128 | **+1 024** |
| Extension totale à prévoir | **+2 560** |
| Groupe CORE 145 si extension en place | **66 602** |
| Limite V2 par groupe | **65 534** |
| **Dépassement** | **1 068** |

La mesure isolée de 64 164 octets **ne donne donc pas la capacité du groupe actif**. Aucune candidate AP20 128 Bobs n'est construite ni présentée comme qualifiée.

## Implantations à approfondir

Ces nombres ne sont que des *budgets de données* : les routines et relocations nécessaires à la nouvelle organisation **ne sont pas prises en compte**.

| Option théorique | CORE 145 hors table extraite | Données dans autre îlot | Marge CORE avant nouveau code |
| --- | ---: | ---: | ---: |
| Extraire les signatures (128 × 16) | **64 554** | **2 048** | **980** |
| Extraire les objets (128 × 24) | **63 530** | **3 072** | **2 004** |

**Aucune des deux options n'est implémentée.** Elles exigent des accès source-relocables sûrs, une adresse de propriétaire stable, une gestion de durée de vie cohérente, l'actualisation du relais depuis A5+$1c8, ainsi que l'audit PC16/AP20. Ne jamais utiliser un pointeur absolu de process ni un saut entre groupes supposé PC16.

## Travail restant pour G5-P5c

1. Choisir et implémenter une séparation **source native MC68020**, avec les tables externalisées et un relais à adresse vérifiée ; remettre à plat P0e/P0f et les offsets du bridge sans dépasser Compiler V2. Vérifier la réinitialisation de **toutes les 128 entrées** au Close/End.
2. Mettre à jour ensemble **m19_p1e_bank_edit_emit.py** (précontrôle puis commit des stamps/objets), **m19_p2d_bob_auto_update_emit.py** (balayage avant Swap), les chemins Get/Set/Off, Save/Restore B8, Clear et invalidations. Les erreurs tardives doivent refuser le Swap et préserver les deux fonds.
3. Construire une **nouvelle candidate en mémoire** avec tous les pointeurs/AP20 et relocations revérifiés ; ajouter des tests CPU publics avec IDs 64, 65, 127, 128, 129, collisions, banque absente/changée, Safe, deux pages, Close/End et échecs d'allocation.
4. Reporter les validations AMOS Runtime B, vrai Compiler C et matériel D à la campagne transversale 0.15. Aucun test manuel Sprite annulé n'est relancé.

## Invariants conservés

La candidate P4b reste **194 956 octets**, SHA256 **f7390a306a685eb0d032ebb345ebeff4aedf6af8680a2d6d49a7cc7f3659ded1**, **257 entrées AP20, 118 commandes/119 signatures**. Alpha.14, LAST_GOOD, ASC, ABK, tests courants/passés et archives **inchangés**. Source P5b uniquement, sans publication de Lib.

Les scripts de contrôle sont [m19_g5_object_stamp_layout_probe.py](../tools/m19_g5_object_stamp_layout_probe.py) et [test_m19_g5_object_stamp_candidate_layout.py](../tools/test_m19_g5_object_stamp_candidate_layout.py).
