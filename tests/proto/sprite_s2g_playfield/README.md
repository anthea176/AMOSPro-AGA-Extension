# S2g-P2 — campagne visuelle consolidée (alpha.4)

**Une seule démonstration à exécuter pour la prochaine preuve OS + rendu.** Les sondes intermédiaires V1/V2/V3 sont historiques ; ne pas demander de relance V3 isolée. Pas de nouveau token ni de nouvelle Lib à ce stade : le chemin de reconstruction doit être observé avant intégration native. L'auteur a confirmé que l'écart Fast V2 correspond au journal RAM:.

**Correction V2 :** `Next _ORDER` et chargement ABK par `Dir# S2g-P2 — campagne visuelle consolidée (alpha.4)

**Une seule démonstration à exécuter pour la prochaine preuve OS + rendu.** Les sondes intermédiaires V1/V2/V3 sont historiques ; ne pas demander de relance V3 isolée. Pas de nouveau token ni de nouvelle Lib à ce stade : le chemin de reconstruction doit être observé avant intégration native. L'auteur a confirmé que l'écart Fast V2 correspond au journal RAM:.
 mémorisé au démarrage, avant ouverture du journal RAM:. Journalise chemin, Errtrap et taille de la banque. Conserver l'ABK existante à côté du programme ; aucune génération de banque, aucune nouvelle Lib. V1 rejetée (erreur For/Next puis ERR22 après correction manuelle).

## Exécuter

- Même `dist/AMOSPro_AGA.Lib` alpha.4, 162432o SHA256 `7c68fb4ba1f903fe11a0c079b37d4f8d54a5a8dcc8bce96b6de4c791b5be9e1d`. WinUAE AGA PAL, 68030/JIT ON, snapshot avant le premier essai. V40.24 actuelle.
- Programme vierge : Project > Merge ASCII de [PLAYFIELD_PROBE.asc](PLAYFIELD_PROBE.asc). Utiliser la **banque existante** [AGSP_HOTSPOT_TEST.ABK](../../current/AGSP_HOTSPOT_TEST.ABK) (6836o, SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a`) dans le dossier courant avec l'ASC. Banque 29 libre, pas d'IFF, aucune autre ressource AGA active.
- Runtime, une exécution automatique. Quatre écrans, titre MODE 0/1/2/3. Trois glyphes 64x16 de la fixture connue, créés 3 puis 2 puis 1. Les trois colonnes du titre indiquent en vert les couches attendues devant le décor.
- Observer les glyphes traverser la bande opaque (pause 150 VBL à mi-bande), puis se recouvrir en dehors de la bande (125 VBL). Mode 0: aucun glyph visible dans la bande ; 1: couche 1 seule ; 2: couches 1 et 2 ; 3: les trois. Tous visibles hors bande. À la superposition, couche 1 devant 2 devant 3. Retour AMOS et curseur normal.
- Envoyer **RAM:M19_PLAYFIELD_RUNTIME.TXT**, SOURCE_TAG M19_PLAYFIELD_VISUAL_V2, et confirmer simplement si les 4 affichages correspondent. En cas de blocage, conserver le dernier journal et restaurer snapshot.

## Périmètre et résultat

Sur chaque écran neuf : GET initial PF1/PF2 4/4 ; SET PF2=mode+1 ; si MUST_REMAKE, MakeScreen puis RethinkDisplay avec garde du contexte. Pas de DB ni Swap pendant le SET/rebuild, pas d'IFF ni Copper utilisateur, aucune écriture directe OS ou registre matériel. Reconstruction **avant** allocation DB, sélection de banque et Show ; aucun rebuild avec sprite actif. Ensuite un DB et un Swap explicite pour présenter le décor et les textes, puis vérification GET/LOF, puis Show et nouvelle vérification. Aucun autre Swap dans l'animation. La preuve Copper non concluante n'est pas masquée : COP_WHY et COP_TRIALS restent journalisés. Le rendu discriminant permet de vérifier l'effet réel même si l'attribution de la LOF n'est pas possible. Le retour de chaque nouveau Screen Open à 4/4 vérifie la réinitialisation. Off explicites, Close, retour AMOS, Bank Free ; conservation banque en cas de cleanup incertain.

Attendu : TRIALS/APPLIED/POST_GET/DISPLAYS/SWAPS=4, OPENED/CLOSED=4, SHOWN/OFF=12, MOVED=624 (51*3+3 par mode), RESULT=1 ERR=0 CLEAN_ERR=0, VERDICT VISUAL_CONFIRMATION_REQUIRED. Ce verdict n'est pas un PASS visuel automatique. Le DB et un Swap après réglage sont inclus ; V39, changements avec DB actif, swaps répétés, sprites actifs pendant un changement, Compiler et matériel réel restent hors validation. Les écarts Chip/Fast avec log ouvert ne prouvent pas de fuite.

ERR 1..16 hérités du diagnostic OS ; 21 banque 29 occupée, 22 chargement fixture, 23 palette, 24 décor, 25 curseur, 26 Show, 27 priorité après Show, 28 animation, 29 DB, 30 Swap, 31 priorité après DB/Swap. CLEAN_ERR bits 1 Off, 2 curseur, 4 Close, 8 Bank Free, 16 Erase. En cas d'échec, ne pas reconstruire de nouveau pour masquer l'erreur.

## Historique

[V2 V40.24](../../../docs/evidence/M19_S2GPF_V2_V40_RUNTIME.TXT) : huit SET acceptés, huit MUST_REMAKE=1, huit restaurations logicielles, COP_WHY=5 ; aucun chemin immédiat retenu. PF1=4 conservé, PF2 bits 3..5. [V3 source historique](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/9551ed06d78e93c4c56299ca8f9d2f236c48cf14/tests/proto/sprite_s2g_playfield/PLAYFIELD_PROBE.asc) jamais exécutée. Le chemin de reconstruction est documenté par [RethinkDisplay](https://d0.se/autodocs/intuition.library/RethinkDisplay), [LVO Intuition](https://d0.se/autodocs/intuition.library), [VideoControl](https://d0.se/autodocs/graphics.library/VideoControl). Aucun changement natif ni IFF.

Ce prototype consolidé remplace la demande de test V3. L'ASC courant, la Lib alpha.4, son ABK et LAST_GOOD restent épinglés ; après preuve OS/rendu, implémentation MC68020, AP20, Gate A complète, puis une seule campagne fonctionnelle sur la candidate alpha.5. Pas de promotion implicite. Préflight V2 à relever ; le résultat V1 est historique.
