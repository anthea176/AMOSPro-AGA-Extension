# Roadmap — AMOSPro AGA Extension

**29/11/2026 — S2k-P1, 0.15.0-alpha.9 : contrat public approuvé par l'auteur (« c est bon »).** `Aga Sprite Col(A,B,Mode)` et `Aga Sprite Bob Col(S,B,Mode)`, modes 0 rectangle / 1 pixel, 1/0/-1, Sprite publié et Bob logique selon P2a/P2b. Parent alpha.8 exact 170824o SHA256 `6182b96a09aa0d3018c4f0c5e024a36d859f32383396d780dc77088838c34760`, A/B/C et visuel PASS. P1 : oracle hôte, noyau privé MC68020 à descripteurs en lecture seule, comparaison par groupes jusqu'à 8 pixels, aucune allocation ni variante raster complète, qualification CPU et deux relocations à relever. Pas de raccord public, pas de binaire installable, alpha.8/ASC/ABK/LAST_GOOD protégés. CI post-bascule alpha.8 : [source editable FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46296571367) au contrôle final de transition Git (ancienne empreinte remplacée deux fois par la nouvelle dans le YAML), pas à l'assemblage. Correction strictement limitée à la paire alpha.7→alpha.8 exacte et au README seul sur alpha.8 inchangée ; rerun nécessaire. Dernier relevé : 35 PASS, 1 FAIL, 11 en cours, 6 en file, 1 skipped.

**29/11/2026 — S2j 0.15.0-alpha.8 : Gate A intégrale, B Runtime (PRG_STATE=1), C Compiler réel (PRG_STATE=-1) et rendu visuel PASS.** Deux journaux originaux concordants, RESULT=1 ERR=0 CLEAN_ERR=0, tous compteurs attendus, CLOSE_RETURNED=1. L'auteur confirme le rendu (« oui » à la question sur les retournements et le clipping). Chip stable dans chaque mode ; Fast -1264o dans les deux modes avec journal RAM ouvert, fichiers 717/724o, reliquat 547/540o non isolé : aucune fuite démontrée. PRG_STATE=0, Gate D physique, SHA installé, versions CPU/graphics.library non journalisés ou non testés. [Rapport](M19_S2J_NATIVE_BC_2026-11-29.md). Les CI post-bascule sont encore partielles : 25 PASS, 15 en cours, 12 en file, 1 skipped, aucun échec à ce relevé. Alpha.8 et ASC/ABK actifs préservés, LAST_GOOD P2d-L2b intacte. S2j clôturé fonctionnellement, S2k collisions : [contrat approuvé](M19_S2K_COLLISIONS_0_15_0.md), validation explicite des signatures requise avant codage ; aucune activation ni promotion autorisée.

Les relevés antérieurs restent historiques.

**S2h alpha.6 : A/B/C PASS V40.24 et rendu confirmé.** [Rapport](M19_S2H_NATIVE_BC_2026-11-29.md). **S2i alpha.7 : A/B/C et rendu PASS.** [Rapport](M19_S2I_NATIVE_BC_2026-11-29.md). [Contrat](M19_S2I_AGSP_EDIT_0_15_0.md) · [CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46281378025). Aucune promotion LAST_GOOD.

## 1. État actuel et objectif

**Socle protégé : 0.14.1 — Stability & Bug Fixes** (publication distincte). Développement repris : M19 Sprite, cible 0.15.0. [Checklist](releases/0.14.1_RELEASE_CHECKLIST.md) · [Qualification](releases/0.14.1_QUALIFICATION.md) · [Notes GitHub](releases/0.14.1_GITHUB_RELEASE.md) · [Notice Aminet](releases/0.14.1/AMOSProAGA.readme).

| Domaine | Statut |
| --- | --- |
| Lib de travail | [0.15.0-alpha.8 S2j](../dist/AMOSPro_AGA.Lib), 170824 octets, SHA256 `6182b96a09aa0d3018c4f0c5e024a36d859f32383396d780dc77088838c34760`, 116 noms / 117 signatures / 244 AP20, MC68020+. [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46291086505), B/C et rendu PASS ; D non testée. |
| LAST_GOOD | [P2d-L2b](../dist/AMOSPro_AGA_LAST_GOOD.Lib), 136708 octets, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, protégée, distincte de S2g ; promotion auteur le 24/11. [Rapport](M19_P2DL2B_LAST_GOOD_PROMOTION_2026-11-24.md). |
| ASC unique | [SPRITE_PUBLIC.asc](../tests/current/SPRITE_PUBLIC.asc) + [AGSP_HOTSPOT_TEST.ABK](../tests/current/AGSP_HOTSPOT_TEST.ABK), même dossier. Flip H/V/HV, limites et cache, rendu. [Campagne](../tests/current/README.md). |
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
**Priorité suivante : S2k, collisions Sprite/Sprite et Sprite/Bob (roadmap approuvée le 29/11/2026).** Terminer S2h–S2k, puis S3a.1–3 pour optimiser l'occupation des canaux, sans rendre le mode exclusif obligatoire. Stabiliser et qualifier le moteur Sprite classique pour 0.15.0 ; multiplexage S3b ultérieur. S3c : mesures et qualification, avec socle classique mesuré avant publication et mesures complémentaires après multiplexage. Aucun changement de l'ordre M21/M20 déjà décidé. [Plan détaillé](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md#plan-approuvé--ergonomie-canaux-et-stabilisation).

| Jalon | Objectif approuvé |
| --- | --- |
| S2h / alpha.6 | Getters X/Y/image, hotspot éditable, lecture du rang matériel ; A/B/C PASS V40.24, visuel PASS. |
| S2i / alpha.7 | Édition transactionnelle AGSP, lecture palette ; A/B/C et rendu PASS. |
| S2j / alpha.8 | [Flip H/V/HV et limites](M19_S2J_GEOMETRY_0_15_0.md) : Gate A intégrale, B/C et visuel PASS ; alpha.8 active 170824o, D non testée. |
| S2k / alpha.9 visée | [Contrat approuvé](M19_S2K_COLLISIONS_0_15_0.md) : P1 noyau privé et oracle écrits, qualification CI en attente ; P2 intégration publique à faire. |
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
