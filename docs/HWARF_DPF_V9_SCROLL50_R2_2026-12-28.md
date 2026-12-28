# HWARF V9 R2 — priorité VBL et copie optimisée
Date 2026-12-28. Candidate MC68020 `0.15.0-alpha.38SCROLL50R2` activée sur main avec accord explicite auteur.
Parent historique exact alpha.37DPF2G ; première candidate alpha.38SCROLL50
figée au commit 1104177be32339c020eae8ac5e597ba0ef17e2a5.
Active remplacée par les octets exacts R2 ; LAST_GOOD alpha.28 inchangée.

## Retour Compiler de V9 (auteur)
WinUAE PAL A1200 68020 cycle-exact sans JIT. Les enregistrements à 60 FPS
V8 (2026-12-27 21-41-10.mp4, secondes 8–20) et V9
(2026-12-28 09-47-03.mp4, secondes 16–28) ont été analysés par différences
pixelliques du cube et déplacement horizontal de la bande, doublons exclus.
V8/V9 : cube ~23,6/~23,6 FPS ; scroll 23,2/23,2 FPS
(278 déplacements d'un pixel en 719 intervalles de capture).
Pas de journal V9 récupéré, donc cause matérielle non confirmée.
V9 non qualifiée, pas de promotion.

## Correction R2
- AMOS 3.65 source +W.s : Add_VBL fixe Ln_Pri=100,
  VblIn exécute les routines AMOS avant retour Z=1.
  Le serveur R1 avait priorité 0 et rejetait tout raster >=32.
  R2 le place à 110 et remplace ce rejet par une échéance privée calculée
  Y - (64 + floor(octets planaires par bande / 16)), après validation
  de la marge minimale de 32 lignes. Pour 320x8x4, Y=228 : ligne 84
  exclusive. Cette marge conservatrice est une hypothèse à qualifier,
  pas une preuve de timing matériel.
- Copie 40 octets/ligne (320 Lores) : une paire MOVEM par ligne,
  conservation des registres, aucun DMA ni OS en IRQ. Autres largeurs
  alignées : copie générique par blocs de 16 octets + reste exact.
  Pas de nouvelle limite de résolution/profondeur, aucune modification API.
- Les swaps du cube ne touchent toujours pas la bande réservée ;
  aucune attente supplémentaire ni capture de poses. Un VBL peut publier
  sans qu'un swap du cube ait lieu.
- Journal fixe `HWARF_V9R2.TXT`, ouverture/fermeture dès lancement dans
  PROGDIR: (sinon répertoire courant, sinon RAM:). Marqueur STARTED,
  SOURCE_TAG HWARF_SCROLL50_V9R2, compteurs et FINISHED après sortie
  normale et fermeture AGA. Aucune écriture disque dans la boucle.
  Le nom ne dépend plus de Prg State. Un STARTED sans FINISHED indique
  une sortie n'ayant pas atteint le journal final.
- Les ressources et texte éditable V8/V9 sont conservés. Le binaire
  compilé doit être un nouvel exécutable V9R2 (pas l'ancien V8/V9).

## Gate A locale
- Reconstruction déterministe VASM 68020 + audit AP20 : PASS.
  126 commandes / 127 signatures / 283 entrées, deux Lib_Empty finaux.
  244920 octets, SHA256
  `7997d863911f71294eed797669f59d94b9bf54008233539ed0147bf286d3b49e`.
- Worker isolé : 1232 cas PASS, 212 octets ; 320x8x4 211 instructions
  émulées/tick contre 1065 R1 (-80,2 %), 1280 octets Chip écrits inchangés.
  MOVEM a un coût supérieur à une instruction simple ; le pourcentage
  n'est pas un gain en cycles, ni une mesure de FPS.
- Intégration : 208 pixels/frames, 32 Open/Close, 8 cycles AP20,
  400 champs indépendants dont 200 swaps, frontière raster, échecs
  et libération, exclusion bande : PASS.
- Préflight strict V9R2 : PASS statique. Politique CPU self-test 9/9.
- CI R2 52263716430 et 52263716432 PASS. B et D R2 non testées.

## Protocole d'essai (historique)
Importer V9R2, recompiler sous un nom distinct avec candidate R2 installée
dans l'environnement de test. Même profil WinUAE 68020 cycle-exact sans JIT.
Filmer au moins 20 secondes en régime établi, puis clic gauche pour quitter.
Récupérer HWARF_V9R2.TXT près de l'exécutable (ou répertoire courant/RAM:).
CUBE*50/TICKS et SCROLL*50/TICKS donnent les fréquences internes sur PAL.
Comparer aux fréquences visibles ; cible scroll ~50, cube >=23,6
(tolérance de capture). Si le compteur atteint 50 mais l'image ne suit pas,
investiguer la publication visible plutôt que l'IRQ. Si seul STARTED
est présent, vérifier la sortie normale/compilation exacte.
Activation autorisée par l'auteur le 28/12/2026 après retour Compiler et contrôle visuel.

## Résultats définitifs Compiler C — 28/12/2026

- [Journal original CRLF](evidence/HWARF_V9R2_COMPILED_2026-12-28.TXT), SHA256 `f0ecee25759cef9f788b19341f623129e8c5cbff2de7153342a754db0022b5d6`.
- PRG_STATE -1, ERR 0, STAGE 70, FINISHED ; 1216 ticks PAL, 24,32 s.
- CUBE 561 = 23,07 FPS ; SCROLL 1215 = 49,96 FPS (99,92 % de 50 Hz).
- V8 vidéo : 23,6 FPS cube / 23,2 scroll ; gain scroll +115,3 %, cube écart apparent -2,3 % (méthodes non identiques).
- Auteur : « pas de corruption graphique, je valide la R2 » ; autorisation de remplacer la seule Lib active sur main.
- [CI intégration](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52263716430) et [politique native](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52263716432) PASS avant activation. Runtime B spécifique R2 et Amiga physique D non testés.
- Lib active exacte `9ae691b594ec3a5ef6dc6f3f6a8934d54e3d7f86` ; LAST_GOOD alpha.28 et ASC Mixed Depth intacts.

Contrat Stop précisé : 1 si contexte existant, également si déjà arrêté ; 0 sans contexte.
