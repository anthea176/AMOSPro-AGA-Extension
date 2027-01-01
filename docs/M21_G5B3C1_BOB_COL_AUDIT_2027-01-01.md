# M21 G5B3c1 — audit de Aga Bob Col en DPF — 01/01/2027

**Audit et proposition uniquement.** Accord auteur limité à documentation et preuve sur main ; aucune implémentation, aucun changement de Lib/banc/archives.

## 1. Base et provenance

HEAD `d75febb0c3221d369bf1599fb6005e4c3ef99af5`. Active alpha.57G5B3B2 271268 o, SHA256 `355fac7362e4f639ff9435fdd3bbf5d155746631c4cc2dfaa5348e04f1dbd6bd`, blob `ecdee9f8d3ed1116e9ef949cd1d0484c4a6bbd7f`, 126 noms / 127 signatures / 283 AP20 ; groupe 280 53370 o. LAST_GOOD `99d6dd029f828e66bc14088e746a89d5f2405015`, ASC courant `ab9327a583233cfaf65134f90895b060ffa861e9`, Mixed Depth `889d895df8ae4c1da392f6e9d3ec702e123cc1d9`. Gate A source 20/20, post-bascule 25/25, B/C et visuel auteur PASS, D non testée. Voir [preuves G5B3b2](M21_G5B3B2_BOB_FLIP_2027-01-01.md).

Règles [EXTENSION_SOURCE_RULES](../EXTENSION_SOURCE_RULES.md) blob `f0f1d8c4f3244d8a0245c8e506cf865d0e17d1b7`, [reprise](NEXT_SESSION.md), skills AMOS et Amiga natif ; MC68020+ exclusivement, source vérifiée, pas de réassemblage du désassemblage. [Builder exact alpha.57](../tools/build_m21_g5b3b2_in_memory.py) blob `9f1d1935cbbbb2f830864853e4936e2e45863681`. Binaire local vérifié au SHA actif et structure AP20 inspectée ; aucun nouveau build lors de cet audit.

## 2. Matrice réelle alpha.57

Offsets décimaux relatifs au groupe AP20 280 ; base table 1398. Clés groupe/offset issues des stubs publics, cibles décodées des LONG relatifs. Le [gate de groupe](../src/native/m21/M21_ALPHA36_GROUP_GATE_MC68020.s) conserve la cible historique en absence d'owner DPF ; aucun changement mono-PF.

| Route | Stub AP20 | Clé hex | Entrée table | Cible | DPF effectif |
| --- | ---: | --- | ---: | ---: | --- |
| Aga Bob Col | 236 | 00FAA4C6 | 2254 | 1362 | m21_refuse_f_8 : LEA 8(A3),A3 ; D2=0 ; D3=0 ; RTS |
| Aga Bob Flip | 238 | 00FAA624 | 2262 | 52066 | m21_g5b3b2_flip |
| Aga Bob Planes | 240 | 00FABC52 | 2270 | 51986 | m21_g5b3b1_planes |
| Aga Bob Draw | 230 | 00FA7872 | 2198 | 46572 | G5B2 compose |
| Aga Bob Bank Free | 245 | 00FAEFE2 | 2302 | 52366 | wrapper G5B3b2 |

Col exportée signature `00,0,0`, stub exact `fe3100faa4c64e75`, D3=mode, pile AMOS A3 = B puis A, deux LONGs consommés même en refus. **Risque actuel : 0 signifie aussi route non raccordée en DPF.** Contrat mono-PF public documenté : 1 collision, 0 pas de collision, -1 invalide. Vérifier ABI exacte et conserver D2=0, D3 signé ; D0-D1/D4-D7 et A0-A2/A4-A6 restaurés, A3 avancé de 8, SP équilibré. Aucun token ajouté.

## 3. Contrat proposé (à valider)

`_C=Aga Bob Col(_A,_B,_MODE)` ; IDs distincts 1..64, actifs et valides (bank/image et stamps/epoch courants). Mode 0 = intersection de rectangles visibles demi-ouverts ; mode 1 = intersection de pixels opaques des deux AGBO. Retour -1 sur ID/mode invalide, slot stale, owner/PF1 DB/Safe/poison invalide, résolution/alloc/refus de source ; 0 seulement pour non-collision de deux objets valides, 1 pour contact. Contact bord-à-bord n'est pas collision. PF2 sélectionné refus -1 proposé, comme les setters géométriques G5B3 ; mono-PF inchangé. READY autorisé (lecture métadonnées et sources), pas de mutation du snapshot. L'état testé est celui des enregistrements courants, pas des pixels déjà affichés.

Positionnement DPF top-left X/Y inchangé : pas de hotspot soustrait, même signé. Le rectangle source a W/H invariants en H/V/HV. Intersection écran et limites globale + individuelle, origine signée. Planes, Priority, ordre de superposition et pen 0 opaque ne modifient pas la collision ; masque absent = image opaque entière ; masque présent = bits MSB-first. Pas de test d'occlusion PF2. Mode 0 ignore le masque. Mode 1 inverse localement les coordonnées source (u,v) : H = W-1-u, V = H-1-v, HV les deux ; ne jamais inclure les bits de padding. Les deux origines sont indépendantes.

## 4. Delta technique

- [G5B2 render](../src/native/m21/M21_G5B2_RENDER_MC68020.s) : `g5b2_slot_live` valide epoch et stamp (frame A3 +96), `g5b2_current_slot` index à +108, slot 32 o, owner slots à 860. [G5B3a](../src/native/m21/M21_G5B3A_ORDER_CLIP_MC68020.s) : `g5b3a_context` contrôle owner PF1 DB/live/poison, puis `g5b3a_clip` intersecte les deux limites et publie rect absolu +44..56 d'une entrée de 64 o. Réutiliser ces routines avec frame privée compatible (ou helper isolé démontré byte-identique pour chemins existants).
- Valider les deux IDs **avant** de conclure à une collision/non-collision, y compris si l'un est entièrement hors écran. Stage toutes banques distinctes avant de résoudre leurs descripteurs (comme Draw), sans sélectionner une nouvelle banque publique. Vérifier chaque registration puis stage via `DPF_BOB_P2B_RESOLVE_ENTRY`, ensuite `DPF_BOB_EXPLICIT_IMAGE_RESOLVE_ENTRY` (D3 bank, D0 image, A1 descripteur 36 o). [Symbols source](../tools/hwarf_dpf_bob_emit.py) et [résolveur explicite](../tools/m19_p0j_explicit_image_resolve_emit.py) ; [format](../tools/m19_p0d_bank_image_resolve_emit.py) : +0 planes, +4 mask, +8 W, +12 H, +16 stride, +20 profondeur, +24 bytes/plan, +28 allocation, +32 taille. Le résolveur exige bank déjà staged et valide les spans. Ne pas dereferencer un pointeur AMOS brut non vérifié. Recheck les deux epochs/stamps après tout stage et avant lecture.
- Recommandation : **ne pas matérialiser une variante Flip pour une collision**. Lire le masque original validé et transformer u/v à la volée avec les modes owner à 4164 (G5B3b2). Aucun bloc Chip de variante, aucune modification du cache Flip, mode 0 sans parcours pixel. Le staging AGBO existant peut créer/remplacer du cache Chip et attendre le Blitter, donc ce n'est pas une garantie de zéro allocation ni de zéro appel OS ; pas de blit sur les surfaces, pas de capture/restauration, pas de swap. Échec staging : -1 ; les caches valides déjà préparés restent selon le contrat existant (pas de promesse de rollback global des caches de banques). Vérifier que la banque sélectionnée ne change pas. Pas de nouveau registre persistant.
- [Noyau M19 P2a](../tools/m19_p2a_collision020_emit.py) : deux descripteurs de 40 o, demi-ouvert, mask opaque, validation stride/borne, boucle BTST ; ancien MAX_SIDE=4096, version G5 wide source-pinnée [geometry](../tools/m19_g5_bob_geometry_source.py) 32767, stride <=4096, MAX_PIXELS AGBO 4 Mi pixels. Ne pas recopier le wrapper M19 `m19_p2a_collision_query020_emit.py` (dépend du State mono-PF et hotspot/P1d). Adaptation source MC68020 de la géométrie/pixel, vérification des deux descripteurs avant early-out, coordonnées transformées avant calcul d'offset ; MULU.L ou bornes 16 bits prouvées. Toutes les adresses de lecture restent dans le span mask validé. Préserver la limite AGBO effective, pas de plafond arbitraire 4096.
- Builder conditionnel G5B3c1 après G5B3b2, **seule entrée route 00FAA4C6 autorisée** et append du noyau à groupe 280 ; avant append, groupe préfixe 53370 o identique hors LONG de destination offset 2258–2261 ; si refactor nécessaire, audit byte-diff renforcé et approbation séparée. Tous autres groupes, tokens, signatures, tailles owner (8324), mono-PF et registres inchangés. AP20 MAX_UNIT_BYTES 65534, marge brute 12164 o avant delta (les contrôles PC16 et source-index Compiler restent requis ; marge brute n'est pas garantie de liaison).
 
## 5. Coûts estimés, non mesurés

| Ressource | Estimation cible |
| --- | --- |
| Owner persistant | +0 o |
| Scratch | deux entrées 64 o + frame privée compatible indices et epoch : ~256–384 o, pile des appels imbriqués à mesurer |
| Chip | +0 pour collision/Flip ; cache AGBO staged éventuellement variable, coût existant distinct |
| Groupe/code | ~1–2 Kio à confirmer (noyau historique ~764 o + wrapper), aucune nouvelle API |
| CPU mode 0 | validation + stage/résolution de 2 slots, intersection O(1) après résolution |
| CPU mode 1 | O(surface intersection) pire cas ; arrêt premier hit ; opaque/opaque raccourci possible après validation |

Ex. intersection 32x32 : au plus 1024 pixels, <=2048 lectures de bits de masque ; 64x64 : <=4096 pixels, <=8192 lectures ; pas une mesure de cycles. Ne pas annoncer de FPS ; mesurer 68020 cycle-exact et matériel si besoin. Le coût d'un cache froid AGBO peut dominer.

## 6. Matrice de qualification proposée

- Gate A : reconstruction parent exacte, double build, SHA/PC16/AP20, 126 noms/127 sig/283 groupes inchangés ; oracle pixel indépendant en Runtime/direct. Rect disjoint/bord/corner/overlap, source opaque pen0/mask trous/masques complémentaires ; mêmes/sources distinctes, 4x4 flips, largeur 1/15/16/17/31/32/33 et axe >4096 sous AGBO valide, X/Y négatifs et proches limites, hotspots signés ignorés, clipping écran/global/ID et rectangles vides. Plans 0/255, priorité et sélection indépendantes. ID même/inactif/stale/0/65, mode hors borne, PF2, sans DB, poison, READY. Deux banques, staging froid/chaud, échec alloc injecté, mutations bank/epoch et Free/Close/End ; aucun write page/snapshot/Flip cache, pas de swap, ABI/SP. Régressions G5B3b2/b1/a/G5B2/G5B1/G5A2/G5A1/scroll et historique mono-PF.
- Gate B/C après autorisation de bascule : ASC prototype indépendant, motifs asymétriques, deux bobs et positions contrôlées, collisions attendues 1/0/-1, affichage distinct compatible flip/limites ; 4 configurations de profondeurs dont 1+4 et 4+1, 2 pages, READY, refus, logs séparés, Chip/Fast et fermeture. Compiler **sans Include Error Messages**. Compteurs précis à figer après contrat, aucun ASC créé aujourd'hui.
- D / endurance / mesure cycles : séparées, non testées.

**Décision demandée :** valider G5B3c1 uniquement, y compris retour -1 des refus DPF, PF2 sélectionné refusé et lecture du masque original avec transformations de coordonnées (pas de cache Flip supplémentaire). Source/prototype et CI seulement sur main ; Lib active, LAST_GOOD, banc courant et archives intacts jusqu'à autorisation distincte. G5B3c2 Auto Update, G5B3d Del/Ins et sprites G5C restent séparés.
