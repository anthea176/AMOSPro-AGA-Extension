# Roadmap — AMOSPro AGA Extension

**G5 / 0.15 — 12/12/2026 : TENTATIVE DE RACCORDEMENT COL FLIP BLOQUÉE AU BUILD.** [CI G5 48948224688 FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48948224688) : la nouvelle chaîne Col atomique source-stagée atteint **66352 octets**, plafond natif strict **<65534** (818o de trop avant les derniers relais ; environ 1638o à gagner au total). CPU privé 688/192/616/450 PASS ; politique CPU/chemins PASS. **Aucune nouvelle candidate RAM construite ni aucun test public Col miroir validé.** La dernière RAM vérifiée reste la candidate antérieure à SHA `2d9af4d16df2d228f06d598ca53478adfd3b0d08900a311e847dec17b8927acd`. Priorité : compaction structurelle vérifiable du groupe349, puis CI AP20, ABI GETP et oracle Col miroir. Lib installable alpha.14, LAST_GOOD et tests protégés inchangés. [Détails](G5_015_BOBS_128_SINGLE_CANDIDATE.md).

**G5 / 0.15 — 12/12/2026 : candidate RAM non installable.**

Le [builder G5 unique](../tools/build_m19_g5_015_bob_single_candidate_ram.py) conserve **128 Bobs maximum** et les **119 signatures AMOS**.
Après [Flip `f6de983b`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/f6de983b25cd5315ccb10a48f0dd008625b2e125), [Draw/Update `8edfa64`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/8edfa64c8c6a807bfe90b0dd4cfeae31ec7b1dd1) et [Col `2de63361`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/2de63361a153587b46be8cb7cb5ee609cf7f3150), **24 routes préparées +1 sélecteur Bank compatible /25**.
Col utilise les vrais masques AGBO non retournés ; si l'un des deux Bobs est en Flip 1/2/3, le calcul est refusé avec **-1**. Le raccordement n'est pas une validation des collisions miroir.

**[Dernière CI G5 48945279903 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48945279903)** : **450 CPU** pour la requête privée Col Flip *atomique* (dont 192 collisions pixel, 2 dispositions et injections d'erreur Flip/Limit/epoch), **616 CPU** géométrie miroir et **663 AP20/MC68020** de fermeture PASS. Le natif atomique privé fait **40358 octets**, sans second cache Bob ; la candidate publique RAM reste **302252 octets /350 sections /groupe349 /119 signatures**, SHA256 `2d9af4d16df2d228f06d598ca53478adfd3b0d08900a311e847dec17b8927acd`. **Col public Flip1/2/3 renvoie encore -1** : cette CI source/CPU n'est pas B/C/D.

**À traiter avant une Lib 0.15 :** substituer les anciens fragments Col à l'unique groupe natif **65302/65534 octets** (232 octets libres), raccorder le GETP public et requalifier son ABI ; P5x AutoUpdate, récupération Chip End/Close, Gate A intégrale, Runtime B, vrai Compiler C et DMA physique D restent ouverts.
La Lib alpha.14 et LAST_GOOD restent protégées ; ASC/ABK inchangés.

Reçus et historique : [NEXT_SESSION.md](NEXT_SESSION.md), [G5 détaillé](G5_015_BOBS_128_SINGLE_CANDIDATE.md), [ROADMAP_HISTORY_2026-11-17.md](ROADMAP_HISTORY_2026-11-17.md).

## 1. État actuel et objectif

**Socle protégé : 0.14.1 — Stability & Bug Fixes** (publication distincte). Priorité 0.15.0 : [généralisation de toutes les routines](GENERALISATION_API_0_15.md) ; S3c annulé. [Checklist](releases/0.14.1_RELEASE_CHECKLIST.md) · [Qualification](releases/0.14.1_QUALIFICATION.md) · [Notes GitHub](releases/0.14.1_GITHUB_RELEASE.md) · [Notice Aminet](releases/0.14.1/AMOSProAGA.readme).

| Domaine | Statut |
| --- | --- |
| Lib de travail | **[alpha.14 classique rétablie](../dist/AMOSPro_AGA.Lib)**, 180636o, SHA256 `e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7`, 118 commandes/119 signatures/249 AP20. [A/B/C/visuel PASS historiques](M19_S3A2_NATIVE_BC_2026-12-02.md). **Exclusif absent** du binaire et des sources, [décision](M19_SPRITES_CLASSIC_ONLY_2026-12-06.md). |
| LAST_GOOD | [P2d-L2b](../dist/AMOSPro_AGA_LAST_GOOD.Lib), 136708 octets, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, protégée, distincte de S3a.2 ; promotion auteur le 24/11. [Rapport](M19_P2DL2B_LAST_GOOD_PROMOTION_2026-11-24.md). |
| ASC unique | [SPRITE_PUBLIC.asc](../tests/current/SPRITE_PUBLIC.asc) original alpha.14 (23827o) + [ABK](../tests/current/AGSP_HOTSPOT_TEST.ABK) inchangée. Régression historique validée Runtime/Compiler/visuel ; aucune campagne Sprite à relancer. |
| Reprise / preuves | [NEXT_SESSION.md](NEXT_SESSION.md) · [L2](AGA_L2_WINUAE_RESULTS_2026-11-24.md) · [L2b](AGA_L2B_PATTERN_SOURCE_GATE_A_2026-11-24.md) · [T10A](../tests/proto/l3_banks/README.md) · [T11A](../tests/proto/l3_cache/README.md) · [T14A](../tests/proto/l3_resources/README.md) · [L3 groupé](../tests/proto/l3_integrated/README.md). |

**[G5-P4a](G5_BATCH_CAPACITY_2026-12-08.md)** : palier 512 PASS ; [G5-P3](G5_CBLOCK_GEOMETRY_2026-12-07.md) : CBlock PASS ; [G5-P2](G5_AGAPIC_GEOMETRY_2026-12-07.md) : AGAPIC PASS. B/C/D ouverts.

## 2. Socle 2D — clôture historique

- **L0–L2b** : IFF, Back Fill Safe, Bind B8, Screen Pattern et Safe post-Swap : résultats [L2](AGA_L2_WINUAE_RESULTS_2026-11-24.md) / [L2b](AGA_L2B_PATTERN_SOURCE_GATE_A_2026-11-24.md). Gate B historique L2, B/C non transférables à d'autres Libs.
- **L3** : T10A (AGBO/B8), T11A (FICON/FICHIP), T14A (Open/Close), T14C (End/Font) : Runtime PASS aux versions rapportées. [Rapports et limites](NEXT_SESSION.md).
- **L4/L5** : [P2 ALL IN ONE](../tests/passed/M19_P2_ALL_IN_ONE.asc) Runtime PASS historique, Compiler reporté ; LAST_GOOD L2b promue sur autorisation. [Audit](AUDIT_AGA_BILAN_PLAN_CORRECTION_2026-11-24.md). Aucune promotion automatique.

## 3. Sprites matériels AGA

S1 : banque AGSP v1 DATA multi-images, capture RGB24 avec transparence explicite, Sprite 16px/3 couleurs, cycle de vie P2m fonctionnel. [Format](M19_S1_AGSP_V1_FORMAT_2026-11-22.md) · [Historique et résultats](M19_S1_P2M_RUNTIME_COMPILER_2026-11-26.md) · [Contrat S0–S3](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md). Réserve Fast transitoire documentée, pas de promotion.

- **S2a/S2b** : premières chaînes matérielles, trois Sprites indépendants et répartition de la mémoire, [B/C PASS historiques](M19_S2B_RUNTIME_COMPILER_2026-11-27.md).
- **S2c/S2d** : P1e corrige ViewPort, [B/C PASS](M19_S2C_P1E_RUNTIME_COMPILER_2026-11-28.md), puis largeur 32/64 et hotspots ; échecs intermédiaires P1c/P1d conservés dans [NEXT_SESSION](NEXT_SESSION.md).

**S3a.2 clôturé A/B/C et visuellement. Le mode exclusif S3a.3 est définitivement abandonné.** Conserver sept sprites simples conditionnels ou trois attachés 16 couleurs, S3c annulé par l'auteur le 07/12 ; S3b non engagé. Généralisation de toute l'API avant M21/M20. [Décision](M19_SPRITES_CLASSIC_ONLY_2026-12-06.md).

| Jalon | Objectif approuvé |
| --- | --- |
| S2h / alpha.6 | Getters X/Y/image, hotspot éditable, lecture du rang matériel ; A/B/C PASS V40.24, visuel PASS. |
| S2i / alpha.7 | Édition transactionnelle AGSP, lecture palette ; A/B/C et rendu PASS. |
| S2j / alpha.8 | [Flip H/V/HV et limites](M19_S2J_GEOMETRY_0_15_0.md) : Gate A intégrale, B/C et visuel PASS ; alpha.8 historique 170824o, D non testée. |
| S2k / alpha.9 | [Collisions](M19_S2K_COLLISIONS_0_15_0.md) : P1–P3 Gate A intégrale PASS, candidate historique 175200o ; Runtime, Compiler réel et visuel PASS ; Fast -2304o à surveiller. |
| S3a.1 / alpha.10 | [Canaux 2–7 indépendants](M19_S3A1_CHANNELS.md) : [P3 Gate A et reçu PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46525044058), six simples ou trois attachés. Candidate historique, [B/C et visuel PASS](M19_S3A1_NATIVE_BC_2026-12-01.md), D distincte. |
| S3a.2 / alpha.14 | [Canal1, pointeur OS protégé](M19_S3A2_POINTER_CHANNEL.md) : [A/B/C/visuel PASS](M19_S3A2_NATIVE_BC_2026-12-02.md), 7 simples et mixte validés en 16/32/64. D non testée. |
| S3a.3 / alpha.17 | **Abandonné** après [B FAIL -206](M19_S3A3_ALPHA17_INDEPENDENT_AUDIT_2026-12-06.md). Prototypes privés P14–P17 restent des preuves CPU/AP20, pas un droit de promotion. DMA/C/D non validés. |
| S3b | Multiplexage vertical, à traiter après stabilisation des Sprites classiques, dans une version ultérieure à 0.15.0. |
| S3c | [ANNULÉ le 07/12](../tests/proto/sprite_s3c/README.md) ; préflight historique PASS, aucune exécution native. |

Canal 1 AUTO conditionnel, pointeur OS protégé. S3a.3 clos : pas de reprise Copper exclusif ni de prise du canal 0.
- Les jalons P2a–P2l-c, leurs preuves et refus sont conservés dans [NEXT_SESSION.md](NEXT_SESSION.md), leurs rapports et [la roadmap avant condensation](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/57a1a9d2085e5d887a1fccc5300a0de5eaeef709/docs/ROADMAP.md).

## 4. Après généralisation : M21 puis M20

**M21 Dual Playfield**, puis **M20 AGTM** : plans, palettes, DB, scrolling et tuiles. Essais historiques du scrolling fin 1/8/16 px [B/C PASS](AGTM_FINE_SCROLL_WINUAE_2026-11-26.md), [deux pages/overlays B/C PASS](AGTM_DB_DIRTY_WINUAE_2026-11-26.md). Prototype [CPU/Blitter/hybride](../tests/proto/agtm_prototype/AGTM_BACKEND_BENCH.asc) seulement modèle hôte, B/C non testés. [Spécification](RPG_ENGINE_AGTM_V1_SPEC_DRAFT.md). Ensuite Aga Print, IFF/Close, API C2P, M22 input et M23/M24 optimisations mesurées.

**Prérequis 0.15 :** [généralisation API](GENERALISATION_API_0_15.md), [inventaire limites/OS](FUTURE_LIMITS_OS_COMPATIBILITY.md). Fast Icons 16×16 conservé, 8 plans non imposés.

## 5. Règles et historique

ASC unique ; tests/passed protégés ; prototypes tests/proto, exemples examples. [Règles](../EXTENSION_SOURCE_RULES.md). [Archive 17/11](ROADMAP_HISTORY_2026-11-17.md) · [archive 23/11](history/ROADMAP_BEFORE_PROTOTYPE_SPLIT_2026-11-23.md) · [état antérieur](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/e7216b51960220d03561c1a6874849bdf104fec4/docs/ROADMAP.md). Preuves dans les rapports et NEXT_SESSION.md ; journaux exclus de cette roadmap.
