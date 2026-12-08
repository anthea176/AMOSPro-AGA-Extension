# G5-P5d-a — Cycle de vie privé des 128 Bobs externes (MC68020)

**8 décembre 2026 — SOURCE + CPU ciblé PASS**, branche `main`.

- [Source émetteur](../tools/m19_g5_object_lifecycle_probe.py) · [Banc CPU](../tools/test_m19_g5_object_lifecycle_cpu.py) · [workflow](../.github/workflows/m19-g5-object-lifecycle.yml)
- [CI G5-P5d-a 48066645750 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48066645750) sur [`a06ea749`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/a06ea7494276c8bedc39369c5398241e5a5c148e).
- Politique CPU et chemins de livraison : **PASS** sur ce commit.
- **Statut strict : privé isolé, NON LIÉ à AP20, NON installable et NON qualifié pour la production.** Aucune nouvelle commande ni lib 128 objets.

## Provenance et identité native

| Élément | Valeur |
| --- | --- |
| Source P0e originale authentifiée | blob Git `04ad69c389e5115ef91402e1f151d60405e48b47` |
| Préfixe P5c conservé byte-exact | 876 octets, SHA256 `b42c2f2c0d1c18a30205cc33ed9e4587d6533f0932e21640a5ce3b0d6f6677b3` |
| Nouveau module natif privé P5d-a | **1446 octets**, SHA256 `8cf9e89cc05df10289353a752450314debcec5710df3314f9d234535d250301c` |
| Records | **128 × 24 = 3072 octets** alloués séparément |
| CPU cible | **MC68020 / 68EC020 minimum** |
| ABI privée | registres AMOS conservés hors D2=0 / D3=succès ou refus |
| Close/End publics | **NON raccordés** ; le `object_close_entry` privé exige des consommateurs déjà arrêtés |

L'émetteur réutilise intégralement les 876 octets P5c. Les anciennes entrées P0e sont conservées sous les labels privés `object_*_raw_entry` ; les nouvelles entrées `put/off/read/reset` passent par une garde commune. Aucune source native issue du désassemblage du binaire installé.

## Gestion mémoire et protection

- `object_open_entry` vérifie le CPU, l'A5 propriétaire et l'absence de session existante. Il appelle Exec `AllocMem(3072, MEMF_PUBLIC|MEMF_CLEAR)` (LVO -198) ; sans succès, rien n'est publié.
- Après contrôle de l'alignement, de l'addition de fin sans débordement et de `TypeOfMem` sur les **deux extrémités**, le pointeur et son propriétaire sont publiés à la racine P0e et dans une copie privée indépendante (deux LONG).
- Les quatre wrappers `put/off/read/reset` refusent un propriétaire erroné, un pointeur nul/impair, un pointeur racine divergent de la copie privée, une plage invalide et l'absence du MC68020, avant toute lecture/écriture des 3072 octets.
- Si l'un des deux `TypeOfMem` échoue immédiatement après un `AllocMem` réussi, `FreeMem(ptr, 3072)` (LVO -210) fait le rollback sans publication.
- `object_close_entry`, **privé uniquement**, valide propriétaire et plage, désarme les deux pointeurs puis libère exactement 3072 octets. L'appelant devra garantir préalablement l'absence d'accès Bob/Blitter/B8 et la restitution des deux fonds ; **ce prérequis n'est pas encore implémenté**.
- `TypeOfMem` seul ne démontre ni l'ownership ni l'absence d'accès concurrents : l'identité d'allocation est dérivée exclusivement de notre `AllocMem` privé et répétée dans le shadow. Le modèle CPU ne remplace pas l'épreuve sur AmigaOS réel.

Références ABI : [Exec AllocMem / FreeMem / TypeOfMem](https://wiki.amigaos.net/wiki/Exec_Memory_Allocation), [table des LVO classiques](https://arisamiga.github.io/amiga-bootcamp/04_linking_and_libraries/lvo_table/).

## Tests effectivement exécutés

[Job GitHub Actions 48066645750](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48066645750) :

- **86 scénarios P5d-a PASS**, dans deux placements MC68020, émulateur Unicorn, appels aux octets natifs générés avec services Exec modélisés.
- Ouverture, échec AllocMem, refus en absence d'AFF_68020 ; échec TypeOfMem sur début et fin avec FreeMem exact et zéro publication.
- Ouverture double/étrangère refusée, objets 1/64/65/127/128, ID 129 refusé, lecture/Off/Reset, identité du propriétaire et canaris préservés.
- Pointeurs racine/shadow incohérents (même lorsque l'adresse cible est dans la zone RAM), blocage des opérations et de la libération ; TypeOfMem défaillant avec données préservées.
- Close privé, libération exactement une fois, refus post-close et réouverture sous un autre propriétaire.
- **562 contrôles P5c PASS** dans le même workflow ; politique MC68020 et vérification de la lib classique PASS. `dist/`, `tests/current/`, `tests/passed/` et `archive/` inchangés.

**Non exécutés :** construction d'une candidate AP20 P5d, Gate A intégrale, AMOS interprété/Runtime B, vrai Compiler C, matériel physique D, restitution B8, DMA/Blitter et vérification WinUAE. Aucune revendication de PASS pour ces parties.

## Correction d'une estimation P5c

Le budget P5c précédent inscrivait **64610 octets**, mais les nombres publiés donnent arithmétiquement **64042 − 2332 + 876 + 1024 = 63610 octets** : l'estimation P5c surestimait CORE145 de 1000 octets, avant intégration réelle. Ce défaut est **documentaire**, il n'a modifié aucune candidate ni aucun résultat CPU. La marge théorique P5c corrigée est 1924 octets sous 65534.

Pour P5d-a : **64042 − 2332 + 1446 + 1024 = 64180 octets**, soit **1354 octets de marge théorique** pour CORE145, avant les relais, corrections P0f/P1e/P2d, close et éventuels ajouts. **Ce calcul ne démontre aucun lien V2 valide** ; l'intégration effective pourra dépasser cette marge.

## Travail restant — G5-P5d-b et suivants

1. Réémettre P0f et les **128 signatures de 16 octets**, y compris les routes de liaison vers les nouvelles entrées P0e, sans supposer que les anciennes distances PC16/AP20 sont encore valides.
2. Généraliser ensemble **P1e Bank Edit**, **P2d Update/Swap**, **B8** et les parcours de 64 objets restants ; garantir la restitution sur les deux pages avant libération, y compris si une allocation/banque échoue. Auditer l'ordre de `Close/End` et les chemins de retour.
3. Composer seulement ensuite **une candidate complète en mémoire** depuis le builder G5-P4b source-pinné ; calculer le vrai CORE145, chaque relais/PC16/AP20 et les tests CPU publics sur 64/65/127/128/129.
4. Supprimer progressivement les autres limites de capacité non justifiées (128 est ici une **étape intermédiaire**, pas une borne contractuelle de l'API généralisée). Regrouper les essais AMOS B et vrai Compiler C à la campagne transversale 0.15.

**À préserver :** la Lib installable 0.15.0-alpha.14, `LAST_GOOD`, l'unique ASC actif, toutes les ABK/IFF, les tests passés, les archives et les preuves historiques. Ne pas promouvoir automatiquement.
