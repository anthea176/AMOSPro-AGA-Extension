# G5-P2 — Géométrie AGAPIC, consommateurs Batch et palette

## État de qualification

**7 décembre 2026 — qualification CPU locale et CI PASS.** La [CI native 47931765114](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47931765114) / [job 147021774380](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47931765114/job/147021774380) est **SUCCESS** sur [`e43ebe69`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/e43ebe695bf0f3faf1af8415f3f6dcc64932e593). Elle reconstruit la même candidate RAM et confirme **656 contrôles publics, 122 Batch, 68 palette et 967 vérifications et scénarios G5-P1/P11**, soit **1813 dans l'agrégateur P2**. Les 526 lignes du journal final ont été relues intégralement, avec confirmation indépendante.

| Élément | Reçu courant |
| --- | --- |
| Base source de reprise | `main`, commit `5c68eef45f04a770762250bf0a2bbce8097fff84` ; [reçu G5-P1](G5_BOB_GEOMETRY_2026-12-07.md) |
| Parent G5-P1 intégral authentifié | 194956 octets, SHA256 `8f10883af53ecc9cf75df9dd78610c027f298ac180a7320e585a1794b93cf3b3` |
| Candidate G5-P2 | **194956 octets**, SHA256 **`d17fd3ef5ec4b6a28ff6c4119b528436f7b69285b3d923cf21162edffe01851d`** |
| Delta natif | **28 comparaisons CMP, 56 octets différents**, longueurs et labels identiques |
| Groupes modifiés | **CORE 145, Bob 248, îlot AGAPIC 249** uniquement |
| API / AP20 | **257 entrées, 118 noms, 119 signatures**, tokens et titre identiques à G5-P1 |
| Groupes conservés | Sprite 202 et LIFE 146 inchangés ; tous les autres groupes identiques |
| Liaisons conservées | Les deux CORE 145 → LIFE 146 aux offsets 0 et 4 ; offsets des stubs publics, tables de relocation et PC16 inchangés |
| Livraison | Source et bancs sur `main` ; candidate conservée en RAM, sans installation de Lib |

Les nouvelles exécutions utilisent **MC68020 / Musashi via machine68k 0.4.0**, avec les véritables octets AP20. AMOS Main et AmigaOS sont modélisés. Les noms de placements « runtime » et « direct » désignent les montages mémoire du banc ; ils ne constituent pas une exécution AMOS Runtime B ou Compiler C.

## Périmètre et routes réellement actives

Le plafond historique de 4096 était présent dans les six API AGAPIC, dans le peintre privé recopié par Batch et dans les deux lecteurs de palette AGAPIC v2. Corriger uniquement les six premières API aurait laissé Batch et Apply/Fade refuser des images devenues admissibles.

Les offsets ci-dessous sont les **offsets RBSR**, avant ajout des **34 octets** du dispatcher natif. Les numéros d'entrée sont ceux de la candidate G2384/G5, après les insertions d'îlots ; ils ne sont pas ceux de l'ancienne alpha.14.

| Commande publique | Entrée | Groupe | Offset RBSR | Source active |
| --- | ---: | ---: | ---: | --- |
| `Aga Image Draw` | 101 | 145 | 26198 / `0x6656` | [Draw v2](../tools/m16_agapic_v2_draw_emit.py) |
| `Aga Image Capture` | 103 | 145 | 28648 / `0x6FE8` | [Capture corrigée](../tools/m16_capture_emit.py) + [noyau scanline](../tools/m16_capture_r47_core_emit.py) |
| `Aga Bank Image Draw` | 105 | 145 | 30650 / `0x77BA` | [Wrapper de banque](../tools/m16_bank_api_r54_emit.py), délégué au Draw public |
| `Aga Image Region` | 109 | 145 | 31540 / `0x7B34` | [Region v2](../tools/m18_image_region_v2_emit.py) |
| `Aga Bank Palette Apply` | 138 | 145 | 50080 / `0xC3A0` | [Lecteur palette v2](../tools/m16_agapic_v2_palette_emit.py) |
| `Aga Bank Palette Fade` | 140 | 145 | 51382 / `0xC8B6` | [Lecteur palette v2](../tools/m16_agapic_v2_palette_emit.py) |
| `Aga Bob Batch` | 206 | 248 | 0 | [Batch](../tools/m19_bob_batch_emit.py), `backend_agapic` → `backend_image` privés |
| `Aga Bank Image Info` | 251 | 249 | 4 | [Info](../tools/m16_agapic_info_emit.py) |
| `Aga Bank Image Capture` | 253 | 249 | 1096 / `0x448` | [Capture versionnée](../tools/m16_agapic_capture_v2_emit.py) + noyau scanline |

Les inclusions correspondantes sont présentes dans [CORE source P2d](../src/native/m19_p2d/M19_P2D_UNIT142_EDITABLE.s). Les labels historiques `UNIT142` restent des identifiants de source ; le groupe courant est 145. [Le split S2r](../tools/build_m19_s2r_in_memory.py) extrait Info et Capture versionnée vers l'îlot actuellement 249, à partir de leur tranche source authentifiée. La capture publique v1 utilise `m16_capture_emit.py` et les identifiants AMOS Main corrigés ; l'ancien wrapper `m16_capture_r47_emit.py` n'est pas son fournisseur actif.

`Aga Pic Info` est distinct : il lit les fichiers FORM/ILBM de la famille IFF. `Aga Bank Palette Init/Capture` délèguent aux routines AGAPAL. Ces commandes ne deviennent pas des lecteurs d'image AGAPIC avec ce correctif. Le backend FICON8 de Batch, AGACBLK et `Aga Cache Blit` / AGPC spécialisé restent hors de ce delta.

## Contrat géométrique retenu

| Domaine | Borne ou règle | Portée |
| --- | --- | --- |
| Axes d'une image AGAPIC chargée | **1..65535** | Champs UWORD, dans Draw, Region, Info, Batch et Apply/Fade |
| Écran logique et rectangle capturé | **1..32767** par axe | Contrat public d'écran conservé ; le rectangle doit tenir entièrement dans cet écran |
| Origine de capture | X/Y non négatifs, rectangle inclus | Le noyau partagé vérifie aussi X, Y, W et X+W ; il ne suffit pas d'élargir le wrapper |
| Destination Draw/Region/Batch | **−32768..32767** | Coordonnées signées, clipping avant écriture ; pas d'extension de cet ABI |
| Rectangle source de Region | Coordonnées et calculs LONG, inclus dans l'image | Une origine source au-delà de 32767 est admissible si le rectangle tient dans une image UWORD valide |
| Aire d'image | **4194304 pixels**, conservée | Produit UWORD×UWORD exact en ULONG, comparaison de budget non signée |
| Payload AGAPIC | **16 Mio maximum**, conservé | Taille exacte, offsets et extrémités bornés ; limites distinctes des axes |
| Profondeur | **1..8**, conservée | Égalité avec l'écran sur les chemins qui dessinent ou appliquent sa palette ; aucune conversion implicite |
| Groupe RLE | 16 pixels ; au plus 4096 groupes par ligne | Compteurs et clipping actifs en LONG ; paquets de 1..128 groupes inchangés |
| Palette AGAPIC v2 | RGB24 complet, **2^Depth** couleurs | Index 0, offsets, format, padding et réservés vérifiés ; pas d'application implicite pendant Draw/Region |
| Fade | **1..255** trames | Interpolation 8.8 existante et dernière trame exacte, allocations/libérations conservées |
| Batch | **1..256** descripteurs | Capacité et format BOB1 de 20 octets par descripteur inchangés |

**65535 est une borne du format source, 32767 une borne du contexte d'écran et de capture.** Les calculs du consommateur permettent cette distinction : `65535×65535 = 4294836225` tient dans le résultat ULONG de `MULU.W`, puis le test `BHI` refuse les aires supérieures au budget. La table de lignes occupe au plus `(65535+1)×4 = 262144` octets. Les origines de groupe, les rectangles source et leurs intersections restent dans le domaine LONG signé. Le décodeur autonome `emit_rle_row_020`, qui conserve un plafond de 256 groupes, n'est pas appelé par ce peintre ; le chemin actif utilise `emit_clip_x_020`, le noyau 16 pixels et le noyau de fragments.

### Stride physique et Rows : capture et dessin ont des gardes distinctes

La capture exige un `BitMap.BytesPerRow` **pair, de 2 à 65534**, couvrant la largeur logique, ainsi qu'un `BitMap.Rows` UWORD au moins égal à la hauteur logique. Elle vérifie la profondeur réelle et les pointeurs des plans avant son encodage.

Draw et Region, y compris leur copie Batch, utilisent le **peintre CPU MC68020**, sans Blitter. Leur précontrôle historique exige un stride UWORD non nul, une largeur physique suffisante, Rows≥H logique et la profondeur attendue. Il ne contient pas la garde de parité présente dans Capture. **P2 ne lui ajoute pas cette garde** : le contrat des fixtures de BitMap OS valides reste un pitch pair, mais il ne faut pas annoncer que Draw refuse désormais tous les pitches impairs. La borne conservatrice **28670** du chemin graphics/Blitter Bob G5-P1 ne se transpose pas à ces accès CPU.

Le produit ligne×stride emploie `MULU.W` et tient dans LONG sous l'écran logique ≤32767. Le banc couvre séparément un stride physique 65534 à petite hauteur et Rows 65535 à petit stride ; il ne prétend pas allouer toutes les combinaisons extrêmes. Les buffers déclarés sont valides et disjoints. Les anciennes gardes non nul/non-sentinelle des plans ne sont pas transformées en une preuve générale d'allocation, d'absence d'alias ou de propriété de tout pointeur fourni par l'OS.

### Lecture de métadonnées et décodage des pixels

Draw, Region et le backend image de Batch décodent toutes les lignes une première fois avant Safe et les écritures, puis décodent de nouveau pour le rendu. **Info et Apply/Fade vérifient les métadonnées et la monotonie complète de la table des lignes, sans décoder les pixels RLE.** Une table invalide reste refusée par ces lecteurs ; un flux de pixels malformé sous une table cohérente ne constitue pas un refus obligatoire d'extraction de palette.

Le refus d'identité AMOS lorsque le numéro LONG de l'enveloppe diffère du numéro demandé fait l'objet d'un contrôle explicite du banc **Bank Image Info**. Ce contrôle n'est pas présenté comme une nouvelle preuve universelle d'identité ou de propriété pour tous les lecteurs. Les vérifications natives de mode, de profondeur, de banque et les refus propres à chaque API sont conservés.

### Batch n'effectue pas un rollback de toute la liste

Le précontrôle de tous les **descripteurs** précède le premier dessin. Une erreur de descripteur final laisse donc BACK intact. En revanche, la banque et le flux de chaque image sont vérifiés par son backend au moment de ce dessin : si la deuxième source est invalide, Batch retourne 0 après les écritures déjà effectuées par la première sur BACK. FRONT reste intact et aucun Swap n'a lieu. Il faut reconstruire le fond avant une nouvelle publication. C'est le [contrat Batch existant](M19_P23_BOBS_BATCH_CONTRACT.md), conservé et testé, et non une transaction globale de rollback.

## Construction et préservation de la chaîne source

[L'adaptateur G5-P2](../tools/m19_g5_agapic_geometry_source.py) authentifie par SHA256 quatorze fichiers fournisseurs/dépendances, puis réémet les composants dans des namespaces isolés. Leurs fichiers et modules historiques ne sont pas modifiés. Chaque émission ancienne complète doit correspondre exactement à sa tranche dans la candidate G5-P1 ; les labels et longueurs des émissions anciennes et nouvelles doivent être identiques.

Les instructions modifiées sont relevées au moment de leur émission source, sans production à partir d'un désassemblage ni recherche aveugle d'opcodes. Les copies de noyau capture et du Draw privé de Batch sont fournies explicitement à leur émetteur parent.

| Composants réémis | Comparaisons modifiées | Nouvelle borne |
| --- | ---: | ---: |
| Draw public + Region | 4 | 65535 |
| Capture v1 : wrapper + scanline | 8 | 32767 |
| Info | 2 | 65535 |
| Capture versionnée : wrapper + scanline | 8 | 32767 |
| Draw privé de Batch | 2 | 65535 |
| Apply + Fade | 4 | 65535 |
| **Total** | **28** | **16 capture / 12 lecture** |

[Le builder](../tools/build_m19_g5_agapic_geometry_link.py) exige la taille et le SHA complets du parent G5-P1 avant le delta, puis vérifie **56 octets différents** uniquement dans les groupes 145, 248 et 249. Le wrapper public Bank Image Draw est authentifié avec sa vraie règle PC+2. Les deux délégations BSR.L de palette vers AGAPAL restent authentifiées. Les cibles internes CORE→LIFE restent identiques, jusque dans leurs octets de site, et les déplacements publics PC16 restent égaux à ceux du parent.

Les services Bob G5-P1, les huit corrections Get P0a, le pont Sprite/Bob P11 et la queue du groupe Bob restent intacts. Le delta Batch est situé dans son préfixe image, avant `Aga Cache Blit`. Les capacités **64 objets Bob / 4096 IDs et entrées d'image**, le budget Bob **4 Mi pixels**, les banques/stages **16 Mio** et la sauvegarde B8 **2 Mio par page** ne sont pas élargis ; cette dernière borne concerne B8 et ne devient pas un nouveau budget AGAPIC.

## Bancs et résultats locaux et CI

| Preuve | Banc | État au présent reçu |
| --- | --- | --- |
| Réémission de la source, delta et AP20 | [Builder / adaptateur](../tools/build_m19_g5_agapic_geometry_link.py) | **PASS local et CI**, candidate SHA ci-dessus |
| Six API image publiques | [Banc public](../tools/test_m19_g5_agapic_public_cpu.py) | **656 PASS locaux et CI** |
| Batch public et copie AGAPIC privée | [Banc Batch](../tools/test_m19_g5_agapic_batch_cpu.py) | **122 PASS locaux et CI**, 61 par placement |
| Apply/Fade publics | [Banc palette](../tools/test_m19_g5_agapic_palette_cpu.py) | **68 PASS locaux et CI** |
| Régressions G5-P1/P11 | [Agrégateur unique](../tools/test_m19_g5_agapic_geometry_link.py) | **967 PASS locaux et CI sur P2** |
| CI P2 | [Workflow dédié](../.github/workflows/m19-g5-agapic-geometry.yml) | **Run 47931765114 SUCCESS**, source `e43ebe69` |

Le banc public a exécuté les deux montages runtime/direct, les cycles **4113×17 / 4 plans** avec capture **4097×9**, et **49×4113 / 8 plans** avec capture **17×4097**. Il compare le contenu capturé, les palettes v2, les modes de masque, les pixels réellement dessinés et tous les octets de padding. Les profondeurs 1..8, les axes chargés 32767/32768/65535, le crop source au-delà de 32767, les refus et les échecs d'allocation sont distincts. À la borne d'écran logique 32767, le banc capture le dernier pixel ; il refuse 32768. Il ne prétend pas avoir capturé chaque combinaison de rectangles maximaux.

Les 122 cas Batch passés localement et en CI couvrent versions 1/2, plans 1/4/8, images et écrans au-delà de 4096, sources d'axe 65535 réellement clippées et dessinées, masques, Safe, répétition, FLAGS=0, capacité 256, précontrôle des descripteurs et refus tardif de source. L'oracle compare tous les octets physiques des plans, FRONT et toutes les banques/enveloppes.

Le banc palette a exécuté 16 appels valides aux axes 32768/65535 dans les deux placements, quatre acceptations explicites d'un padding RLE malformé sous des métadonnées valides, deux Fade d'une trame, 44 refus et deux durées invalides. Chaque trame RGB32 est comparée à un oracle d'interpolation indépendant. Les services modélisés sont `GetRGB32`, `LoadRGB32`, `WaitTOF`, AMOS GetAdr et Exec ; les banques, les pages, les contrôles d'écran et les couleurs hors palette sont conservés. Le banc interdit toute lecture des octets RLE par ces lecteurs de palette et toute écriture CPU dans une banque ou une page.

### Portée exacte du garde mémoire Musashi

[Le support de test partagé](../tools/m19_g5_agapic_test_support.py) surveille les zones de pages, banques et temporaires, y compris leurs trous et canaries. La version épinglée de Musashi réalise des accès hôte de 32 bits pour certains `BFEXTU` / `BFINS`, même lorsque l'opérande logique contient moins de quatre octets.

L'exception du banc est limitée aux opcodes indirects par registre reconnus dans le **code natif fourni**, avec adresse effective, décalage et largeur décodés. Elle exige que l'étendue logique complète tienne dans le span déclaré. Pour un `BFINS`, les octets supplémentaires de l'écriture hôte doivent rester identiques. Les autres accès hors span sont refusés ; des compteurs distincts rendent ces exceptions visibles. **Cette garde prouve l'étendue logique et l'intégrité finale des données sous ce modèle ; elle ne qualifie pas les cycles de bus physiques du 68020.** Elle ne vaut pas validation d'allocations aliasées ou de pointeurs étrangers.

## CI et suites

[L'agrégateur](../tools/test_m19_g5_agapic_geometry_link.py) construit une seule candidate et exige les comptes **656 publics / 122 Batch / 68 palette**, puis les régressions **322 helpers / 68 gardes / 142 limites Bob / 2 cycles G5-P1 / 380 résolveur / 2 cycles actifs / 25 transactions / 6 commandes / 18 fermetures / 2 cycles mixtes**. Ces comptes ont tous été constatés localement et en CI sur la candidate P2 `d17fd3ef…`, pour un total de **1813 vérifications et scénarios CPU** avec les trois nouveaux bancs.

La fixture publique G4 exige historiquement un CORE identique à G2384, tandis que son banc de limites Bob exige le SHA complet du groupe Bob G5-P1. Ces préconditions restent intactes dans leurs fichiers d'origine. Le nouvel agrégateur conserve le parent P1 déjà construit en RAM pour obtenir uniquement les métadonnées de fixture. Il authentifie les deux images complètes, tokens, tailles, offsets, liens et services Bob inchangés à partir de l'offset 5220 ; il adapte le SHA de Bob248 dans une copie du reçu. **Les dix bancs de régression reçoivent et exécutent les octets P2**, jamais P1 à leur place. Aucun second build du parent ni affaiblissement des tests historiques n'est nécessaire.

[Le workflow](../.github/workflows/m19-g5-agapic-geometry.yml) a également exécuté avec succès les mappings CORE/LIFE et Sprite/Bob, le batch G2384, les **48 captures P0a**, le contrôle CPU et le contrôle final des fichiers protégés. Les contrôles de politique de livraison du projet restent des reçus distincts. La reconstruction utilise une copie simple `git archive` avec accès en lecture à la base Git ; aucun nouveau worktree ou branche n'est créé. Les résultats G5-P1 ont été rejoués sur P2, sans transfert automatique de leur ancien PASS.

### Reçu CI du 7 décembre 2026

Le [run 47931765114](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47931765114) et le [job 147021774380](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47931765114/job/147021774380) ont réussi leurs quinze étapes sur [`main e43ebe695bf0f3faf1af8415f3f6dcc64932e593`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/e43ebe695bf0f3faf1af8415f3f6dcc64932e593), tree `9dea5b1343e4a8f23e3a2cdff06c0a5ca2bb2c05`. Le marqueur final est émis à **23:29:40 heure de Paris** (22:29:40 UTC).

- `G5_AGAPIC_SOURCE_CHAIN_PASS` : parent G5-P1 complet BYTE EXACT, candidate **194956 octets / d17fd3ef…**, huit composants, **28 CMP / 56 octets**, **257 AP20 / 118 noms / 119 signatures**, CORE 145 → LIFE 146 aux offsets 0/4, PC16 690/682.
- `G5_AGAPIC_PUBLIC_CPU_PASS 656` : 64 captures, 250 Info, 124 Draw, 60 Region, 158 refus. Les quatre cycles étendus donnent les mêmes compteurs mémoire qu'en local.
- `G5_AGAPIC_BATCH_CPU_PASS 122` : 61 cas runtime et 61 direct. `G5_PUBLIC_AGAPIC_PALETTE_MC68020_PASS 68` confirme les trames RGB32, DDA, métadonnées et invariance des pages/banques.
- `G5_AGAPIC_REGRESSION_FIXTURE_PASS` : métadonnées P1 authentifiées, octets **P2 exécutés**, services Bob identiques après 5220 ; SHA Bob248 `ef90a5cc…` → `94907c43…` explicitement distingués.
- `G5_AGAPIC_GEOMETRY_CPU_PASS` : public **656**, Batch **122**, palette **68**, puis helpers **322**, pointer **68**, limits **142**, geometry_cycles **2**, resolver **380**, active **2**, transactions **25**, commands **6**, lifecycle **18**, mixed **2**. Total du banc groupé : **1813**, dont **967** régressions.
- Identité alpha.14, mapping Sprite/Bob **11**, banc G2384, **48 captures P0a** et contrôles finaux `git diff HEAD^ HEAD` puis `git diff HEAD` sur `dist/`, `tests/current/`, `tests/passed/` : **PASS**.

Le journal public expose **76 événements `bfextu_model_overfetch`**, **0 `bfins_model_overread`** et **0 `bfins_model_overwrite`** ; les étendues logiques et les données restent contrôlées conformément à la limite du modèle décrite ci-dessus.

[Politique CPU/livraison 47931764924](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47931764924), job **147021774579** : **SUCCESS**, sept nouveaux fichiers source contrôlés. [Documentation 47931764876](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47931764876), job **147021775281** : **SUCCESS**, API active 118 et ROADMAP 8826 caractères à ce commit source. Ces deux reçus sont distincts du banc natif.

**Gate A intégrale, AMOS Runtime B, véritable Compiler C et matériel/DMA D ne sont pas qualifiés par ce bloc.** Les anciennes preuves conservent leur périmètre. La Lib alpha.14 active, LAST_GOOD, ASC/ABK et tests historiques restent protégés. Aucun nouveau test manuel, chantier S3c/exclusif ou test Copper refusé n'est ouvert ici.

G5 global reste ouvert : capacités Bob, budgets, conversions/profondeurs selon famille, AGACBLK, banques/palettes et AGPC spécialisé demandent leurs lots propres. Une campagne B/C transversale unique reste prévue après traitement des dépendances ; ce correctif ne vaut pas promotion de la candidate.
