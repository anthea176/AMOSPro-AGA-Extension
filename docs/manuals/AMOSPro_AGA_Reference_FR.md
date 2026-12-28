---
title: "AMOSPro AGA Extension — Manuel des 126 commandes — version 0.15"
subtitle: "Référence AMOS Professional • 0.15.0-alpha.38SCROLL50R2 • candidate active • 68020+"
author: "AMOSPro-AGA-Extension — documentation API"
date: "28 décembre 2026"
lang: fr-FR
colorlinks: true
linkcolor: NavyBlue
urlcolor: NavyBlue
toc-title: "Sommaire"
---

> **Révision documentaire :** 2026-12-28 • **Bibliothèque :** `0.15.0-alpha.38SCROLL50R2` • **API :** `126` commandes / `127` signatures / `283` entrées AP20 • **CPU minimum :** `MC68020 / 68EC020` • **Chipset :** `AGA`.
> **Empreinte de la bibliothèque :**  
> `7997d863911f71294eed797669f59d94b9bf54008233539ed0147bf286d3b49e`  
> **Révision source qualifiée :** [9cb4b42a9373](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/9cb4b42a9373c33d625773a30dc213a5c79bbdb8) (`main`).

Ce manuel décrit l’**API réellement exposée par la bibliothèque active 0.15.0-alpha.38SCROLL50R2**, sans ajouter de commandes projetées. Il ne s’agit pas du manuel d’AMOS Professional lui-même : les appels `Aga` pilotent un écran Intuition privé et ne sont pas des synonymes des commandes AMOS natives.

## Comment utiliser ce manuel
Chaque fiche donne **le nom exact du token**, **la forme AMOS** (fonction ou instruction), **les paramètres**, **le comportement et les limites**, **un fragment d’appel** et **les prérequis**. Les fragments individuels supposent que l’écran, les banques et les ressources ont été préparés. Seuls les exemples complets de l’annexe sont des programmes autonomes.
Le code est en syntaxe **AMOS Professional**, pas en pseudo-BASIC : blocs `If … End If` sans `Then`, et `End Proc[...]` pour les résultats des procédures. Importer des sources `.asc` par `Project → Merge ASCII` dans un programme vierge.

### Portée de validation

La bibliothèque active décrite ici est **0.15.0-alpha.38SCROLL50R2**, 244 920 octets. L'audit de ses octets recense **126 commandes, 127 signatures et 283 entrées AP20**, dont deux entrées finales vides réservées au Compiler. Aga Sprite a deux signatures. **LAST_GOOD reste alpha.28** ; R2 active avec accord auteur ; aucune publication publique. Les 18 commandes Sprite (101–118) sont expérimentales et absentes du paquet 0.14.1 ; Copper RGB (119), Line/Quad (120–121) et Dual Playfield (122–123) appartiennent aussi à la série de test 0.15. Les preuves historiques ci-dessous se rapportent aux versions indiquées.

| Qualification | Résultat et portée |
|---|---|
| CPU/source alpha.26 | 118/120 signatures (117/119 noms) avec preuves ciblées A/S ; 2 diagnostics historiques distincts. 13 630 cas/cycles comptabilisés PASS. Services AMOS/OS/DMA modélisés, non une qualification exhaustive. |
| WinUAE alpha.26 | Runtime B et vrai Compiler C : PASS, rendu confirmé, 64 Bobs + deux sprites simples + RGB24, 320×256 et 352×288 en 256 couleurs ; six Swaps, Chip/Fast stables aux points de mesure. |
| CPU/source alpha.27 | CI ciblée 8/8 PASS : correctif de libération des polices à End, seize cycles de nettoyage modélisés, quatre cycles de coexistence avec 64 Bobs, régressions écran/Sprite/mixte et 2 504 cas Copper. Préflight strict PASS. |
| WinUAE alpha.27 | B fonctionnelle avec réserve End ; C et rendu PASS. Modes 1/4/8 plans, Batch 513, 64 Bobs, deux Bank Swap avec réenregistrement, refus attendus et cinq Close explicites réussis. End seul : FAIL en Runtime (écran ouvert), PASS en Compiler. READY_FOR_END ne prouve pas le retour. |
| CPU/source alpha.28 | 2 612 contrôles ciblés PASS : 856 AGPC, 1 632 Playfield variable, 124 régressions Playfield. Modèles OS/AMOS/DMA, pas une exécution native. |
| WinUAE alpha.28 V2 | Runtime B et vrai Compiler C : PASS fonctionnel. Pour chacun : 3 caches préparés en Chip, 55 réglages Playfield, 76 captures pixel-exactes, 78 succès Cache Blit et 16 refus attendus, 20 Swap, 11/11 Close, Chip/Fast Δ0, RESULT 1 ERR 0 CLEAN_ERR 0. Deux séquences Sprite exécutées ; pas de compte rendu visuel détaillé indépendant. |
| Alpha.30–.32 | Line/Quad : B/C fonctionnelles historiques, profils 4 et 8 plans. [Line / Quad](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/P3A_QUAD_HYBRID_ALPHA31.md) |
| Alpha.34–.35 | Mixed Depth : B/C PASS, 18 sondes, six fermetures ; correctif Compiler sans messages d'erreur confirmé par l'auteur sur Quad (C ciblée). [Mixed Depth](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/MIXED_DEPTH_ALPHA34_BC_2026-12-22.md) · [AP20 alpha.35](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/QUAD_COMPILER_AP20_ALPHA35.md) |
| Alpha.36R3 | A CI, B/C fonctionnelles PASS ; 16 couples de couleurs en 320×200 et 16+16 en 320×256 et 640×256 ; 704 swaps, 19 retours Close dont mono-PF. Fast −1040 octets sur un cas, origine non établie. [M21 R3](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_R3_2026-12-27.md) |
| DPF2G | A locale et CI 4/4 PASS ; B/C banc partiel HWARF PASS auteur, sans corruption signalée, 700 itérations par mode, ERR 0 / RESULT 1. PAL : statique 49,83/s, scroll 49,75/s, quad+scroll 18,69/s Runtime et 24,45/s Compiler. Qualification complète V8-DPF distincte du banc. [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md) |
| HWARF V9 R2 | A/CI et Compiler C PASS, visuel sans corruption. 49,96 FPS scroll, 23,07 FPS cube. B R2 et D non testées. [Preuve](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md) |
| Matériel physique | Gate D, interpréteur strict Prg State 0, performances 68020 et endurance générale : pas de qualification établie par ces preuves. |

[API matrix alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G015_ALPHA26_API_MATRIX_2026-12-14.md) · [G0–G6 source coverage](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G015_ALPHA26_SOURCE_COVERAGE_AND_BC_PLAN_2026-12-14.md) · [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md) · [CI alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49403443493) · [Preflight alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49405794074) · [G0–G6 alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/tests/current/README.md).

**LAST_GOOD interne depuis le 15/12/2026.** Le fichier `dist/AMOSPro_AGA_LAST_GOOD.Lib` reste alpha.28 (203 680 octets, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`), distinct de la candidate active. Promotion autorisée après les deux PASS V2, sans reconstruction du binaire. Le premier banc V1 Runtime avait échoué ; V2 a corrigé le staging des caches AGPC en Chip et la journalisation, sans modifier la Lib. Les deltas Chip/Fast V2 sont nuls aux points mesurés après les fermetures explicites, sans preuve d'endurance. La réserve End Runtime de l'alpha.27 reste applicable : appeler **Aga Screen Close, puis Amos To Front, puis End**. Le delta Fast −17 024 octets de l'alpha.27 avant End reste une observation historique, pas une fuite démontrée. La promotion interne n'est pas une release publique ni une certification exhaustive. [Rapport de promotion, journaux B/C et limites](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md) · [Dossier des deux corrections](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md) · [Protocole V2](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/tests/current/README.md).

## Installation et environnement
1. Utiliser un **Amiga AGA A1200/A4000** ou WinUAE configuré avec chipset AGA et CPU **68020/68EC020 minimum**. AMOS Professional doit déjà être installé. Vérifier la RAM Chip disponible.
2. Installer la seule bibliothèque `dist/AMOSPro_AGA.Lib` dans `APSystem` sous le nom `AMOSPro_AGA.Lib` ; effectuer une sauvegarde préalable, puis déclarer la bibliothèque dans un slot AMOS libre (**14** est le slot des tests historiques, uniquement s’il est libre). Conserver ce slot entre les versions ; enregistrer la configuration et relancer AMOS.
3. Contrôler la version installée, la bibliothèque dans `About Loaded Extensions` et le SHA256. Ne pas installer `LAST_GOOD` comme seconde extension ni changer les numéros de slot sans maîtriser les fichiers AMOS déjà tokenisés.
4. **C2P uniquement :** copier séparément la bibliothèque AmigaOS `c2p.library` dans `LIBS:`. Elle ne s’enregistre **pas** comme extension AMOS. `Aga Iff To Chunky` employée seule n’en dépend pas. Une BankFont au format AMCAF est prise en charge par AGA sans imposer l’installation de toutes les commandes AMCAF.
[Installation détaillée](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/INSTALL.fr.md).

## Modèle d’exécution et pièges courants
| Sujet | Règle à respecter |
|---|---|
| **Écran privé** | `Aga Screen Open` crée un seul écran AGA Intuition, différent de `Screen Open` AMOS ; le fermer avant un nouveau mode. |
| **État du buffer** | Dessiner dans la page arrière Safe ; un retour `0` peut exiger une reprise bornée après `Aga Wait Vbl`, puis `Aga Swap`. Ne pas présenter une frame partielle. |
| **Synchronisation** | `Aga Swap` est une **fonction** avec statut, pas `Screen Swap`. `Aga Wait Vbl` est une **instruction** sans résultat. |
| **Rectangles** | Les commandes Blit, Hotspot et Capture prennent une largeur et une hauteur ; `Aga Box` et `Get AGA Bob` utilisent des coins inclusifs. |
| **Couleurs** | Pen 0 n'est pas forcément noir ni transparent. `Aga Copper Move` prend un registre et RGB4 ; `Aga Copper RGB` prend un index 0..255 et RGB24. Ne pas mélanger les deux dans une liste. |
| **Banques AMOS** | Vérifier l’existence avec `Length(n)` avant `Start(n)` ; ne jamais supposer que les numéros 10, 24, 27 ou 28 sont disponibles. |
| **Compiler** | Un PASS en Runtime ne prouve pas le Compiler. Conserver le même ASC et vérifier la bibliothèque chargée lors des deux essais. |
| **Sprites matériels** | AGSP, 6 canaux classiques + 1 conditionnel, canal 0 réservé OS. `Aga Sprite` : tester =1, pas non nul. Voir chapitre sprites. |

## Formats de banque : aide-mémoire
| Format | Contenu et particularités |
|---|---|
| `AGAPAL v1` | Palettes RGB24 : en-tête 16 octets + 776 octets par slot ; emplacement à partir de 0. |
| `AGAPIC v1/v2` | Images compactées ; v1 sans palette embarquée, v2 peut embarquer RGB24 + ModeID. Les fonctions acceptées diffèrent. |
| `AGBO v1` | Banque DATA d’images pour Bobs logiciels, sélection par `Aga Bob Bank` ; masque et image sont deux notions distinctes. |
| `AGSP v1` | Banque DATA AGASPRT, images matérielles, 2/4 plans, palette RGB24 et hotspot par image ; incompatible AGBO/OCS. |
| `FICON8` | Icônes 16×16×8 planes en banque AMOS (Fast/Chip selon utilisation), identifiants à partir de 1. |
| `FICHIP8` | Cache d’icônes préparé physiquement en Chip RAM pour le Blitter. |
| `AGPC v1/v2` | Un cache planaire 16×16×8, masque indépendant, payload 360 octets (ABK 380 octets) ; nom AGPCACHE, Chip RAM réelle. Destination 1..8 plans si tous les indices sont représentables ; ModeID v2 contrôlé. |
| `AGACBLK` | Capture planaire temporaire du décor en Chip RAM, avec coordonnées de restauration. |
| `C2P chunky` | DATA/WORK d'indices 8 bits : au moins W×H octets, selon géométrie réelle. C2P : 2 097 152 pixels au maximum ; 320×256 = 81 920 octets à titre d'exemple. |

## Repères communs — numéros, positions et budgets

| Notion | Convention |
|---|---|
| Numéro de banque | DATA/WORK 5..65535 pour les API documentant ce domaine ; vérifier disponibilité et capacités de l'AMOS installé. Les banques des exemples ne sont pas réservées. |
| Adresse / position | `Start(B)` = adresse, `Length(B)` = longueur en octets ; vérifier B avant Start. ByteOffset = position en octets depuis Start(B), base 0, non un ID image. |
| Identifiant image | AGBO/AGSP 1..4096 ; FICON/FICHIP 1..Count. AGAPIC et CBlock : une image/bloc par banque. |
| Objet actif | Bob 1..64 ; Sprite logique 1..64, mais 6+1 simples ou 3 attachés + 1 simple conditionnel simultanés. Espaces d'ID distincts. |
| Slot palette | AGAPAL 0..N-1 (N<=256) ; AGAPIC v2 index 0. |
| Coordonnées | X/Y et W/H : rectangle ; Get AGA Bob/Sprite et Box : coins inclusifs. Les bornes dépendent de la famille. |
| Taille / mémoire | Les maxima ne sont pas cumulables à volonté : aire, stride, longueur réelle, budgets cache, mode et mémoire physique restent contraignants. |

Ne pas modifier, charger ou effacer une banque dont une routine détient encore une référence. Source Fast si le format et son consommateur le permettent ; ressources DMA réellement Chip. La plage 5..65535 n'est pas une promesse du nombre total de banques allouables. Pour AGBO, respecter en plus le plafond de 256 banques préparées.

## Index des 126 commandes

Numéros de fiches 001–119 et ancres d'origine conservés ; ordre de lecture thématique ; nouvelles fiches 120–126.

### 1. Écrans AGA, buffers et synchronisation
[Accéder au chapitre](#ch-01) · 12 commandes

[001 Aga Detect](#cmd-001) · [002 Aga Screen Open](#cmd-002)
[003 Aga Screen Close](#cmd-003) · [004 Aga Double Buffer](#cmd-004)
[005 Aga Swap](#cmd-005) · [021 Aga Wait Vbl](#cmd-021)
[093 Aga Back Fill](#cmd-093)
[122 Aga Dual Playfield Open](#cmd-122) · [123 Aga Playfield Select](#cmd-123)

[124 Aga Scroll Start](#cmd-124) · [125 Aga Scroll Position](#cmd-125) · [126 Aga Scroll Stop](#cmd-126)

### 2. Images IFF/ILBM et banques AGAPIC
[Accéder au chapitre](#ch-02) · 8 commandes

[006 Aga Pic Info](#cmd-006) · [007 Aga Iff Load](#cmd-007)
[046 Aga Bank Image Draw](#cmd-046) · [047 Aga Image Region](#cmd-047)
[058 Aga Bank Image Info](#cmd-058) · [059 Aga Bank Image Capture](#cmd-059)
[098 Aga Image Draw](#cmd-098) · [099 Aga Image Capture](#cmd-099)

### 3. Palettes RGB24, banques et transitions
[Accéder au chapitre](#ch-03) · 15 commandes

[008 Aga Palette Load](#cmd-008) · [009 Aga Palette Set](#cmd-009)
[010 Aga Palette Get](#cmd-010) · [011 Aga Palette Save](#cmd-011)
[012 Aga Bank Palette Init](#cmd-012) · [013 Aga Bank Palette Capture](#cmd-013)
[014 Aga Bank Palette Apply](#cmd-014) · [015 Aga Bank Palette Fade](#cmd-015)
[016 Aga Fade To Black](#cmd-016) · [017 Aga Fade To White](#cmd-017)
[018 Aga Palette Cycle](#cmd-018) · [094 Aga Palette Bank Init](#cmd-094)
[095 Aga Palette Bank Capture](#cmd-095) · [096 Aga Palette Bank Apply](#cmd-096)
[097 Aga Fade To Bank](#cmd-097)

### 4. Dessin 2D et Blitter
[Accéder au chapitre](#ch-04) · 9 commandes

[022 Aga Blit Copy](#cmd-022) · [023 Aga Blit Fill](#cmd-023)
[024 Aga Blit Clear](#cmd-024) · [041 Aga Plot](#cmd-041)
[042 Aga Draw](#cmd-042) · [043 Aga Box](#cmd-043)
[044 Aga Circle](#cmd-044)
[120 Aga Blit Line](#cmd-120) · [121 Aga Blit Quad](#cmd-121)

### 5. Copper et effets raster
[Accéder au chapitre](#ch-05) · 7 commandes

[025 Aga Copper Clear](#cmd-025) · [026 Aga Copper Wait](#cmd-026)
[119 Aga Copper RGB](#cmd-119)
[027 Aga Copper Move](#cmd-027) · [028 Aga Copper End](#cmd-028)
[029 Aga Copper On](#cmd-029) · [030 Aga Copper Off](#cmd-030)

### 6. Clavier, souris, zones et collisions géométriques
[Accéder au chapitre](#ch-06) · 10 commandes

[019 Aga Key](#cmd-019) · [020 Aga Wait Key](#cmd-020)
[031 Aga Mouse X](#cmd-031) · [032 Aga Mouse Y](#cmd-032)
[033 Aga Mouse Buttons](#cmd-033) · [034 Aga Mouse Pressed](#cmd-034)
[035 Aga Mouse Released](#cmd-035) · [036 Aga Hotspot Hit](#cmd-036)
[037 Aga Rect Overlap](#cmd-037) · [045 Aga Mouse Cursor](#cmd-045)

### 7. Texte et polices
[Accéder au chapitre](#ch-07) · 4 commandes

[038 Aga Text](#cmd-038) · [039 Aga Font Select](#cmd-039)
[040 Aga Bank Font Select](#cmd-040) · [100 Aga Font Bank Select](#cmd-100)

### 8. Fast Icons, caches FICON/FICHIP et AGPC
[Accéder au chapitre](#ch-08) · 8 commandes

[048 Aga F Icon](#cmd-048) · [049 Aga F Blit](#cmd-049)
[050 Aga F Icon Bank Create](#cmd-050) · [051 Aga F Icon Bank Put](#cmd-051)
[052 Aga F Chip Bank Create](#cmd-052) · [053 Aga F Chip Stage](#cmd-053)
[054 Aga F Icon Capture](#cmd-054) · [061 Aga Cache Blit](#cmd-061)

### 9. CBlocks et restauration de décors
[Accéder au chapitre](#ch-09) · 3 commandes

[055 Aga C Block Capture](#cmd-055) · [056 Aga C Block Draw](#cmd-056)
[057 Aga C Block Restore](#cmd-057)

### 10. Bobs logiciels AGA et dessin Batch
[Accéder au chapitre](#ch-10) · 23 commandes

[062 Aga Bob Bank](#cmd-062) · [063 Aga Bob Bank Free](#cmd-063)
[064 Get AGA Bob](#cmd-064) · [065 Make AGA Bob Mask](#cmd-065)
[066 No AGA Bob Mask](#cmd-066) · [067 Aga Bob Blit](#cmd-067)
[068 Aga Bob](#cmd-068) · [069 Aga Bob Off](#cmd-069)
[070 Aga Bob Draw](#cmd-070) · [071 Aga Bob Clear](#cmd-071)
[072 Aga Bob Update](#cmd-072) · [073 Aga Bob Priority](#cmd-073)
[074 Aga Limit Bob](#cmd-074) · [075 Aga Del Bob](#cmd-075)
[076 Aga Ins Bob](#cmd-076) · [077 Aga Bob Col](#cmd-077)
[078 Aga Bob Flip](#cmd-078) · [079 Aga Bob Planes](#cmd-079)
[080 Aga Bob Auto Update](#cmd-080) · [081 Aga X Bob](#cmd-081)
[082 Aga Y Bob](#cmd-082) · [083 Aga I Bob](#cmd-083)
[060 Aga Bob Batch](#cmd-060)

### 11. Sprites matériels AGA
[Accéder au chapitre](#ch-11) · 18 commandes

[101 Aga Sprite Bank](#cmd-101) · [102 Get AGA Sprite](#cmd-102)
[103 Aga Sprite](#cmd-103) · [104 Aga Sprite Playfield](#cmd-104)
[105 Aga X Sprite](#cmd-105) · [106 Aga Y Sprite](#cmd-106)
[107 Aga I Sprite](#cmd-107) · [108 Aga Sprite Layer](#cmd-108)
[109 Aga Sprite Hotspot](#cmd-109) · [110 Aga Del Sprite](#cmd-110)
[111 Aga Ins Sprite](#cmd-111) · [112 Aga Sprite Palette](#cmd-112)
[113 Aga Sprite Flip](#cmd-113) · [114 Aga Limit Sprite](#cmd-114)
[115 Aga Sprite Col](#cmd-115) · [116 Aga Sprite Bob Col](#cmd-116)
[117 Aga Sprite Off](#cmd-117) · [118 Aga Sprite Bank Free](#cmd-118)

### 12. Chunky-to-planar (C2P) et opérations chunky
[Accéder au chapitre](#ch-12) · 6 commandes

[084 Aga Iff To Chunky](#cmd-084) · [085 Aga C2P Open](#cmd-085)
[086 Aga C2P Blit](#cmd-086) · [087 Aga C2P Zoom](#cmd-087)
[088 Aga C2P Convert](#cmd-088) · [089 Aga C2P Close](#cmd-089)

### 13. Diagnostics et essais visuels
[Accéder au chapitre](#ch-13) · 3 commandes

[090 Aga Probe](#cmd-090) · [091 Aga Demo](#cmd-091)
[092 Aga Screen Pattern](#cmd-092)

# Référence par grands thèmes

## 1. Écrans AGA, buffers et synchronisation {#ch-01}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Écrans / pages | Un écran Intuition privé ; deux pages en double buffering. |
| Dimensions | Garde Screen Open : 1..32767 px par axe ; ModeID, dimensions et mémoire réelles validés par l'OS. Ce n'est pas une garantie de mode 32767×32767. |
| Profondeur | 1..8 plans indexés ; argument 2/4/8/16/32/64/128/256 couleurs. HAM/EHB/dual playfield non couverts par ce contrat. |
| Mémoire | Pages DMA en Chip ; minimum estimatif par page 2×ceil(W/16)×H×Depth octets, hors stride OS supplémentaire et allocations auxiliaires. |
| Synchronisation | Swap=1 seul confirme le succès ; respecter Safe/Disp et CLEAN/READY/DIRTY. Une VBL seule ne prouve pas qu'une page est Safe. |
| Compatibilité | AGA, 68020/68EC020 minimum ; OS V39 minimum pour le contrat AGA. Certaines familles imposent une géométrie plus restrictive. |

**Conseils d'utilisation —** Ouvrir, vérifier, activer DB si nécessaire, préparer toute la frame et contrôler les retours, puis Swap. En cas d'échec de dessin ne pas présenter la frame partielle.

**Sources des limites :** [M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/src/native/m19_p2d/M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s) · [FUTURE_LIMITS_OS_COMPATIBILITY.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/FUTURE_LIMITS_OS_COMPATIBILITY.md)

**Dual Playfield (candidate DPF2G) —** Voir fiches 122–123. Les routes raccordées en contexte DPF ouvert sont limitées :

| Famille | Commandes |
|---|---|
| Écran | Aga Playfield Select, Aga Double Buffer, Aga Swap, Aga Wait Vbl, Aga Screen Close |
| Primitives | Aga Blit Fill, Aga Blit Clear, Aga Blit Line, Aga Blit Quad |
| Palette | Aga Palette Set/Get (pens locaux, PF1 base 0 / PF2 base 16) |
| Images | Aga Bank Image Draw, Aga Image Region |
| Bob ponctuel | Aga Bob Bank, Get AGA Bob, Make AGA Bob Mask, Aga Bob Blit |

Autres routes historiques refusées en DPF, notamment IFF, capture AGAPIC, pointeur Aga Image Draw, palettes de banque/fades, Blit Copy, texte, Copper, sprites, Bobs persistants et C2P. Lire métadonnées AGAPIC avant Open. Préparer PF2 avant premier Swap ; ensuite PF2 fixe, publication PF1 seule. Pas de Swap atomique des deux PF ni de commande de scroll indépendante. Palettes modifiables par Set ; Get invalide = −1. Safe/Disp et vérification Copper priment sur VBL ; ne pas forcer une fermeture incertaine. DPF2G copie les zones PF1 modifiées de façon conservatrice avec repli intégral. [M21 API](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_INTEGRATION_2026-12-26.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md) · [HWARF_DPF2G_TEST.asc](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/tests/proto/hwarf_dpf2g/HWARF_DPF2G_TEST.asc).

**Fiches de commandes (9)**

### 001. Aga Detect {#cmd-001}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_AGA=Aga Detect
```

**Rôle et comportement —** Détecte le chipset AGA. Un résultat non nul signifie disponible ; la valeur vraie n'est pas obligatoirement 1.

**Retour / effet —** valeur non nulle = AGA détecté ; 0 = absent.

**Exemple d’appel :**
```amos
_AGA=Aga Detect
```

### 002. Aga Screen Open {#cmd-002}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Screen Open(largeur,hauteur,nbCouleurs,modeID)
```

**Rôle et comportement —** Ouvre l'écran Intuition privé de l'extension, indépendant des écrans AMOS. Les couleurs sont un nombre d'entrées (2 à 256 en puissances de deux), non un nombre de plans. Un ModeID AmigaOS est requis ; retour 1/0.

**Paramètres :**
- `largeur` — largeur de l’écran en pixels.
- `hauteur` — hauteur de l’écran en pixels.
- `nbCouleurs` — nombre de couleurs indexées, non nombre de plans.
- `modeID` — identifiant de mode AmigaOS (`$00021000` = PAL LowRes).

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** dimensions en pixels

**Exemple d’appel :**
```amos
_OK=Aga Screen Open(320,256,256,$00021000)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 003. Aga Screen Close {#cmd-003}

**Forme AMOS :** Instruction (sans affectation)

```amos
Aga Screen Close
```

**Rôle et comportement —** Ferme l'écran AGA privé après acquittement des messages Safe/Disp ; libère les ressources dont la fin d'utilisation est confirmée, dont les polices sélectionnées. Instruction sans retour ; ne pas la confondre avec Screen Close natif. Prévoir une fermeture explicite sur tous les chemins de sortie, avant `End` et `Amos To Front`. Ne pas compter sur End seul pour restituer l'écran en Runtime.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Exemple d’appel :**
```amos
Aga Screen Close
```

### 004. Aga Double Buffer {#cmd-004}

**DPF : active le double buffer PF1 et staging PF2 ; aucun dessin avant succès.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_DB=Aga Double Buffer
```

**Rôle et comportement —** Active le double buffering de l'écran privé ; retour 1 en cas de succès, 0 en cas d'échec.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_DB=Aga Double Buffer
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 005. Aga Swap {#cmd-005}

**DPF : publication de PF2 une seule fois puis PF1 seul.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_SW=Aga Swap
```

**Rôle et comportement —** Présente la page arrière préparée. Retour 1 en cas de présentation, 0 si l'état des buffers ne l'autorise pas ; une page DIRTY non validée peut être refusée.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_SW=Aga Swap
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 021. Aga Wait Vbl {#cmd-021}

**Forme AMOS :** Instruction (sans affectation)

```amos
Aga Wait Vbl
```

**Rôle et comportement —** Attente d'un rafraîchissement vertical par WaitTOF ; ne fait rien en l'absence d'écran AGA ouvert.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Exemple d’appel :**
```amos
Aga Wait Vbl
```

### 093. Aga Back Fill {#cmd-093}

**Forme AMOS :** Instruction (sans affectation)

```amos
Aga Back Fill couleur
```

**Rôle et comportement —** Remplit toute la page arrière avec un index de couleur (par exemple 255 à huit plans). Instruction sans retour.

**Paramètres :**
- `couleur` — index couleur appliqué à toute la page arrière.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Exemple d’appel :**
```amos
Aga Back Fill 0
```

### 122. Aga Dual Playfield Open {#cmd-122}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Dual Playfield Open(_W,_H,_COL1,_COL2,_MODEID)
```

**Rôle et comportement —** Ouvre un écran privé AGA Dual Playfield : PF1 arrière, PF2 avant (pen 0 transparent). PF1 double-bufferisé, PF2 staging modifiable avant première publication, figé ensuite. Aucun dessin avant Double Buffer ; PF1 sélectionné au départ.

**Paramètres :**
- `_W,_H` — dimensions pixels positives, max 32767 par axe et limites OS/mode/DMA.
- `_COL1,_COL2` — 2/4/8/16 couleurs par PF ; en asymétrique max(d1,d2) plans physiques par PF, complément à zéro.
- `_MODEID` — mode DPF validé par OS, mot haut nul ; $440 exemple PAL LowRes, $8440 HiRes. Alice/Lisa requises.

**Retour / effet —** 1 / 0.

**Exemple d’appel :**
```amos
_OK=Aga Dual Playfield Open(320,256,16,16,$440)
```
*Fragment isolé : vérifier le retour et les prérequis.*
[M21 API](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_INTEGRATION_2026-12-26.md) · [M21 R3](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_R3_2026-12-27.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md).

### 123. Aga Playfield Select {#cmd-123}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Playfield Select(_PF)
```

**Rôle et comportement —** Sélectionne le PF pour les commandes raccordées, sans dessin ni Swap. Sélection PF2 après publication possible pour la palette ; ne redonne aucun droit d'écriture bitmap.

**Paramètres :**
- `_PF` — 1 ou 2 ; autres valeurs refusées.

**Retour / effet —** 1 / 0.

**Exemple d’appel :**
```amos
_OK=Aga Playfield Select(2)
```
*Fragment isolé : vérifier le retour et les prérequis.*
[M21 API](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_INTEGRATION_2026-12-26.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md).


### 124. Aga Scroll Start {#cmd-124}

**Statut : expérimental — API de test 0.15, Compiler C HWARF validé.**

**Forme AMOS :** Fonction numérique.

```amos
_OK=Aga Scroll Start(_BANK,_Y,_PERIOD)
```

Prépare un snapshot privé des pages AGBO opaques et réserve une bande PF1 pour le serveur VBL. Les pages doivent avoir largeur écran identique, hauteur et profondeur logique identiques ; `_BANK` (5..65535), `_Y` (ligne PF1), `_PERIOD` (période en pixels, positive et couverte par les pages). DPF progressif, double buffer actif, PF2 déjà publié, largeur multiple de 16. La bande doit être dans le PF1 avec marge raster : Y ≥ 96 + floor(octets planaires par bande / 16). Snapshot ≤16 Mio. 1 succès, 0 refus. Aucun dessin concurrent de cette bande.

[Contrat et preuve](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md).

### 125. Aga Scroll Position {#cmd-125}

**Statut : expérimental — API de test 0.15, Compiler C HWARF validé.**

**Forme AMOS :** Fonction numérique.

```amos
_POS=Aga Scroll Position
```

Retourne le dernier offset publié modulo la période, 0 avant le premier tick, -1 si inactif. Pas d'attente ni de publication supplémentaire.

[Contrat et preuve](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md).

### 126. Aga Scroll Stop {#cmd-126}

**Statut : expérimental — API de test 0.15, Compiler C HWARF validé.**

**Forme AMOS :** Fonction numérique.

```amos
_OK=Aga Scroll Stop
```

Désarme le serveur avant libération du snapshot et rétablit la publication normale de PF1. Retour 1 si contexte existant, même déjà arrêté, 0 sans contexte. Close/End et échec de Swap désarment également.

[Contrat et preuve](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md).

## 2. Images IFF/ILBM et banques AGAPIC {#ch-02}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| IFF | FORM ILBM indexé compatible ; BMHD/CMAP/BODY, RAW ou ByteRun1 selon le décodeur. Pic Info : champs 0..7. |
| AGAPIC v1/v2 | Une image par banque DATA 5..65535. Axes d'image chargée 1..65535 px ; capture/écran 1..32767. Aire ≤4 194 304 pixels et payload ≤16 Mio ; limites cumulatives. |
| Plans / palette | 1..8 plans, profondeur compatible avec le dessin ; v1 sans palette, v2 RGB24 complet et ModeID. Draw/Region n'appliquent pas la palette. |
| Positions | Destination Draw/Region signée -32768..32767 et clipping. Source Region entièrement contenue ; capture X/Y non négatifs et W/H positifs entièrement dans la page Safe, sans clipping. |
| Masque | Mode 0 opaque, 1 masque indépendant ; TransparentIndex=-1 opaque, ou 0..2^Depth-1 à la capture. |
| Infos / versions | Bank Image Info : 1..5 ; 4/5 valent 0 en v1 ; -1 erreur. Bank Image Capture version 1/2 ; Image Capture = v1. |

**Conseils d'utilisation —** Préférer les formes Bank. Une capture crée une banque libre ; les formes à pointeur exigent une banque vivante et sa longueur. Vérifier mode, profondeur et dimensions avant chargement/dessin.

**Qualification —** G5-P2 intégré, axes et limites vérifiés en CPU ; parcours image transversal B/C alpha.20. Le maximum théorique des axes ne garantit pas la mémoire ni une validation native à ces tailles.

**Sources des limites :** [M16_AGAPIC_FORMAT_DESIGN.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M16_AGAPIC_FORMAT_DESIGN.md) · [AGAPIC_R84_V1_V2_CONTRACT_2026-11-14.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/AGAPIC_R84_V1_V2_CONTRACT_2026-11-14.md) · [G5_AGAPIC_GEOMETRY_2026-12-07.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G5_AGAPIC_GEOMETRY_2026-12-07.md)

**Fiches de commandes (8)**

### 006. Aga Pic Info {#cmd-006}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_V=Aga Pic Info(fichier$,champ)
```

**Rôle et comportement —** Lit un champ des métadonnées d'un IFF/ILBM par index 0 à 7 ; retourne la valeur ou -1 en cas d'erreur.

**Paramètres :**
- `fichier$` — chemin fichier AmigaDOS, chaîne AMOS.
- `champ` — index du champ : consulter le tableau des métadonnées.

**Retour / effet —** valeur du champ ; −1 en cas d’erreur.

**Exemple d’appel :**
```amos
_W=Aga Pic Info(_FILE$,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 007. Aga Iff Load {#cmd-007}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Iff Load(fichier$)
```

**Rôle et comportement —** Charge pixels et palette d'un IFF/ILBM compatible vers l'écran AGA actif. Retour 1/0 ; ouvrir l'écran avec les dimensions et le mode appropriés auparavant.

**Paramètres :**
- `fichier$` — chemin fichier AmigaDOS, chaîne AMOS.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Iff Load(_FILE$)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 046. Aga Bank Image Draw {#cmd-046}

**DPF2G : source AGAPIC 1..4 plans ≤ profondeur logique PF ; v2 accepte ModeID standard demandé ou DPF exact vérifié. DB/Safe obligatoires, refus PF2 après publication ; masque indépendant, clipping, validation RLE.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bank Image Draw(Bank,X,Y,Mode)
```

**Rôle et comportement —** Dessine une image AGAPIC v1/v2 RLE depuis une banque DATA vivante par numéro ; axes chargés 1..65535, aire ≤4 194 304 pixels et payload ≤16 Mio, profondeur 1..8 compatible. Destination Safe inactive, clipping. Mode 0 opaque, 1 masque indépendant ; retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `X` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y` — coordonnée en pixels (rôle source/destination selon son nom).
- `Mode` — mode entier spécifique à la commande.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Bank Image Draw(10,32,32,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 047. Aga Image Region {#cmd-047}

**DPF2G : source AGAPIC 1..4 plans ≤ profondeur logique PF ; v2 accepte ModeID standard demandé ou DPF exact vérifié. DB/Safe obligatoires, refus PF2 après publication ; masque indépendant, clipping, validation RLE.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Image Region(Bank,SrcX,SrcY,Width,Height,X,Y,Mode)
```

**Rôle et comportement —** Dessine une région source entièrement contenue dans une image AGAPIC v1/v2, avec les mêmes limites d'axes/aire/payload/profondeur que Bank Image Draw. Destination distincte, clipping quatre bords, mode 0 opaque/1 masqué ; retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `SrcX` — coordonnée en pixels (rôle source/destination selon son nom).
- `SrcY` — coordonnée en pixels (rôle source/destination selon son nom).
- `Width` — largeur positive en pixels.
- `Height` — hauteur positive en pixels.
- `X` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y` — coordonnée en pixels (rôle source/destination selon son nom).
- `Mode` — mode entier spécifique à la commande.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Image Region(10,0,0,16,16,64,32,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 058. Aga Bank Image Info {#cmd-058}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_VALEUR=Aga Bank Image Info(Bank,Champ)
```

**Rôle et comportement —** Lit les métadonnées sans modifier banque ni pixels. Champs 1 largeur, 2 hauteur, 3 profondeur, 4 nombre de couleurs embarquées, 5 DisplayModeID ; 4/5 valent 0 en v1. Retour -1 si refus.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `Champ` — identifiant du champ de métadonnées.

**Retour / effet —** valeur du champ d’information ; consulter les champs du contrat AGAPIC.

**Exemple d’appel :**
```amos
_W=Aga Bank Image Info(10,1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 059. Aga Bank Image Capture {#cmd-059}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bank Image Capture(Bank,X,Y,Width,Height,TransparentIndex,Version)
```

**Rôle et comportement —** Capture une région entièrement incluse de la page Safe dans une banque DATA libre AGAPIC v1/v2. Axes de capture 1..32767, budgets d'aire/payload conservés ; v2 ajoute RGB24 et ModeID. Retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `X` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y` — coordonnée en pixels (rôle source/destination selon son nom).
- `Width` — largeur positive en pixels.
- `Height` — hauteur positive en pixels.
- `TransparentIndex` — -1 opaque ; sinon index 0..2^Depth-1 pour créer le masque indépendant.
- `Version` — paramètre entier ou adresse selon la description ci-dessous.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Bank Image Capture(10,0,0,32,32,0,2)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 098. Aga Image Draw {#cmd-098}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Image Draw(Start(_B),Length(_B),_X,_Y,_MODE)
```

**Rôle et comportement —** Variante bas niveau à pointeur et longueur d'une image AGAPIC v1/v2 RLE dans une banque DATA vivante. Dessin dans la page arrière, retour 1/0.

**Paramètres :**
- `Start(_B)` — adresse de banque DATA existante (`Start`), à ne pas demander à une banque absente.
- `Length(_B)` — longueur de la banque existante en octets.
- `_X` — coordonnée en pixels (rôle source/destination selon son nom).
- `_Y` — coordonnée en pixels (rôle source/destination selon son nom).
- `_MODE` — mode de fonctionnement propre à la commande.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Image Draw(Start(10),Length(10),32,32,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 099. Aga Image Capture {#cmd-099}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Image Capture(Bank,X,Y,Width,Height,TransparentIndex)
```

**Rôle et comportement —** Crée une banque AGAPIC v1 libre par capture d'un rectangle entièrement contenu dans le back buffer Safe. Axes 1..32767, budgets d'aire/payload conservés. Retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `X` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y` — coordonnée en pixels (rôle source/destination selon son nom).
- `Width` — largeur positive en pixels.
- `Height` — hauteur positive en pixels.
- `TransparentIndex` — -1 opaque ; sinon index 0..2^Depth-1 pour créer le masque indépendant.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** L’image capturée est au format AGAPIC v1 ; utiliser la variante Bank pour demander la version 2.

**Exemple d’appel :**
```amos
_OK=Aga Image Capture(10,0,0,32,32,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

## 3. Palettes RGB24, banques et transitions {#ch-03}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Pens / RGB | 0..2^Depth-1 (max 255), limité par ColorMap ; R/G/B 0..255. Get : $00RRGGBB, -1 erreur. |
| AGAPAL v1 | DATA 5..65535, 1..256 slots, index 0..N-1. Taille exacte 16+776×N octets (max 198 672 octets). |
| AGAPIC v2 | Palette embarquée index 0 uniquement ; ModeID correspondant, capacité couleur suffisante. Capture palette vers AGAPAL seulement. |
| Transitions | Fade 1..255 VBL, bloquant, dernier pas exact. Cycle : First<Last, bornes inclusives, direction +1/-1 ; un pas par appel. |
| Fichiers | CMAP IFF FORM ILBM, palette seule admise ; Palette Save chemin 1..255 octets, écrase le fichier. |
| Restrictions | Pas de HAM/EHB ; en DPF, seuls Palette Set/Get sont raccordés. Ne pas modifier les pens matériels utilisés par les sprites actifs. |

**Conseils d'utilisation —** Distinguer numéro de banque, index de slot et pen. Les formes à pointeur sont regroupées ici avec les formes Bank ; dimensionner AGAPAL avant Init.

**Sources des limites :** [README.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md) · [FUTURE_LIMITS_OS_COMPATIBILITY.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/FUTURE_LIMITS_OS_COMPATIBILITY.md)

**Fiches de commandes (15)**

### 008. Aga Palette Load {#cmd-008}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Palette Load(_FILE$)
```

**Rôle et comportement —** Importe uniquement le CMAP d'un IFF FORM ILBM, y compris un fichier palette sans BODY ni BMHD. N'écrit aucun pixel. Retour 1/0.

**Paramètres :**
- `_FILE$` — chemin AmigaDOS, chaîne AMOS.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Palette Load(_FILE$)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 009. Aga Palette Set {#cmd-009}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Palette Set(_PEN,_R,_G,_B)
```

**Rôle et comportement —** Modifie une entrée indexée de la ColorMap avec composantes RVB 8 bits (0 à 255), via LoadRGB32. Sans attente VBL. Refuse HAM et EHB ; en DPF, pen local du PF sélectionné, base PF1=0 / PF2=16. Retour 1/0.

**Paramètres :**
- `_PEN` — index de palette de l’écran privé.
- `_R` — composante rouge 8 bits (0..255).
- `_G` — composante verte 8 bits (0..255).
- `_B` — composante bleue 8 bits (0..255).

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Palette Set(1,255,0,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 010. Aga Palette Get {#cmd-010}

**DPF : pen local du PF sélectionné ; −1 si invalide.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_RGB=Aga Palette Get(_PEN)
```

**Rôle et comportement —** Lit une entrée de palette via GetRGB32. Renvoie $00RRGGBB, ou -1 en cas de refus ; la couleur noire vaut 0 et ne signifie pas une erreur.

**Paramètres :**
- `_PEN` — index de palette de l’écran privé.

**Retour / effet —** RGB24 `$00RRGGBB` ; −1 en cas d’erreur.

**Exemple d’appel :**
```amos
_RGB=Aga Palette Get(1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 011. Aga Palette Save {#cmd-011}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Palette Save(_FILE$)
```

**Rôle et comportement —** Écrit la ColorMap en IFF FORM ILBM contenant BMHD et CMAP, sans BODY. Le chemin AmigaDOS fait 1 à 255 octets. Écrase le fichier existant, même si une erreur survient ensuite ; retour 1/0.

**Paramètres :**
- `_FILE$` — chemin AmigaDOS, chaîne AMOS.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Attention : un fichier existant est écrasé.

**Exemple d’appel :**
```amos
_OK=Aga Palette Save("RAM:aga_palette.iff")
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 012. Aga Bank Palette Init {#cmd-012}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bank Palette Init(_B,_N)
```

**Rôle et comportement —** Initialise dans une banque DATA AMOS existante un conteneur AGAPAL v1 de N emplacements (1 à 256), taille exacte 16+776×N octets. Banque 5 à 65535 ; retour 1/0.

**Paramètres :**
- `_B` — numéro de banque DATA AMOS déjà existante.
- `_N` — nombre de slots de palette, de 1 à 256.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** La banque AGAPAL doit exister, de longueur exacte `16 + 776 × N` octets.

**Exemple d’appel :**
```amos
_OK=Aga Bank Palette Init(10,2)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 013. Aga Bank Palette Capture {#cmd-013}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bank Palette Capture(_B,_INDEX)
```

**Rôle et comportement —** Copie les couleurs actuelles de l'écran dans un slot AGAPAL v1 d'une banque DATA, indexé à partir de zéro. Ne modifie pas l'écran ; retour 1/0.

**Paramètres :**
- `_B` — numéro de banque DATA AMOS déjà existante.
- `_INDEX` — indice d’emplacement commençant à 0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Bank Palette Capture(10,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 014. Aga Bank Palette Apply {#cmd-014}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bank Palette Apply(_B,_INDEX)
```

**Rôle et comportement —** Applique immédiatement un slot AGAPAL v1 non vide, ou la palette AGAPIC v2 à l'index 0. Le ModeID doit convenir à AGAPIC v2 ; pas de dessin ni attente VBL ; retour 1/0.

**Paramètres :**
- `_B` — numéro de banque DATA AMOS déjà existante.
- `_INDEX` — indice d’emplacement commençant à 0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Bank Palette Apply(10,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 015. Aga Bank Palette Fade {#cmd-015}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bank Palette Fade(_B,_INDEX,_VBL)
```

**Rôle et comportement —** Fondu bloquant vers AGAPAL v1 ou AGAPIC v2 (index 0), de 1 à 255 VBL. La dernière étape garantit la palette cible exacte. Retour 1/0.

**Paramètres :**
- `_B` — numéro de banque DATA AMOS déjà existante.
- `_INDEX` — indice d’emplacement commençant à 0.
- `_VBL` — durée bloquante de 1 à 255 VBL.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Bank Palette Fade(10,0,32)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 016. Aga Fade To Black {#cmd-016}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Fade To Black(_VBL)
```

**Rôle et comportement —** Fondu bloquant de toutes les entrées logiques de la palette vers le noir exact, de 1 à 255 VBL. Pixels inchangés ; retour 1/0.

**Paramètres :**
- `_VBL` — durée bloquante de 1 à 255 VBL.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Fade To Black(32)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 017. Aga Fade To White {#cmd-017}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Fade To White(_VBL)
```

**Rôle et comportement —** Fondu bloquant de toutes les entrées logiques de palette vers le blanc exact, de 1 à 255 VBL. Pixels inchangés ; retour 1/0.

**Paramètres :**
- `_VBL` — durée bloquante de 1 à 255 VBL.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Fade To White(32)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 018. Aga Palette Cycle {#cmd-018}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Palette Cycle(First,Last,Direction)
```

**Rôle et comportement —** Décale une seule fois une plage inclusive de couleurs : 0 ≤ First < Last < 256. Direction 1 décale la dernière vers First, -1 inverse. Conserve les composantes RGB32 ; aucun VBL automatique ; retour 1/0.

**Paramètres :**
- `First` — premier index de palette, inclus.
- `Last` — dernier index de palette, inclus.
- `Direction` — sens de rotation : 1 ou −1.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Une seule rotation par appel ; aucune attente VBL implicite.

**Exemple d’appel :**
```amos
_OK=Aga Palette Cycle(1,15,1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 094. Aga Palette Bank Init {#cmd-094}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Palette Bank Init(Start(_B),_N)
```

**Rôle et comportement —** Variante bas niveau AGAPAL : adresse Start d'une banque DATA déjà réservée et taille exacte 16+776×N (N=1–256). Retour 1/0 ; vérifier la présence avant Start.

**Paramètres :**
- `Start(_B)` — adresse de banque DATA existante (`Start`), à ne pas demander à une banque absente.
- `_N` — ID ou nombre selon l’opération (voir règles de la section).

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Palette Bank Init(Start(10),2)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 095. Aga Palette Bank Capture {#cmd-095}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Palette Bank Capture(Start(_B),_INDEX)
```

**Rôle et comportement —** Variante bas niveau à pointeur : capture la ColorMap dans un slot AGAPAL à index zéro-based d'une banque réservée. Retour 1/0.

**Paramètres :**
- `Start(_B)` — adresse de banque DATA existante (`Start`), à ne pas demander à une banque absente.
- `_INDEX` — indice d’emplacement commençant à 0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Palette Bank Capture(Start(10),0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 096. Aga Palette Bank Apply {#cmd-096}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Palette Bank Apply(Start(_B),_INDEX)
```

**Rôle et comportement —** Variante bas niveau à pointeur : applique un slot AGAPAL non vide à la palette privée. Aucune écriture de pixels ; retour 1/0.

**Paramètres :**
- `Start(_B)` — adresse de banque DATA existante (`Start`), à ne pas demander à une banque absente.
- `_INDEX` — indice d’emplacement commençant à 0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Palette Bank Apply(Start(10),0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 097. Aga Fade To Bank {#cmd-097}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Fade To Bank(Start(_B),_INDEX,_VBL)
```

**Rôle et comportement —** Fondu bloquant vers un slot AGAPAL référencé par Start(_B), de 1 à 255 VBL, avec palette finale exacte. Retour 1/0.

**Paramètres :**
- `Start(_B)` — adresse de banque DATA existante (`Start`), à ne pas demander à une banque absente.
- `_INDEX` — indice d’emplacement commençant à 0.
- `_VBL` — durée bloquante de 1 à 255 VBL.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Fade To Bank(Start(10),0,32)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

## 4. Dessin 2D et Blitter {#ch-04}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Blit Copy/Fill/Clear | X/Y et W/H en pixels, W/H positifs ; rectangles source/destination dans la page. Ne pas supposer de clipping implicite. |
| Plot | X=0..W-1, Y=0..H-1 ; aucun clipping hors écran. |
| Draw/Box | Coordonnées signées 16 bits -32768..32767, coins inclusifs ; clipping des contours originaux. |
| Circle | CX/CY signés 16 bits, rayon 0..32767 ; 0 peint un pixel ; contour seul, avec clipping. |
| Couleurs / page | Pen 0..2^Depth-1 ; Clear écrit l'index 0, pas nécessairement noir. Page Safe requise ; pas de Swap implicite. |

**Conseils d'utilisation —** W/H pour Blit, deux coins inclusifs pour Box. Vérifier le retour avant présentation ; 0 peut signifier refus ou aucun pixel peint selon la fonction.

**Sources des limites :** [README.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md) · [FUTURE_LIMITS_OS_COMPATIBILITY.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/FUTURE_LIMITS_OS_COMPATIBILITY.md)

**Fiches de commandes (9)**

### 022. Aga Blit Copy {#cmd-022}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Blit Copy(sourceX,sourceY,destX,destY,largeur,hauteur)
```

**Rôle et comportement —** Copie une zone rectangulaire à l'intérieur d'un même back buffer. Largeur et hauteur sont des dimensions, pas les coins de fin. Test Safe non bloquant avant DMA ; retour 1/0.

**Paramètres :**
- `sourceX` — coordonnée en pixels (rôle source/destination selon son nom).
- `sourceY` — coordonnée en pixels (rôle source/destination selon son nom).
- `destX` — coordonnée en pixels (rôle source/destination selon son nom).
- `destY` — coordonnée en pixels (rôle source/destination selon son nom).
- `largeur` — largeur de l’écran en pixels.
- `hauteur` — hauteur de l’écran en pixels.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Les deux rectangles appartiennent au même back buffer ; largeur et hauteur, pas coins finaux.

**Exemple d’appel :**
```amos
_OK=Aga Blit Copy(16,24,152,24,104,68)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 023. Aga Blit Fill {#cmd-023}

**DPF : PF sélectionné ; PF2 non modifiable après publication.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Blit Fill(x,y,largeur,hauteur,indexCouleur)
```

**Rôle et comportement —** Remplit un rectangle de la page arrière avec un index de couleur. Test Safe non bloquant avant DMA ; retour 1/0, sans dessin si le buffer n'est pas prêt.

**Paramètres :**
- `x` — paramètre entier ou adresse selon la description ci-dessous.
- `y` — paramètre entier ou adresse selon la description ci-dessous.
- `largeur` — largeur de l’écran en pixels.
- `hauteur` — hauteur de l’écran en pixels.
- `indexCouleur` — paramètre entier ou adresse selon la description ci-dessous.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** La dernière valeur est un index de couleur, non une couleur RGB24.

**Exemple d’appel :**
```amos
_OK=Aga Blit Fill(16,24,104,68,63)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 024. Aga Blit Clear {#cmd-024}

**DPF : pen local 0, transparent sur PF2 ; PF2 non modifiable après publication.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Blit Clear(x,y,largeur,hauteur)
```

**Rôle et comportement —** Remplit une zone rectangulaire du back buffer avec l'index 0 (qui n'est pas forcément noir). Test Safe, retour 1/0.

**Paramètres :**
- `x` — paramètre entier ou adresse selon la description ci-dessous.
- `y` — paramètre entier ou adresse selon la description ci-dessous.
- `largeur` — largeur de l’écran en pixels.
- `hauteur` — hauteur de l’écran en pixels.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** La mise à zéro concerne l’index de palette 0, pas forcément le noir.

**Exemple d’appel :**
```amos
_OK=Aga Blit Clear(32,40,72,36)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 041. Aga Plot {#cmd-041}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Plot(X,Y,Pen)
```

**Rôle et comportement —** Pose un pixel dans le back buffer aux coordonnées X/Y, avec index couleur valide pour la profondeur active. Retour 1/0.

**Paramètres :**
- `X` — coordonnée X du pixel.
- `Y` — coordonnée Y du pixel.
- `Pen` — index de couleur de la palette courante.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Plot(24,40,1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 042. Aga Draw {#cmd-042}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Draw(X1,Y1,X2,Y2,Pen)
```

**Rôle et comportement —** Trace une ligne d'un pixel entre deux points (extrémités incluses), avec gestion des parties hors écran selon le contrat de clipping. Retour 1/0.

**Paramètres :**
- `X1` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y1` — coordonnée en pixels (rôle source/destination selon son nom).
- `X2` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y2` — coordonnée en pixels (rôle source/destination selon son nom).
- `Pen` — index de couleur de la palette courante.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Draw(10,20,80,100,2)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 043. Aga Box {#cmd-043}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Box(X1,Y1,X2,Y2,Pen)
```

**Rôle et comportement —** Trace le contour d'un rectangle à partir de deux coins inclusifs. Les quatre coordonnées ne sont pas des dimensions ; retour 1/0.

**Paramètres :**
- `X1` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y1` — coordonnée en pixels (rôle source/destination selon son nom).
- `X2` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y2` — coordonnée en pixels (rôle source/destination selon son nom).
- `Pen` — index de couleur de la palette courante.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Coordonnées des deux coins inclusifs ; ne pas confondre avec les dimensions du Blitter.

**Exemple d’appel :**
```amos
_OK=Aga Box(10,20,90,90,3)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 044. Aga Circle {#cmd-044}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Circle(CX,CY,Radius,Pen)
```

**Rôle et comportement —** Trace un cercle de contour centré sur CX/CY, rayon entier de 0 à 32767 et index de couleur. Rayon zéro : un pixel ; retour 1/0.

**Paramètres :**
- `CX` — abscisse du centre.
- `CY` — ordonnée du centre.
- `Radius` — rayon entier positif (0..32767).
- `Pen` — index de couleur de la palette courante.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Circle(80,80,24,4)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 120. Aga Blit Line {#cmd-120}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Blit Line(X1,Y1,X2,Y2,Pen)
```

**Rôle et comportement —** Segment d'un pixel, extrémités incluses, clipping réel, page Safe/PF sélectionné. Aucun Swap/VBL implicite. Retour 0 si invisible, invalide ou non Safe.

**Paramètres :**
- `X1,Y1,X2,Y2` — coordonnées des extrémités en pixels.
- `Pen` — index couleur 0..2^profondeur logique−1.

**Retour / effet —** 1 / 0.

**Exemple d’appel :**
```amos
_OK=Aga Blit Line(10,10,80,40,1)
```
*Fragment isolé : vérifier le retour et les prérequis.*
[Line / Quad](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/P3A_QUAD_HYBRID_ALPHA31.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md).

### 121. Aga Blit Quad {#cmd-121}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Blit Quad(X1,Y1,X2,Y2,X3,Y3,X4,Y4,Pen)
```

**Rôle et comportement —** Face convexe opaque, sommets en ordre du contour ; pas de polygone croisé, concave ou dégénéré. Clipping, couverture demi-ouverte (haut inclus, bas exclu ; ceil gauche inclus, ceil droite exclu). Pen local, aucun Swap/VBL implicite. 0 si invisible/invalide/non Safe. DPF2G optimise les écritures intérieures de spans larges sur 4 plans physiques, couverture inchangée.

**Paramètres :**
- `X1,Y1,...,X4,Y4` — quatre couples de coordonnées en pixels, ordre du contour.
- `Pen` — index couleur 0..2^profondeur logique−1.

**Retour / effet —** 1 / 0.

**Exemple d’appel :**
```amos
_OK=Aga Blit Quad(30,12,160,40,145,142,38,112,12)
```
*Fragment isolé : vérifier le retour et les prérequis.*
[Line / Quad](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/P3A_QUAD_HYBRID_ALPHA31.md) · [AP20 alpha.35](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/QUAD_COMPILER_AP20_ALPHA35.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md).


## 5. Copper et effets raster {#ch-05}

### Capacités et limites

Deux API raster distinctes coexistent : **RGB4 (Aga Copper Move)** historique et **RGB24 (Aga Copper RGB)**, nouvelle fonction expérimentale intégrée depuis alpha.23 et qualifiée dans le parcours alpha.25. Le RGB24 ne transforme pas l'écran indexé en framebuffer true colour : il change une entrée de palette AGA pendant le balayage.

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Liste | Une liste privée, 1 024 entrées : 1 022 utiles + CEND + une réserve. Pas de réallocation automatique. |
| WAIT | V=0..DHeight-1 du ViewPort effectif, H=0..222 ; positions strictement croissantes. |
| RGB4 | `Aga Copper Move(registre,rgb4)` : offsets pairs $180..$1BE, COLOR00..31, $000..$FFF. Une paire WAIT/MOVE = 2 entrées ; plafond arithmétique 511 paires, non promesse de débit. |
| RGB24 | `Aga Copper RGB(index,rgb24)` : index 0..255, $000000..$FFFFFF. Une transition par WAIT, H=0, cinq MOVE contigus avec restauration BPLCON3 : 6 entrées, plafond arithmétique 170 transitions isolées. |
| Position RGB24 | Lignes relatives au ViewPort, strictement croissantes ; ligne physique = V + origine, ≤511, un seul franchissement 255/256. Contexte progressif compatible exigé. |
| Pens réservés | Contexte BPLCON4=$0011 : indices 17..19, 21..23, 25..27, 29..31 interdits en RGB24 même sans sprite visible. Pointeur inclus. Ne pas modifier BPLCON3/4 soi-même. |
| Coexistence | G6 autorise Copper + sprites simples + Bobs + Swap dans le profil contrôlé ; sprites attachés hors contrat simultané. Préparer priorité/palette, construire/activer Copper avant Show. Off des sprites avant Copper Off. |
| Restrictions | Ne pas mélanger RGB4 et RGB24 dans une liste, pas de MOVE arbitraire DMA/FMODE ni multiplexage, pas de mode exclusif. Les gardes peuvent refuser un autre contexte OS ou une fusion différente. |

### Utilisation et sécurité

- Préparer la page Safe, régler les couleurs Sprite et éventuellement `Aga Sprite Playfield` avant DB/Show. Construire Clear → Wait → RGB (ou Move, liste séparée) → End → On. Tester chaque retour à 1. Un RGB réussi signifie seulement que le groupe a été ajouté ; On doit également réussir.
- En RGB24, appeler RGB exactement une fois immédiatement après chaque Wait(V,0). Le moteur sélectionne automatiquement la banque couleur AGA et écrit les nibbles hauts/bas ; il restaure BPLCON3, mais la couleur raster reste modifiée jusqu'à un autre changement. Pour retrouver la couleur initiale plus bas, ajouter une transition avec sa valeur.
- La coexistence suppose une liste possédée et vérifiée ; le contrôle est effectué après fusion Intuition, pas une preuve de sûreté DMA absolue. Un changement de contexte/listes peut révoquer le témoin. Ne pas modifier les listes ou registres depuis un autre code. En cas de refus arrêter la séquence, retirer les sprites, désactiver Copper et fermer proprement.
- `Aga Copper Off` avec des sprites actifs sous le profil de coexistence renvoie 0 ; ce refus est attendu. Retirer les sprites d'abord, puis Copper Off, puis fermer l'écran. Ne jamais présenter une frame échouée.

**Qualification —** Alpha.25 B/C et visuel PASS pour six transitions RGB24 en 320×256, sept en 352×288 (ligne locale 256 supplémentaire), toutes sur l'index 0, deux sprites simples, un Bob et trois Swaps par écran. Alpha.26 B/C et visuel PASS sur les mêmes géométries avec **64 Bobs persistants** et Chip/Fast stables aux points de mesure. Les index 32/255 et les gardes ont aussi des preuves CPU ciblées ; les 170 transitions théoriques, toutes les ROM/modes et le matériel physique ne sont pas qualifiés. Le WAIT de franchissement observé dans les listes fusionnées est $FFD9FFFE ; l'extension le vérifie sans insertion manuelle. [G6 B/C alpha.25](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) · [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md).

**Sources des limites :** [Contrat G6 RGB24 / G6 RGB24 contract](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/tests/proto/g6_rgb24/README.md) · [G6 B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) · [G2–G6](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/GENERALISATION_API_0_15.md).

**Fiches de commandes (7)**

### 025. Aga Copper Clear {#cmd-025}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Copper Clear
```

**Rôle et comportement —** Crée une liste Copper privée vide terminée, 1 024 entrées dont 1 022 utiles. Avant Wait/Move/RGB, aucune réallocation automatique. Retour 1/0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Copper Clear
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 026. Aga Copper Wait {#cmd-026}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Copper Wait(v,h)
```

**Rôle et comportement —** Insère un WAIT à V relatif au ViewPort (0..DHeight-1), H 0..222, ordre strictement croissant. Pour RGB24, H=0 et une seule transition par WAIT, ligne physique ≤511. Retour 1/0.

**Paramètres :**
- `v` — ligne verticale relative au ViewPort, 0..DHeight-1.
- `h` — position horizontale 0..222.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Copper Wait(20,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 119. Aga Copper RGB {#cmd-119}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Copper RGB(index,rgb24)
```

**Rôle et comportement —** Ajoute un changement de palette AGA RGB24 après un WAIT valide dans une liste en construction. Le groupe de cinq MOVE sélectionne la banque, écrit les composantes hautes/basses et restaure BPLCON3. La liste est ensuite finalisée avec End et contrôlée à On.

**Paramètres :**
- `index` — index de palette 0..255 ; exclusions 17..19, 21..23, 25..27, 29..31 pour le contexte BPLCON4=$0011.
- `rgb24` — entier $000000..$FFFFFF, format $RRGGBB (8 bits par composante).

**Retour / effet —** 1 si le groupe est ajouté, 0 sur refus. Un succès ne garantit pas la fusion ni le rendu. On doit renvoyer 1. Pas de modification directe de ColorMap par cet appel.

**Point de vigilance —** Après Wait(V,0), une transition RGB par WAIT, sans mélange RGB4. Respecter capacité, lignes physiques ≤511 et contexte progressif. Les listes étrangères, couleurs Sprite réservées et états incompatibles sont refusés. Voir les limites de coexistence ci-dessus.

**Exemple d’appel (fragment) :**
```amos
_RC=Aga Copper RGB(0,$E72539)
```
Valeur utilisée dans la campagne G6 alpha.25. À appeler après Clear et Wait(V,0) réussis. Vérifier _RC=1 avant End et On. [G6 B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) · [Contrat G6 RGB24 / G6 RGB24 contract](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/tests/proto/g6_rgb24/README.md).

### 027. Aga Copper Move {#cmd-027}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Copper Move(registre,rgb4)
```

**Rôle et comportement —** Insère une écriture RGB4 de registre couleur : offset pair $180..$1BE pour COLOR00–COLOR31 et valeur 12 bits $000..$FFF. Ce n'est pas un index palette ; retour 1/0.

**Paramètres :**
- `registre` — registre couleur pair de `$180` à `$1BE`.
- `rgb4` — valeur RVB4 sur 12 bits, et non index palette.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** `$180` désigne COLOR00 ; `$F00` = rouge RGB4. Pour une valeur RGB24 et un index palette, employer Aga Copper RGB dans une autre liste.

**Exemple d’appel :**
```amos
_OK=Aga Copper Move($180,$F00)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 028. Aga Copper End {#cmd-028}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Copper End
```

**Rôle et comportement —** Finalise une liste Copper non vide. Un second End ou un ajout après End est refusé ; retour 1/0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Copper End
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 029. Aga Copper On {#cmd-029}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Copper On
```

**Rôle et comportement —** Installe la liste finalisée via Intuition et vérifie le contexte/fusion RGB24 ; un écart provoque un refus et retrait. Tester 1 avant de créer ou déplacer les sprites. Retour 1/0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Copper On
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 030. Aga Copper Off {#cmd-030}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Copper Off
```

**Rôle et comportement —** Retire la liste et restaure l'affichage en libérant les ressources propres. Si des sprites sont actifs sous coexistence G6, retour 0 attendu : retirer les sprites puis recommencer. Retour 1/0 ; Off répété accepté hors blocage.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Copper Off
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

## 6. Clavier, souris, zones et collisions géométriques {#ch-06}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Clavier | FIFO RAWKEY 16 entrées, partagé avec IDCMP ; RAWKEY non ASCII, rétention non illimitée. |
| Souris | X/Y dans 0..W-1 / 0..H-1, -1 hors écran/indisponible. Masque 0..7 : 1 gauche, 2 droite, 4 milieu. |
| Événements | Pressed/Released stockent des bits indépendants jusqu'à lecture ; transitions répétées fusionnées, non comptées. |
| Curseur | 0 masqué, 1 normal, fenêtre privée seulement ; ne libère pas les canaux Sprite réservés. |
| Tests géométriques | Origine et dimensions, bords droite/bas exclus ; aire positive pour Overlap. Origines signées, débordements 32 bits refusés pour Rect Overlap. Pas de table persistante de zones. |

**Conseils d'utilisation —** Distinguer état maintenu (Buttons) et événements consommés (Pressed/Released). Les zones sont des tests à effectuer par le programme, pas des objets réservés.

**Sources des limites :** [README.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md) · [FUTURE_LIMITS_OS_COMPATIBILITY.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/FUTURE_LIMITS_OS_COMPATIBILITY.md)

**Fiches de commandes (10)**

### 019. Aga Key {#cmd-019}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_K=Aga Key
```

**Rôle et comportement —** Lecture clavier non bloquante depuis une FIFO RAWKEY de 16 éléments partagée avec le dispatcher d'événements souris. Le code n'est pas de l'ASCII.

**Retour / effet —** code clavier RAWKEY disponible / sentinelle selon état.

**Exemple d’appel :**
```amos
_K=Aga Key
```

### 020. Aga Wait Key {#cmd-020}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_K=Aga Wait Key
```

**Rôle et comportement —** Attend un événement clavier de la fenêtre Intuition AGA et rend le code RAWKEY ; ce n'est pas une valeur ASCII.

**Retour / effet —** code clavier RAWKEY, non ASCII garanti.

**Exemple d’appel :**
```amos
_K=Aga Wait Key
```

### 031. Aga Mouse X {#cmd-031}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_MX=Aga Mouse X
```

**Rôle et comportement —** Lit la position horizontale du pointeur en pixels logiques d'écran ; retourne -1 si hors écran ou écran fermé.

**Retour / effet —** position en pixels ; −1 si non disponible.

**Exemple d’appel :**
```amos
_MX=Aga Mouse X
```

### 032. Aga Mouse Y {#cmd-032}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_MY=Aga Mouse Y
```

**Rôle et comportement —** Lit la position verticale du pointeur en pixels logiques d'écran ; retourne -1 si hors écran ou écran fermé.

**Retour / effet —** position en pixels ; −1 si non disponible.

**Exemple d’appel :**
```amos
_MY=Aga Mouse Y
```

### 033. Aga Mouse Buttons {#cmd-033}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_B=Aga Mouse Buttons
```

**Rôle et comportement —** Renvoie l'état instantané des boutons : bit 1 gauche, bit 2 droit, bit 4 central (0–7 cumulable) ; -1 si dispositif/fenêtre indisponible.

**Retour / effet —** masque 0..7 ; −1 en cas d’indisponibilité.

**Exemple d’appel :**
```amos
_B=Aga Mouse Buttons
```

### 034. Aga Mouse Pressed {#cmd-034}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_P=Aga Mouse Pressed
```

**Rôle et comportement —** Retourne les fronts d'appui accumulés depuis le dernier relevé, masque 1/2/4. À distinguer de l'état maintenu Buttons.

**Retour / effet —** masque de fronts 0..7.

**Exemple d’appel :**
```amos
_P=Aga Mouse Pressed
```

### 035. Aga Mouse Released {#cmd-035}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_R=Aga Mouse Released
```

**Rôle et comportement —** Retourne les fronts de relâchement accumulés depuis le dernier relevé, masque 1/2/4, indépendamment de Pressed.

**Retour / effet —** masque de fronts 0..7.

**Exemple d’appel :**
```amos
_R=Aga Mouse Released
```

### 036. Aga Hotspot Hit {#cmd-036}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_HIT=Aga Hotspot Hit(_PX,_PY,_X,_Y,_W,_H)
```

**Rôle et comportement —** Teste l'appartenance d'un point au rectangle défini par origine X/Y et dimensions W/H. Retour entier 1 dedans, 0 dehors.

**Paramètres :**
- `_PX` — abscisse du point testé.
- `_PY` — ordonnée du point testé.
- `_X` — origine X de la zone.
- `_Y` — origine Y de la zone.
- `_W` — largeur de la zone, en pixels.
- `_H` — hauteur de la zone, en pixels.

**Retour / effet —** 1 = point dans le rectangle, 0 = hors rectangle.

**Exemple d’appel :**
```amos
_HIT=Aga Hotspot Hit(20,30,10,10,64,40)
```

### 037. Aga Rect Overlap {#cmd-037}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_C=Aga Rect Overlap(_AX,_AY,_AW,_AH,_BX,_BY,_BW,_BH)
```

**Rôle et comportement —** Teste le recouvrement de surfaces de deux rectangles (origine et dimensions de chacun). Retour 1 en cas de surface commune, 0 sinon.

**Paramètres :**
- `_AX` — origine X du rectangle A.
- `_AY` — origine Y du rectangle A.
- `_AW` — largeur du rectangle A.
- `_AH` — hauteur du rectangle A.
- `_BX` — origine X du rectangle B.
- `_BY` — origine Y du rectangle B.
- `_BW` — largeur du rectangle B.
- `_BH` — hauteur du rectangle B.

**Retour / effet —** 1 = intersections, 0 = aucune.

**Exemple d’appel :**
```amos
_C=Aga Rect Overlap(0,0,32,32,16,16,32,32)
```

### 045. Aga Mouse Cursor {#cmd-045}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Mouse Cursor(Visible)
```

**Rôle et comportement —** Affiche (1) ou masque (0) uniquement le curseur Intuition de la fenêtre AGA privée. Ne réserve pas un canal Sprite matériel ; retour 1/0.

**Paramètres :**
- `Visible` — 0 = masquer ; 1 = afficher.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Mouse Cursor(0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

## 7. Texte et polices {#ch-07}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Texte | 1..128 caractères par appel ; une ligne JAM1, fond transparent, Y = ligne de base. |
| Police disque | Nom .font 1..127 caractères, hauteur demandée 1..255 ; nom vide et 0 = défaut. Toutes les tailles ne sont pas garanties. |
| BankFont | DATA vivante 5..65535 au format AMCAF BankFont ; forme adresse+longueur possible, copie privée Chip, capacité liée au format et à la mémoire. |
| Rendu | Une police sélectionnée à la fois ; pen 0..2^Depth-1, page Safe. Pas d'éditeur de police ni de texte multiligne automatique. |

**Conseils d'utilisation —** Contrôler la sélection et fractionner les longues chaînes. Le format BankFont peut être lu sans installer toute l'extension AMCAF. Après sélection réussie, la copie privée en Chip est indépendante de la banque source ; l'effacement de cette banque est permis. Une police disque est libérée au remplacement/reset/Screen Close. Fermer explicitement l'écran avant End, notamment si BankFont/police disque ou curseur privé sont actifs.

**Sources des limites :** [M11_TEXT_R26.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M11_TEXT_R26.md) · [README.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md)

**Fiches de commandes (4)**

### 038. Aga Text {#cmd-038}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Text(_X,_BASELINE_Y,_PEN,_TEXT$)
```

**Rôle et comportement —** Dessine une ligne de texte JAM1 transparente dans le back buffer : X, Y de ligne de base, index de couleur, chaîne AMOS. Retour 1/0.

**Paramètres :**
- `_X` — position horizontale en pixels.
- `_BASELINE_Y` — ordonnée de ligne de base du texte.
- `_PEN` — index de palette du texte.
- `_TEXT$` — texte AMOS à tracer.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Text(16,32,1,"AGA TEXT")
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 039. Aga Font Select {#cmd-039}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Font Select(_FONT$,_YSIZE)
```

**Rôle et comportement —** Charge une police AmigaOS .font par diskfont.library et sélectionne sa taille verticale (1 à 255). Retour 1/0.

**Paramètres :**
- `_FONT$` — nom de la police AmigaOS `.font`.
- `_YSIZE` — hauteur de police demandée, 1 à 255.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Font Select("topaz.font",8)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 040. Aga Bank Font Select {#cmd-040}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bank Font Select(Bank)
```

**Rôle et comportement —** Sélectionne une BankFont AMCAF à partir d'un numéro de banque DATA vivant ; adresse et longueur sont résolues automatiquement. Retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Utilise une BankFont au format AMCAF ; la présence de l’extension AMCAF n’est pas imposée par cet appel.

**Exemple d’appel :**
```amos
_OK=Aga Bank Font Select(10)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 100. Aga Font Bank Select {#cmd-100}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Font Bank Select(_START,_LENGTH)
```

**Rôle et comportement —** Variante bas niveau de sélection de BankFont AMCAF par adresse et longueur de banque déjà réservée (Start/Length). Retour 1/0 ; ne requiert pas automatiquement une seconde extension AMCAF.

**Paramètres :**
- `_START` — pointeur de banque AMOS vivante.
- `_LENGTH` — taille de banque en octets.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Appeler `Length(_B)` sur la banque attendue avant `Start(_B)` pour éviter Bank not reserved.

**Exemple d’appel :**
```amos
_OK=Aga Font Bank Select(Start(10),Length(10))
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

## 8. Fast Icons, caches FICON/FICHIP et AGPC {#ch-08}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Format | 16×16 px, 8 plans de stockage FICON8/FICHIP8 et AGPC. Destination indexée 1..8 plans pour les trois chemins de dessin, si indices représentables. AGPC conserve son masque indépendant et son format v1/v2. |
| Banques / slots | DATA 5..65535, 1..4096 slots par banque ; IconID 1..Count, jamais 0. Cache : slot correspondant. |
| Taille | FICON8 = 12+288×N ; FICHIP8 = 12+289×N octets, dont validité par slot. ABK : +20 octets, hors frais AMOS. |
| Position en banque | Bank Put : 256 octets chunky à ByteOffset >=0 depuis Start(PixelBank), dans une banque source distincte ; ByteOffset+256 <= Length(source). |
| Position / masque | Dessin au pixel, clipping ; capture 16×16 entièrement dans la page Safe. Mode 0 opaque, 1 transparent (pen 0 FICON/FICHIP, masque indépendant AGPC). |
| AGPC v1/v2 | Un cache par banque, payload 360 octets, ABK 380 octets. Nom AGPCACHE ; ModeID v2 compatible ; DB et page Safe. Aucun plafond arbitraire 4096 dans le noyau alpha.28. |
| Mémoire | FICON source Fast/Chip ; FICHIP/AGPC DMA réellement Chip. Re-stage explicite après Put/Capture pour FICHIP. Pour AGPC, Load ne garantit pas la résidence Chip : préparer une banque Chip Data effective. |

**Conseils d'utilisation —** Créer/remplir FICON ; pour Blitter, créer le cache, Stage chaque slot utile puis F Blit. Count ne représente pas des objets persistants.

**Préparer un cache AGPC pour le Blitter —** Charger l'ABK dans une banque temporaire libre ; réserver une banque Chip Data définitive de 360 octets, copier exactement le payload et le nom de banque (8 octets), sans recopier l'en-tête système AMOS ni ses flags. Contrôler longueur, nom et résidence Chip ; les flags AMOS 3 sont un contrôle complémentaire, la vérification native TypeOfMem fait foi. Libérer la temporaire. Cette méthode a réussi pour trois caches dans V2. Une banque chargée en Fast sera refusée, même si le fichier ABK demande Chip. [Protocole](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/tests/current/README.md).

**Qualification —** G2 et minimum 1 slot intégrés ; FICON/FICHIP 1..8 plans ont des preuves CPU et B/C alpha.20. AGPC alpha.28 : 856 cas CPU PASS et V2 B/C fonctionnel PASS, 76 captures exactes par mode d'exécution sur les deux pages, destinations 1..8 plans en LowRes/HiRes PAL. Pas de garantie exhaustive de tous les modes ni de mesure FPS. [Rapport alpha.28](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

**Sources des limites :** [M18_FAST_ICON_CACHE.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M18_FAST_ICON_CACHE.md) · [m18_ficon_bank_create_emit.py](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/tools/m18_ficon_bank_create_emit.py) · [GENERALISATION_API_0_15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/GENERALISATION_API_0_15.md)

**Fiches de commandes (8)**

### 048. Aga F Icon {#cmd-048}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga F Icon(Bank,IconID,X,Y,Mode)
```

**Rôle et comportement —** Dessine au CPU une icône FICON8 16×16 à huit plans de stockage vers un écran indexé de 1 à 8 plans. Refuse avant dessin les indices couleur non représentables ; mode 0 opaque, 1 transparence pen 0. Retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `IconID` — identifiant d’icône, à partir de 1.
- `X` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y` — coordonnée en pixels (rôle source/destination selon son nom).
- `Mode` — mode entier spécifique à la commande.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga F Icon(11,1,32,32,1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 049. Aga F Blit {#cmd-049}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga F Blit(CacheBank,IconID,X,Y,Mode)
```

**Rôle et comportement —** Dessine par Blitter une icône FICHIP8 16×16 préparée en Chip RAM vers un écran indexé 1 à 8 plans si indices représentables. Mode 0 opaque, 1 transparent pen 0 ; retour 1/0.

**Paramètres :**
- `CacheBank` — numéro de banque AMOS selon le format attendu.
- `IconID` — identifiant d’icône, à partir de 1.
- `X` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y` — coordonnée en pixels (rôle source/destination selon son nom).
- `Mode` — mode entier spécifique à la commande.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga F Blit(12,1,32,32,1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 050. Aga F Icon Bank Create {#cmd-050}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga F Icon Bank Create(Bank,Count)
```

**Rôle et comportement —** Crée une banque DATA FICON8 16×16×8 de 1 à 4096 slots vides. Banque libre 5..65535 ; priorité Fast RAM ; retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `Count` — nombre d'emplacements, 1..4096.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga F Icon Bank Create(11,16)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 051. Aga F Icon Bank Put {#cmd-051}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga F Icon Bank Put(DestBank,IconID,PixelBank,ByteOffset)
```

**Rôle et comportement —** Convertit 256 indices chunky 8 bits d'une banque DATA source à partir de ByteOffset dans un emplacement FICON8 existant. ID à partir de 1 ; retour 1/0.

**Paramètres :**
- `DestBank` — numéro de banque AMOS selon le format attendu.
- `IconID` — identifiant d’icône, à partir de 1.
- `PixelBank` — numéro de banque AMOS selon le format attendu.
- `ByteOffset` — paramètre offset en octets depuis Start(PixelBank), >=0 ; 256 octets doivent tenir dans la banque source.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga F Icon Bank Put(11,1,13,0)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 052. Aga F Chip Bank Create {#cmd-052}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga F Chip Bank Create(CacheBank,Count)
```

**Rôle et comportement —** Crée une banque cache FICHIP8 de 1 à 4096 icônes 16×16×8 en vraie Chip RAM. Retour 1/0.

**Paramètres :**
- `CacheBank` — numéro de banque AMOS selon le format attendu.
- `Count` — nombre d'emplacements, 1..4096.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga F Chip Bank Create(12,16)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 053. Aga F Chip Stage {#cmd-053}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga F Chip Stage(SourceBank,CacheBank,IconID)
```

**Rôle et comportement —** Copie/prépare l'icône FICON8 désignée dans le cache FICHIP8 du même ID, avec réservation Chip déjà faite. Retour 1/0.

**Paramètres :**
- `SourceBank` — numéro de banque AMOS selon le format attendu.
- `CacheBank` — numéro de banque AMOS selon le format attendu.
- `IconID` — identifiant d’icône, à partir de 1.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga F Chip Stage(11,12,1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 054. Aga F Icon Capture {#cmd-054}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga F Icon Capture(Bank,IconID,X,Y)
```

**Rôle et comportement —** Capture un rectangle 16×16 entièrement inclus dans le back buffer Safe à 1..8 plans dans un slot FICON8 existant ; plans hauts inutilisés mis à zéro. Retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `IconID` — ID de destination de l’icône existante, commençant à 1.
- `X` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y` — coordonnée en pixels (rôle source/destination selon son nom).

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga F Icon Capture(11,1,32,32)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 061. Aga Cache Blit {#cmd-061}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Cache Blit(CacheBank,X,Y,Mode)
```

**Rôle et comportement —** Dessine via Blitter un cache AGPC v1/v2 16×16×8 (360 octets) en vraie Chip RAM sur une destination indexée de 1 à 8 plans, avec DB et page arrière Safe. Le stockage reste à huit plans ; toute couleur source non représentable dans la profondeur de destination est refusée avant écriture, même si masquée (aucune troncature). Mode 0 opaque, mode 1 masque indépendant du pen 0. X/Y signés, clipping aux dimensions réelles, ModeID v2 contrôlé, WaitBlit. Retour 1 ou 0, aucun Swap implicite. Ne pas confondre avec FICON/FICHIP. [Contrat alpha.28](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md) · [Qualification B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

**Paramètres :**
- `CacheBank` — numéro d'une banque AGPC valide, physiquement en Chip RAM ; un cache par banque.
- `X` — position horizontale signée de destination, en pixels.
- `Y` — position verticale signée de destination, en pixels.
- `Mode` — 0 opaque ; 1 masque indépendant de l'index couleur.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Cache Blit(16,32,32,1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

## 9. CBlocks et restauration de décors {#ch-09}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Banque | DATA libre 5..65535, un bloc AGACBLK v1 par banque, réellement Chip. Recapture même taille/profondeur possible ; banque étrangère refusée. |
| Géométrie | Axes et coordonnées contrôlés jusqu'à 32767 ; rectangle entièrement dans écran, sans clipping. Le budget 1 Mio reste. |
| Alignement | Méthodes 0 CPU8 / 2 Blitter : X et W multiples de 8 à la capture ; 1 CPU16 : multiples de 16. Dessin : X aligné selon méthode et largeur compatible. |
| Taille | 40+Depth×2×ceil(W/16)×H octets, budget 1 Mio par banque. Padding DMA hors rectangle logique. |
| Restore | Opaque même pen 0 ; position de capture mémorisée. Pas d'historique de blocs, Erase libère la banque. |

**Conseils d'utilisation —** Capturer/restaurer sur la bonne page physique Safe, respecter méthode et alignement. Pas de Swap implicite.

**Qualification —** G5-P3 intégré ; axes 32767 testés en CPU, alignement, refus hors écran et budget 1 Mio conservés. Parcours CBlock B/C alpha.20, pas de validation exhaustive de toutes les tailles.

**Sources des limites :** [M18_CBLOCK_DESIGN.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M18_CBLOCK_DESIGN.md) · [G5_CBLOCK_GEOMETRY_2026-12-07.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G5_CBLOCK_GEOMETRY_2026-12-07.md)

**Fiches de commandes (3)**

### 055. Aga C Block Capture {#cmd-055}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga C Block Capture(Bank,X,Y,Width,Height,Method)
```

**Rôle et comportement —** Capture des données planaires non compressées dans une banque AGACBLK résidant physiquement en Chip RAM. Paramètre Method choisit CPU/Blitter suivant contrat ; retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `X` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y` — coordonnée en pixels (rôle source/destination selon son nom).
- `Width` — largeur positive en pixels.
- `Height` — hauteur positive en pixels.
- `Method` — méthode de transfert : 0 CPU8, 1 CPU16, 2 Blitter pour CBlock.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** La banque de destination AGACBLK doit se trouver en vraie Chip RAM.

**Exemple d’appel :**
```amos
_OK=Aga C Block Capture(14,32,32,16,16,2)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 056. Aga C Block Draw {#cmd-056}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga C Block Draw(Bank,X,Y,Method)
```

**Rôle et comportement —** Restaure à X/Y un CBlock AGACBLK opaque, y compris l'index zéro. Method 0 CPU8, 1 CPU16, 2 Blitter ; respecter l'alignement X 8/16 pixels ; retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `X` — coordonnée en pixels (rôle source/destination selon son nom).
- `Y` — coordonnée en pixels (rôle source/destination selon son nom).
- `Method` — méthode de transfert : 0 CPU8, 1 CPU16, 2 Blitter pour CBlock.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga C Block Draw(14,64,64,2)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 057. Aga C Block Restore {#cmd-057}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga C Block Restore(Bank,Method)
```

**Rôle et comportement —** Restaure le CBlock Chip à sa position de capture mémorisée. Method 0 CPU8, 1 CPU16, 2 Blitter ; la banque est libérée par Erase Bank ; retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `Method` — méthode de transfert : 0 CPU8, 1 CPU16, 2 Blitter pour CBlock.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga C Block Restore(14,2)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

## 10. Bobs logiciels AGA et dessin Batch {#ch-10}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Bobs persistants | 64 objets simultanés maximum, IDs 1..64 ; N=0 réservé à la limite globale. Plafond maintenu à 64 pour 0.15 ; chantier 128 Bobs annulé le 12/12/2026. |
| Banques préparées | 256 banques AGBO maximum dans le registre Chip. Refus de la 257e avant allocation ; correctif intégré depuis alpha.26, vérifié en CPU (255/256/257, libération/réinsertion). Plafond réel également dépendant de la mémoire. |
| AGBO v1 | DATA 5..65535, 0..4096 images par banque, IDs stables 1..4096. Pas de renumérotation après Del, ni écrasement par Ins. |
| Géométrie | Axes 1..32767 px, aire max 4 194 304 pixels par image, 1..8 plans ; profondeur source ≤ destination (Mixed Depth alpha.34) pour dessin AGBO. Capture à coins inclusifs dans la page Safe. |
| Positions / limites | Bob X/Y signés -32768..32767 ; X/Y/I=-32769 absent. Limit Bob N=0 global ou 1..64, X/Y signés, W/H positifs ; quatre zéros annulent. Intersection avec écran, bords exclus. |
| Budgets mémoire | Payload AGBO 32 octets..16 Mio (32+40×N+pixels+masques) ; stage 16 Mio ; sauvegarde B8 2 Mio par page. Disponibilité Chip peut limiter bien avant ces plafonds. |
| Pixels / masque | Stride AGBO par plan 2×ceil(W/16), 2..4096 octets/ligne ; stride physique destination pair ≤28670 (garde graphics/Blitter). Sans masque pen 0 opaque ; Bob Planes 0..255, défaut 255 ; 0 préserve tous les plans sans changer collision. |
| Modes | Priority 0..3 ; Flip 0..3 ; collision 0 rectangle/1 pixels, IDs distincts Bob–Bob ; Auto Update 0/1, régler sur CLEAN. |
| Batch indépendant | 1..65535 descripteurs BOB1 par appel, DATA 5..65535, payload exact 16+20×Count (max 1 310 716 octets). AGAPIC/FICON ; aucun slot persistant ni sauvegarde automatique du fond. |

**Conseils d'utilisation —** Sélectionner AGBO, capturer/éditer hors frame engagée, créer les Bobs, choisir manuel ou Auto Update. Bob Bank Free libère le cache propriétaire et désactive les Bobs concernés sans effacer AGBO. Ne pas présenter une frame DIRTY. Batch et Bob Blit ne remplacent ni Update ni les sauvegardes par page ; un échec Batch ne prouve pas un rollback intégral.

**Qualification —** G5-P1/P4b intégrés : axes 32767 et Count Batch 65535 sous contrainte MULU.W et longueur réelle (513/1024 rendus CPU, pas 65535 dessins réussis). Alpha.26 B/C et visuel PASS sur deux géométries, 64 Bobs + deux sprites simples + Copper RGB24 et six Swaps ; Chip/Fast stables aux points de mesure. Les limites 64 Bobs, 256 banques préparées, 4096 images, 16 Mio/banque, 4 194 304 pixels/image, 2 Mio/page restent inchangées. Refus du 65e Bob, 257e banque et cas ABA couverts en CPU ; pas d'essai natif à 256 banques. [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md) · [AGBO bank events](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_AMOS_BANK_EVENTS_2026-12-14.md).

### Changements de banque et Bobs déjà enregistrés

Un Bob persistant conserve l'identité de sa banque source : numéro logique, cachet de la charge utile et génération. Sélectionner une autre banque avec `Aga Bob Bank` ne réaffecte pas les Bobs déjà créés. Les notifications AMOS de changement de banque invalident les caches ; la longueur réelle est également contrôlée (par exemple Bank Shrink sans notification). Ne pas modifier par Poke une banque utilisée ni contourner les contrôles de génération.

Après un `Bank Swap` touchant des sources AGBO actives, **réenregistrer explicitement les Bobs concernés avant le prochain Draw/Update** (avant Swap également si Auto Update actif) :

- Pour suivre les numéros de banque, sélectionner les mêmes numéros, puis rappeler `Aga Bob` pour chaque objet concerné.
- Pour conserver les images physiques d'origine, sélectionner les nouveaux numéros correspondants et rappeler `Aga Bob` avec leurs IDs, positions et images.

Faire ces changements hors transaction de frame, sur un état CLEAN. Aucun rebinding automatique : une ancienne identité peut provoquer Draw/Update=0, état DIRTY et refus de Swap. Dans ce cas, arrêter la frame et fermer/réouvrir l'écran ; ne pas tenter de réparer après le refus en forçant Swap. Les mêmes règles de prudence valent pour Erase, remplacement/chargement de banque et réduction de taille. Le cachet protège l'identité ; la sécurité d'écritures directes ou de notifications tierces n'est pas garantie. Les deux politiques Bank Swap ont des preuves CPU alpha.26 et ont réussi dans le parcours fonctionnel B/C alpha.27. [Journaux de promotion](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/2278647bcd46f70c4f8060d161a903decedd8f82/docs/G015_ALPHA27_LAST_GOOD_PROMOTION_2026-12-14.md). [Bank Swap/rebinding](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_BANK_SWAP_REBIND_2026-12-14.md) · [AGBO bank events](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_AMOS_BANK_EVENTS_2026-12-14.md) · [G0–G6 alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/tests/current/README.md).

**Sources des limites :** [M19_P0A_ABK_FORMAT_2026-11-15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_P0A_ABK_FORMAT_2026-11-15.md) · [M19_P2C_BOB_PLANES_MODEL.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_P2C_BOB_PLANES_MODEL.md) · [G5_BOB_GEOMETRY_2026-12-07.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G5_BOB_GEOMETRY_2026-12-07.md) · [G5_BATCH_WORD_CAPACITY_2026-12-08.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G5_BATCH_WORD_CAPACITY_2026-12-08.md) · [GENERALISATION_API_0_15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/GENERALISATION_API_0_15.md)

**Mixed Depth mono-PF (depuis alpha.34) —** AGBO et AGAPIC : source ≤ destination, indices conservés ; plans supplémentaires sélectionnés mis à zéro sur pixels opaques, pixels transparents et plans non sélectionnés préservés. Source plus profonde refusée avant écriture. Voie profondeur égale Blitter, mixte CPU MC68020 ; aucun gain de cadence garanti. [Mixed Depth](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/MIXED_DEPTH_ALPHA34_BC_2026-12-22.md).

**Fiches de commandes (23)**

### 062. Aga Bob Bank {#cmd-062}

**DPF2G : route Bob ponctuel raccordée ; capture à profondeur logique et cache natif Chip pour Blit. Pas de Bobs persistants ; PF2 non modifiable après publication.**

**Forme AMOS :** Instruction (sans affectation)

```amos
Aga Bob Bank _BANK
```

**Rôle et comportement —** Sélectionne ou prépare la banque AGBO v1 désignée par son numéro (5 à 65535). La banque peut être vide ; pas de retour fonction.

**Paramètres :**
- `_BANK` — numéro de banque AGBO DATA.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Point de vigilance —** Une banque non vide peut nécessiter un staging Chip immédiat ; un refus conserve la sélection précédente. Ne pas dépasser 256 banques préparées. La sélection seule ne réaffecte pas les Bobs existants.

**Exemple d’appel :**
```amos
Aga Bob Bank 24
```
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 063. Aga Bob Bank Free {#cmd-063}

**Forme AMOS :** Instruction (sans affectation)

```amos
Aga Bob Bank Free _BANK
```

**Rôle et comportement —** Libère la mise en cache Chip liée à la banque AGBO et désactive les Bobs qui l'utilisent, sous condition de frame CLEAN. Ne détruit pas arbitrairement d'autres banques ; pas de retour.

**Paramètres :**
- `_BANK` — numéro de banque AGBO DATA.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Exemple d’appel :**
```amos
Aga Bob Bank Free 24
```

### 064. Get AGA Bob {#cmd-064}

**DPF2G : route Bob ponctuel raccordée ; capture à profondeur logique et cache natif Chip pour Blit. Pas de Bobs persistants ; PF2 non modifiable après publication.**

**Forme AMOS :** Instruction (sans affectation)

```amos
Get AGA Bob _I,_X1,_Y1,_X2,_Y2
```

**Rôle et comportement —** Capture dans la banque AGBO sélectionnée une image ID 1 à 4096 depuis les coins inclusifs du back buffer. Exemple : de (0,0) à (31,31) produit 32×32. Instruction sans retour.

**Paramètres :**
- `_I` — ID d’image AGBO destination, 1..4096.
- `_X1` — coin gauche inclusif du rectangle.
- `_Y1` — coin haut inclusif du rectangle.
- `_X2` — coin droit inclusif du rectangle.
- `_Y2` — coin bas inclusif du rectangle.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Point de vigilance —** `X1,Y1,X2,Y2` sont inclusifs ; (0,0)–(31,31) donne 32×32.

**Exemple d’appel :**
```amos
Get AGA Bob 1,0,0,31,31
```
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 065. Make AGA Bob Mask {#cmd-065}

**DPF2G : route Bob ponctuel raccordée ; capture à profondeur logique et cache natif Chip pour Blit. Pas de Bobs persistants ; PF2 non modifiable après publication.**

**Forme AMOS :** Instruction (sans affectation)

```amos
Make AGA Bob Mask _I,_C
```

**Rôle et comportement —** Construit ou remplace le masque de transparence d'une image AGBO existante : les pixels d'index C deviennent transparents. Instruction sans retour.

**Paramètres :**
- `_I` — ID d’image AGBO existante, 1..4096.
- `_C` — index de palette qui devient transparent.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Exemple d’appel :**
```amos
Make AGA Bob Mask 1,0
```

### 066. No AGA Bob Mask {#cmd-066}

**Forme AMOS :** Instruction (sans affectation)

```amos
No AGA Bob Mask _I
```

**Rôle et comportement —** Retire le masque de transparence d'une image AGBO, rendant tous les pixels opaques (y compris index 0). Instruction sans retour.

**Paramètres :**
- `_I` — ID d’image AGBO dont retirer le masque.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Point de vigilance —** Sans masque : les pixels index 0 sont opaques.

**Exemple d’appel :**
```amos
No AGA Bob Mask 1
```

### 067. Aga Bob Blit {#cmd-067}

**DPF2G : route Bob ponctuel raccordée ; capture à profondeur logique et cache natif Chip pour Blit. Pas de Bobs persistants ; PF2 non modifiable après publication.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bob Blit(_I,_X,_Y)
```

**Rôle et comportement —** Dessine immédiatement l'image AGBO I sélectionnée aux coordonnées signées X/Y dans le back buffer, sans créer un Bob persistant. Retour 1/0.

**Paramètres :**
- `_I` — ID d’image AGBO à afficher.
- `_X` — position de dessin X, signée.
- `_Y` — position de dessin Y, signée.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Bob Blit(1,32,32)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 068. Aga Bob {#cmd-068}

**Forme AMOS :** Instruction (sans affectation)

```amos
Aga Bob _N,_X,_Y,_I
```

**Rôle et comportement —** Déclare ou déplace un Bob persistant ID 1 à 64, avec image I d'une banque AGBO identifiée. Les coordonnées X/Y sont signées. Instruction sans retour.

**Paramètres :**
- `_N` — identifiant de Bob persistant, 1..64.
- `_X` — position du Bob X, signée.
- `_Y` — position du Bob Y, signée.
- `_I` — identifiant d’image AGBO, 1..4096.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Point de vigilance —** Réenregistrer après changement de numéro/identité de banque (notamment Bank Swap) avant Draw/Update. ID 1..64 ; pas de 65e Bob persistant.

**Exemple d’appel :**
```amos
Aga Bob 1,32,32,1
```
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 069. Aga Bob Off {#cmd-069}

**Forme AMOS :** Instruction (sans affectation)

```amos
Aga Bob Off _N
```

**Rôle et comportement —** Désactive le Bob persistant N (1 à 64), sans effacement immédiat, sans dessin ni Swap. Instruction sans retour.

**Paramètres :**
- `_N` — Bob persistant à désactiver, 1..64.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Exemple d’appel :**
```amos
Aga Bob Off 1
```

### 070. Aga Bob Draw {#cmd-070}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bob Draw
```

**Rôle et comportement —** Dessine les Bobs persistants actifs dans le back buffer Safe, dans l'ordre de priorité. N'effectue pas de présentation implicite ; retour 1/0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Une identité AGBO périmée provoque un refus de préflight avant dessin. Après échec et DIRTY, Swap est interdit jusqu'à une fermeture effective ; le rebinding doit précéder le premier Draw.

**Exemple d’appel :**
```amos
_OK=Aga Bob Draw
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 071. Aga Bob Clear {#cmd-071}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bob Clear
```

**Rôle et comportement —** Restaure le décor mémorisé de la page arrière physique Safe. Ne suppose pas que les deux pages partagent le même fond ; retour 1/0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Bob Clear
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 072. Aga Bob Update {#cmd-072}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bob Update
```

**Rôle et comportement —** Prévalide les images, rétablit les fonds nécessaires et dessine les Bobs actifs sur la page arrière physique. Retour 1/0 ; aucune présentation implicite.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Contrôle des sources avant préparation de la frame. Après une erreur DIRTY, ne pas présenter la page ni relancer Update pour masquer le défaut : fermer et réouvrir.

**Exemple d’appel :**
```amos
_OK=Aga Bob Update
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 073. Aga Bob Priority {#cmd-073}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bob Priority(Mode)
```

**Rôle et comportement —** Configure l'ordre : 0 ID ascendant, 1 Y puis ID ascendants, 2 ID descendant, 3 Y puis ID descendants. Retour 1/0.

**Paramètres :**
- `Mode` — 0 ID ascendant ; 1 Y/ID ascendants ; 2 ID descendant ; 3 Y/ID descendants.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Priorités : 0 ID croissant ; 1 Y puis ID croissants ; 2 ID décroissant ; 3 Y puis ID décroissants.

**Exemple d’appel :**
```amos
_OK=Aga Bob Priority(1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 074. Aga Limit Bob {#cmd-074}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Limit Bob(N,X,Y,W,H)
```

**Rôle et comportement —** Définit une limite globale (N=0) ou pour un Bob (N=1 à 64), avec origine signée et dimensions positives. Région demi-ouverte [X,X+W) × [Y,Y+H). Retour 1/0.

**Paramètres :**
- `N` — 0 limite globale ; 1..64 limite de Bob.
- `X` — origine X du rectangle limite.
- `Y` — origine Y du rectangle limite.
- `W` — largeur positive du rectangle limite.
- `H` — hauteur positive du rectangle limite.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Rectangle de limite : `[X,X+W) × [Y,Y+H)` ; N=0 global, N=1..64 individuel.

**Exemple d’appel :**
```amos
_OK=Aga Limit Bob(0,0,0,320,256)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 075. Aga Del Bob {#cmd-075}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Del Bob(Bank,First,Last)
```

**Rôle et comportement —** Supprime des images AGBO dont les identifiants vont de First à Last inclus. Les autres ID restent stables ; interdit les modifications pendant une frame engagée. Retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `First` — premier ID d’image à supprimer, inclus.
- `Last` — dernier ID d’image à supprimer, inclus.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Del Bob(24,2,4)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 076. Aga Ins Bob {#cmd-076}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Ins Bob(Bank,Image,W,H,Depth)
```

**Rôle et comportement —** Insère dans une banque AGBO un emplacement d'image transparent à identifiant libre, dimensions W/H et profondeur 1 à 8 plans. Retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.
- `Image` — ID libre de l’image à créer.
- `W` — largeur de l’image en pixels.
- `H` — hauteur de l’image en pixels.
- `Depth` — nombre de plans de l’image, 1 à 8.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Ins Bob(24,2,16,16,8)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 077. Aga Bob Col {#cmd-077}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_C=Aga Bob Col(_A,_B,_MODE)
```

**Rôle et comportement —** Teste deux Bobs persistants actifs distincts : mode 0 rectangles visibles, mode 1 masques de pixels visibles. Retour 1 collision, 0 absence, -1 refus/paramètre invalide.

**Paramètres :**
- `_A` — ID du premier Bob persistant actif, 1..64.
- `_B` — ID distinct du second Bob persistant actif, 1..64.
- `_MODE` — 0 rectangle visible ; 1 masques visibles.

**Retour / effet —** 1 = collision ; 0 = aucune ; −1 = refus.

**Point de vigilance —** Mode 0 = boîtes visibles ; 1 = masques visibles ; distinct des tests `Aga Rect Overlap`.

**Exemple d’appel :**
```amos
_C=Aga Bob Col(1,2,1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 078. Aga Bob Flip {#cmd-078}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bob Flip(_N,_MODE)
```

**Rôle et comportement —** Oriente le Bob N : 0 normal, 1 miroir horizontal, 2 miroir vertical, 3 deux axes. Garde le point X/Y ; retour 1/0.

**Paramètres :**
- `_N` — Bob persistant actif, 1..64.
- `_MODE` — 0 normal ; 1 horizontal ; 2 vertical ; 3 H+V.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Mode 0 normal, 1 horizontal, 2 vertical, 3 combiné ; attention au hotspot.

**Exemple d’appel :**
```amos
_OK=Aga Bob Flip(1,1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 079. Aga Bob Planes {#cmd-079}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bob Planes(_N,_MASK)
```

**Rôle et comportement —** Choisit les plans de destination écrits par le Bob N au moyen d'un masque de 8 bits (0 à 255). Le masque des plans est distinct du masque de transparence AGBO. Retour 1/0.

**Paramètres :**
- `_N` — Bob persistant actif, 1..64.
- `_MASK` — masque des 8 plans de destination, 0..255.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Les bits 0..7 sélectionnent les plans physiques ; 255 = tous les plans.

**Exemple d’appel :**
```amos
_OK=Aga Bob Planes(1,255)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 080. Aga Bob Auto Update {#cmd-080}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bob Auto Update(_MODE)
```

**Rôle et comportement —** Mode 1 : effectue la préparation/mise à jour Bob à chaque Aga Swap ; mode 0 : rétablit le mode manuel. Exige une page propre lors du changement ; retour 1/0.

**Paramètres :**
- `_MODE` — 0 : manuel (défaut) ; 1 : automatique avant Swap.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Le mode automatique prépare les Bobs juste avant `Aga Swap` ; ne pas déclencher un Update manuel supplémentaire à l’aveugle.

**Exemple d’appel :**
```amos
_OK=Aga Bob Auto Update(1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 081. Aga X Bob {#cmd-081}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_X=Aga X Bob(_N)
```

**Rôle et comportement —** Lit la position X signée d'un Bob persistant actif N. Retour -32769 si absent, désactivé ou inaccessible ; pas d'effet graphique.

**Paramètres :**
- `_N` — identifiant du Bob actif, 1..64.

**Retour / effet —** coordonnée X ; −32769 = Bob indisponible.

**Exemple d’appel :**
```amos
_X=Aga X Bob(1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 082. Aga Y Bob {#cmd-082}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_Y=Aga Y Bob(_N)
```

**Rôle et comportement —** Lit la position Y signée d'un Bob persistant actif N. Retour -32769 si absent, désactivé ou inaccessible ; pas d'effet graphique.

**Paramètres :**
- `_N` — identifiant du Bob actif, 1..64.

**Retour / effet —** coordonnée Y ; −32769 = Bob indisponible.

**Exemple d’appel :**
```amos
_Y=Aga Y Bob(1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 083. Aga I Bob {#cmd-083}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_I=Aga I Bob(_N)
```

**Rôle et comportement —** Lit le numéro d'image (1 à 4096) du Bob N actif. Retour -32769 en cas de Bob absent, OFF ou inaccessible ; pas d'effet graphique.

**Paramètres :**
- `_N` — identifiant du Bob actif, 1..64.

**Retour / effet —** ID d’image ; −32769 = Bob indisponible.

**Exemple d’appel :**
```amos
_I=Aga I Bob(1)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 060. Aga Bob Batch {#cmd-060}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Bob Batch(DescriptorBank,Count)
```

**Rôle et comportement —** Dessine 1..65535 descripteurs BOB1 dans l'ordre depuis une banque DATA, vers la page inactive Safe ; taille exacte 16+20×Count, backends AGAPIC/FICON. Indépendant des Bobs persistants ; retour 1/0.

**Paramètres :**
- `DescriptorBank` — banque DATA contenant des descripteurs BOB1.
- `Count` — nombre de descripteurs, 1..65535 ; longueur exacte de la banque requise.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga Bob Batch(15,4)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

## 11. Sprites matériels AGA {#ch-11}

**Statut expérimental :** 18 commandes, 19 signatures, absentes de 0.14.1. Aucune route Sprite en DPF. Les preuves historiques ne qualifient pas exhaustivement DPF2G.

Les sprites sont des objets matériels DMA, indépendants du décor et de ses pages de double buffering. Ils ne sont ni des Bobs AGBO, ni les sprites natifs AMOS OCS. Le mode pris en charge est **classique, coopératif avec Intuition**.

### Capacités et limites — configuration

- Amiga AGA, MC68020/68EC020 minimum ; écran privé indexé compatible, géométrie effective pour clipping et collisions. 320×256 PAL LowRes était le cas historique S3a.2 ; G4 dynamique est intégré. Les profils OS, modes et ressources disponibles restent contrôlés ; pas de généralisation à HAM/EHB, dual playfield ou RTG. Coexistence RGB24 qualifiée en PAL progressif 320×256 et 352×288, 256 couleurs.
- graphics.library V39 minimum ; V39/V40/V47 modélisées en Gate A, contexte WinUAE V40.24 pour la qualification native. Aucun plafond arbitraire de version ; la disponibilité dépend des gardes de contexte.
- Refuser ressources Sprite étrangères et contexte incompatible. Un Copper utilisateur n'est admissible que dans le profil G6 contrôlé, avec sprites simples (voir chapitre 5) ; les attachés sont hors contrat de coexistence. Ne pas modifier FMODE, BPLCON2/4, Copper/DMA ou descripteurs OS. Préparer palette et priorité avant Show.
- Le canal 0 reste réservé au système. Masquer le pointeur (`Aga Mouse Cursor(0)`) ne libère pas le canal 0 et ne garantit pas le canal 1. **Pas de huitième sprite matériel, de mode exclusif ou de multiplexage raster**.

**Playfield — géométrie variable :** depuis alpha.28, `Aga Sprite Playfield` utilise le ModeID, la géométrie et la profondeur effectifs de l'écran privé indexé. Pas de restriction fixe PAL 320×256×8 ; le mode doit annoncer les capacités sprites et changement de priorité via graphics.library, avec cohérence du ViewPort et contrôles Copper LOF/SHF si entrelacé. Avant Double Buffer, Copper utilisateur et Sprite actif ; HAM/EHB/Dual Playfield et contextes étrangers refusés. Cette généralisation ne promet pas que tous les modes autorisent toutes les commandes Sprite. B/C V2 : 55 réglages sur 11 configurations PAL LowRes/HiRes dont deux Lace, 1..8 plans couverts ; scènes Sprite exécutées, pas de mesure visuelle indépendante. [Rapport alpha.28](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

### Capacité et couleurs

| Type | Largeur (px) | Hauteur (px) | Couleurs par image | Canaux |
|---|---|---|---|---|
| Simple (2 plans) | 16 / 32 / 64 | 1 à 256 | 3 opaques + transparent | 1 |
| Attaché (4 plans) | 16 / 32 / 64 | 1 à 256 | 15 opaques + transparent | 2, paire alignée |

La largeur DMA est **commune à tous les objets actifs**. Pour la changer, retirer tous les sprites puis les réafficher à la nouvelle largeur, si le contexte l'autorise. Les hauteurs peuvent différer entre objets. Les 64 IDs logiques ne représentent pas 64 canaux ; la banque peut stocker jusqu'à 4096 images (payload maximum 16 Mio).

| Attachés actifs | Simples max. sur 2..7 | Simples max. avec canal 1 | Total conditionnel |
|---:|---:|---:|---:|
| 0 | 6 | 7 | 7 |
| 1 | 4 | 5 | 6 |
| 2 | 2 | 3 | 5 |
| 3 | 0 | 1 | 4 |

Ces maxima supposent palettes compatibles, canaux disponibles et paires non fragmentées. Un attaché ne peut pas utiliser deux canaux isolés. Aucune migration automatique. Le canal 1 est uniquement un secours **AUTO pour simple 2 plans**, conditionné par la réservation OS, le pointeur, les pens 17..19 et la largeur. En cas de refus, réduire la scène ou recourir à un Bob.

| Couche demandée | Canaux | Pens écran d'un simple |
|---|---|---|
| 0 (AUTO) | 2..7 puis 1 conditionnel | Dépend de la paire ; 17..19 pour 1 |
| 1 (avant) | 2/3 | 21..23 |
| 2 | 4/5 | 25..27 |
| 3 (arrière) | 6/7 | 29..31 |

Un attaché utilise les pens **17..31** quelle que soit sa paire ; deux simples d'une même paire partagent trois couleurs. Les couleurs RGB24 locales doivent correspondre exactement et dans le même ordre aux pens de la palette écran utilisés. L'extension ne les réécrit pas à l'affichage : préparer `Aga Palette Set` ou charger une palette compatible. Les palettes des objets peuvent se chevaucher : elles ne sont pas indépendantes. Le canal 1 exige des couleurs du pointeur déjà compatibles ; ne pas les modifier pour forcer son acquisition.

**Banques et positions :** DATA AGSP v1 5..65535, 0..4096 images par banque, IDs images 1..4096, payload 32 octets..16 Mio. IDs objets 1..64 indépendants du canal ; N=0 réservé à la limite globale. X/Y d'ancre LONG signés ; hotspot signé -32768..32767 ; débordements refusés.

**Avec Copper :** les maxima du tableau concernent le mode classique sans Copper utilisateur. La coexistence G6 contrôlée reste limitée aux simples, avec protection des couleurs du pointeur et des sprites. Deux simples + 64 Bobs + Copper RGB24 ont été validés B/C et visuellement sur alpha.26 ; ne pas en déduire sept simples simultanés avec Copper. [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md).

### Préparer une planche et une banque AGSP

1. Préparer un IFF/ILBM indexé à CMAP RGB24 et un index transparent choisi. Charger sur l'écran AGA et capturer uniquement lorsque le buffer arrière inactif est Safe.
2. Sélectionner une banque DATA libre, p. ex. `Aga Sprite Bank 29` si 29 est libre. Capturer avec `Get AGA Sprite`, coins inclusifs. Exemple de rectangle 16×16 à l'origine : `Get AGA Sprite 1,0,0,15,15,0`.
3. L'index transparent source exact devient pen local 0 ; le noir opaque reste opaque. Les RGB24 opaques identiques fusionnent, les couleurs distinctes sont numérotées par ordre de première apparition. Aucune quantification automatique, aucun masque AGBO séparé. Contrôler avec `Aga Sprite Palette`.
4. Éditer les hotspots avant activation ; sauvegarder la banque avec `Save "SPRITES.ABK",29`, recharger avec `Load "SPRITES.ABK",29` dans une banque libre et sélectionner de nouveau. AGSP v1 est une banque AmBk DATA de nom AGASPRT, incompatible avec les banques OCS Sprite/Object et AGBO. Les images peuvent résider en Fast RAM ; les flux DMA sont des copies Chip gérées par l'extension.

### Affichage, animation et nettoyage

Après Open, régler si nécessaire `Aga Sprite Playfield` **avant Double Buffer et tout Show**, puis préparer couleurs et banque. Utiliser des IDs logiques 1..64 distincts et tester chaque retour de `Aga Sprite` par **=1** (un négatif est un diagnostic, pas un succès). Déplacer en rappelant la même image ; animer en changeant d'ID image avec largeur, hauteur, profondeur et palette compatibles. Pour changer le type, la géométrie ou la paire, Off puis Show. Pour changer la largeur, Off de tous les objets. Les sprites ne nécessitent ni dessin Bob ni Swap pour leur publication ; le décor et les Bobs gardent leurs propres règles de buffer. Cadencer avec `Aga Wait Vbl` selon le besoin, sans garantie de 50 fps.

Le hotspot définit l'ancre logique. Flip conserve cette ancre ; les limites globales et individuelles s'appliquent lors du prochain Show/Move/Flip réussi, avec clipping à l'écran. Un objet entièrement hors champ conserve son canal. Les collisions mode 0 (rectangles visibles) ou 1 (pixels opaques) ne dépendent pas de la priorité ou de l'occultation. La collision mixte utilise le Sprite publié et le Bob logique courant ; terminer les mises à jour Bob réussies avant la requête pour correspondre au rendu.

Nettoyer avec `Aga Sprite Off` ou `Aga Sprite Bank Free` (vérifier les retours), puis `Aga Screen Close` et `Amos To Front`. Bank Free ne supprime pas la banque DATA. En cas d'état incertain (-211) ou de refus de nettoyage, arrêter la scène et utiliser la fermeture gérée par l'extension ; ne jamais libérer directement une allocation DMA. En coexistence G6, retirer tous les sprites avant `Aga Copper Off`, vérifier le retour, puis fermer l'écran. Voir chapitre 5.

**Référence historique qualifiée B/C (campagne close, ne pas relancer) :** [SPRITE_PUBLIC.asc](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/tests/current/SPRITE_PUBLIC.asc) et [AGSP_HOTSPOT_TEST.ABK](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/tests/current/AGSP_HOTSPOT_TEST.ABK) dans le même dossier ; [protocole](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/tests/current/README.md), import Merge ASCII et compilation réelle. Les banques 24 et 29 et une banque scratch 100..255 doivent être libres. Ce banc couvre sept simples conditionnels, mélanges, trois attachés, les trois largeurs, animation, clipping, collisions et nettoyage. Il ne prouve ni le matériel physique ni une cadence mesurée.

**Qualification —** G4 dynamique intégré, preuves CPU ciblées et parcours alpha.20. G5/G6 alpha.26 qualifie deux sprites simples + Copper RGB24 + 64 Bobs ; les preuves S3a.2 du septième canal restent historiques. Contraintes 16/32/64, hauteur 1..256, 6+1 canaux et protection OS inchangées. [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md). Alpha.28 valide fonctionnellement Playfield variable (55 réglages sur 11 configurations par exécution B/C) ; les preuves de capacité matérielle et de coexistence précédentes restent historiques et distinctes. [Rapport](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

**Sources des limites :** [M19_SPRITES_CLASSIC_ONLY_2026-12-06.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_SPRITES_CLASSIC_ONLY_2026-12-06.md) · [M19_S3A2_POINTER_CHANNEL.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S3A2_POINTER_CHANNEL.md) · [M19_S1_AGSP_V1_FORMAT_2026-11-22.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S1_AGSP_V1_FORMAT_2026-11-22.md) · [G4_SPRITE_BOB_COPPER_VARIABLE_GEOMETRY_2026-12-07.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G4_SPRITE_BOB_COPPER_VARIABLE_GEOMETRY_2026-12-07.md)

**Fiches de commandes (18)**

### 101. Aga Sprite Bank {#cmd-101}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Instruction

```amos
Aga Sprite Bank _N
```

**Rôle, comportement et limites —** Sélectionne ou crée une banque DATA AMOS AGSP ; refuse les banques étrangères ou invalides. Aucune allocation DMA. Numéro 5..65535. Une sélection échouée invalide l'ancienne sélection. Instruction AMOS : pas de résultat numérique accessible ; contrôler la banque/image avant utilisation.

**Exemple d’appel (fragment) :**
```amos
Aga Sprite Bank 29
```

### 102. Get AGA Sprite {#cmd-102}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Instruction

```amos
Get AGA Sprite _I,_X1,_Y1,_X2,_Y2,_TRANSPARENT
```

**Rôle, comportement et limites —** Capture le buffer AGA inactif Safe vers la banque AGSP sélectionnée ; bornes inclusives, largeur 16/32/64, hauteur 1..256, 0..3 opaques RGB24 en 2 plans, 4..15 en 4 plans, refus à partir de 16 sans altérer la banque. Remplace l'ID, sans affichage DMA. ID 1..4096, index transparent source 0..255. Instruction AMOS : pas de résultat numérique accessible ; contrôler la banque/image avant utilisation.

**Exemple d’appel (fragment) :**
```amos
Get AGA Sprite 1,0,0,15,15,0
```

### 103. Aga Sprite {#cmd-103}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Sprite(_N,_X,_Y,_I)
_OK=Aga Sprite(_N,_X,_Y,_I,_LAYER)
```

**Rôle, comportement et limites —** Affiche, déplace ou change l'image d'un objet logique (ID 1..64, sept simples conditionnels, ou trois attachés et un simple maximum (ou mélanges compatibles), largeur 16/32/64 commune aux objets actifs, hotspot signé par image). 2 plans : 3 opaques ; 4 plans attachés : 15 opaques, pens 17..31. Paires 2/3, 4/5, 6/7, palettes simples compatibles 21..23, 25..27, 29..31. Même hauteur, profondeur et palette par objet ; Off puis Show pour changer de profondeur ; retirer tous les objets avant changement de largeur. graphics.library V39 minimum ; pas de plafond de version, contexte vérifié. Aucune écriture ColorMap. X/Y est l'ancre logique ; origine = X/Y moins le hotspot de l'image courante. Hotspot nul : comportement précédent. Clipping selon la géométrie logique réelle à largeur DMA inchangée ; un objet entièrement extérieur reste réservé et transparent, puis peut revenir. Débordement signé refusé (-128). Le déplacement de même image utilise l'original et le hotspot mémorisés même après effacement de la banque source. Modifier le hotspot via Aga Sprite Hotspot avant activation des objets. Retour 1 ou diagnostic négatif ; tester =1. Couche 0 : premier canal admissible dans l'ordre 2–7, puis 1 en dernier recours pour un simple (pens 17..19 compatibles avec le pointeur OS, largeur et contexte prouvés) ; 1=2/3 devant, 2=4/5, 3=6/7 derrière. Canal 0 réservé OS. Deux simples peuvent partager rang et palette ; un attaché exige une paire alignée libre. Pas de migration ni défragmentation automatique. Rang indisponible/incompatible ou migration d'un objet actif : -206 ; rang hors 0..3 : -210. Off puis Show pour changer de paire. Priorité du playfield réglée avant DB/Show par Aga Sprite Playfield.

**Exemple d’appel (fragment) :**
```amos
_OK=Aga Sprite(17,96,80,17,1)
```

### 104. Aga Sprite Playfield {#cmd-104}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Sprite Playfield(_MODE)
```

**Rôle, comportement et limites —** Mode 0..3 : nombre de paires Sprite devant le décor (0 derrière, 3 devant ; défaut 3 à chaque Open). Écran privé indexé compatible, géométrie/profondeur/ModeID effectifs cohérents ; graphics.library V39 minimum et capacités DIPF_IS_SPRITES/DIPF_IS_SPRITES_CHNG_PRI requises. Contrôle du Copper fusionné (LOF et SHF si entrelacé), préservation des bits BPLCON2 hors priorités. Avant DB, tout Sprite actif et Copper utilisateur ; refus des ressources étrangères, HAM/EHB/Dual Playfield et contextes non prouvés. Retour 1 réglage vérifié, 0 refus sans mutation ou ancien état restauré et vérifié, -211 état incertain : fermer l'écran. Canal 1 soumis à la priorité du pointeur, pas de réglage indépendant. V39 réelle et tous modes non qualifiés. [Contrat](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md) · [B/C V2](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

**Exemple d’appel (fragment) :**
```amos
_OK=Aga Sprite Playfield(2)
```

### 105. Aga X Sprite {#cmd-105}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_X=Aga X Sprite(_N)
```

**Rôle, comportement et limites —** Dernière ancre X logique signée 32 bits, même hors écran ; -32769 si objet absent/inaccessible. Ce nombre peut aussi être une coordonnée valide : contrôler Aga I Sprite. Aucune allocation ni modification DMA.

**Exemple d’appel (fragment) :**
```amos
_X=Aga X Sprite(17)
```

### 106. Aga Y Sprite {#cmd-106}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_Y=Aga Y Sprite(_N)
```

**Rôle, comportement et limites —** Dernière ancre Y logique signée 32 bits ; -32769 si objet absent/inaccessible, à distinguer par Aga I Sprite. Aucune allocation ni modification DMA.

**Exemple d’appel (fragment) :**
```amos
_Y=Aga Y Sprite(17)
```

### 107. Aga I Sprite {#cmd-107}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_I=Aga I Sprite(_N)
```

**Rôle, comportement et limites —** Image publiée 1..4096 ; -32769 si objet absent, contexte inaccessible ou publication incertaine.

**Exemple d’appel (fragment) :**
```amos
_I=Aga I Sprite(17)
```

### 108. Aga Sprite Layer {#cmd-108}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_L=Aga Sprite Layer(_N)
```

**Rôle, comportement et limites —** Rang matériel 0 pour un simple sur canal 1, 1..3 pour les paires 2/3, 4/5, 6/7 ; deux simples peuvent partager un rang ; -32769 si objet absent/inaccessible. Ne pas confondre rang lu 0 avec AUTO en entrée.

**Exemple d’appel (fragment) :**
```amos
_L=Aga Sprite Layer(17)
```

### 109. Aga Sprite Hotspot {#cmd-109}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Sprite Hotspot(_I,_X,_Y)
```

**Rôle, comportement et limites —** Édite le hotspot signé 16 bits de l'image AGSP sélectionnée, écran détenu et aucun objet actif/pending/étranger. Retour 1/0 ; édition RAM, génération incrémentée seulement si changement ; overflow refusé. Off de tous les sprites avant édition puis Show. Save AMOS pour conserver la banque. A/B/C PASS V40.24 ; D non testée.

**Exemple d’appel (fragment) :**
```amos
_OK=Aga Sprite Hotspot(1,8,8)
```

### 110. Aga Del Sprite {#cmd-110}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Del Sprite(_FIRST,_LAST)
```

**Rôle, comportement et limites —** Banque AGSP sélectionnée ; supprime les images présentes dans la plage inclusive 1..4096 sans renumérotation. La dernière suppression conserve un en-tête vide valide. Retour 1/0, refus si aucun ID correspondant, contexte invalide, Sprite actif, registre invalide ou génération saturée (limite globale seule autorisée). Publication transactionnelle, aucune mutation en cas de refus avant publication.

**Exemple d’appel (fragment) :**
```amos
_OK=Aga Del Sprite(10,12)
```

### 111. Aga Ins Sprite {#cmd-111}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Ins Sprite(_I,_W,_H,_DEPTH)
```

**Rôle, comportement et limites —** Insère une image transparente à un ID libre 1..4096, W=16/32/64, H=1..256, DEPTH=2 ou 4. Hotspot et palette à zéro, aucun écrasement. Retour 1/0 ; mêmes gardes que Del Sprite. Une image 4 plans vide est un emplacement de banque non affichable tant qu'elle ne satisfait pas les contraintes de Show. Une capture à 4..15 couleurs opaques permet de remplacer cet emplacement par une image affichable.

**Exemple d’appel (fragment) :**
```amos
_OK=Aga Ins Sprite(10,32,24,2)
```

### 112. Aga Sprite Palette {#cmd-112}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_RGB=Aga Sprite Palette(_I,_PEN)
```

**Rôle, comportement et limites —** Lit le RGB24 exact de la palette locale de l'image AGSP (PEN=0..15). -1 sur absence ou refus, 0 pour pen transparent et entrées inutilisées (le noir opaque est possible). Lecture autorisée sur snapshot valide même si un Sprite est actif ; aucune modification de la banque ni DMA. A/B/C PASS ; D non testée.

**Exemple d’appel (fragment) :**
```amos
_RGB=Aga Sprite Palette(1,1)
```

### 113. Aga Sprite Flip {#cmd-113}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Sprite Flip(_N,_MODE)
```

**Rôle, comportement et limites —** Sprite actif N=1..64 ; mode 0 normal, 1 H, 2 V, 3 HV. Publication immédiate transactionnelle, ancre logique fixe, hotspot transformé, mode conservé jusqu'à Off/Close. Retour 1/0 ; applique les limites désirées. A/B/C et visuel PASS ; D non testée. H transforme HX en W-1-HX ; V transforme HY en H-1-HY.

**Exemple d’appel (fragment) :**
```amos
_OK=Aga Sprite Flip(17,1)
```

### 114. Aga Limit Sprite {#cmd-114}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Limit Sprite(_N,_X,_Y,_W,_H)
```

**Rôle, comportement et limites —** N=0 global, 1..64 Sprite actif. X/Y LONG signés, W/H positifs, bornes sans overflow ; quatre zéros désactivent. Appliqué au prochain Move/Show/Flip réussi, sans changer la largeur DMA ; global conservé jusqu'à Close/End. Retour 1/0. A/B/C et visuel PASS ; D non testée.

**Exemple d’appel (fragment) :**
```amos
_OK=Aga Limit Sprite(17,0,0,320,128)
```

### 115. Aga Sprite Col {#cmd-115}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_C=Aga Sprite Col(_S1,_S2,_MODE)
```

**Rôle, comportement et limites —** Deux Sprites actifs distincts (1..64). Mode 0 : intersection des rectangles visibles publiés ; mode 1 : pixels opaques selon image, flip et clipping publiés. Retour 1 collision, 0 aucune, -1 invalide. Cache publié utilisable après Erase de banque. Aucun dessin ni Swap. A/B/C et visuel PASS ; D non testée. L'occultation et la priorité n'affectent pas le résultat.

**Exemple d’appel (fragment) :**
```amos
_C=Aga Sprite Col(17,42,1)
```

### 116. Aga Sprite Bob Col {#cmd-116}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_C=Aga Sprite Bob Col(_S,_B,_MODE)
```

**Rôle, comportement et limites —** Sprite actif et Bob logique (1..64 ; ID identiques autorisés). Mode 0 rectangle, mode 1 pixels opaques : cache Sprite publié et masque AGBO original (sans masque Bob, tous les pixels sont opaques, y compris pen 0). Retour 1/0/-1. Aucun dessin ni Swap. A/B/C et visuel PASS ; D non testée. Bob logique courant, pas les pixels du front buffer.

**Exemple d’appel (fragment) :**
```amos
_C=Aga Sprite Bob Col(17,17,1)
```

### 117. Aga Sprite Off {#cmd-117}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Sprite Off(_N)
```

**Rôle, comportement et limites —** Retire uniquement l'objet logique demandé et libère les allocations confirmées ; réaffichage depuis la banque sélectionnée. Retour 1/0.

**Exemple d’appel (fragment) :**
```amos
_OK=Aga Sprite Off(17)
```

### 118. Aga Sprite Bank Free {#cmd-118}

**Statut : expérimental — API de test 0.15.**

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Sprite Bank Free(_N)
```

**Rôle, comportement et limites —** Libère les ressources Sprite associées après retraite confirmée, sans effacer la banque DATA AMOS. Retour 1/0.

**Exemple d’appel (fragment) :**
```amos
_OK=Aga Sprite Bank Free(29)
```

## 12. Chunky-to-planar (C2P) et opérations chunky {#ch-12}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Contexte | Un contexte C2P ; écran privé indexé 1..8 plans, W/H réels 1..32767, aire ≤2 097 152 pixels (SDK), double buffer requis. |
| Banque liée | DATA/WORK 5..65535, ≥W×H octets ; pitch destination W octets. Indices compatibles avec profondeur ; bitmap intermédiaire SDK Chip. |
| Source Blit/Zoom | Autre DATA/WORK 5..65535 sans alias, SrcPitch>0, SrcX/Y>=0 ; largeur/hauteur source 1..32767 ; SrcX+W<=SrcPitch. Dernier octet lu dans longueur réelle, calculs sans débordement. |
| Destination | Clipping aux dimensions réelles du contexte, intersection vide = 0. Zoom DstW/H 1..32767, X/Y signés avec contrôles d'intersection et overflow. Opaque même index 0 ; plus proche voisin. |
| IFF To Chunky | Sans contexte/c2p.library : ILBM indexé W×H selon BMHD (UWORD), 1..8 plans, RAW/ByteRun1 ; DATA/WORK ≥W×H octets, produit valide. Ancien plafond fichier 1 Mio supprimé ; mémoire/format/DOS restent contraignants. HAM/EHB/dual playfield et masquage non gérés. |
| Dépendance | LIBS:c2p.library (OpenLibrary version 1), pas un slot AMOS. Close/Screen Close/End gèrent la durée de vie ; pas de deuxième Open. |

**Conseils d'utilisation —** Dessiner en chunky, Convert vers page Safe, Swap explicite. Pour Blit/Zoom : (SrcY+H-1)×SrcPitch+SrcX+W <= Length(source), sans débordement. Ne pas réallouer une banque liée pendant utilisation.

**Qualification —** G3-P4/P5 intégrés ; dimensions/profondeurs variables CPU et parcours transversal B/C alpha.20. Les plafonds SDK, capacités réelles de c2p.library et mémoire restent applicables ; pas de promesse universelle de mode/performances.

**Sources des limites :** [C2P_R74_OPEN_2026-11-14.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/C2P_R74_OPEN_2026-11-14.md) · [C2P_R78_BLIT_CONTRACT_2026-11-14.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/C2P_R78_BLIT_CONTRACT_2026-11-14.md) · [C2P_R79_ZOOM_CONTRACT_2026-11-14.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/C2P_R79_ZOOM_CONTRACT_2026-11-14.md) · [GENERALISATION_API_0_15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/GENERALISATION_API_0_15.md)

**Fiches de commandes (6)**

### 084. Aga Iff To Chunky {#cmd-084}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga Iff To Chunky(File$,Bank)
```

**Rôle et comportement —** Décode un ILBM indexé RAW/ByteRun1 selon BMHD W×H et 1..8 plans dans une DATA/WORK existante d'au moins W×H octets. Refuse débordement, fichier invalide, HAM/EHB/dual playfield et masquage non géré ; retour 1/0.

**Paramètres :**
- `File$` — chemin AmigaDOS de l’image ILBM.
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** Décodeur indépendant de l'écran et de `c2p.library` ; taille de la banque calculée sur BMHD réel.

**Exemple d’appel :**
```amos
_OK=Aga Iff To Chunky(_FILE$,10)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 085. Aga C2P Open {#cmd-085}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga C2P Open(Bank)
```

**Rôle et comportement —** Associe une banque chunky DATA/WORK d'au moins W×H octets, dimensions réelles et profondeur 1..8 plans, alloue le bitmap SDK Chip. Aire ≤2 097 152 pixels ; c2p.library et double buffer requis, second Open refusé. Retour 1/0.

**Paramètres :**
- `Bank` — numéro de banque AMOS vivante, sauf forme pointeur explicitée.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** `LIBS:c2p.library`, banque W×H octets minimum, écran et double buffer compatibles ; Convert n'applique ni palette ni Swap.

**Exemple d’appel :**
```amos
_OK=Aga C2P Open(10)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 086. Aga C2P Blit {#cmd-086}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga C2P Blit(SrcBank,SrcPitch,SrcX,SrcY,W,H,DstX,DstY)
```

**Rôle et comportement —** Copie un rectangle chunky 8 bits opaque depuis une banque source vers la banque chunky du contexte C2P. SrcPitch est un pas en octets. Retour 1/0, sans présentation.

**Paramètres :**
- `SrcBank` — numéro de banque source.
- `SrcPitch` — pas source réel en octets entre deux lignes.
- `SrcX` — coordonnée en pixels (rôle source/destination selon son nom).
- `SrcY` — coordonnée en pixels (rôle source/destination selon son nom).
- `W` — taille en pixels selon le rôle du paramètre.
- `H` — taille en pixels selon le rôle du paramètre.
- `DstX` — coordonnée en pixels (rôle source/destination selon son nom).
- `DstY` — coordonnée en pixels (rôle source/destination selon son nom).

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga C2P Blit(11,320,0,0,32,32,64,64)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 087. Aga C2P Zoom {#cmd-087}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga C2P Zoom(SrcBank,SrcPitch,SrcX,SrcY,SrcW,SrcH,DstX,DstY,DstW,DstH)
```

**Rôle et comportement —** Redimensionne par plus proche voisin un rectangle chunky 8 bits vers le contexte C2P, avec dimensions source et destination explicites. Retour 1/0.

**Paramètres :**
- `SrcBank` — numéro de banque source.
- `SrcPitch` — pas source réel en octets entre deux lignes.
- `SrcX` — coordonnée en pixels (rôle source/destination selon son nom).
- `SrcY` — coordonnée en pixels (rôle source/destination selon son nom).
- `SrcW` — taille en pixels selon le rôle du paramètre.
- `SrcH` — taille en pixels selon le rôle du paramètre.
- `DstX` — coordonnée en pixels (rôle source/destination selon son nom).
- `DstY` — coordonnée en pixels (rôle source/destination selon son nom).
- `DstW` — taille en pixels selon le rôle du paramètre.
- `DstH` — taille en pixels selon le rôle du paramètre.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga C2P Zoom(11,320,0,0,32,32,64,64,64,64)
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*

### 088. Aga C2P Convert {#cmd-088}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga C2P Convert
```

**Rôle et comportement —** Convertit la banque chunky liée en bitmap planaire avec c2p.library puis transfère sur la page arrière Safe. Ne change ni palette ni affichage ; Aga Swap explicite requis ; retour 1/0.

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Point de vigilance —** La conversion ne provoque pas `Aga Swap` ; la palette doit être gérée à part.

**Exemple d’appel :**
```amos
_OK=Aga C2P Convert
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

### 089. Aga C2P Close {#cmd-089}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_OK=Aga C2P Close
```

**Rôle et comportement —** Libère le contexte C2P et son bitmap Chip après synchronisation du Blitter. Retour 1 si un contexte est fermé, 0 s'il n'y en a pas (notamment second Close).

**Retour / effet —** Fonction numérique. Pour les commandes de statut, `1` indique la réussite et `0` un refus/échec ; consulter la description pour les lectures de données et les cas particuliers.

**Exemple d’appel :**
```amos
_OK=Aga C2P Close
```
*Fragment isolé : prévoir la création de l’écran/banque et contrôler le retour avant d’enchaîner.*
[Contrat public et autres détails](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md).

## 13. Diagnostics et essais visuels {#ch-13}

### Capacités et limites

| Domaine | Capacité / limite de l'API 0.15 |
|---|---|
| Probe / Demo | Pas de contrat stable d'application ; réservés aux essais désignés. |
| Screen Pattern | Écran privé et page écrivable nécessaires ; diagnostic, pas une primitive de jeu ou un benchmark garanti. |
| Qualification | A statique/CPU, B Runtime, C vrai AMOS Compiler, D physique distincts. Aucune nouvelle preuve d'exécution par la présente révision. |

**Conseils d'utilisation —** Les applications utilisent les fonctions documentées de rendu, entrées et objets ; campagnes historiques = références, pas tests à relancer.

**Sources des limites :** [NEXT_SESSION.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/NEXT_SESSION.md) · [GENERALISATION_API_0_15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/GENERALISATION_API_0_15.md)

**Fiches de commandes (3)**

### 090. Aga Probe {#cmd-090}

**Forme AMOS :** Instruction (sans affectation)

```amos
Aga Probe
```

**Rôle et comportement —** Instruction de diagnostic interne sans paramètre, non conçue comme API de jeu. Ne pas fonder une logique applicative dessus.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Exemple d’appel :**
```amos
Aga Probe
```

### 091. Aga Demo {#cmd-091}

**Forme AMOS :** Fonction numérique (résultat à affecter)

```amos
_D=Aga Demo
```

**Rôle et comportement —** Fonction de diagnostic interne sans contrat de retour stable pour un jeu. À réserver aux essais explicitement prévus.

**Retour / effet —** diagnostic : ne pas supposer de valeur contractuelle stable.

**Exemple d’appel :**
```amos
_D=Aga Demo
```

### 092. Aga Screen Pattern {#cmd-092}

**Forme AMOS :** Instruction (sans affectation)

```amos
Aga Screen Pattern
```

**Rôle et comportement —** Trace un motif de diagnostic sur l'écran AGA ouvert. Instruction sans retour, utile pour contrôler la présentation visuelle.

**Retour / effet —** Instruction sans valeur de retour ; ne pas écrire une affectation.

**Exemple d’appel :**
```amos
Aga Screen Pattern
```

# Exemples commentés et schémas d’utilisation

## Exemple A — ouverture et fermeture sûres
Programme complet adapté de `examples/screen.asc`, sans les commentaires initiaux. Aucun fichier image requis. L’instruction de dessin `Aga Screen Pattern` est volontairement diagnostique.
```amos
Cls
Print "AGA SCREEN - 320 X 256"
If Aga Detect=0
   Print "AGA CHIPSET NOT DETECTED"
   End
End If
_OK=Aga Screen Open(320,256,256,$00021000)
If _OK<>1
   Print "SCREEN OPEN FAILED"
   End
End If
Aga Screen Pattern
Amos To Back
For _I=1 To 150
   Aga Wait Vbl
Next _I
Aga Screen Close
Amos To Front
Print "SCREEN CLOSED - BACK IN AMOS"
End
```
[Source originale](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/examples/screen.asc).

## Exemple B — IFF, Blitter et contrôles de retours
Programme complet issu de `examples/blitter.asc`. Choisir un ILBM **320×256×8 plans** compatible, par exemple `examples/demo.iff` ; **dossier monté dans AmigaOS obligatoire**. Ce listing n’est pas un test nouvellement exécuté.
```amos
Cls
Print "AGA BLITTER - SELECT demo.iff"
_FILE$=Fsel$("**")
If _FILE$=""
   Print "CANCELLED"
   End
End If
_W=Aga Pic Info(_FILE$,0)
_H=Aga Pic Info(_FILE$,1)
_D=Aga Pic Info(_FILE$,2)
_C=Aga Pic Info(_FILE$,7)
_MODE=Aga Pic Info(_FILE$,6)
If _W<>320 or _H<>256 or _D<>8 or _C<>256
   Print "PLEASE SELECT A 320X256X8 IFF"
   End
End If
_OPEN=Aga Screen Open(_W,_H,_C,_MODE)
If _OPEN<>1
   Print "SCREEN OPEN FAILED"
   End
End If
_DB=Aga Double Buffer
If _DB<>1
   Aga Screen Close
   Amos To Front
   Print "DOUBLE BUFFER FAILED"
   End
End If
_LOAD=Aga Iff Load(_FILE$)
If _LOAD<>1
   Aga Screen Close
   Amos To Front
   Print "IFF LOAD FAILED"
   End
End If
_F=Aga Blit Fill(16,24,104,68,63)
_C=Aga Blit Clear(32,40,72,36)
_B=Aga Blit Copy(16,24,152,24,104,68)
If _F<>1 or _C<>1 or _B<>1
   Aga Screen Close
   Amos To Front
   Print "BLITTER ERROR ";_F;" ";_C;" ";_B
   End
End If
_SW=Aga Swap
If _SW<>1
   Aga Screen Close
   Amos To Front
   Print "SWAP FAILED"
   End
End If
Amos To Back
_K=Aga Wait Key
Aga Screen Close
Amos To Front
Print "FILL ";_F;" CLEAR ";_C;" COPY ";_B
Print "BLITTER CLOSED - KEY ";_K
End
```
[Source originale](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/examples/blitter.asc).

## Exemple C — effet Copper (fragment)
Après une ouverture d’écran AGA et un double buffer réussis, ces appels forment la séquence de couleur. Ce **fragment n’est pas autonome** : les sorties d’échec et la fermeture doivent être traitées par le programme appelant.
```amos
_C=Aga Copper Clear
_W1=Aga Copper Wait(20,0)
_M1=Aga Copper Move($180,$F00)
_W2=Aga Copper Wait(80,0)
_M2=Aga Copper Move($180,$0F0)
_W3=Aga Copper Wait(140,0)
_M3=Aga Copper Move($180,$00F)
_W4=Aga Copper Wait(200,0)
_M4=Aga Copper Move($180,$000)
_E=Aga Copper End
_ON=Aga Copper On
_SW=Aga Swap
_K=Aga Wait Key
_OFF=Aga Copper Off
```

## Exemple D — Copper RGB24 (fragment)

Après une ouverture réussie en PAL LowRes progressif compatible (320×256 ou 352×288, 256 couleurs), préparer les ressources et le décor. Voici les appels du parcours, avec des valeurs de couleur réellement observées dans les journaux G6. Ce fragment illustre l'ordre, ce n'est pas un programme autonome : tester **chaque** retour à 1 avant de passer à l'appel suivant, et gérer l'échec/fermeture dans l'appelant.

```amos
_RC=Aga Copper Clear
_RC=Aga Copper Wait(20,0)
_RC=Aga Copper RGB(0,$E72539)
_RC=Aga Copper Wait(80,0)
_RC=Aga Copper RGB(0,$36D872)
_RC=Aga Copper End
_RC=Aga Copper On
```
Les lignes sont relatives au ViewPort. Ne pas mélanger avec les MOVE RGB4 de l'exemple C. Une fois On réussi, les sprites simples compatibles peuvent être affichés et les Bobs préparés puis Swap. Pour terminer, retirer les sprites puis Copper Off et Screen Close. Référence complète historique : [campagne G6 V1](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md); le fragment n'a pas été réexécuté séparément.

## Cycle de rendu conseillé
```text
Détection AGA -> Open -> Double Buffer
  -> créer/charger ressources -> attendre une page Safe
  -> dessiner toute la frame -> vérifier les retours
  -> Swap (reprise VBL bornée si refus)
  -> libérer les ressources -> Screen Close -> Amos To Front
```

## Bob manuel et Bob automatique : ne pas mélanger
**Mode manuel :** `Aga Bob Bank` choisit les images, `Get AGA Bob` capture, `Aga Bob` enregistre les objets. La boucle applique selon le scénario `Aga Bob Clear`, `Aga Bob Update`/`Aga Bob Draw`, puis `Aga Swap`, avec vérifications Safe. **Mode automatique P2d :** activer `Aga Bob Auto Update(1)` sur une page CLEAN ; l’étape de préparation se fait avant le Swap. Ne pas ajouter un second Update manuel dans la reprise d’un `Swap` refusé.
**Exemple de référence validé B/C :** utiliser sans modification `examples/bob_p2_all_in_one/BOB_ALL_IN_ONE.asc` ; il mobilise les banques 24, 27 et 28 (à libérer avant import) et exploite des canaux AMAL natifs en complément des commandes AGA. Les journalisations d’origine sont conservées dans le dépôt.
[Exemple Bob intégral](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/examples/bob_p2_all_in_one/BOB_ALL_IN_ONE.asc).

# Annexes et vérifications

## Table des champs de Aga Pic Info
| Champ | Donnée renvoyée |
|---:|---|
| 0 | Largeur |
| 1 | Hauteur |
| 2 | Nombre de bitplanes |
| 3 | Nombre de couleurs CMAP |
| 4 | Compression (0 RAW ; 1 ByteRun1) |
| 5 | CAMG original |
| 6 | ModeID utilisable pour l’ouverture |
| 7 | Nombre de couleurs demandé pour l’écran |

## Valeurs et erreurs qui prêtent à confusion
| Cas | Convention |
|---|---|
| `Aga Detect` | non nul = présent ; `−1` peut correspondre à vrai sur WinUAE |
| `Aga Screen Open` / `Aga Double Buffer` | `1` = succès ; `0` = refus |
| `Aga Palette Get` | `$00RRGGBB` = valeur valide ; `−1` = erreur |
| `Aga Pic Info` | `−1` = erreur ; champs indexés `0..7` |
| `Aga Mouse Buttons` | `1/2/4` : gauche/droite/centre ; `−1` invalide |
| `Aga Bob Col` | `1` collision, `0` aucune, `−1` refus |
| `Aga Sprite` | `1` seul = succès ; négatif = diagnostic, notamment -206 contexte/canal indisponible, -210 couche invalide, -128 overflow. |
| `Aga Sprite Playfield` | `-211` = état incertain, fermer l'écran. |
| `Aga Sprite Col` / `Aga Sprite Bob Col` | `1` collision, `0` aucune, `-1` invalide. |
| `Aga I Sprite` / `Aga Sprite Layer` | `-32769` absent/inaccessible ; X/Y peuvent valoir -32769 comme coordonnée valide. |
| `Aga X/Y/I Bob` | `−32769` = Bob invalide/indisponible |
| `Aga Swap` | retour `0` possible si non prêt ; reprise VBL bornée et vérifiée |

## Liste de contrôle avant de publier un programme
- Identifier le binaire exact installé, son slot AMOS et son SHA256 ; ne pas confondre le titre du programme avec la version chargée.
- Vérifier les dépendances : `LIBS:c2p.library`, banques libres et leur taille, IFF/ABK visibles par AmigaOS, RAM Chip suffisante.
- Vérifier les bornes des rectangles, le masque de transparence et l’index couleur ; tester les retours à chaque dessin et Swap.
- Capturer séparément les résultats WinUAE Runtime et ceux du véritable AMOS Compiler ; ne pas annoncer Gate C sur une simulation.
- Réenregistrer les Bobs concernés avant Draw/Update après Bank Swap ; ne jamais présenter une page DIRTY.
- Fermer explicitement avec `Aga Screen Close` avant End, revenir à `Amos To Front`, vérifier le retour réel et la libération des ressources. READY_FOR_END ne prouve pas le retour. Tester séparément les interruptions et les exécutions répétées.

## Sources et références
- [G0–G6 alpha.28 LAST_GOOD](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md) · [AGPC / Playfield](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md) · [V2](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/tests/current/README.md)
- [G0–G6 alpha.27 LAST_GOOD](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/2278647bcd46f70c4f8060d161a903decedd8f82/docs/G015_ALPHA27_LAST_GOOD_PROMOTION_2026-12-14.md)
- [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md) · [API matrix alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G015_ALPHA26_API_MATRIX_2026-12-14.md) · [G0–G6 source coverage](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G015_ALPHA26_SOURCE_COVERAGE_AND_BC_PLAN_2026-12-14.md) · [CI alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49403443493) · [Preflight alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49405794074) · [G0–G6 alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/tests/current/README.md)
- [AGBO bank events](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_AMOS_BANK_EVENTS_2026-12-14.md) · [Bank Swap/rebinding](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_BANK_SWAP_REBIND_2026-12-14.md) · [NEXT_SESSION.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/NEXT_SESSION.md)
- [G6 B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) · [Contrat G6 RGB24 / G6 RGB24 contract](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/tests/proto/g6_rgb24/README.md) · [Audit AGBO 13/12](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/G5_AGBO_BANK_REGISTRY_AUDIT_2026-12-13.md) · [G2–G6](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/GENERALISATION_API_0_15.md)
- [S3a.2 B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S3A2_NATIVE_BC_2026-12-02.md) · [Gate A](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46763087944) · [Classic only](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_SPRITES_CLASSIC_ONLY_2026-12-06.md) · [Channel 1](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S3A2_POINTER_CHANNEL.md).
- [AGSP v1](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S1_AGSP_V1_FORMAT_2026-11-22.md) · [Geometry](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S2J_GEOMETRY_0_15_0.md) · [Collisions](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S2K_COLLISIONS_0_15_0.md)
- [README API FR](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md)
- [README API EN](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md)
- [EXTENSION_SOURCE_RULES](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/EXTENSION_SOURCE_RULES.md)
- [INSTALL FR](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/INSTALL.fr.md)
- [INSTALL EN](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/INSTALL.md)
- [Bob P2d promotion](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/docs/M19_P2D_LAST_GOOD_PROMOTION_2026-11-21.md)
- [Bob P2 integrated tests](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/docs/M19_P2_ALL_IN_ONE_2026-11-21.md)
- [AMOS examples](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/examples)
- [Original AMOS Pro manual](https://amospromanual.dev/)

---

**Note de méthode :** syntaxe et signatures recoupées avec les README bilingues du dépôt sur une révision précise. Les exemples courts sont des fragments d’appel illustratifs, **non validés un par un sous AMOS**. Cette édition documente l'activation exacte R2 autorisée ; les preuves historiques restent liées à leur version.

- [M21 API](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_INTEGRATION_2026-12-26.md) · [M21 R3](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_R3_2026-12-27.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md) · [Mixed Depth](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/MIXED_DEPTH_ALPHA34_BC_2026-12-22.md) · [AP20 alpha.35](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/QUAD_COMPILER_AP20_ALPHA35.md).
