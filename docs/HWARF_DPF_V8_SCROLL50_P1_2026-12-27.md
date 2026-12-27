# HWARF V8 — scrolling indépendant 50 Hz, P1
27/12/2026 — demande auteur : V8, main uniquement, sans pénaliser le cube.

## Référence établie
- V8 compilée validée visuellement par l'auteur, A1200 PAL, MC68020 cycle-exact sans JIT.
- ASC de référence : `tests/proto/hwarf_cracktro/HWARF_INTRO_DPF_V8.asc`, blob
  `be2165f66fb1dd15b79fb85302908dcd763688cf`, SHA256
  `761dd978fcbf31aacb695ad902f8c02319aad6709471a4eb26e352dcf4a772d2`.
- Vidéo auteur 2026-12-27 21-41-10.mp4, 60 images/s : 5 fenêtres de 8 s.
  Cube/scrolling ~23 FPS (23,5 / 21,9 / 23,3 / 23,7 / 22,7).
  Mesure par changement des pixels, pas un compteur interne.
- DPF2G compilée : 200 scrolls / 201 ticks PAL = 49,75 FPS ; 200 quad+scroll /
  409 ticks = 24,45 FPS. Le scroll est déjà rapide sans cube.
- Lib active alpha.37DPF2G 242952 octets, SHA256
  `619c841a0cd2151819ea3615577ff6c92141052082a39319ed4de59c6f937c48`.
  LAST_GOOD alpha.28 SHA256
  `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`.

## Cause et architecture
Le texte et le cube partagent le même PF1 et le même Aga Swap dans V8.
Aucun décalage d'offset calculé à partir de Timer ne crée de nouvelles images :
il accélère les déplacements existants seulement. PF2 est scellé après
publication (corrections de corruption/souris). Il ne faut pas rouvrir ce grant.

P1 : worker CPU MC68020 indépendant pour la bande de texte PF1, destiné à
un serveur VBL Exec. Le PF1 visible de DPF2G est fixe ; les deux pages de
rendu du cube sont détachées. Le worker copie une fenêtre planaire depuis
un strip cyclique préalablement déphasé 0..15 ; pas de Blitter, pas de
WaitTOF, pas de mutation Copper ou PF2, pas de calcul de glyphes en IRQ.
L'offset avance d'un pixel à chaque invocation, modulo la période exacte.
Le texte éditable, les ressources, palettes, projection et quads de V8
restent la référence. Aucun cache de poses du cube.

## P1 réalisé
- `src/native/m21/HWARF_DPF_SCROLL_VBL_MC68020.s` : worker isolé, données
  fournies par le propriétaire. Pas de plafonnement 320x256 ; profondeur et
  strides paramétrés. Copie alignée en mots (fast path privé), quatre plans
  PF1 maximum matériel DPF, largeur non multiple de 16 à traiter lors du
  futur raccordement (masque bord ou refus explicite documenté du fast path,
  pas une restriction de l'API générale).
- `tools/test_hwarf_dpf_scroll_vbl_cpu.py` : assemble VASM -m68020, oracle
  pixel indépendant, 1232 cas (2 placements, 1..4 plans, 5 géométries,
  phase, wrap, désactivation, gardes, ABI, source intacte).
  Worker 138 octets SHA256
  `e379f7778788f0bcf310359850e0082227a7cb340bb3861e466f2d06a5e05236`.
  320x8x4 : 1280 octets écrits et 1065 instructions émulées par tick.
  Ce nombre n'est PAS un nombre de cycles/coups d'horloge ni une preuve 50 FPS.
- Native CPU policy self-test 9/9 PASS. DPF2G active, LAST_GOOD et V8 intacts.
  Ni nouveau token, ni Lib candidate, ni test AMOS exécuté pour P1.

## P2 obligatoire avant essai réel
1. Préparer le strip 16 phases depuis les pages AGBO déjà capturées par V8.
   Snapshot privé, allocations/offsets validés, source CPU Fast si disponible.
2. Intégrer le serveur Exec VERTB dans le propriétaire M21 ; retrait obligatoire
   avant Close/End/rollback et avant toute libération de source/destination.
   Ne jamais conserver de pointeur AMOS non possédé dans l'IRQ.
3. Réserver la bande PF1 : aucun dessin concurrent, aucune publication dirty
   ou repli full-copy ne doit écraser la bande. Refus si métadonnées/ownership
   manquants ; vérifier avant armement et sur tous les chemins de publication.
   Si le témoin écran/viewport devient incertain, désarmer avant libération.
4. Qualifier la fenêtre raster en PAL : la copie CPU doit finir avant le DMA
   de la bande (ligne 228 dans V8) ; aucun appel OS ou DMA concurrent dans l'IRQ.
   Vérifier focus, souris, sortie, Break, réouverture et échec d'allocation.
5. Contrat API à confirmer : `Aga Scroll Start(_BANK,_Y,_PERIOD)` (banque AGBO
   de pages opaques, largeur écran, hauteur des pages, période en pixels),
   `Aga Scroll Stop` (fonction 1/0), arrêt automatique Close/End.
   Aucune modification des signatures existantes ni des deux Lib_Empty finaux.
6. V9 dérivée de V8 : Start après initialisation complète ; cube direct
   conserve son rendu et Aga Swap. Plus de Bob Blit scroll dans sa boucle.
   Fades déclenchés par progression du compteur scroll, pas le compteur cube.
   Compteurs mesurés après Close sur HDD ; aucune trace par frame.

Objectif de qualification Compiler : scrolling 50 Hz et cube >=23 FPS
(non-régression baseline) puis >=25 FPS idéalement. Mesures séparées,
même profil et mêmes ressources. B/C/D et preuve réelle 50 Hz en attente.
