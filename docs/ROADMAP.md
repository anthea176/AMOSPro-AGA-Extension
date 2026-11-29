# Roadmap — AMOSPro AGA Extension

**S2i P1 : qualification ciblée PASS — campagne intégrale engagée après accord auteur « go ».** [CI 46249695601](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46249695601) : link (double build), 630 contrôles Runtime CPU et 630 Compiler CPU, même Lib exacte 167308 octets SHA256 `118e1217a2b6880d5c22f796a8ce207b3d01899fac5ffa4e47123c447955e0e5`, blob `968d219b2e8ca732780d6cebaa33b2533e8b00f8`, 114 noms / 115 signatures / 240 AP20, MC68020+, registre v9 696o, UNIT142 65062o inchangée, UNIT231 22808o, PC16 max 3658 et réserve 16384o. Les 11 suites héritées + 2 suites d'édition utiliseront la même identité et les mêmes ASC/ABK. Nouveau prototype non actif `tests/proto/sprite_s2i_agsp_edit/SPRITE_PUBLIC.asc`, 12591o, blob `57c3dd562bdd18b76949fe9dde4af367c8651ef1`, ABK identique à alpha.6. Préflight et qualification intégrale à constater. Aucune livraison alpha.7, B/C/D non testées. Alpha.6 et LAST_GOOD protégées. CI historique P2d planifiée en échec 46254762655 : six audits UNIT142 lisaient le LAST_GOOD mobile comme s'il était P2d historique 136020o ; remplacement de cette résolution par `frozen_p2d` (reconstruction source et vérification de filiation), assertions exactes conservées ; rerun à relever.

**29/11/2026 — S2i P1 source-only engagé après accord auteur « ok go ».** Oracle hôte P0 [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46249116877). Noyau natif MC68020 append-only dans l'îlot Sprite v9, trois fonctions candidates Del Sprite, Ins Sprite, Sprite Palette ; builder alpha.7 et banc CPU ciblé en deux layouts. Parent alpha.6 exact (164988 octets, SHA256 `c7004a2f9b59b8c6ee4fab612ca900857447f564b0d33f9b1c4eba17e9a83c87`). Objectifs 114 noms / 115 signatures / 240 AP20 ; UNIT142 et code natif hérité byte-identiques exigés, registre v9 inchangé. Nouvelle CI ciblée à relever ; aucun binaire alpha.7 livré, Gates A complète/B/C/D non acquises. Alpha.6 active, ASC/ABK, LAST_GOOD et archives inchangés. [Contrat S2i](M19_S2I_AGSP_EDIT_0_15_0.md).

**S2h alpha.6 : A/B/C PASS V40.24 et visuel confirmé.** [Rapport](M19_S2H_NATIVE_BC_2026-11-29.md). S2i engagé : [contrat et oracle hôte](M19_S2I_AGSP_EDIT_0_15_0.md). CI historiques après activation en correction ; aucune promotion LAST_GOOD.

## 1. État actuel et objectif

**Socle protégé : 0.14.1 — Stability & Bug Fixes** (publication distincte). Développement repris : M19 Sprite, cible 0.15.0. [Checklist](releases/0.14.1_RELEASE_CHECKLIST.md) · [Qualification](releases/0.14.1_QUALIFICATION.md) · [Notes GitHub](releases/0.14.1_GITHUB_RELEASE.md) · [Notice Aminet](releases/0.14.1/AMOSProAGA.readme).

| Domaine | Statut |
| --- | --- |
| Lib de travail | [0.15.0-alpha.6 S2h](../dist/AMOSPro_AGA.Lib), 164988 octets, SHA256 `c7004a2f9b59b8c6ee4fab612ca900857447f564b0d33f9b1c4eba17e9a83c87`, 111 noms / 112 signatures / 234 AP20, MC68020+. [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46244806974), B/C V40.24 et visuel PASS ; D non testée. |
| LAST_GOOD | [P2d-L2b](../dist/AMOSPro_AGA_LAST_GOOD.Lib), 136708 octets, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, protégée, distincte de S2g ; promotion auteur le 24/11. [Rapport](M19_P2DL2B_LAST_GOOD_PROMOTION_2026-11-24.md). |
| ASC unique | [SPRITE_PUBLIC.asc](../tests/current/SPRITE_PUBLIC.asc) + [AGSP_HOTSPOT_TEST.ABK](../tests/current/AGSP_HOTSPOT_TEST.ABK), même dossier. Priorités, getters, édition hotspot, refus, clipping et contrôle visuel. [Campagne](../tests/current/README.md). |
| Reprise / preuves | [NEXT_SESSION.md](NEXT_SESSION.md) · [L2](AGA_L2_WINUAE_RESULTS_2026-11-24.md) · [L2b](AGA_L2B_PATTERN_SOURCE_GATE_A_2026-11-24.md) · [T10A](../tests/proto/l3_banks/README.md) · [T11A](../tests/proto/l3_cache/README.md) · [T14A](../tests/proto/l3_resources/README.md) · [L3 groupé](../tests/proto/l3_integrated/README.md). |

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
**Priorité : S2i, édition transactionnelle des banques AGSP (roadmap approuvée le 29/11/2026).** Terminer S2h–S2k, puis S3a.1–3 pour optimiser l'occupation des canaux, sans rendre le mode exclusif obligatoire. Stabiliser et qualifier le moteur Sprite classique pour 0.15.0 ; multiplexage S3b ultérieur. S3c : mesures et qualification, avec socle classique mesuré avant publication et mesures complémentaires après multiplexage. Aucun changement de l'ordre M21/M20 déjà décidé. [Plan détaillé](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md#plan-approuvé--ergonomie-canaux-et-stabilisation).

| Jalon | Objectif approuvé |
| --- | --- |
| S2h / alpha.6 | Getters X/Y/image, hotspot éditable, lecture du rang matériel ; A/B/C PASS V40.24, visuel PASS. |
| S2i | Édition transactionnelle AGSP : Del/Ins Sprite, lecture palette, sécurité des objets actifs. |
| S2j | Flip H/V/HV, hotspot cohérent, limites de clipping globales et individuelles. |
| S2k | Collisions Sprite/Sprite et Sprite/Bob, rectangle puis pixel. |
| S3a.1 | Canaux 2–7 indépendants : jusqu'à 6 simples ou 3 attachés, sous réserve de qualification. |
| S3a.2 | Canal 1 avec pointeur OS protégé : objectif jusqu'à 7 simples. |
| S3a.3 | Mode exclusif facultatif sans pointeur OS : objectif jusqu'à 8 simples ou 4 attachés, avec restitution sûre à Intuition. |
| S3b | Multiplexage vertical, à traiter après stabilisation des Sprites classiques, dans une version ultérieure à 0.15.0. |
| S3c | Benchmarks Bob/Sprite, animation groupée et qualification finale ; AMAL facultatif ensuite. |

Les maxima matériels visés ne sont pas des capacités livrées. Alpha.5 : trois objets simultanés, paire 0/1 protégée. Masquer le curseur via `Aga Mouse Cursor(0)` ne libère pas son canal DMA. Aucun nouveau code, token, binaire ou test actif dans cette mise à jour de roadmap.
- Les jalons P2a–P2l-c, leurs preuves et refus sont conservés dans [NEXT_SESSION.md](NEXT_SESSION.md), leurs rapports et [la roadmap avant condensation](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/57a1a9d2085e5d887a1fccc5300a0de5eaeef709/docs/ROADMAP.md).

## 4. Après Sprite : M21 puis M20

M21 Dual Playfield avant M20 AGTM : plans indépendants, palettes, DB, défilement. Prototypes AGTM DATA Save/Load Runtime B PASS ; benchmark de tuiles B/C historique PASS. Scrolling fin horizontal 1/8/16 px **B Runtime et C Compiler PASS** (26/11), 983 040 octets planaires sans écart par mode. [Preuves initiales](AGTM_WINUAE_PROTOTYPES_2026-11-23.md) · [preuves scrolling fin](AGTM_FINE_SCROLL_WINUAE_2026-11-26.md). [Prototype deux pages/scrolling 2D/édits/overlays](../tests/proto/agtm_prototype/AGTM_DB_DIRTY_BENCH.asc) : **Runtime B et Compiler C PASS** (26/11), gain global ×5,17 / ×4,68, [preuves](AGTM_DB_DIRTY_WINUAE_2026-11-26.md). [Comparatif CPU/Blitter/hybride](../tests/proto/agtm_prototype/AGTM_BACKEND_BENCH.asc) : préflight et modèle hôte PASS, Runtime/Compiler non testés. [Spécification](RPG_ENGINE_AGTM_V1_SPEC_DRAFT.md). Après M21 et avant M20 : Aga Print, procédure IFF/fermeture, accès C2P simplifié. Puis input/joystick M22, C2P/Copper M23/M24 et optimisations mesurées.

## 5. Règles et historique

Un seul ASC actif, tests/passed protégés, prototypes uniquement tests/proto, exemples publics exclusivement examples. [Règles](../EXTENSION_SOURCE_RULES.md). [ROADMAP_HISTORY_2026-11-17.md](ROADMAP_HISTORY_2026-11-17.md) · [archive 23/11](history/ROADMAP_BEFORE_PROTOTYPE_SPLIT_2026-11-23.md) · [état détaillé avant condensation](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/e7216b51960220d03561c1a6874849bdf104fec4/docs/ROADMAP.md). Les preuves datées restent dans les rapports et NEXT_SESSION.md ; ne pas recopier les journaux dans la roadmap.
