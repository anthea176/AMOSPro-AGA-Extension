# Roadmap — AMOSPro AGA Extension

**P3 clôturé (20/12/2026).** Alpha.30 CPU retenue, P3 hybride abandonné ; [preuves historiques](NEXT_SESSION.md).

**Alpha.28 = LAST_GOOD interne** : [clôture et promotion](G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md), A ciblée 2612 PASS et B/C V2 fonctionnelles PASS. Réserve End Runtime conservée ; D et strict0 non testés. Pas de release publique.

## 1. État actuel et objectif

**Historique alpha.35 : correctif Guru Compiler validé par l’auteur le 22/12/2026** (« ca a bien reglé le probleme ! »), C ciblée PASS déclarée ; B/C transversales et D non établies pour ce binaire. [Rapport AP20](QUAD_COMPILER_AP20_ALPHA35.md).

Le socle interne reste alpha.28. **Mixed Depth alpha.34 clos fonctionnellement :** Gate A CPU et B/C auteur PASS, 18/18 pixels et 6/6 fermetures par mode ; D non testée. [Clôture et preuves](MIXED_DEPTH_ALPHA34_BC_2026-12-22.md).

| Domaine | Statut |
| --- | --- |
| Lib active | [alpha.49G4B1](../dist/AMOSPro_AGA.Lib), 261576 o, SHA256 `35013fab64ecf37dabbaea549fa673a5fc40e326ecb3725d2ee0393e84d45e3d`, 126 noms/127 signatures/283 AP20. A locale PASS ; CI en attente ; B/C/visuel/D G4B1 à établir. |
| LAST_GOOD | [alpha.28](../dist/AMOSPro_AGA_LAST_GOOD.Lib), blob `99d6dd029f828e66bc14088e746a89d5f2405015`, 203680 o, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`. |
| ASC unique | [M21_G4B1_FONT.asc](../tests/current/M21_G4B1_FONT.asc) · G4A, G3D, G2 et Mixed Depth archivés · [protocole](../tests/current/README.md). |
| Reprise / preuves | [NEXT_SESSION.md](NEXT_SESSION.md) · [Promotion alpha.28](G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md) · [Roadmap historique](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/ROADMAP.md). |

**[G5-P4a](G5_BATCH_CAPACITY_2026-12-08.md)** : palier 512 PASS ; [G5-P3](G5_CBLOCK_GEOMETRY_2026-12-07.md) : CBlock PASS ; [G5-P2](G5_AGAPIC_GEOMETRY_2026-12-07.md) : AGAPIC PASS. B/C transversales PASS sur alpha.20.

## 2. Clôture du socle 2D

L0–L5 : corrections IFF/BACK/Safe et B8, tests EDGE/RPG/P2, mémoire et End ; qualifications limitées aux versions des preuves. [Audit L0–L5](AUDIT_AGA_BILAN_PLAN_CORRECTION_2026-11-24.md) · [T14C End/Font](../tests/proto/l3_end/README.md) · [état détaillé avant condensation](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/92c30fcb3b7e8313c6e23eca627dc85b5bcda966/docs/ROADMAP.md#2-clôture-du-socle-2d).

## 3. Sprites matériels AGA

S1 : banque AGSP v1 DATA multi-images, capture RGB24 avec transparence explicite, Sprite 16px/3 couleurs, cycle de vie P2m fonctionnel. [Format](M19_S1_AGSP_V1_FORMAT_2026-11-22.md) · [Historique et résultats](M19_S1_P2M_RUNTIME_COMPILER_2026-11-26.md) · [Contrat S0–S3](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md). Réserve Fast transitoire documentée, pas de promotion.

S2a–S2r : trois sprites indépendants, division des unités AP20 et readback de chaîne ; B/C selon étapes et D non testée. [Résultats S2b](M19_S2B_RUNTIME_COMPILER_2026-11-27.md) · [S2r](M19_S2R_REPARTITION_2026-11-27.md) · [S2c](M19_S2C_P1E_RUNTIME_COMPILER_2026-11-28.md) · [détails historiques](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/92c30fcb3b7e8313c6e23eca627dc85b5bcda966/docs/ROADMAP.md#3-sprites-matériels-aga).
**S3a.2 clôturé A/B/C et visuellement. Le mode exclusif S3a.3 est définitivement abandonné.** Conserver sept sprites simples conditionnels ou trois attachés 16 couleurs, S3c annulé par l'auteur le 07/12 ; S3b non engagé. Généralisation de toute l'API avant M21/M20. [Décision](M19_SPRITES_CLASSIC_ONLY_2026-12-06.md).

S2h–S2k : getters/hotspots, édition AGSP, géométrie et collisions qualifiés A/B/C et visuellement selon [preuves S2j](M19_S2J_GEOMETRY_0_15_0.md) et [S2k](M19_S2K_COLLISIONS_0_15_0.md) ; Fast -2304 o à surveiller. S3a.1 : [canaux 2–7 validés](M19_S3A1_NATIVE_BC_2026-12-01.md). S3a.2 : [canal 1 conditionnel](M19_S3A2_NATIVE_BC_2026-12-02.md). S3b multiplexage reporté après stabilisation, S3c annulé. [Table historique complète](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/92c30fcb3b7e8313c6e23eca627dc85b5bcda966/docs/ROADMAP.md#3-sprites-matériels-aga).

Canal 1 AUTO conditionnel, pointeur OS protégé. S3a.3 clos : pas de reprise Copper exclusif ni de prise du canal 0.
- Les jalons P2a–P2l-c, leurs preuves et refus sont conservés dans [NEXT_SESSION.md](NEXT_SESSION.md), leurs rapports et [la roadmap avant condensation](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/57a1a9d2085e5d887a1fccc5300a0de5eaeef709/docs/ROADMAP.md).

## 4. Généralisation 0.15 — clôture interne

**15/12/2026 — alpha.28 LAST_GOOD interne :** Cache Blit 1–8 plans et Sprite Playfield variable, A ciblée PASS et B/C V2 PASS. [Suivi](G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md). [Qualification et limites](G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

### Après généralisation : M21 puis M20

[M21 R3](M21_ALPHA36_R3_2026-12-27.md) et [HWARF R2](HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md) validées selon leurs preuves. AGTM DATA Save/Load, tuiles et scrolling horizontal B/C PASS ; [preuves scrolling](AGTM_FINE_SCROLL_WINUAE_2026-11-26.md), [deux pages/overlays](AGTM_DB_DIRTY_WINUAE_2026-11-26.md), [spécification M20](RPG_ENGINE_AGTM_V1_SPEC_DRAFT.md). Avant M20 : texte/polices, IFF/fermeture, C2P. Puis M22 input/joystick, M23/M24 C2P/Copper, optimisations.


**Réserves avant publication 0.15 :** End Runtime ; Fast RAM -17024 octets sur alpha.27 ; AGPC/Playfield V2 B/C fonctionnelles PASS, retour visuel sans mesure indépendante ; strict0 et D non testés. [Inventaire](FUTURE_LIMITS_OS_COMPATIBILITY.md).

## 4c. M21 — Généralisation Dual Playfield (plan approuvé le 28/12/2026)

Référence active : alpha.49G4B1, 126 commandes / 127 signatures / 283 AP20. [Preuves HWARF R2](HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md). Plan approuvé, non validation des travaux restants. Vérifier les routes exactes avant chaque lot ; ne pas réimplémenter les routes compatibles.

| Lot | Périmètre | Statut | Difficulté / risque estimés |
| --- | --- | --- | --- |
| M21-G1 | Socle DPF, PF1 double buffer, primitives, scroll autonome HWARF | Développement terminé ; A/C et visuel R2 PASS, B/D R2 à faire | — |
| M21-G2 | Palette Apply, Fade, Black/White, capture, init, IFF et cycle | [G2a+b alpha.40G2B](M21_G2_PALETTE_2026-12-28.md) : A/B/C et visuel PASS, clôturé ; D non documentée | Faible / faible |
| M21-G3 | AGAPIC, IFF, Copy, Fill, Pattern, CBlock, caches, Batch Blit | [G3A](M21_G3A2_AGAPIC_2026-12-28.md), [G3B](M21_G3B2_IFF_2026-12-29.md), [G3C1](M21_G3C1_CBLOCK_2026-12-29.md) clos A/B/C + visuel ; [G3C2 clos](M21_G3C2_CACHE_2026-12-30.md) ; [G3D clos A/B/C + visuel, D non testé](M21_G3D_BATCH_2026-12-30.md) | Moyenne / moyen |
| M21-G4 | Texte, polices | [G4A clos B/C + visuel](M21_G4A_TEXT_2026-12-30.md), A locale PASS, CI en attente ; [G4B1 TEST alpha.49G4B1](M21_G4B1_FONT_2026-12-30.md), A locale PASS, CI en attente, B/C/visuel à établir ; G4B2 à suivre | Moyenne / moyen |
| M21-G5 | Bobs persistants, animation, masques, collisions, sprites matériels et priorités | Audit puis raccordement ; préserver les routes AGBO existantes | Élevée / élevé |
| M21-G6 | Copper RGB24, C2P, scrolling général X/Y et priorité PF1/PF2 | Étude puis raccordement | Élevée / élevé |
| M21-G7 | PF2 dynamique, double buffering indépendant et synchronisation DMA | Étude structurelle séparée, avant toute implémentation | Très élevée / très élevé |

G1 : scroll 49,96 FPS et cube 23,07 FPS en Compiler PAL 68020 cycle-exact noJIT, ERR 0, aucune corruption signalée. Le scroll autonome de bande n'est pas un moteur de scrolling matériel général. PF2 reste statique après publication dans le contrat initial ; vérifier les routes actuelles avant extension. P5 historique reste omis ; G7 ne réactive pas automatiquement P5.

Ordre retenu : G2, G3, G4, G5, G6, G7. Préparer les fonctions images/cache utiles à M20 ; ne pas lancer M20 avant décision de clôture M21. Pour chaque lot : inventaire des signatures et routes exactes, contrat mono-PF/DPF et refus sûrs, proposition technique avant implémentation, tests ciblés et régressions. Aucun nouveau token sans contrôle AP20.

Critères transversaux : préserver le scroll HWARF proche de 50 FPS et les performances cube (référence 23,07 FPS), le mono-PF 256 couleurs, le pointeur OS, la sécurité DMA, les deux Lib_Empty finaux et LAST_GOOD alpha.28. Gates A/B/C distinctes sur chaque candidate, D séparée ; Compiler réel sans Include Error Messages ; vérifier les deux modes statiquement dans AP20. Aucune promotion automatique. Conserver l'ASC Mixed Depth archivé et les preuves historiques.

## 5. Règles et historique

ASC unique ; tests/passed protégés ; prototypes tests/proto, exemples examples. [Règles](../EXTENSION_SOURCE_RULES.md). [Archive 17/11](ROADMAP_HISTORY_2026-11-17.md) · [archive 23/11](history/ROADMAP_BEFORE_PROTOTYPE_SPLIT_2026-11-23.md) · [état antérieur](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/e7216b51960220d03561c1a6874849bdf104fec4/docs/ROADMAP.md). Preuves dans les rapports et NEXT_SESSION.md ; journaux exclus de cette roadmap.
