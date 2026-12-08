# G5-P5a — Préqualification de 128 Bobs persistants (table privée)

**8 décembre 2026 — PASS CPU ciblé**, commit [8b53a431](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/8b53a4312222b5b74fe934b0e0ec1218a95b8b19), [GitHub Actions 48020212749](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48020212749), [job 147319161768](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48020212749/job/147319161768).

**Périmètre exact : la table native privée P0e est vérifiée à 128 slots ; elle n'est PAS reliée au moteur public.** Ne pas présenter « 128 Bobs opérationnels » sur la Lib 0.15.0-alpha.14 ou sur la candidate G5-P4b.

## Source et résultat

Le script [m19_g5_object_capacity_probe.py](../tools/m19_g5_object_capacity_probe.py) charge et authentifie l'émetteur [m19_p0e_object_table_emit.py](../tools/m19_p0e_object_table_emit.py), blob Git **04ad69c389e5115ef91402e1f151d60405e48b47**. Dans un espace Python isolé, il remplace uniquement **MAX_OBJECTS = 64 par 128**. Il réémet les deux tables depuis la source ; il ne modifie pas l'émetteur historique.

| Propriété | Table historique | Table privée 128 testée |
| --- | ---: | ---: |
| Capacité | 64 | **128** |
| Octets par objet | 24 | **24** |
| Taille totale de la routine et de la table | 2332 | **3868** |
| Données objet | 1536 | **3072** |
| Offset object_root | 788 | **788** |
| Offset object_table | 796 | **796** |
| Changements de code avant les données | — | **5 octets** |
| Écart de données total | — | **+1536 octets** |
| SHA256 routine native | 7c7486f57a00e6c1c0839a5d2472df2596c9d25fbd95a4b7ae4e4ed231127409 | **9c3214ef41e1a8dbb7438f4e866256e2a917bbfce94119a8bf52f9f2232d913e** |

La source native cible **MC68020/68EC020 minimum**, conserve la taille des records, les offsets de code et le registre d'identité du propriétaire.

## Qualification CPU

Le banc [test_m19_g5_object_capacity_cpu.py](../tools/test_m19_g5_object_capacity_cpu.py) exécute les **vrais octets MC68020 du module privé 128 slots**, sur les placements **0x10000** et **0x21000**, avec Exec AttnFlags modélisé.

**542 contrôles P5a PASS (271 par placement)** : reset initial, Put/Read des **128 IDs**, données banque/image/X/Y/active exactes, bornes ID 0/129/65536/−1, Off et réactivation de 128, refus d'un propriétaire différent, refus sans MC68020, reset intégral et nouvelle identité de propriétaire. Le test vérifie l'intégrité de tous les slots et des 24 octets de chaque record.

Le banc historique 64 slots est également **PASS : 316 contrôles**, et l'alpha.14 de référence a conservé ses octets/signatures. Les fichiers installables, LAST_GOOD, ASC/ABK et répertoires de tests protégés sont inchangés.

## Dépendances d'intégration bloquantes

Les sources actives imposent **64** ailleurs que dans P0e :

1. **Identité / estampilles** : [m19_p0f_object_identity_emit.py](../tools/m19_p0f_object_identity_emit.py) fige le nombre de stamps à MAX_OBJECTS × 16, soit **1024 octets** ; à 128, il faut **2048 octets**. Les déplacements PC-relatifs, le calcul OBJECT_REL et l'assertion de routine historique de 2332 octets doivent être reconstruits et vérifiés à partir des sources, pas neutralisés arbitrairement.
2. **Gestion des banques** : [m19_p1e_bank_edit_emit.py](../tools/m19_p1e_bank_edit_emit.py) contrôle des spans **64 × 24** et **64 × 16**, et balaye **64** objets deux fois, dans le précontrôle et la publication d'une banque. Un slot ignoré risquerait de conserver une référence périmée après édition.
3. **Swap / Update** : [m19_p2d_bob_auto_update_emit.py](../tools/m19_p2d_bob_auto_update_emit.py) balaye **MAX_OBJECTS × SLOT_BYTES** pour détecter les objets actifs avant la transaction. La taille et les vérifications TypeOfMem doivent couvrir tous les objets.
4. **Relais et intégration AGA/BOBS** : [m19_p0e_v2_object_bridge_emit.py](../tools/m19_p0e_v2_object_bridge_emit.py), [m19_p0e_split_bridge_emit.py](../tools/m19_p0e_split_bridge_emit.py) et les builders associés posent des longueurs et offsets historiques fixes. Agrandir P0e de **1536 octets** puis les stamps de **1024 octets** ajoute **2560 octets** de données et peut dépasser les portées Compiler V2 / PC16 ou déplacer les points d'entrée.
5. **Restitution des fonds** : l'état des pages B8, Clear, Close/End et la gestion du propriétaire doivent être requalifiés avec des Bobs dont l'ID dépasse 64. Aucun résultat visuel ni cycle public Bob/Swap n'est validé ici.

L'option de travail pour **G5-P5b** est une implantation relogeable sourcée des tables agrandies, avec adaptation groupée des stamps, edits, balayage et pointeurs, puis vérification des **deux pages** avant nouvelle candidate AP20. Ne pas traiter les 64 Bobs comme une simple constante de configuration.

## Statut de livraison

- **PASS :** faisabilité native de la table privée 128, tests CPU/CI, régression historique.
- **NON TESTÉ / NON INTÉGRÉ :** API publique 128 Bobs, collision, dessin, Save/Restore B8, cycle Safe/Swap/Close/End, AMOS Runtime B, vrai Compiler C et matériel D.
- **Candidate courante inchangée :** G5-P4b RAM **194956 octets**, SHA256 **f7390a306a685eb0d032ebb345ebeff4aedf6af8680a2d6d49a7cc7f3659ded1**.
- **Protection :** alpha.14, LAST_GOOD, ASC/ABK et tests passés conservés.
