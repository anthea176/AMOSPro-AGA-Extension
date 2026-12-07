# Audit après les sprites — M21 Dual Playfield, scrolling et M20 AGTM

## Addendum impératif auteur — 07/12/2026

**Interdiction d'imposer 320×256×8 bitplanes dans tout nouveau chantier.** Les configurations et budgets chiffrés de cet audit sont des exemples de mesure, non des contraintes d'architecture, d'API, de stockage ou d'acceptation. Le P1 initial 4+4 PAL LowRes est une preuve discriminante, pas le seul mode autorisé. M21 doit concevoir les deux surfaces avec dimensions, stride, profondeur effective et clip indépendants, sous les contraintes matérielles du DPF ; ne pas imposer quatre plans sur chaque PF si une autre combinaison est possible. M20 doit accepter des dimensions de viewport et des profondeurs compatibles variables ; la taille de tuile et le format des ressources restent un contrat distinct (Fast Icons 16×16 explicitement accepté, huit plans écran imposés interdits). Pas de constante de pitch, de taille de page, de masque ou de clipping dérivée arbitrairement de 320×256×8. Vérifier les modes et capacités OS/AGA, puis des configurations représentatives de profondeurs, dimensions, alignements, PAL/NTSC, LowRes/HiRes, entrelacé et overscan lorsqu'applicables. Un chemin optimisé spécialisé n'est admissible qu'avec un chemin générique et une équivalence vérifiée.

**Actualisation du contexte après l'audit initial :** la [généralisation API préalable à la 0.15](GENERALISATION_API_0_15.md) est devenue prioritaire ; S3c annulé, M21/M20 en attente. L'ordre M21 puis M20 demeure. Le texte historique ci-dessous reste conservé ; ses propositions de S3c ne sont plus d'actualité. Cette règle documentaire ne lance aucun nouveau chantier ni build. Voir aussi les [règles sources](../EXTENSION_SOURCE_RULES.md).

**07/12/2026 — AUDIT UNIQUEMENT, propositions non approuvées pour développement.** Branche main ; périmètre figé au [commit 11d32044](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/11d32044f0a2f74ce9d9662ef42dde3b30bd43fb). L'auteur demande l'enregistrement de l'audit sur GitHub, pas une implémentation. Ce rapport ne modifie ni roadmap, ni NEXT_SESSION, ni code, ni ASC/ABK, ni builders/workflows, ni Lib, ni LAST_GOOD. Aucune nouvelle Gate, build ou mesure.

## 1. Référence et décisions déjà prises

- [ROADMAP](ROADMAP.md), [NEXT_SESSION](NEXT_SESSION.md), [règles sources](../EXTENSION_SOURCE_RULES.md), [campagne actuelle](../tests/current/README.md) et [rapport S3a.2](M19_S3A2_NATIVE_BC_2026-12-02.md).
- Dist vérifiée par métadonnées Git : alpha.14 classique, 180636 octets, blob ceb5dab85ae1c69c1c8aa0ac2fe38fd0d221b3ff, SHA256 documentée e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7. 118 noms/119 signatures/249 entrées AP20. Builder actif [build_m19_s3a2_in_memory.py](../tools/build_m19_s3a2_in_memory.py), blob 4c7d6ef1c9553e2dd5c47a30ccc7a28d7d357aca. Cible MC68020/68EC020 minimum. A/B Runtime/C Compiler et visuel historiques PASS, D physique et PRG_STATE 0 non testés. Pas de recalcul local du SHA256.
- LAST_GOOD P2d-L2b : 136708 octets, blob 2809b4b409eea9e234df1b96bf2b08bd393d8c85, protégée. Ne pas promouvoir automatiquement.
- S3c classique : PREPARE, préflight CI PASS ; aucune nouvelle validation Runtime/Compiler ni mesure 68020. Clôturer le périmètre 0.15 suivant décision auteur, sans rouvrir l'exclusif S3a.3, sans multiplexage S3b ni relance du test manuel Copper refusé. Le septième simple reste conditionnel ; les limites de largeur, palette, contexte et pointeur sont conservées.
- Ordre approuvé déjà présent dans ROADMAP §4 : M21 avant M20 ; entre les deux, ergonomie Aga Print, procédure IFF/fermeture et simplification C2P ; puis M22 input/joystick, M23/M24 C2P/Copper, optimisations mesurées. Le rapport le conserve.

## 2. Priorités proposées et justification

| Chantier | Valeur | Risque | Avis |
|---|---|---|---|
| M21 dual playfield + fondations scrolling matériel | Haute pour jeux à parallaxe, séparation du décor et acteurs | Élevé : architecture bitmap, palette, Safe/Disp, focus | Premier chantier, par étapes bornées |
| M20 AGTM natif | Très haute pour moteur RPG et jeux 2D 256 couleurs | Moyen à élevé : mémoire, backends, Bobs/dirty par page | Deuxième chantier ; réutiliser preuves AMOS et modèle hôte, indépendant de DPF |
| Aga Print / IFF / accès C2P simple | Haute pour ergonomie | Faible à moyen si API additive | Petits lots entre M21 et M20, selon roadmap ; pas de réécriture globale |
| M22 joystick/manettes | Haute pour jeux | Moyen : ownership, ports et compatibilité | Après M20 conformément à la roadmap |
| M23/M24 C2P et Copper RGB24 | Haute pour démo et 3D | Moyen/élevé selon chemin | Optimiser seulement sur mesures ; ne pas refaire le C2P existant |
| AMAL / S3b / multi-écrans / HAM8 | Spécifique | Élevé, non qualifié | Différer ; AMAL est une étude distincte, multi-écran un choix auteur |

M21 ne doit pas devenir une obligation de développer tous les jeux en 16+16 couleurs. Le moteur AGTM 256 couleurs reste utile sur un playfield unique. Le scrolling matériel simple-playfield mérite un essai discriminant dans M21, si autorisé : il peut profiter aux jeux 256 couleurs et réduire les copies de viewport, sans imposer de DPF. Aucun changement de roadmap ni d'ordre de réalisation décidé ici.

## 3. Audit M21 — constats et verrous

### 3.1 État du code et des contrats

| ID | Niveau de preuve | Constat et conséquence |
|---|---|---|
| DPF-01 | Source lue | [Open historique MC68020](../src/native/m19_p2d/M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s#L39-L41) teste d7 avec $0400 et refuse si non nul ; DUALPF confirmé par l'include graphics/view.h. Supprimer la garde seule ne crée pas deux bitmaps ; préserver le mode indexé actuel. |
| DPF-02 | Manuel actuel, architecture documentée | [Référence FR](manuals/AMOSPro_AGA_Reference_FR.md) : un seul écran privé Intuition ; Palette Set refuse DPF/HAM/EHB. Iff To Chunky refuse DPF. Cartographier tous les writers/readers (pixels, IFF, blocs, texte, captures, Bobs, C2P) et les pointeurs de page avant extension. Ne pas supposer que toutes les commandes deviennent compatibles. |
| DPF-03 | Source lue et contrat | [M19 S2g](M19_S2G_PLAYFIELD_NATIVE_0_15_0.md), [source](../src/native/m19_s2/M19_S2G_PLAYFIELD_MC68020.s#L378) : garde d'un seul viewport visible non-dual. Aga Sprite Playfield règle rang des sprites vis-à-vis du décor, ce n'est pas le DPF. La nouvelle géométrie doit avoir une qualification séparée ; les anciennes gardes ne doivent pas être supprimées aveuglément. |
| DPF-04 | Autodoc | ChangeVPBitMap cible vp->RasInfo->BitMap, pas une transaction atomique documentée de deux RasInfo. ChangeScreenBuffer porte un ScreenBuffer ; le Safe/Disp actuel ne peut pas être transféré au PF2 par hypothèse. Point d'arrêt de M21 avant toute promesse de swap double-PF. |
| DPF-05 | Autodoc | VideoControl V39 dispose des bases PF1/PF2 et sprites, et priorités PF/sprites. Palette PF1/PF2/sprites, base du pointeur et FULLPALETTE à qualifier ; ne pas réutiliser automatiquement les pens 17..31 des sprites pour PF2. Après changement de bases, refaire le viewport avant écriture couleur selon Autodoc. |
| DPF-06 | Audit de risque | ScrollVPort modifie les listes Copper à partir des offsets RasInfo. Le texte ne garantit pas timing sans tearing, ownership Intuition, Safe du PF2 ou coexistence Copper/sprites. Il faut qualifier affichage, rebuild/focus/Swap et bornes de fetch. Aucun patch de liste active ni reprise de S3a.3. |
| DPF-07 | Audit de risque | Un bitmap plus grand que le clip peut nécessiter marge de fetch, alignement, stride et bordures. Dissocier dimensions bitmap et fenêtre, utiliser dimensions effectives OS ; ne jamais déduire une allocation sûre des seules dimensions visibles. |
| DPF-08 | Historique source/AP20 | S3a.2 alpha.11 rapportait CORE 64042o (1492 libres), Bob 63322o, Sprite 32336o ; chiffres historiques, non recalculés pour alpha.14. Builder alpha.14 calcule tailles et distances RBSR/PC16. Préférer une unité indépendante avec liaison contrôlée et réserve de croissance mesurée ; vérifier l'image Runtime et Compiler réelle avant intégration. |
| DPF-09 | Audit documentaire | ARCHITECTURE.md commence encore par alpha.18, src/native/README.md par S1-P1g ; README.fr.md contient encore un plafond V39/40 dans la ligne Sprite, contredit par manuel FR 0.15 et FUTURE_LIMITS_OS_COMPATIBILITY. Prendre ROADMAP, règles sources en tête, tests/current, reçu alpha.14 et dist comme référence, pas ces en-têtes historiques. Corrections documentaires à proposer séparément, non réalisées. |

### 3.2 Faisabilité matérielle et OS (documentation, pas validation)

AGA dispose de huit plans au total ; jusqu'à 4+4 en dual playfield, plans matériels impairs/pairs, 16 indices par PF, zéro transparent pour la superposition. Pas deux écrans 256 couleurs. Le jeu peut séparer terrain, décor et acteurs matériels. Les bases palette sont à choisir et vérifier via VideoControl et DisplayInfo, pas par valeurs magiques ; privilégier un jeu de couleurs distinct du pointeur/sprites. Les règles de priorité sprite existantes doivent être conservées sur simple PF.

Documentation primaire/amigaOS :
- [Classic Intuition Screens — Dual-Playfield Screen Example](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens) : exemple historique d'un écran Intuition et d'un deuxième RasInfo/BitMap, suivi de MakeScreen/RethinkDisplay, démontage avant libération. **L'exemple historique limite sa manipulation directe de Modes aux ModeID dont le mot haut est nul** ; ne pas transposer naïvement au PAL explicite $00021000, ni en déduire 4+4 AGA validé.
- [graphics/view.h V39.34](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node05ED.html) : DUALPF $0400, PFBA, RasInfo.Next/RxOffset/RyOffset.
- [VideoControl V39/V40](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node0338.html) : bases palette, sprite, priorités et reconstruction ; pas de garantie de swap des deux PF.
- [ScrollVPort](https://developer.amigaos3.net/autodocs/graphics.library/ScrollVPort.html) : réinterprétation des offsets RasInfo ; réécriture V39 documentée, mais aucun temps de frame garanti.
- [ChangeVPBitMap](https://developer.amigaos3.net/autodocs/graphics.library/ChangeVPBitMap.html), [AllocDBufInfo](https://developer.amigaos3.net/autodocs/graphics.library/AllocDBufInfo.html), [ChangeScreenBuffer](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node039A.html) : bitmap de même layout, Safe/Disp, refus Intuition possibles ; aucune preuve d'atomicité PF1+PF2.
- [Compilation de documentation AGA, section Dual playfield](https://github.com/rkrajnc/minimig-mist/blob/master/doc/amiga/aga/RandyAGA.txt) : confirmation secondaire des 4 plans par PF ; à recouper avec les données DisplayInfo/NDK et la ROM utilisée au démarrage de M21.
- [M5 contrat Safe/Disp historique](M5_DB_SWAP_SYNC_DESIGN.md) : distinction des réponses DBufInfo et IDCMP ; ignorer ses anciennes instructions de branche et cible CPU. La version active reste main/MC68020.

Recommandation : un écran privé Intuition (pas deux écrans OS, pas de takeover), deux surfaces identifiées, propriétaire unique, composition chipset. Conserver graphics.library et intuition.library V39 minimum sans plafond, vérifier capacités et conditions par API, tester V39/V40 et 3.2 ; ne pas désactiver les gardes si le contexte n'est pas prouvé.

### 3.3 Budget mémoire théorique 320x256, sans suralignement ni métadonnées

| Surface(s) | Octets | Kio |
|---|---:|---:|
| Un PF 8 plans | 81920 | 80 |
| PF1 4 plans + PF2 4 plans | 81920 | 80 |
| Un PF 4 plans doublé + autre fixe | 122880 | 120 |
| Deux PF 4 plans doublés | 163840 | 160 |
| Deux PF 4 plans à 384x288, chacun doublé (stride théorique 48o) | 221184 | 216 |

Le buffer plus large est seulement un exemple de dimensionnement, pas une limite publique. Les tailles réelles devront inclure allocation et padding/fetch matériel, structures OS, sprites, caches, éventuels snapshots Bobs. Pas de gain FPS calculable avec ces seules tailles.

### 3.4 Plan proposé, non engagé

- M21-P0 : étude de faisabilité et matrice des chemins actuels ; modes DisplayInfo, NDK/Autodocs V39+, contrat d'ownership, rollback, AP20/PC16 et intégrité du socle ; examiner un scrolling matériel simple PF 8 plans en sous-étude indépendante (aucune commande publique). Point d'arrêt si aucune voie coopérative sûre.
- M21-P1 : preuve minimale ouverture/fermeture 4+4 PAL LowRes, deux bitmaps/rasinfo, mires et palettes distinctes, ordre de superposition et refus sans mutation ; aucun DB/sprite/Bob/Copper au départ. Cible de test, pas plafond arbitraire.
- M21-P2 : destination de dessin explicitement sélectionnée (PF1/PF2), primitives et palette par PF, clipping et coordonnées documentés ; contrôler les autres APIs : compatibilité par fonction ou refus propre. Aucune réinterprétation silencieuse des indices existants.
- M21-P3 : scrolling indépendant X/Y, bitmap plus grand que le clip, déplacements +/-1, 8, 16, diagonales, bords, saut et recentrage ; phase visuelle sans copies inutiles puis benchmark. Vérifier calculs de fetch/stride, focus, Copper OS ; ne pas imposer de buffer circulaire avant preuve.
- M21-P4 : un PF statique + un PF animé double-bufferisé en premier, seulement si ownership Safe/Disp et fermeture établis. Double buffering des deux PF ensuite uniquement si mécanisme coopératif et cohérence de génération prouvés. Un refus de présentation ne doit pas basculer le rôle des pages ; aucune libération sur seule attente VBL.
- M21-P5 : intégration progressive sprites (priorités, palettes, pointeur), Bobs (capture du fond par page/PF, Clear/Update/Swap), IFF/C2P/Copper si justifiés. Refuser les combinaisons non supportées sans casser single-PF. Pas de réouverture S3a.3. Vérifier tests existants sans modifier leurs octets.
- M21-P6 : régression complète, performance, manuel, décision de livraison distincte. Gates A source/CPU/CI (vraie liaison AP20, RBSR/PC16, ABI, canaris, échecs allocation), B Runtime, C nouveau vrai Compiler, PRG_STATE 0 séparé, D matériel distinct. Nouveau chantier uniquement sur accord auteur.

**Critères de sortie :** affichage et palettes exacts, scrolling sans décalage visible, aucun accès hors allocation, pas d'écriture sur page présentée, retrait avant libération, retour AMOS/pointeur correct y compris après perte de focus/Ctrl+C, mémoire Chip/Fast stable après cycles et hors journal, mode 256 couleurs historique non régressé. Mesures sur MC68020 14 MHz sans JIT (configuration effective documentée), cible PAL 20 ms/frame à étudier, pas une promesse de 50 fps.

## 4. M20 AGTM — preuves déjà disponibles

| Prototype | État réel | Résultat |
|---|---|---|
| [M20 P0](M20_TILEMAP_P0_HOST_MODEL.md) | 13 tests hôtes PASS, pas natif | Caméra et révision par page, dirty, 405 frames simulées |
| [AGTM BANK/TILE](AGTM_WINUAE_PROTOTYPES_2026-11-23.md) | Banque B PASS/C non testée ; tuiles B/C PASS | Sauvegarde/chargement DATA, FULL/SCROLL ×5,36 B et ×4,52 C |
| [Fine scroll](AGTM_FINE_SCROLL_WINUAE_2026-11-26.md) | B/C PASS du prototype AMOS | 1/8/16 px : ×5,59/5,30/5,42 B ; ×4,63/4,34/4,47 C ; 983040o comparés sans écart par mode |
| [Deux pages / dirty](AGTM_DB_DIRTY_WINUAE_2026-11-26.md) | B/C PASS du prototype AMOS | 70 swaps, 983040o comparés sans écart ; gain frame complet ×5,17 B et ×4,68 C |
| [CPU/Blitter/hybride](../tests/proto/agtm_prototype/README.fr.md) | Préflight/modèle hôte PASS, B/C non testées | Comparaison native non mesurée |

Deux pages/dirty Compiler : FULL FRAME 740 ticks et SCROLL FRAME 158 ticks sur 24 frames, soit 78,65 % de réduction ; 158/24×20 ms = 131,7 ms/frame SI Timer PAL 50 Hz (environ 7,6 mises à jour/s, sans logique de jeu ni Bob dans ce banc). Le CPU/fréquence/JIT et SHA installée ne sont pas attestés par les logs ; aucune assimilation à un A1200 standard. Il ne s'agit pas de scrolling matériel ni d'un moteur AGTM natif. Aucun gain du backend Blitter supposé.

M20 doit réutiliser la [spécification exploratoire](RPG_ENGINE_AGTM_V1_SPEC_DRAFT.md) sans la figer avant décision : carte indices Fast, tuiles planaires FICON8 ou équivalent, FICHIP staging optionnel, un lot natif MC68020 plutôt que N appels AMOS, caméras/révisions/dirty séparés par page, reconstruction si historique insuffisant, pen 0 opaque pour fond, masque pour overlays selon format. Comparer CPU direct, Blitter pré-stagé, hybride et éventuel scrolling matériel sur le même parcours et oracle de pixels ; coût de staging, trafic Chip, frame complet, mémoire, Bobs et Safe inclus. La spécification actuelle 16x16, 8 bits par index, limites 256 et 4 couches est exploratoire, pas un plafond logiciel définitif. Séparer logique de jeu et moteur AGA. Ne pas utiliser C2P pour des tuiles planaires par défaut.

## 5. Points transversaux et décision

Le [registre FUTURE_LIMITS_OS_COMPATIBILITY](FUTURE_LIMITS_OS_COMPATIBILITY.md) est le chantier distinct pour limites, V39+ sans plafond, provenance/ownership, piles et C2P ABI. Retenir ses exigences au fil de M21/M20 sans lancer une refonte générale. Ne pas modifier le CORE uniquement pour ajouter des features ; vérifier les marges exactes de la base post-0.15. Les anciens états alpha.15–18 et leurs essais exclusifs ne sont pas des travaux à reprendre. Une anomalie documentaire ne justifie pas un changement natif.

**Avis : conserver M21 puis M20, mais commencer M21 par une petite étude discriminante du chemin Intuition/graphics.library et du scrolling matériel, non par une nouvelle API publique.** Si l'OS ne fournit pas de voie sûre pour double-PF + DB, livrer ultérieurement seulement les combinaisons démontrées (sur accord auteur), sans contourner le système ni fragiliser la 0.15. M20 reste exploitable sur écran indexé même sans cette capacité. Ni code, ni test, ni CI volontairement déclenchée par l'audit ; aucune nouvelle preuve de fonctionnement ou de performance. Les priorités, sous-jalons, cibles et budgets sont des propositions de l'audit, pas des décisions de développement.
