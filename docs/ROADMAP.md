# Roadmap — AMOSPro AGA Extension

**20/12/2026 — P3 clôturé.** Alpha.30 CPU restaurée au commit `75aed51fd756032131ae024ec723d8642b30916f` ; B/C PASS 68020 noJIT, CI 5/5 PASS. HWARF Combined : alpha.30 29,70 FPS ; alpha.31 27,86 ; alpha.32 27,90. P3 hybride et alpha.33 abandonnés ; preuves et archives dans [NEXT_SESSION.md](NEXT_SESSION.md). M21-P1g 16/16 WinUAE PASS : [preuves](M21_P1G_QUALIFICATION_2026-12-22.md).

**Alpha.28 = LAST_GOOD interne** : [clôture et promotion](G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md), A ciblée 2612 PASS et B/C V2 fonctionnelles PASS. Réserve End Runtime conservée ; D et strict0 non testés. Pas de release publique.

## 1. État actuel et objectif

**Alpha.35 : correctif Guru Compiler validé par l’auteur le 22/12/2026** (« ca a bien reglé le probleme ! »), C ciblée PASS déclarée ; B/C transversales et D non établies pour ce binaire. [Rapport AP20](QUAD_COMPILER_AP20_ALPHA35.md).

Le socle interne reste alpha.28. **Mixed Depth alpha.34 clos fonctionnellement :** Gate A CPU et B/C auteur PASS, 18/18 pixels et 6/6 fermetures par mode ; D non testée. [Clôture et preuves](MIXED_DEPTH_ALPHA34_BC_2026-12-22.md).

| Domaine | Statut |
| --- | --- |
| Lib active | [alpha.35 de test](../dist/AMOSPro_AGA.Lib), 216308 octets, SHA256 `b509a8e53f55f59dd9b7260f961d7efc4fc4faeecf36f80fcf9f07925b1f0208`, 121 noms/122 signatures/272 AP20. |
| LAST_GOOD | [alpha.28](../dist/AMOSPro_AGA_LAST_GOOD.Lib), blob `99d6dd029f828e66bc14088e746a89d5f2405015`, 203680 o, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`. |
| ASC unique | [MIXED_DEPTH_ALPHA34.asc](../tests/current/MIXED_DEPTH_ALPHA34.asc) · [protocole sans ABK](../tests/current/README.md). |
| Reprise / preuves | [NEXT_SESSION.md](NEXT_SESSION.md) · [Promotion alpha.28](G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md) · [Roadmap historique](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/ROADMAP.md). |

**[G5-P4a](G5_BATCH_CAPACITY_2026-12-08.md)** : palier 512 PASS ; [G5-P3](G5_CBLOCK_GEOMETRY_2026-12-07.md) : CBlock PASS ; [G5-P2](G5_AGAPIC_GEOMETRY_2026-12-07.md) : AGAPIC PASS. B/C transversales PASS sur alpha.20.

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
| S3a.3 / alpha.17 historique | Abandonnée ; [audit FAIL -206](M19_S3A3_ALPHA17_INDEPENDENT_AUDIT_2026-12-06.md). Preuves historiques en Git. |
| S3b | Multiplexage vertical, à traiter après stabilisation des Sprites classiques, dans une version ultérieure à 0.15.0. |
| S3c | [ANNULÉ le 07/12](../tests/proto/sprite_s3c/README.md) ; préflight historique PASS, aucune exécution native. |

Canal 1 AUTO conditionnel, pointeur OS protégé. S3a.3 clos : pas de reprise Copper exclusif ni de prise du canal 0.
- Les jalons P2a–P2l-c, leurs preuves et refus sont conservés dans [NEXT_SESSION.md](NEXT_SESSION.md), leurs rapports et [la roadmap avant condensation](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/57a1a9d2085e5d887a1fccc5300a0de5eaeef709/docs/ROADMAP.md).

## 4. Généralisation 0.15 — clôture interne

**15/12/2026 — alpha.28 LAST_GOOD interne :** Cache Blit 1–8 plans et Sprite Playfield variable, A ciblée PASS et B/C V2 PASS. [Suivi](G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md). [Qualification et limites](G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

## 4b. Après généralisation : M21 puis M20

[M21-P4a R2](M21_P4A_R2_COPPER_2026-12-23.md) PASS WinUAE ; [P4b R3](M21_P4B_R3_DIFFERENTIAL_2026-12-23.md) : A/C FAIL, B OK ; [R4](M21_P4B_R4_GUARDED_REFRESH_2026-12-24.md) à tester. AGTM DATA Save/Load B PASS ; tuiles B/C PASS. Scrolling fin horizontal 1/8/16 px **B Runtime et C Compiler PASS** (26/11), 983 040 octets planaires sans écart par mode. [Preuves initiales](AGTM_WINUAE_PROTOTYPES_2026-11-23.md) · [preuves scrolling fin](AGTM_FINE_SCROLL_WINUAE_2026-11-26.md). [Prototype deux pages/scrolling 2D/édits/overlays](../tests/proto/agtm_prototype/AGTM_DB_DIRTY_BENCH.asc) : **Runtime B et Compiler C PASS** (26/11), gain global ×5,17 / ×4,68, [preuves](AGTM_DB_DIRTY_WINUAE_2026-11-26.md). [Comparatif CPU/Blitter/hybride](../tests/proto/agtm_prototype/AGTM_BACKEND_BENCH.asc) : préflight et modèle hôte PASS, Runtime/Compiler non testés. [Spécification](RPG_ENGINE_AGTM_V1_SPEC_DRAFT.md). Après M21 et avant M20 : Aga Print, procédure IFF/fermeture, accès C2P simplifié. Puis input/joystick M22, C2P/Copper M23/M24 et optimisations mesurées.


**Réserves avant publication 0.15 :** End Runtime ; Fast RAM -17024 octets sur alpha.27 ; AGPC/Playfield V2 B/C fonctionnelles PASS, retour visuel sans mesure indépendante ; strict0 et D non testés. [Inventaire](FUTURE_LIMITS_OS_COMPATIBILITY.md).

## 5. Règles et historique

ASC unique ; tests/passed protégés ; prototypes tests/proto, exemples examples. [Règles](../EXTENSION_SOURCE_RULES.md). [Archive 17/11](ROADMAP_HISTORY_2026-11-17.md) · [archive 23/11](history/ROADMAP_BEFORE_PROTOTYPE_SPLIT_2026-11-23.md) · [état antérieur](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/e7216b51960220d03561c1a6874849bdf104fec4/docs/ROADMAP.md). Preuves dans les rapports et NEXT_SESSION.md ; journaux exclus de cette roadmap.
