# M21-G5C1 — Audit natif des banques AGSP en Dual Playfield
**01/01/2027 — Contrat proposé, aucun code ni bascule autorisés.**
## 1. Référence et portée
Source unique : `main` au commit `acf7568326d4f285e6b9675ea630fbacd01dc429`.
CI après enregistrement G5B4 : [documentation PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53180886146), [politiques/CPU PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53180886076).
Alpha.60G5B4 active, 273384 octets, SHA256
`01e59d6344dbdf820ec3297feda0ef1664d0d65b66110b93e034f724b157eaef`,
126 noms, 127 signatures, 283 entrées AP20. Builder source
[build_m21_g5b4_in_memory.py](../tools/build_m21_g5b4_in_memory.py)
(blob `0d83756f0da57d1689bf8eec8eac3d51356e04b9`).
Extraction passive du binaire exact ; aucun assemblage ou mesure nouvelle.
G5B4 A/B/C PASS, visuel RAS, D non établie.
Lib active (blob `59cf17b4d85850df9ad40aee58565c9b4183d250`),
LAST_GOOD alpha.28 (`99d6dd029f828e66bc14088e746a89d5f2405015`),
ASC actif (`ba516e05d176cfe46de1466c8bbd55a41bcd4135`),
Mixed Depth et archives ne changent pas.
Règles intégrales déjà lues, blob inchangé `f0f1d8c4f3244d8a0245c8e506cf865d0e17d1b7` ; skills AMOS et Amiga natif et prompt de reprise appliqués.

## 2. Matrice réelle de dispatch alpha.60
Offsets décimaux du groupe AP20 280, y compris préfixe 34 octets.
Clé = group 203 ($CB) <<16 | offset natif ; table base 1398.
L'offset cible = 1398 + déplacement signé LONG lu à table+4.
Le gate groupe203 est actif (BRA.L à +18) ; mono-PF sans ancre DPF
garde le target natif historique. DPF possède actuellement uniquement
ces refus génériques : instructions dépilent sans action, fonctions D2=0
D3=0, y compris Palette qui devrait renvoyer -1 en cas de refus selon API.

| Route AMOS | Signature | Stub AP20 | Clé | Table | Cible refus | A3 octets | Entrée mono-PF |
|---|---|---:|---|---:|---:|---:|---|
| Aga Sprite Bank N | I0 | 168 | 00CB0000 | 2014 | 1372 | 0 | agsp_s1_select_body |
| Get Aga Sprite I,X1,Y1,X2,Y2,Transparent | I0,0,0,0,0,0 | 170 | 00CB0008 | 2022 | 1386 | 20 | agsp_s1_get_body |
| Aga Sprite Bank Free(N) | 00 | 176 | 00CB18E8 | 2046 | 1276 | 0 | p2i_bank_free |
| Aga Sprite Hotspot(I,X,Y) | 00,0,0 | 188 | 00CB1900 | 2094 | 1362 | 8 | s2h_hotspot |
| Aga Del Sprite(First,Last) | 00,0 | 190 | 00CB7038 | 2102 | 1352 | 4 | s2i_delete |
| Aga Ins Sprite(I,W,H,Depth) | 00,0,0,0 | 192 | 00CB703C | 2110 | 1282 | 12 | s2i_insert |
| Aga Sprite Palette(I,Pen) | 00,0 | 194 | 00CB7040 | 2118 | 1352 | 4 | s2i_palette |

D3 porte le dernier argument LONG ; A3 consomme les précédents en
ordre inverse. Les deux instructions n'exposent pas de retour AMOS,
bien que leur noyau utilise D3=1/0. Fonctions 1/0 sauf Palette RGB24/-1.
Aucun nouveau token/signature ; deux Lib_Empty finaux et mapping Compiler
inchangés ; vérifier les deux modes Include Error Messages en statique,
essai utilisateur compilé **sans** cette option.

## 3. Chemins source et écarts
| Source (blob main) | Constat |
|---|---|
| [BANK_PUBLIC](../src/native/m19_s1/M19_S1P1I_BANK_PUBLIC_MC68020.s) `639989441d701f04300855b1ed6f159ea431ae84` | Selection 12 o = A5, numéro, Cur_Banks $05EA(A5). Toute nouvelle tentative invalide la sélection précédente. Bnk.GetAdr 797, AGSP_I_OWNER/LIVE ; création du header 32 o via commit transactionnel. Aucune dépendance bitmap. |
| [GET_PUBLIC](../src/native/m19_s2/M19_S2D_GET_PUBLIC_MC68020.s) `bfee8801eb15481b48ff71d898bed83ee5f1d2b7` | Snapshot owner/numéro/payload/longueur/génération/flags 24 o ; State $01C8(A5) mono-PF, largeur/hauteur State, scratch + stage. Ne pas l'appeler tel quel en DPF. |
| [CAPTURE_PIPELINE](../src/native/m19_s2/M19_S2D_CAPTURE_PIPELINE_MC68020.s) `5dc6fa7416e5c44682606356a51ee2f2be4e3f11` | SCREEN_PREPARE mono-PF (8 plans, 256 couleurs et DB historique), puis AGSP_S2D_CAPTURE (descripteur 64 o), AGSP_S2D_REPACK_ONE, validator, AGSP_P1C_BANK_COMMIT. Reprendre noyau, repack et validation, remplacer seulement l'acquisition DPF et ajouter revalidation avant publication. |
| [PUBLIC](../src/native/m19_s2/M19_S2D_PUBLIC_MC68020.s) `be2529d36a9b6aeecb8abb52b900d0e89bb79101` | p2i_context lit ancien State+Screen/Gfx et cellule AGSI ; s2d_pub_bank/expect vérifient sélection et image Showable. p2i_bank_free peut drainer objets, et récupération après Close via bibliothèque ; ne pas appeler cette branche en DPF C1. |
| [ERGONOMICS](../src/native/m19_s2/M19_S2H_ERGONOMICS_MC68020.s) `7561f4f766ff32b6d208c07fbbffb0c724d0d23b` | Hotspot signed16, même valeur aucune génération ; s2d_pub_bank impose l'éligibilité historique (notamment 4 plans avec >=4 couleurs). s2h_no_registry est remplacé au build par s2j_no_active_registry et accepte un root global-only valide. |
| [AGSP_EDIT](../src/native/m19_s2/M19_S2I_AGSP_EDIT_MC68020.s) `b4822bac197cfa38fb5a279c172fe503b7a80996` | s2i_resolve (banque entière, même vide), s2i_context_stable (State/Screen/Gfx/cell), s2i_guard, plan/emit du payload détaché, S2I_C_AGSP_P1C_BANK_COMMIT avec guard post Lst.Cree. Palette est une **lecture de palette locale AGSP**, pas une lecture ColorMap/PF. |
| [Builder G4 Sprite](../tools/build_m19_g4_sprite_public_link.py) `ae313da280ca625cf9b09cebec5135f4cf511265` | Source réellement assemblée avec overlays S2/S3/G4 ; ne pas réutiliser des offsets de sources historiques non assemblées. S2j valide le root global-only, G4 généralise les dimensions ; conserver ces overlays. |

## 4. Contrat proposé : deux incréments et aucune DMA Sprite
### G5C1a — Métadonnées AGSP (6 routes)
- Même sélection unique canonique groupe203 que mono-PF ; pas de copie
  de sélection ni pointeur payload persistant. N=5..65535. Selection
  échouée invalide conformément au contrat, pas d'Erase. Bank crée
  uniquement un DATA absent ou sélectionne un AGSP validé.
- Palette(I,Pen), I=1..4096, Pen=0..15 ; retourne exactement $00RRGGBB
  dans les 48 o locaux, -1 si refus ; 0 valide (transparent/inutilisé ou
  noir opaque). Lecture sans DB ni sélection PF ; pas de lecture ColorMap.
- Del(First,Last) : inclusif 1..4096, supprime présents sans renumérotation,
  dernier ID laisse header 32 o valide ; zéro match refus. Ins(I,W,H,Depth)
  ID libre 1..4096 ; W=16/32/64, H=1..256, Depth=2/4, plans, palette et
  hotspot à zéro ; ne pas écraser. Garder les validations AGSP et
  commit détaché. Génération saturée refuse mutation ; ne pas changer
  le format v1, les flags, le nom/attribut DATA ni le comportement mono.
- Hotspot signed16 (-32768..32767), I=1..4096 ; même valeur succès
  sans bump, sinon +1, overflow refus. Conserver l'éligibilité d'image
  du chemin historique (notamment 4 plans vides non Showables).
  Ne pas étendre silencieusement le contrat des images vierges.
- Contexte DPF valide ancré (owner, A5, State legacy et epoch du contexte),
  indépendant de PF sélectionné, de page DB et de scroll ; aucune
  écriture bitmap/copper/ColorMap. Mutations refusées si registry actif,
  pending, étranger, inaccessible, incohérent ; autoriser root global-only
  uniquement si preuve de vide et ownership équivalente à S2j/G4, sinon
  refuser. Vérifier cellule AGSI versionnée, registre global, identité
  Cur_Banks et snapshot avant/après allocations, juste avant publication ;
  aucun « root absent » déduit d'un pointeur nul seul. Lecture Palette
  peut lire un snapshot valide même avec sprite actif (sans toucher DMA).
- Free(N) : C1a seulement preuve d'absence de ressources à drainer
  (aucun objet/pending/foreign), clear matching A5+Cur_Banks+N seulement,
  1/0, idempotent sans ressource, ne jamais effacer DATA ni changer
  sélection d'un autre N. Refus sans mutation si doute ; récupération
  et retraite DMA restent **G5C2** (contrat DPF conservateur, pas
  de changement du comportement mono-PF). Pas de création de root pour
  simuler une réussite, pas d'emprunt de canal 0 ou 1.
- Proposer alpha.61G5C1A après accord, Gate A puis accord de bascule,
  B/C et RAS avant G5C1b.

### G5C1b — Get Aga Sprite (une route ; audit final avant implémentation)
- Sélection PF1 ou PF2 via Aga Playfield Select existant. Capture **surface
  logique** du PF, jamais composite ou palette sprite matérielle;
  ne pas décaler les coordonnées avec le scroll d'affichage.
  PF1 = page inactive autorisée par Safe ; PF2 = surface statique
  détachée autorisée par grant existant (refus si PF2 verrouillé).
  DB live requis ; descriptors disjoints et même génération, mode
  et bitmap/pitch/planes réels, profondeur logique 2 ou 4 (pas de
  lecture physique des plans de padding). Refuser page PF1 READY/poison,
  PF2 non autorisé, pending non résolu, mode/selection instable.
  Pas de Swap ni attente VBL implicite ; WaitBlit puis revalidation.
- X2/Y2 inclusifs, X/Y non négatifs et rectangle entièrement dans la
  surface ; W=16/32/64, H=1..256, I=1..4096. Transparent = pen local
  0..(2^depth-1), jamais numéro ColorMap absolu. Les pens du PF2
  sont convertis via la preuve de base palette, pas par mélange PF1.
  [g3b_resolve](../src/native/m21/M21_G3B1_RECT_MC68020.s) valide grants,
  dimensions, disjoint et mode ; [m21o_palette_index](../src/native/m21/M21_ALPHA36_OWNER_MC68020.s)
  valide palette et base PF1=0, PF2=16. GetRGB32 (-900) seulement
  sur plage logique prouvée, conversion RGB24 exacte, snapshot stable.
- AGSP_S2D_CAPTURE: descripteur 64 o (jusqu'à huit plane pointers,
  palette RGB24, plans stage, palette locale, pitch, dimensions/depth,
  rectangle, transparent). Réutiliser la profondeur 2/4 résultat,
  0..3 / 4..15 couleurs opaques **distinctes RGB24** en ordre de
  première apparition, 16+ refus sans changement de banque ; opaque noir
  distingué du pen transparent. Repack et commit vérifiés, remplacement
  ID autorisé, hotspot initial zéro. Revalidation de sélection, bank,
  grants, génération, page et registre jusqu'au point de publication
  (même après Lst.Cree). Aucun payload/cache Chip retenu ; aucune
  mutation d'écran, palette, Bob, priorité, Swap ni DMA sprite.
- Ne pas autoriser Show, Off ou changement de couche DPF sur cette base.
  Ni PF2 dynamique/double buffer (G7).

## 5. Delta de construction et coûts (estimation, pas un build)
Groupe203 : 34668 / 65534 o, réserve brute 30866 o ; groupe280 :
55490 / 65534 o, réserve 10044 o. Groupe146 65504, groupe250 65398 :
pas de marge pour y ajouter les noyaux. Source-first : exposer les points
internes exacts groupe203 (symbol receipts assemblés et retirés de la Lib),
réutiliser les helpers communs et ajouter l'adaptateur bank-only au groupe203.
Gate existant groupe203 : transmettre la base native relocalisée au bridge
DPF, comme le gate Bob groupe250 (owner+624). Option proposée : champ
LONG supplémentaire à la fin de l'owner DPF (8332 -> 8336 o) uniquement
si nécessaire au bridge ; alternative sans stockage persistant à qualifier
au préflight. Aucun nouveau slot AMOS A5. Ne pas copier un ancien binaire.
Groupe280 : six puis un déplacement de table, adaptateur DPF, appels
indirects sur base relocalisée et offsets source vérifiés. Si champ ajouté,
inventorier aussi les seules constantes d'allocation/libération modifiées ;
pas de réécriture des routes mono-PF ni des autres targets. Tous les
changements anciens octets listés, assertions parent exact, taille,
PC16 et portée branches, compiler 127 signatures et table AP20 283.
C1a estimation 1–3 Kio code, C1b 2–5 Kio ; répartition précise et
PC16 à mesurer Gate A. C1a pile quelques centaines d'octets
(I_FRAME historique 448, G4 overlay 588 ; J_FRAME +84) ; édition
stage détaché exact S octets, pic ancien+stage+nouveau DATA (environ
ancien + 2*S, hors entêtes OS). Ins image incrément 48+48+(W/8)*H*Depth
= max 8288 o, limite payload 16 Mio. Palette/Hotspot/Free aucune
allocation image. Capture historique scratch 4120+128*W
= 6168/8216/12312 o, stage capacité L+96+W*H/2
(max L+8288). Nouveau payload en plus à la publication.
Réutiliser les tailles prouvées ou recalculer proprement, ne pas annoncer
de pic Fast mesuré ; allocation PUBLIC peut résider en Chip en absence
de Fast. Aucun coût par frame, Chip DMA ajouté = 0, cycle CPU non mesuré.

## 6. Tests et critères de passage
**C1a A** : reproduction déterministe parent ; diff limité, signatures,
AP20, ABI A3/D2/D3/préservation registres, garde mono-PF et tous G5B.
Sélection valide/invalide, banque étrangère et stale Cur_Banks, DATA
vide, insert 16/32/64, 2/4 plans, hauteur limites ; duplicate ID,
Del range/dernier, palette noire/-1, hotspot limites et idempotence,
génération saturée, root vide/actif/pending/étranger, Free matching/
non-matching ; allocation et Lst.Cree échoués, mutation/résélection entre
préflight et commit, ancien payload byte-exact sur refus, mémoire libérée.
**C1b A** : oracle pixels source, quatre couples PF1/PF2 4/16 couleurs ;
patterns distincts deux PF et pages, padding non lu, base palette
différente et basses composantes RGB24, transparent local, 0/3/4/15
opaques, 16 via noyau historique ou entrée synthétique (impossible avec
16 pens locaux et un transparent si ce pen est présent), bords/largeur/
hauteur, palier RGB identiques, Safe non reçu/identity/dirty/poison,
invalidité owner ou page et échec commit ; pas de lecture hors span,
ni écriture écran ni enregistrement DMA. Régression mono-PF 8 plans.
**B/C** seulement après accord de bascule : banc unique futur, quatre
combinaisons PF, lecture palette, IDs et refus vérifiés, avant/après
pages et couleurs + Swap/Close, DELTA CHIP/FAST, Runtime Prg State=1,
Compiler véritable Prg State=-1 sans Include Error Messages ; visuel
auteur RAS. Pour C1b, vérifier palette capturée et contenu planaire via
fixture/oracle AGSP, pas via Show DPF (toujours interdit). D matériel
non acquis ; pas de promesse DMA ou performance.

## 7. Décision
Valider **G5C1a** (6 routes metadata et Free sans DMA), puis audit de
capture **G5C1b** avant code. G5C2 (publication/retraite), G5C3
(géométrie/collisions) et G5C4 (priorité réelle avec G6) restent ouverts.
Seuls audit, roadmap et NEXT_SESSION sont mis à jour. Pas de source, builder,
binaire, ASC, banque, archive ni LAST_GOOD modifiés.
