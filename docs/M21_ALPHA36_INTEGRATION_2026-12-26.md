# M21 alpha.36 — intégration (en cours, pas de Lib installable)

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

## Reste pour candidate alpha.36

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
