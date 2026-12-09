# Roadmap — AMOSPro AGA Extension

**G5-P5z :** [CI SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48343013090), [rapport](G5_P5Z_128_POST_OPEN_ARM_ROLLBACK_2026-12-09.md). Finalisation **privée** après P5s Open : ARM P5t-b End et rollback via P5t-a Close authentifié ; **152 CPU P5z +115 P5y +235 P5t-b +500 AP20 PASS**. RAM 235020o/303 sections/119 signatures, PC16 32416. **Open public** est la fonction `00,0,0,0`, index12/groupe145/offset62656, **non raccordé** : liaison sûre inter-groupes reste à établir. **Non installable : dix consommateurs64, Gate A intégrale/B/C/D/DMA non exécutés.**

**G5-P5y :** [CI SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48340874082), [rapport](G5_P5Y_128_SCREEN_CLOSE_2026-12-09.md). Sixième route RAM `Aga Screen Close` 128, source P5t-b/B7 et reset du mode Auto Update uniquement sur fermeture vraie ; **115 CPU P5y +143 P5x +235 P5t-b +615 AP20 PASS**. 302 sections/234956o, 119 signatures, PC16 32416. Ancien Close groupe248/29036, aucun ancien relais public vers groupe263. **Non installable : Open/End publics encore non raccordés, 10 anciens consommateurs64, Gates A intégrale/B/C/D/DMA non exécutées.** Prochain : intégration transactionnelle Open public→P5s→P5t-b ARM, toujours RAM.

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

## 2. Clôture du socle 2D

- L0 : CI historiques/provenance à requalifier ; [rapport](AGA_L0_PROVENANCE_CI_2026-11-24.md).
- L1/L2 : corrections IFF / Back Fill Safe et premier Bind B8, Gate A PASS, Runtime B confirmé sur L2 selon preuves ; C limitée aux essais rapportés sur L2. EDGE sans pré-VBL, RPG, P2 intégrés PASS sur L2.
- L2b : Screen Pattern, échec FRONT L2 puis BACK PASS, Safe post-Swap PASS ; B/C/D ne sont jamais transférés entre binaires.
- L3 : T14A Open/Close/curseur, T11A FICON/FICHIP, T10A AGBO/B8, AGPC Fast/Chip/C2P/Copper PASS Runtime L2b ; mémoire stable sur chacun. [T14C End/Font](../tests/proto/l3_end/README.md) Runtime PASS ; ABA, BankFont et injections natives encore à disposer. Aucune anomalie nouvelle observée, pas de preuve exhaustive.
- L4 : [P2 ALL IN ONE](../tests/passed/M19_P2_ALL_IN_ONE.asc) Runtime PASS transmis sur L2b (journal identique à P2d historique, attribution contextuelle), B/C distinctes ; C manuelle reportée par l'auteur, D séparée. L5 : promotion interne L2b autorisée et effectuée ; publication distincte, CI post-promotion à requalifier. Aucune promotion automatique. [Audit et critères](AUDIT_AGA_BILAN_PLAN_CORRECTION_2026-11-24.md).

## 3. Sprites matériels AGA

S1 : banque AGSP v1 DATA multi-images, capture RGB24 avec transparence explicite, Sprite 16px/3 couleurs, cycle de vie P2m fonctionnel. [Format](M19_S1_AGSP_V1_FORMAT_2026-11-22.md) · [Historique et résultats](M19_S1_P2M_RUNTIME_COMPILER_2026-11-26.md) · [Contrat S0–S3](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md). Réserve Fast transitoire documentée, pas de promotion.

- **S2a-P1 validée A/B/C :** [résultats](M19_S2A_RUNTIME_COMPILER_2026-11-27.md). UNIT142 inchangée (110 octets libres), UNIT207 12142 octets, marge PC16 20592.
- **S2b-P1 Gates A/B/C PASS (D non testée) :** [trois Sprites indépendants](M19_S2B_RUNTIME_COMPILER_2026-11-27.md), UNIT142 65524 (10 libres), UNIT207 13756 (18978 libres PC16). [S2r-P1](M19_S2R_REPARTITION_2026-11-27.md) : UNIT142 2184 libres (+2174), UNIT207 18978 libres PC16 ; B/C fonctionnelles PASS. **S2c-P1c :** Gate B FAIL -153. P1d B FAIL check 5 ; [P1e correctif actif](M19_S2C_P1E_VIEWPORT_CHAIN_2026-11-28.md) ; capture 2/4 plans et affichage mixte 15 couleurs, îlot 213 de 20298 octets, réserve AP20 16384 ; [B/C PASS](M19_S2C_P1E_RUNTIME_COMPILER_2026-11-28.md) ; S2d : largeur 32/64 via mode global et motifs contrastés, 0.15.0-alpha.1 ; ensuite coordonnées/hotspots, priorité/clipping, ergonomie et benchmarks.
**S3a.2 clôturé A/B/C et visuellement. Le mode exclusif S3a.3 est définitivement abandonné.** Conserver sept sprites simples conditionnels ou trois attachés 16 couleurs, S3c annulé par l'auteur le 07/12 ; S3b non engagé. Généralisation de toute l'API avant M21/M20. [Décision](M19_SPRITES_CLASSIC_ONLY_2026-12-06.md).

| Jalon | Objectif approuvé |
| --- | --- |
| S2h / alpha.6 | Getters X/Y/image, hotspot éditable, lecture du rang matériel ; A/B/C PASS V40.24, visuel PASS. |
| S2i / alpha.7 | Édition transactionnelle AGSP, lecture palette ; A/B/C et rendu PASS. |
| S2j / alpha.8 | [Flip H/V/HV et limites](M19_S2J_GEOMETRY_0_15_0.md) : Gate A intégrale, B/C et visuel PASS ; alpha.8 historique 170824o, D non testée. |
| S2k / alpha.9 | [Collisions](M19_S2K_COLLISIONS_0_15_0.md) : P1–P3 Gate A intégrale PASS, candidate historique 175200o ; Runtime, Compiler réel et visuel PASS ; Fast -2304o à surveiller. |
| S3a.1 / alpha.10 | [Canaux 2–7 indépendants](M19_S3A1_CHANNELS.md) : [P3 Gate A et reçu PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46525044058), six simples ou trois attachés. Candidate historique, [B/C et visuel PASS](M19_S3A1_NATIVE_BC_2026-12-01.md), D distincte. |
| S3a.2 / alpha.14 | [Canal1, pointeur OS protégé](M19_S3A2_POINTER_CHANNEL.md) : [A/B/C/visuel PASS](M19_S3A2_NATIVE_BC_2026-12-02.md), 7 simples et mixte validés en 16/32/64. D non testée. |
| S3a.3 / alpha.17 historique | B FAIL -206 ([audit](M19_S3A3_ALPHA17_INDEPENDENT_AUDIT_2026-12-06.md)), P3a/b/c PASS, P4–P13 PASS ([reprise](NEXT_SESSION.md)). [P14 AP20 v15 mémoire](M19_S3A3_P14_V15_AP20_MEMORY_2026-12-06.md) : 215780o PASS. [P15 helpers privés LIFE](M19_S3A3_P15_PRIVATE_HELPERS_AP20_2026-12-06.md) : AP20 privé 219268o PASS ; sans appel public. P16/P17 PASS. DMA non prouvé ; C/D non exécutées ; LAST_GOOD protégé. |
| S3b | Multiplexage vertical, à traiter après stabilisation des Sprites classiques, dans une version ultérieure à 0.15.0. |
| S3c | [ANNULÉ le 07/12](../tests/proto/sprite_s3c/README.md) ; préflight historique PASS, aucune exécution native. |

Canal 1 AUTO conditionnel, pointeur OS protégé. S3a.3 clos : pas de reprise Copper exclusif ni de prise du canal 0.
- Les jalons P2a–P2l-c, leurs preuves et refus sont conservés dans [NEXT_SESSION.md](NEXT_SESSION.md), leurs rapports et [la roadmap avant condensation](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/57a1a9d2085e5d887a1fccc5300a0de5eaeef709/docs/ROADMAP.md).

## 4. Après généralisation : M21 puis M20

M21 Dual Playfield avant M20 AGTM : plans indépendants, palettes, DB, défilement. Prototypes AGTM DATA Save/Load Runtime B PASS ; benchmark de tuiles B/C historique PASS. Scrolling fin horizontal 1/8/16 px **B Runtime et C Compiler PASS** (26/11), 983 040 octets planaires sans écart par mode. [Preuves initiales](AGTM_WINUAE_PROTOTYPES_2026-11-23.md) · [preuves scrolling fin](AGTM_FINE_SCROLL_WINUAE_2026-11-26.md). [Prototype deux pages/scrolling 2D/édits/overlays](../tests/proto/agtm_prototype/AGTM_DB_DIRTY_BENCH.asc) : **Runtime B et Compiler C PASS** (26/11), gain global ×5,17 / ×4,68, [preuves](AGTM_DB_DIRTY_WINUAE_2026-11-26.md). [Comparatif CPU/Blitter/hybride](../tests/proto/agtm_prototype/AGTM_BACKEND_BENCH.asc) : préflight et modèle hôte PASS, Runtime/Compiler non testés. [Spécification](RPG_ENGINE_AGTM_V1_SPEC_DRAFT.md). Après M21 et avant M20 : Aga Print, procédure IFF/fermeture, accès C2P simplifié. Puis input/joystick M22, C2P/Copper M23/M24 et optimisations mesurées.

**Prérequis 0.15 :** [généralisation API](GENERALISATION_API_0_15.md), [inventaire limites/OS](FUTURE_LIMITS_OS_COMPATIBILITY.md). Fast Icons 16×16 conservé, 8 plans non imposés.

## 5. Règles et historique

ASC unique ; tests/passed protégés ; prototypes tests/proto, exemples examples. [Règles](../EXTENSION_SOURCE_RULES.md). [Archive 17/11](ROADMAP_HISTORY_2026-11-17.md) · [archive 23/11](history/ROADMAP_BEFORE_PROTOTYPE_SPLIT_2026-11-23.md) · [état antérieur](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/e7216b51960220d03561c1a6874849bdf104fec4/docs/ROADMAP.md). Preuves dans les rapports et NEXT_SESSION.md ; journaux exclus de cette roadmap.
