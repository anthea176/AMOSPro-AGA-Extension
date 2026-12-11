# Roadmap — AMOSPro AGA Extension

**[ÉTAT COURANT G5/0.15 — 11/12/2026](G5_015_BOBS_128_SINGLE_CANDIDATE.md) :** [`f6de983b`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/f6de983b25cd5315ccb10a48f0dd008625b2e125) + [`8edfa64`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/8edfa64c8c6a807bfe90b0dd4cfeae31ec7b1dd1) : Flip setter 128 et Draw/Update orientés raccordés dans l'unique candidate RAM ; [CI G5 48851596904 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48851596904), 52 nouveaux contrôles pixel CPU + 661 AP20/MC68020 PASS. RAM **302236 o /348 sections**, groupe347, SHA256 `a0e1eebe569de726b7a962bec0b3df7d320d7e786f2ee3b42c8c0949090480dd`, **23 routes préparées +1 Bank /25**, seule route publique Col restante. **NON INSTALLABLE** : raccordement Col/Flip, AutoUpdate, End/Close récupérable, Gate A intégrale/B/C/D et DMA réel à qualifier. Lib alpha.14, LAST_GOOD, ASC/ABK inchangés.


**[HISTORIQUE G5/0.15 — 10/12/2026](G5_015_BOBS_128_SINGLE_CANDIDATE.md) :** [PlanES/CI 48600402555](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48600402555) validée en source/AP20, candidate RAM 296640o SHA256 `4d6d728c2bef6cc3afe0e171aa0ab34c8328fe77e05ed0b9ddcfa16040ddd973`. [Commit Limit a9aac725](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/a9aac725d3e846e21744bfd693a4bee5e96dc959) : **21 routes préparées +1 Bank /25, 3 en attente (Priority, Col, Flip)**, CI [48601479159](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48601479159) en attente de reçu exact. G5 **NON INSTALLABLE**, pas de Gate A intégrale/B/C/D ni OS/DMA réels.


**[ÉTAT COURANT G5/0.15 — 10/12/2026](G5_015_COL_SOURCE_CHAIN_2026-12-10.md)** : [CI 48497784278 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48497784278), **58 contrôles CPU MC68020** de la vraie chaîne privée P0f/P0j → descripteurs P2a → collision rectangle/masque → recontrôle P0f, **42 CPU** du formateur P2a, [politique CPU 48497784229 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48497784229). Candidate RAM **292808 octets /340 AP20**, racine native339, SHA256 `39dc46cd6046bb926d56996778c42cbb7860c91e5d34e20bcdcafcd0edad8294` ; **653 AP20 PASS, 38 dispatchs, 119 signatures AMOS inchangées, 128 Bobs MAX**. **19 routes préparées +1 Bank compatible /5 restantes** : Priority, Limit, Col, Flip, Planes. **Col encore PRIVÉ** : provenance native des hotspots AGBO, Limit/epoch et variantes Chip Flip non reliées. **NON INSTALLABLE**, Gate A intégrale/B/C/D/DMA non qualifiées ; Lib alpha.14/LAST_GOOD/ASC/ABK inchangés.


**Historique 0.15 Bobs128 (avant routage Flip) :** 22 routes préparées +1 Bank /25, 2 restantes (`Col`, `Flip`). [CI intégrée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48625855127) en cours ; **NON INSTALLABLE**. [Candidate RAM, CI PASS et blocages](G5_015_BOBS_128_SINGLE_CANDIDATE.md). **NON INSTALLABLE**.


Historique et preuves : [NEXT_SESSION.md](NEXT_SESSION.md). Alpha.14 : D non testée.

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
