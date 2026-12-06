# M19 S3a.3 — P13 : assemblage conceptuel des fragments v15 en mémoire

**06/12/2026 — SOURCE ONLY / qualification CI à constater.** Continuation après la [garde P12](M19_S3A3_P12_V15_CONSUMER_GATE_2026-12-06.md). Base main `feb3d511c27502e924da33be8477c7c08013bebc`. **Aucun binaire AP20, aucune migration du dispatcher historique, aucune activation et aucune modification du LAST_GOOD.**

## Objectif

P12 avait établi que les six transformations v15 existaient, mais étaient encore utilisées isolément, tandis que le checkpoint historique v14 et son dispatcher étaient inchangés. P13 construit une représentation **cohérente du jeu de sources** du root v15 directement dans des chaînes Python, en prenant comme autorité les vrais émetteurs ROOT/REG et la composition LIFE historique.

Il ne crée ni lien binaire ni nouvelle bibliothèque. L'intérêt est de vérifier l'ensemble du paquet à transformer, y compris le corps LIFE complet, avant d'intervenir dans un historique de builder qualifié.

## Sources et découpage

- [Générateur de staging P13](../tools/m19_s3a3_v15_stage_source.py) : produit **quatre fragments complets** `ROOT`, `REG`, `CHECK`, `LIFE` ; le dernier concatène exactement `tail + slot0 guard + plan`, depuis `m19_s3a3_backend_source.life_source()` et le vrai `m19_s3a3_slot0_source.life_source()`. Le texte v14 est d'abord reconstitué et comparé **octet pour octet** à la composition attendue, puis la transformation v15 existante s'applique exclusivement à ces mêmes éléments.
- [Autotests P13](../tools/test_m19_s3a3_v15_stage_source.py) : vérifient les tags v15, root 2136/2080, scan des 507 LONGS, propriétaire +2076, dernière garde DBRA, planner v15 ; détectent les erreurs de chaque fragment et les substitutions rétrogrades v14, ainsi que l'identité de deux générations successives.
- [Workflow source P4–P13](../.github/workflows/m19-s3a3-first-low-os-bridge.yml) : source-only, sans modification de VASM ni de pipeline AP20.

## Contrat qui reste bloqué

La sortie est un objet descriptif, **pas** un binaire `.Lib`. Elle contient des SHA256 des chaînes de sources reconstituées et les indicateurs `in_memory=true`, `ap20_link_executed=false`, `abi_link_verified=false`, `installable=false`, `safe_to_link_public_ap20=false` et `safe_to_free_any_stream=false`.

Cette étape ne vérifie ni la relocation des unités AP20, ni le dispatcher public, ni le comportement OS/WinUAE après intégration. Le staging n'est pas branché à `m19_s3a3_v14_checkpoint.py` et n'active aucune commande. La preuve P11 reste un test MC68020 de la vraie source ROOT v15 isolée ; elle ne se transforme pas ici en réussite de Gate A complète.

## Qualification CI du 06/12/2026

[**Run 47646446686 — PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47646446686/job/146072381633), commit source exact `3c20239837db14ff4ed0278c4649ca35bb3a57b5`. **10/10 contrôles P13 PASS** : 4 mutations de fragments et 4 substitutions rétrogrades v14 refusées, génération double identique, 4 unités textuelles cohérentes. Non-régression P4 64, P5 60, P6 32, P7 108, P8 152, P9 synthétique 60, P10 synthétique 30, P11 CPU36, P12 contrôle 21, P3c parseur 52 : PASS. [Politique CPU/chemins PASS 47646446712](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47646446712) et [docs/API PASS 47646446645](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47646446645). Aucun binaire AP20 n'a été émis par P13 et l'alpha.17 n'a pas changé.

## Suite

Transformer ensuite le vrai **raccord historique v14** en point d'extension v15 avec comparaisons exactes de sources et reconstitution d'une **candidate in-memory** ; rendre une future candidate installable uniquement après qualification AP20/ABI/régression, et ne jamais confondre cela avec la sûreté DMA ou une preuve que la première publication corrige réellement le `-206`.

L'alpha.17 demeure Gate B FAIL `-206`, C/D non exécutées. Les anciens tests P3a/P3b/P3c WinUAE sont déjà acquis ; aucune réexécution n'est demandée pour P13.
