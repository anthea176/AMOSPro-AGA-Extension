# M21 alpha.36 — candidate publique en mémoire, activation non autorisée

Décision auteur : main uniquement, R5 PASS WinUAE, sans P5. Pas de remplacement
de l'alpha.35 avant accord explicite. LAST_GOOD alpha.28 et ASC inchangés.

## Contrat et géométrie

Signatures précédemment approuvées :
`_OK=Aga Dual Playfield Open(_W,_H,_COL1,_COL2,_MODEID)` ;
`_OK=Aga Playfield Select(_PF)`.
Deux palettes et profondeurs indépendantes 1 à 4 plans, 2/4/8/16 couleurs
par PF, sans modifier la voie single playfield 1 à 8 plans. Pen 0 PF2
transparent. Aucune résolution imposée par les mires R5. La validation
native lit les limites raster et MaxDepth de DimensionInfo pour les
deux modes réellement disponibles. Le nombre de slots DMA requis est
max(2*d1-1,2*d2) ; >6 exige Alice et Lisa. Les dimensions sont bornées
par les champs signés AmigaOS (32767) et la base de modes. Le contrôle
legacy actuel ne peut convertir en sécurité un ModeID dont le mot haut
est non nul (voir P1c / Intuition dualplayfield.c), et refuse ce cas.
Ce n'est pas une restriction aux résolutions testées ; les modes
étendus restent à supporter par un chemin documenté séparé, sans
troncature silencieuse. Les profils CPU ne prouvent pas la disponibilité
de ces modes sur une machine réelle.

## Première intégration privée AP20

- [Qualifier général](../src/native/m21/M21_ALPHA36_MODE_MC68020.s) :
  validation avant OpenScreen, puis au moment de publier le ViewPort ;
  pas de mutation du contexte ni de la base des modes.
- [Core PIC](../src/native/m21/M21_ALPHA36_CORE_MC68020.s) : qualifier,
  préparer, attacher, détacher, fermer, réutilisation P1b/P1c avec
  compilation conditionnelle ; les anciens binaires doivent rester identiques.
- [Builder](../tools/build_m21_alpha36_core_in_memory.py) : lien privé
  avec un groupe supplémentaire ; reconstruction exacte alpha.35,
  préservation de ses tokens, entrées et déplacements PC16, deux Lib_Empty
  finaux réservés. Aucun fichier Lib créé. Les groupes historiques 146 et
  250 sont presque à la limite du format AP20 (65534 octets).
- [Test CPU](../tools/test_m21_alpha36_core_cpu.py) : 64 profils géométrie/
  profondeur, 16 cycles de vie prepare/attach/detach/close, refus des modes
  invalides et fermeture attachée, contrôles ABI ; OS simulé.
  Build en mémoire 218692 octets, SHA256
  `6ec8b2e93cfb9aedd21d3542a9ad2fb6e3f2717c74d41a532a0c35f301fda94b`.
  Ces entrées privées ne sont pas encore des commandes AMOS.

## Plan initial de raccordement (historique)

1. Owner persistant AP20 et ancrage compatible avec le State historique,
   sans détourner les slots A5 d'AMOS. Hooks Screen Open/Close et End
   (y compris erreur de fermeture et retry).
2. Portage de R5 en owner contextuel, avec Safe/Disp, original PF1,
   rétention en cas d'incertitude et retrait des droits d'écriture.
   Palette PF1/PF2 indépendante et scroll sans code de mire.
3. Raccorder les deux tokens approuvés et les primitives sélectionnées,
   double buffer/Swap, palette, unsupported routes fail-closed ; ancien
   écran et ancien code mono-PF inchangés.
4. Gate A, puis ASC de qualification B/C 68020 noJIT, avec Include Error
   Messages on/off et Create Default Screen on/off ; tests mixte 1..8
   en mono-PF, tous les couples DPF possibles et modes OS disponibles.
   Démo HWARF uniquement après validation des commandes.
5. Présenter SHA candidate et CI, attendre autorisation de remplacement.

Aucun P5, aucun nouveau HUNK nécessaire à la suite de l'intégration.

## Intégration publique — candidate alpha.36, 26/12/2026

Autorisation auteur : terminer sur main, R5, sans P5, sans remplacer la Lib
active. 229508 octets, SHA256
`13891ac32b4fdefa01bf7b3ec21ccf73956200448a0511579a411d6970585774`
(candidat en mémoire, aucun fichier Lib ni ZIP publié).
[Builder autoritatif](../tools/build_m21_alpha36_public_in_memory.py).
277 unités AP20, 2 Lib_Empty finaux réservés, 125 lignes tokens y compris
dummy ; taille max groupe 65454/65534, PC16 max absolu 11968.
Toutes les entrées, signatures et corps natifs historiques sont conservés.
Les dispatchers des groupes publics ont leur LEA/ADDA remplacé par BRA.L
vers une garde contextuelle en fin de groupe : sans owner DPF on retourne
à l'adresse native historique, avec owner on sélectionne la route DPF.
Le préfixe de dispatch historique est rétabli **uniquement dans la vue
d'audit structurel** des déplacements, jamais dans l'image testée.
La vraie initialisation alpha.35 résout State à +$1A0 et End à +$38
relativement au début natif (les anciens offsets source +$1C2/+$5A
incluent le dispatcher de 34 octets). Anchor dans le groupe 146 à
State+64926, sans nouveau slot A5. Les slots 460/464 sont armés uniquement
si les deux callbacks historiques sont identiques et authentifiés ;
un ancien owner/End non reconnu fait refuser Open. Contexte Exec
576 octets, bibliothèques V39 ouvertes et fermées indépendamment ;
teardown incertain conserve mémoire, bases et droits d'écriture retirés.
Si le processus compilé quitte après teardown incertain, la durée de
vie du code callback n'est pas prouvée : ne pas forcer End, reset
du snapshot si fermeture non récupérable.

### API de cette candidate

- `Aga Dual Playfield Open(W,H,COL1,COL2,MODEID)` et
  `Aga Playfield Select(PF)` (fonctions entières, 1/0).
- Réutilisation des commandes `Aga Double Buffer`, `Aga Swap`,
  `Aga Blit Fill`, `Aga Blit Clear`, `Aga Blit Line`, `Aga Blit Quad`,
  `Aga Palette Set`, `Aga Palette Get`, `Aga Wait Vbl`,
  `Aga Screen Close`. Pen local, Palette Get invalide -1.
- Avant Double Buffer aucun droit de dessin. PF1 initialement sélectionné.
  Palette indépendante locale PF1 base 0 / PF2 base 16 (readback).
  AGA Alice+Lisa nécessaires au chemin palette 16, même à faible profondeur.
- R5 : PF1 double-bufferisé avec messages exacts Safe/Disp,
  observation Copper LOF/SHF, reconstruction conditionnelle ScrollVPort,
  vérification de la chaîne et des modulos. PF2 est une page de staging
  détachée, modifiable avant sa première publication. Swap publie PF2
  seulement sur le PF1 original ; ensuite PF2 est immuable et les
  échanges PF1 continuent. Même stratégie de restauration au Close.
  R5 n'a pas prouvé un Safe PF2 après affichage : aucun droit réattribué
  par simple VBL, pas de promesse de swap atomique PF1/PF2, ni de scroll
  public indépendant. Les deux pages PF2 sont conservées jusqu'au Close.
- Tous les autres tokens publics historiques sont refusés proprement
  en contexte DPF (dont bonus AGAPIC, Bobs, texte, fades, sprites, scroll).
  En mono-PF ce sont les routes historiques ; le portage HWARF et
  l'import du logo AGAPIC restent à compléter après qualification.
- Pas de plafond 320x200, 320x256 ou 4+4 imposé par le code ; le mode
  et la géométrie sont contrôlés par les limites OS et la capacité DMA.
  Les ModeIDs étendus (mot haut non nul) sont toujours refusés par
  la conversion legacy P1c ; ce n'est pas une limitation AGA.
  Les 16 couples de profondeurs ont été testés sur CPU simulé,
  non sur la base de modes réelle de tous les moniteurs.

### Gate A locale

- [Qualifier/core](../tools/test_m21_alpha36_core_cpu.py) : 64 profils,
  16 cycles lifecycle.
- [Owner](../tools/test_m21_alpha36_owner_cpu.py) : 32 couples depth/base,
  rollback, retry et lecture/écriture palette.
- [Draw](../tools/test_m21_alpha36_draw_cpu.py) : 768 appels, pixels,
  ABI et refus, sur 16 couples.
- [DB](../tools/test_m21_alpha36_db_cpu.py) : 32 profils depth/lace,
  Safe/Disp, reconstruction, défauts injectés.
- [AP20 public](../tools/test_m21_alpha36_public_cpu.py) : routes originales
  tracées, 224 refus de commandes non supportées, Open/Select/Palette/
  Close/End/retry et deux modèles de relocation.
- [AP20 DB public](../tools/test_m21_alpha36_public_db_cpu.py) : 6
  lifecycles complets DB/Close à partir d'un owner attaché, 2 sticky holds,
  Fill/Clear/Select/Swap réels au niveau instructions.
- [Mono-PF exact alpha.36](../tools/test_m21_alpha36_legacy_cpu.py) :
  704 oracles G1 et 218 appels Line/Quad, 1..8 plans.
- Reconstruction double identique, 2 entrées finales vides, tokens
  inspectés, aucune modification du slot actif ni de LAST_GOOD.
- OS mocké, pas de Gate B/C/D ni FPS mesurés.

### Banc unique WinUAE après autorisation de test

[ASC M21_ALPHA36_PUBLIC.asc](../tests/proto/m21_alpha36/M21_ALPHA36_PUBLIC.asc),
SHA256 `a633d8b04921675e3e94741ddc5e72dc500e0cc3717083632701ebdbc0bba381`.
ASC séparé de la campagne active, aucun remplacement de celle-ci.
AMOS preflight PASS. Test 18 DPF (16 couples à 320x200, puis 4+4
320x256 et 640x256), 704 swaps DPF, puis 1 ouverture mono-PF 256 couleurs.
Palette lue, transparent PF2 visible, PF2 write-after-publish refusé.
Le test ne contient ni Cls ni affichage console dépendant du Create Default
Screen. Project -> Merge ASCII. A1200 PAL cycle-exact 68020 noJIT, snapshot
jetable. Runtime B puis vrai AMOS Compiler C (Include Error Messages
Yes puis No ; Create Default Screen Yes puis No). Observer les trous
dans le PF2 orange, mouvement PF1 bleu derrière, absence d'artefact,
retour AMOS et relevés Chip/Fast par cycle. Logs RAM:M21A36_RUNTIME.TXT,
RAM:M21A36_COMPILED.TXT (renommer entre variantes de compilation).
Attendus RESULT 1, ERR 0, OPENED 19, CLOSE RETURNED 19, SWAPS 704.
La valeur CLOSE RETURNED mesure le retour de l'instruction, pas le
succès OS ; les reopens et relevés mémoire sont nécessaires.
Si un mode refuse, noter CASE/STAGE, ne pas forcer les paramètres.
En cas de blocage/ownership incertain reset du snapshot. Aucune
activation avant décision de l'auteur ; alpha.35 et LAST_GOOD préservées.

## Retour auteur — 26/12/2026 : Gate B FAIL

[Journal original](evidence/M21_ALPHA36_RUNTIME_FAIL_2026-12-26.TXT) :
Open OK, ERR 20 au premier Double Buffer (320×200 2+2), aucun swap.
Aucun PASS B/C transféré depuis R5. [R2 diagnostic](M21_ALPHA36_R2_DIAGNOSTIC_2026-12-26.md)
autorisé, alpha.35 et LAST_GOOD inchangées.
