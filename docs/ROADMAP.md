# Roadmap — AMOSPro AGA Extension

**[ÉTAT COURANT G5/0.15 — 10/12/2026](G5_015_COL_NATIVE_2026-12-10.md)** : [CI 48474085769 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48474085769), **82 CPU vraie résolution P0j Chip de deux Bobs 65/128 sur banques d'origine et publication atomique 120 octets** ; [CI 48473015344 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48473015344), **49 CPU P2a masque pixel et 50 CPU paire P0f → P2a**. Candidate RAM UNIQUE **290428 octets /340 AP20**, racine native339, SHA256 `963558cbc030f862d3b67d5c6eb899346b5f45860fc9375b2757fb60e27ed454` ; **653 AP20 PASS, 38 dispatchs, 119 signatures AMOS inchangées, 128 Bobs MAX**. **Col encore PRIVÉ** : assembler les véritables descripteurs 40 octets depuis P0j + hotspots Flip + limites écran avant le token. **19 routes préparées +1 Bank compatible /5 restantes** : Priority, Limit, Col, Flip, Planes. **NON INSTALLABLE**, vrais Gates A intégrale/B/C/D/DMA non qualifiés ; Lib alpha.14/LAST_GOOD/ASC/ABK inchangés.


**0.15 Bobs128 :** 19 routes + 1 Bank /25, 5 restantes. [Candidate RAM, CI PASS et blocages](G5_015_BOBS_128_SINGLE_CANDIDATE.md). **NON INSTALLABLE**.

**G5-P5ah :** [rapport](G5_P5AH_NONEXECUTED_RJSR_COMPILER_B7_2026-12-09.md), [CI SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48371970281) : 661 CPU +255 P5af +149 P5ae PASS, RAM273920o/316 AP20, témoin Rjsr source13→B7 groupe249 non exécuté. Compiler C non testé, Open public inchangé, 10 blockers64 ; NON installable. [P5ag](G5_P5AG_SOURCE_CONTIGUOUS_B7_POINTER_2026-12-09.md).

**G5-P5ab :** [CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48352855420), [rapport](G5_P5AB_SIX_PUBLIC_ROUTES_ONE_OWNER_2026-12-09.md). Six routes publiques sur une seule racine native313, 588 AP20 +399 CPU PASS, RAM 272768o/314 sections ; non installable : Open/End, dix consommateurs64, A intégrale/B/C/D/DMA.

**G5-P5aa :** [CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48348334724), [rapport](G5_P5AA_COLOCATED_OPEN_128_2026-12-09.md). Co-localisation P5s/P5z source-exacte en RAM : 132 CPU +267 régressions +516 AP20 PASS, non installable. Les sources/anciens jalons restent documentés dans [NEXT_SESSION.md](NEXT_SESSION.md).

**Historique G5-P5z/P5y :** [ARM End/rollback](G5_P5Z_128_POST_OPEN_ARM_ROLLBACK_2026-12-09.md) / [Close128](G5_P5Y_128_SCREEN_CLOSE_2026-12-09.md) : CI ciblées PASS, non installables.

**G5-P5x :** [CI SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48333323330), [rapport](G5_P5X_128_AUTO_UPDATE_SWAP_2026-12-09.md). Auto Update 0/1 + vrai Swap B7 sur deux pages, 143 CPU +36 AP20 PASS, 301 sections/234916o, non installable.

**G5-P5u :** [CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48325290683), [rapport](G5_P5U_P5TB_STAGED_BOB_ROUTES_2026-12-09.md). Trois routes Bob en RAM, 298 sections, PC16 32416, 119 signatures. **Non installable : 10 consommateurs 64 bloquants.** Suite : routage public puis Gate A complète.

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
