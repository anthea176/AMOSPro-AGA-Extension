# HWARF V9 — scrolling VBL indépendant (P2)
**2026-12-28 — candidate 0.15.0-alpha.38SCROLL50, non promue.**

Parent exact : alpha.37DPF2G (123 commandes / 124 signatures / 277 entrées AP20).
Candidate : 126 commandes / 127 signatures / 283 entrées AP20, 244828 octets,
SHA256 `7ec79eeee73cc78038498e2154ee2aa4457fc9b8ef493a12d662031cb922ca14`.
Les deux dernières entrées Lib_Empty et tous les anciens indices de tokens
sont préservés. Aucun changement de Lib active ni de LAST_GOOD.

## Contrats expérimentaux

- `Aga Scroll Start(BANK,Y,PERIOD)` : fonction numérique 1 succès / 0 refus.
  Snapshot privé de pages AGBO opaques, adjacentes horizontalement, de même
  largeur que PF1, même hauteur et même profondeur logique. Période en pixels,
  indépendante de l'alignement 16. L'appel réserve les lignes correspondantes
  du PF1 physique visible et démarre un serveur Exec VERTB.
- `Aga Scroll Position` : fonction numérique, offset du dernier pixel
  publié (0 au démarrage, modulo PERIOD), -1 si inactif.
- `Aga Scroll Stop` : fonction numérique 1 si arrêté, 0 si inactif.
  Retire le serveur avant de libérer son snapshot et rétablit la publication
  normale du PF1. Close/End et échec de swap désarment également le serveur.

Le fast path expérimental exige DPF progressif, PF2 déjà publié,
largeur alignée sur 16 et métadonnées dirty disponibles. La bande doit être
entièrement dans PF1 et suffisamment basse pour la copie raster ; Y minimal
conservateur = 96 + floor(octets planaires par bande / 16). Le tick tardif
(ligne >=32) est ignoré ; ce seuil n'est pas une garantie temporelle réelle.
Snapshot limité à 16 Mio ; allocation CPU publique, Fast si disponible.
Les autres commandes, modes et profondeurs DPF existants ne sont pas restreints.
Aucun DMA, appel OS, calcul de glyphe ni mutation Copper dans le worker IRQ.
Les swaps excluent la bande réservée, y compris le repli copie complète.

## Gate A local

- Reconstruction déterministe VASM 68020 et audit AP20 : PASS.
- Parent DPF2G reconstruit bit à bit ; contrôles de relocation des deux layouts.
- `tools/test_hwarf_scroll50_cpu.py` : PASS, 208 frames pixel IRQ,
  32 Open/Close et huit lifecycles AP20 ; late skip, stop/close, échec
  d'allocation, snapshot indépendant, exclusion bande et reprise du swap.
- Préflight AMOS V9 strict, zéro avertissement : PASS statique uniquement.
- CI : ajout des trois contrôles P2 au workflow DPF2A.

## Essai B/C demandé

Installer la candidate dans une configuration AMOS de test ; conserver la
bibliothèque active. Charger `tests/proto/hwarf_cracktro/HWARF_INTRO_DPF_V9.asc`
avec les mêmes ressources privées que V8 (logo, police/scroll, palettes, MOD).
V9 conserve le cube projeté en direct et son swap ; le scroll n'effectue plus
de Bob Blit dans la boucle cube. Tester interprété puis compilé, PAL A1200
68020 cycle-exact sans JIT, souris en mouvement, plusieurs passages du texte,
sortie et réouverture ; vérifier aussi les options compiler sans écran par
défaut et sans messages d'erreur. Le journal est écrit après fermeture
(`HWARF_V9_RUNTIME.TXT` / `HWARF_V9_COMPILED.TXT`) sur HDD.

Comparer les compteurs CUBE, SCROLL et TICKS : FPS cube = 50*CUBE/TICKS ;
FPS scroll = 50*SCROLL/TICKS pour la période V8 normale et hors erreurs.
Mesures à comparer à V8 (~23 FPS estimés), cible scroll 50 et cube >=23
(25 souhaités). Ces résultats ne sont pas encore mesurés sur WinUAE.
La synchronisation réelle, absence de scintillement et charge CPU restant à
qualifier, aucune promotion avant validation utilisateur.
