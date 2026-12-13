# G5 — Validation des frontières AGBO et budgets mémoire (13/12/2026)

## Résultat

**Gate A ciblée HOST + MC68020 : PASS**, sur les deux workflows source vérifiables :

- [Run 49136502271 — AGBO 4096 / 16 Mio / Chip](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49136502271) : **39 groupes d'assertions hôte + 94 groupes CPU nouveaux**, et **120 cas P0c historiques** ; **SUCCESS**.
- [Run 49136626024 — campagne complète avec B8](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49136626024) : réexécution des précédents et **70 groupes CPU B8 supplémentaires**, plus **52 cas de référence B8** ; **SUCCESS**.

**Mise en garde :** « groupe » désigne un bloc de vérifications comptabilisé par le banc, pas un nombre d'instructions ni de tests unitaires indépendants. Les tests MC68020 exécutent les opcodes réellement émis par les sources historiques, avec **AMOS, Exec, graphics, allocations et états Chip simulés** et deux implantations mémoire. Ce ne sont ni AMOS Runtime B, ni véritable AMOS Compiler C, ni Amiga physique D.

La Lib canonique [0.15.0-alpha.25](../dist/AMOSPro_AGA.Lib) (**199 216 octets**, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`) est **inchangée**. La variante source G5 du registre plein, candidate **en mémoire seulement**, reste distincte (SHA256 `e053be3c468ca7c70070b173e357947ce52ac49a09c49a7fa5599b0cc198f382`). Ni `LAST_GOOD`, ni ASC/ABK, ni archives de tests, ni sources natives historiques ne sont remplacés.

## Contrats exacts vérifiés

| Contrat | Résultat et provenance |
| --- | --- |
| Nombre maximal d'images | **4096** images acceptées par [le modèle AGBO](../tools/m19_p0a_multi_bob_abk.py) et par [le stage natif P0c](../tools/m19_p0c_checked_bank_stage_emit.py) émulé. Banque de 4095 images également valide ; 4097 rejetées par le modèle, en-tête count 4097 rejeté avant stage. |
| IDs d'images | IDs dans **1..4096**, ordre strict et unicité dans le modèle. Dernière entrée transformée en doublon ou ID régressif : refus par le modèle et la routine P0c CPU, **avant allocation Chip**. |
| Taille d'en-tête/répertoire | **32 + 40×N** octets. À N=4096, répertoire **163872 octets** ; avec une image 1×1×1 par entrée (2 octets chacune), banque minimale de **172064 octets**. Stage CPU : **8192 octets** de pixels préparés. |
| Dernière entrée corrompue | Refus de la dernière entrée invalide (ID, flag de masque, offset de pixels, réservés, bits de padding) : **modèle + CPU**. Masque indépendant : padding final testé dans le modèle et régressions P0c historiques. Aucun faux succès après les 4095 entrées précédentes. |
| Aire par image | **4194304 pixels** acceptés en modèle et P0c CPU sur une image **4096×1024×1** (524288 octets planaires) ; dépassement **4096×1025** refusé. Ce plafond ne signifie pas un écran 4096×1024 pris en charge. |
| Payload AGBO | **16777216 octets (16 Mio) exactement** : le modèle construit, valide et relit un cas déterministe de **6 images** totalisant ce nombre d'octets. Dépassement **+2 octets** : refus du constructeur/parser. Le stage P0c CPU rejette un **en-tête AMOS déclarant 16 Mio+2 avant allocation**. Un stage réel natif de 16 Mio **n'a pas été effectué** : la machine Amiga peut ne pas avoir cette quantité de Chip. |
| AllocVec Chip refusé | Sur une banque valide de 4096 images, le stage natif P0c refuse l'allocation défaillante sans publier de contexte, copie ni bloc résiduel. |
| TypeOfMem première/dernière adresse | Si l'allocation échoue au contrôle MEMF_CHIP de l'un des bords, le buffer est libéré, le contexte demeure nul, aucune copie n'est faite. |
| Réallocation/refus | Une tentative de renouvellement avec AllocVec refusé conserve **l'ancien contexte et l'ancien buffer Chip**. `WaitBlit` précède la libération d'un buffer précédemment publié, selon le mock. |
| B8, mémoire CPU de sauvegarde | **2097152 octets par page**, avec **deux** snapshots privés `MEMF_PUBLIC` : plafond exact accepté dans le banc CPU, +2 octets refusés, allocation des deux pages atomique, rollback si premier/deuxième AllocMem échoue, fermeture libérant les deux. **Ce ne sont pas des buffers Chip pour DMA**. |

Calcul AGBO (planar sans compression) : `stride = 2 × ceil(width/16)` ; `bytes = 32 + 40×N + somme(stride×height×depth + masque éventuel stride×height)`. L'enveloppe AMOS et les frais Exec éventuels **s'ajoutent** aux 16 Mio du payload. B8 prévoit deux sauvegardes CPU de 2 Mio au maximum chacune, soit 4 Mio de données en cas d'allocation maximale réussie (sans garantir que la mémoire soit disponible).

**Construction exacte 16 Mio utilisée par le test :** 3 images **4096×1024×8** + 1 image **4096×1023×8** + 1 image **1×1856×1** + 1 image **1×56×1**, toutes opaques et à pixels nuls : **16776944 octets de données + 272 octets en-tête/répertoire = 16777216**.

## Sources et reproductibilité

- [G5 — Tests de format hôte](../tools/test_m19_g5_agbo_payload_limits_host.py) : 4095/4096/4097, dernières entrées, masque, aire 4 Mi-pixels et banque 16 Mio **exacte**.
- [G5 — Banc CPU MC68020 de staging Chip](../tools/test_m19_g5_agbo_memory_bounds_cpu.py) : 4096 entrées réelles, refus sans allocation, rollback et contrôle des limites en deux implantations.
- [G5 — Banc CPU B8 à 2 Mio/page](../tools/test_m19_g5_b8_page_budget_cpu.py) : deux buffers, plafond exact et échecs d'allocation.
- [Workflow G5 budgets](../.github/workflows/m19-g5-agbo-payload-budgets.yml) : installe les dépendances CPU épinglées ; isole la référence historique de banc R88 et **ne touche pas** au `dist/AMOSPro_AGA.Lib` actuel.
- Fournisseurs historiques lus sans modification : [format AGBO](../tools/m19_p0a_multi_bob_abk.py), [validateur P0c](../tools/m19_p0c_checked_bank_stage_emit.py), [allocation Chip P0c](../tools/m19_p0c_chip_stage_emit.py), [pool B8](../tools/m19_b8_snapshot_pool_emit.py) et [manager B8](../tools/m19_b8_page_manager_emit.py).

Le script de construction de la candidate G5 précédente est encore [vérifié par la CI](../tools/m19_g5_agbo_registry_full_source.py). Les tests ne réémettent pas une nouvelle Lib distribuable.

## Écarts et limites encore ouverts

1. **Géométrie AGBO — correction hôte appliquée** : après [cartographie native 45/45 déjà généralisées](G5_AGBO_ALPHA25_AXIS_ROUTING_2026-12-13.md), le modèle [m19_p0a_multi_bob_abk.py](../tools/m19_p0a_multi_bob_abk.py) utilise désormais **`HOST_MAX_SIDE=32767` dans `_geometry()`**, pour création, parsing et validation des payloads. **`MAX_SIDE=4096` historique reste inchangé** pour les anciens émetteurs de source MC68020. Les entrées `4097×1`, `1×32767` sont couvertes par le [nouveau banc HOST](../tools/test_m19_g5_agbo_host_extended_axes.py), avec refus des axes 32768 et conservation des budgets 4 Mi-pixels / 16 Mio. Aucun source natif ni Lib installable modifié.
2. **Stage Chip à 16 Mio** : le modèle valide le payload, mais les bancs matériels ne démontrent ni présence de 16 Mio de Chip ni allocation réellement contiguë. Le refus en mémoire insuffisante doit rester un succès de sécurité, pas être compté comme réussite de chargement.
3. **Provenance TypeOfMem / ABA** : les deux extrémités d'une zone mappée ne prouvent pas à elles seules une allocation unique ; l'AllocVec du stage couvre ses propres buffers. La [nouvelle campagne G5 ABA](G5_AGBO_ABA_CHIP_LIFECYCLE_2026-12-13.md) reproduit **un cache périmé sous réutilisation exacte simulée** malgré les validations de pointeur/génération ; de vrais Erase/Load/Reserve et les notifications d'époque restent non qualifiés.
4. **B8 en situation réelle** : les 2 Mio/page sont un **budget de sauvegarde CPU**, non une consommation Chip réservée. Tester ultérieurement un vrai scénario avec deux surfaces aux géométries/strides réels et échecs de mémoire, sans fixer un mode vidéo arbitraire.
5. **Qualification** : Gate A actuelle ciblée seulement. Aucune nouvelle Gate B/C/D pour ces limites ; pas de test Compiler V2 G6 ni d'endurance demandés.

**Décision à préserver** : 64 Bobs persistants, 4096 images par banque, 256 banques préparées, 16 Mio par banque, 4194304 pixels par image, 2 Mio de sauvegarde par page et capacité Batch indépendante. Pas de changement silencieux de ces plafonds.
