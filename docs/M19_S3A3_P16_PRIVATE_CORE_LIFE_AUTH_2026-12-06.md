# M19 S3a.3 — P16 : liaison privée CORE → LIFE et discriminateur root v15

**06/12/2026 — SOURCE ONLY / qualification P16 en cours.** Départ `main` `9b6126894a7cb5f4d6384d1cfcc69f9db818ef66`, sur le [P15 qualifié](M19_S3A3_P15_PRIVATE_HELPERS_AP20_2026-12-06.md) : image privée AP20 **219268 octets**, SHA256 `3547e341491d73139a1936a2895dd606e1291ed2331718075f69c73ad4ba6292`. P14 et P15, non installables, sont des images **assemblées en mémoire**, non des candidates de Runtime.

## Contrat P16

- [Garde source 68020](../src/native/m19_s3/M19_S3A3_P16_PRIVATE_ROOT_AUTH_MC68020.s) : entrée privée LIFE `P16_AUTH_GUARD`, lecture seule, résultat interne **D0=1** pour le descripteur exact v15 `AGSP`/tag `$000f0858`/type `1`, **D0=0** en cas de refus. Registres D1–D7/A0–A6 et pile conservés. Le pointeur A0 doit **déjà** être un borrow nommé, valide et détenu par l'appelant. Ces comparaisons de tags ne prouvent ni ownership ni sûreté d'un pointeur arbitraire.
- [Builder P16](../tools/build_m19_s3a3_p16_private_entry_ap20_in_memory.py) : prolonge exactement le builder P15, sans réécriture du code v14/v15 ni modification de l'AP20 public. Ajoute **8 octets privés** en toute fin de CORE après son `RTS` historique ; remplace le marqueur VASM unique par `RBSR + unit143 + offset + RTS`, même format qu'en P14/P15. Ajoute la garde comme tail LIFE après les helpers privés P2/P4/P5/P7/P8, sans appel vers eux.
- Identité requise : source P16 blob Git `4b5eebdec8144ed6d4874f2f515cc712435b35b8`, VASM MOT verrouillé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, cible MC68020. Les sources et blobs P15 restent inchangés.
- Vérification attendue : image privée P15 reconstruite au SHA exact, CORE et LIFE P16 identiques octet pour octet à P15 **jusqu'aux append**, deux assemblages indépendants VASM de la garde identiques au suffixe AP20, mêmes tokens/titre/249 unités, unités modifiées 142/143/194, limites de CORE/LIFE et PC16 contrôlées. L'entrée privée est ajoutée **après un RTS**, sans édition ni nouveau site d'appel public ; cela ne prouve pas l'absence de tous les chemins indirects d'exécution sur un système vivant.
- [Banc CPU MC68020](../tools/test_m19_s3a3_p16_private_root_auth_cpu.py) : 9 scénarios × 2 relocalisations, dont `A0=0`, A0 impair, signature erronée, tags v14/v16, type erroné, owner occupé ; mémoire source et root inchangés, D1–D7/A0–A6 et pile intacts ; deux mutations de source doivent être refusées. Ceci n'exécute pas la pseudo-instruction AP20 `RBSR` dans Unicorn : sa liaison est qualifiée séparément par le builder.
- [Workflow P14–P16](../.github/workflows/m19-s3a3-v15-ap20-in-memory.yml) : historique autoritatif alpha.14 réassemblé isolément ; contrôle Git des Libs/ASC/ABK ; vérification CPU et policy ; P15 et P16 bâtis en mémoire ; aucune écriture dans `dist/`.

## Sécurité fonctionnelle conservée

`P16_AUTH_GUARD` **n'appelle pas** P2/P4/P5/P7/P8 et ne possède aucune action Copper, Intuition, allocation, publication ou retirement DMA. Les helpers P8/P7/P5/P4/P2 demeurent inertes, sans branche CORE vers eux, sans token public. **`P2/P5_RETIRE=0`**, `safe_to_free_any_stream=false`, `public_p5_integrated=false`, `safe_to_link_public_ap20=false`, `installable=false`, `gate_A_complete=false`.

Le Runtime alpha.17 reste **Gate B FAIL -206**, C Compiler et D matériel non exécutées. Aucun nouvel ASC, ABK, binaire installable, `LAST_GOOD`, archive, branche ni release n'est autorisé par P16.

## Qualification

CI P16 de départ : [run 47651876556](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47651876556), sur commit `e9b915ea28dd949f4ceca14bd45c5c006af7f4e2` ; **résultat à vérifier avant de déclarer PASS**. [Politique CPU associée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47651876577). Les tailles/SHA/offsets de P16 et son verdict ne sont pas repris d'une génération anticipée : les relever exclusivement dans la CI.
