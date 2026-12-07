# G5-P1 — Géométrie Bob étendue, candidate source en mémoire

## État de qualification

**7 décembre 2026 — source MC68020 émise, deux cycles publics étendus et 142 contrôles ciblés PASS locaux ; reconstruction fraîche BYTE EXACT PASS ; régressions P11 en cours. CI G5 non encore lancée.** Ce reçu concerne une candidate en mémoire, sans remplacement de la Lib alpha.14, de LAST_GOOD, des ASC/ABK ni des tests historiques.

| Élément | Valeur |
| --- | --- |
| Prédécesseur intégral authentifié | P11 `024bf4e91dc7c1d0af5690ef260f60a45a2b11067793aeb7a4d5d052dfe34ff2` |
| Candidate G5-P1 | **194956 octets**, SHA256 **`8f10883af53ecc9cf75df9dd78610c027f298ac180a7320e585a1794b93cf3b3`** |
| API et organisation | **257 AP20 / 118 noms / 119 signatures**, tokens et titre identiques |
| Seul groupe modifié | **Bob 248**, 63342 octets, **2192 libres** |
| Delta natif | **13 composants source, 36 comparaisons et une fenêtre de 60 octets ; 117 octets différents** |
| Préservation | Tailles et labels stables ; queue P11, correction L2, hooks P1b/P1d/P2b/P2c et huit corrections Get P0a conservés |
| Autres groupes | Sprite 202, CORE 145, LIFE 146 et tous les autres groupes identiques à P11 |
| Liaison | PC16 Sprite→Bob **310**, **16694** avec réserve de 16 Kio ; maximum public **6390**, inchangés |

Les preuves sont des exécutions MC68020 des vrais octets AP20. AMOS Main, AmigaOS et Blitter sont modélisés. Elles ne constituent ni une Gate A intégrale, ni AMOS Runtime B, ni véritable Compiler C, ni DMA ou matériel D. Les placements « runtime » et « direct » nomment les dispositions mémoire du banc CPU.

## Pourquoi modifier toute la chaîne

Le résolveur Sprite/Bob P11 acceptait les dimensions de l'écran courant, mais ses callbacks Bob traversaient encore des contrôles W/H≤4096 et stride≤512. Le même plafond existait dans la validation des masques, le staging complet, le précontrôle de frame, le peintre, le hotspot, le flip, les collisions Bob–Bob et l'insertion.

Un refus du helper hotspot pouvait devenir « entièrement hors champ », puis un résultat de dessin réussi sans appel graphique. Les nouveaux tests exigent donc des pixels effectivement modifiés au-delà de 4096 et des appels Blt*, en plus des retours de commande.

## Contrat géométrique

| Champ ou garde | G5-P1 | Justification / portée |
| --- | --- | --- |
| W/H logiques et W/H image | **1..32767** | Coordonnées et rectangles graphics en WORD signé ; clipping avant appel |
| Stride AGBO | **2..4096**, exactement `2×ceil(W/16)` | Image planaire compacte, padding de fin de ligne contrôlé |
| Stride physique destination | **pair, 2..28670** | Borne conservatrice des adresses et modulos OS/Blitter, expliquée ci-dessous |
| `BitMap.Rows` physique | **1..65535**, au moins H logique | UWORD, distinct de la hauteur passée à graphics |
| Profondeur | **1..8**, égalité image/écran pour ce chemin | Contrat existant conservé ; pas de conversion implicite |
| IDs et nombre d'images | **4096**, inchangés | Limite de capacité encore à traiter dans G5 ; ce n'est pas une dimension |
| Aire d'image | **4194304 pixels**, inchangée | Budget transactionnel des producteurs/validateurs, distinct des axes |
| Banque/stage | **16 Mio**, inchangés | Allocations, spans, générations et retenues toujours contrôlés |
| Sauvegarde B8 | **2 Mio par page**, inchangés | Copie des dimensions physiques ; une surface dépassant ce budget reste refusée |
| Objets Bob | **64**, inchangés | Capacité existante ; ne pas annoncer la clôture globale de G5 |

### Stride physique : pourquoi 28670

Le champ `BytesPerRow` est UWORD, mais cela ne permet pas de transmettre arbitrairement 65534 à graphics. La [source OS V40 `bltcopy.asm`](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/text/bltcopy.asm), blob `9114d59442ce6aaff4280cb2e7561ae58acf6c87`, calcule les adresses de départ par `MULS.W` (lignes 779–792), puis les modulos `stride−largeur` ou `−(stride+largeur)` (823–830, 947–958, 1096–1107). Certains chemins ajoutent un mot (918, 1059).

Avec les coordonnées et étendues validées, une ligne transférée occupe au plus 4096 octets, avec une marge de deux octets pour ce mot supplémentaire. **`28670 = 32768 − 4098`** maintient donc le pire modulo négatif dans le domaine signé 16 bits. Le produit signé stride×Y reste positif et représentable. Cette borne est **conservatrice**, dérivée de l'implémentation OS V40 ; ce n'est ni une limite intrinsèque AGBO ni le maximum optimisé pour chaque petit rectangle. Une garde dépendant du rectangle transféré pourra être étudiée séparément.

Les [Autodocs BltBitMap](https://developer.amigaos3.net/autodocs/graphics.library/BltBitMap.html) confirment les paramètres géométriques signés, les restrictions partagées par les wrappers RastPort et la responsabilité de l'appelant pour la sûreté des paramètres. `WaitBlit` reste obligatoire et contrôlé avant retour ou accès dépendant.

Le peintre refuse désormais explicitement un pitch impair. Les huit octets de `BTST/BNE` réemploient l'espace du contrôle redondant de borne haute de Rows : sa lecture UWORD garantit déjà ≤65535. Un NOP complète l'équivalence de longueur. La fenêtre entière de **60 octets** est réémise depuis la source ; tous les labels restent identiques. Les gardes Rows≥1 et Rows≥H logique restent actives. B8 conserve également sa vérification de pitch pair et sa validation des plans physiques.

## Construction et provenance

- [Adaptateur source G5](../tools/m19_g5_bob_geometry_source.py) : treize fichiers Python historiques authentifiés par SHA256, évalués dans des namespaces isolés, sans modifier leurs modules ni leurs fichiers. Chaque ancien émetteur est exécuté ; son variant est ensuite réémis intégralement.
- [Builder G5](../tools/build_m19_g5_bob_geometry_link.py) : reconstruit P11 par son builder historique et exige son SHA et sa taille complets avant toute substitution.
- Le corps P2d est reconstruit depuis ses émetteurs : **53890 octets**, SHA256 `b1b36ed6d5ad04d3129ca0947636b5dfa8529800f397b4bc9de01c1393018c1b`, préfixe de groupe **7038**. Chaque instruction ou fenêtre ancienne doit correspondre à la fois à cette chaîne source et à la candidate P11.
- Les comparaisons modifiées sont identifiées lors de leur émission source, sans désassemblage ni recherche d'opcodes. Les différences sont limitées aux 36 instructions déclarées et à la fenêtre du peintre. Les sorties anciennes/nouvelles ont exactement les mêmes longueurs et labels.
- Le garde SHA interne de l'émetteur P0j reste actif : ancienne émission `a91a0b99…`, variant G5 source `3ad79378…`. Aucun garde historique n'est supprimé.
- La candidate AP20 complète est conservée uniquement en mémoire. Les fournisseurs historiques, leurs reçus et les anciens bancs P11 restent inchangés.

| Composants source | Modification géométrique |
| --- | --- |
| P0b validation Make/No Mask + noyau020 | Axes 32767 |
| P0c staging de banque | Axes 32767, y compris les images non utilisées |
| P0d IMAGE + P0j précontrôle | Axes 32767, stride compact 4096 |
| P0d Safe sélectionné + P0j Safe explicite | Écran logique 32767 |
| P0d peintre | Écran/image 32767, pitch pair≤28670, Rows UWORD |
| P1b hotspot + P2b flip | Axes 32767 |
| P2a géométrie + noyau Bob–Bob | Axes image et écran 32767 |
| P1e repack/Ins Bob | Axes 32767, budget d'aire inchangé |

Les callbacks IMAGE et LOOKUP gardent les offsets de groupe **26246** et **25214**. Le peintre reste à **20508**, Safe explicite à **26376** ; aucun réadressage AP20 n'est nécessaire.

## Bancs et résultats

### Deux cycles publics étendus — PASS locaux

[Banc public G5](../tools/test_m19_g5_bob_geometry_cpu.py), vrais tokens de la candidate et services Bob/B8 natifs :

| Placement CPU | Écran / plans | Image capturée | Stage complet | Fermeture | Appels graphics | Lectures / écritures de page CPU |
| --- | --- | --- | --- | --- | --- | --- |
| runtime | **4113×17 / 4** | **4097×9**, stride 514 | 46350 octets | Close | **7** | **150184 / 123284** |
| direct | **49×4113 / 8** | **17×4097**, stride 4 | 295146 octets | End | **7** | **1381784 / 1151640** |

Capture Get, Make Mask, Ins Bob, staging intégral avec deux grandes images inutilisées, Set/Update, transparence, limites publiques, collisions rectangle/pixel Bob–Bob, Flip XY, deux pages physiques, Clear/Off et fermeture idempotente sont vérifiés. Les canaries et les fonds complets constituent l'oracle ; aucune allocation Bob ne reste après Close/End. Ins hors axe et allocation refusée préservent banque, pages et allocations antérieures. Le refus public **Ins 2049×2049** distingue le budget de 4 Mio pixels des axes admissibles ; banque, pages, contexte et allocations Bob/AMOS restent identiques. Ce dernier contrôle a été ajouté après les deux cycles complets puis qualifié par un nouveau prepare ; la CI exécutera le banc final complet.

Il n'existe pas de setter public Hotspot Bob dans ces tokens. Le banc fournit donc un hotspot AGBO de fixture **après** avoir vérifié Get/Mask et **avant** le premier staging ; seules sa génération et deux métadonnées signées sont modifiées. La lecture native, le placement, le flip et les collisions utilisent ensuite ce vrai payload. Ce geste n'est pas présenté comme une commande publique.

### Bornes ciblées — 142 PASS locaux

[Banc limites G5](../tools/test_m19_g5_bob_geometry_limits_cpu.py) : **20 cas IMAGE, 27 hotspot/flip/collision et 24 painter/Safe** sur chacun des placements **0x10000 et 0x50000**, soit **142 PASS**. Formats et registres de fixture sont déclarés, seuls AMOS GetAdr/Exec/graphics sont modélisés. Sont vérifiés 32767/32768, pitch28670/28672 et impair, Rows65535 à petite hauteur logique, spans, identité, génération, carry, ABI, canaries, pixels BACK et FRONT intact.

### Régressions P11 — en cours

[Entrée CI unique](../tools/test_m19_g5_bob_geometry_link.py) et [workflow](../.github/workflows/m19-g5-bob-geometry.yml) construisent une seule image puis exécutent ces deux nouveaux bancs ainsi que les régressions P11 historiques. Le SHA G5 attendu est explicite ; les anciens tests ne sont pas assouplis.

## Suite et limites

Ce bloc ferme les plafonds d'axes du pipeline Bob courant, sous ses contrats graphics et ses budgets existants. **G5 global reste ouvert** : capacités 64 objets/4096 images, budgets de mémoire, profondeur/conversions, AGAPIC, AGACBLK, Batch et banques/palettes demandent encore leur propre audit et qualification.

Alpha.14 active : `e968c76a…` ; LAST_GOOD : `a7ed96e9…`. Pas d'installation de candidate, pas de nouveau test manuel, pas de relance S3c/exclusif ou du test Copper refusé. La campagne B/C transversale unique reste prévue après résolution des dépendances.
