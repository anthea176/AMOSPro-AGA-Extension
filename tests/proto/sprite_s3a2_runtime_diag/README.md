# S3a.2 alpha.13 — diagnostic Runtime, pas une campagne de qualification

La bibliothèque active alpha.13 (180580 octets, SHA256 `776f8419df53e3648f0a69eee0e97ea1c2c176c8d8fffe078a220aa4e586671a`) et la campagne `tests/current/SPRITE_PUBLIC.asc` restent intactes.

1. Le dossier contient **SPRITE_DIAG.asc** et **AGSP_HOTSPOT_TEST.ABK** (le même blob de 8308 octets que dans tests/current). Aucune copie manuelle : utiliser le dossier directement après synchronisation de main.
2. Redémarrer AMOS avec alpha.13, Merge ASCII dans un programme vierge et lancer en Runtime. Aucun changement de Lib.
3. Renvoyer **RAM:M19_S3A2_DIAG_RUNTIME.TXT** intégral. Si le test est interrompu, garder ce journal partiel.

Le diagnostic reprend l'ASC exact, conserve les erreurs/compteurs et ne modifie ni les seuils ni les chemins AGA. Sur le premier refus du septième sprite, après l'appel réel : GfxBase, View/Viewport, table (pointeurs seulement), CopInit, listes Copper actives, quatre VideoControl GET et RGB 17..19. Le SHF résiduel n'est jamais suivi lorsque SHFCprList est nul. TypeOfMem aux deux extrémités, alignement, longueur bornée et vérifications d'identité ; observation en lecture seule hors Forbid, non atomique, pas une preuve d'allocation. VideoControl GET écrit uniquement les tags dans une banque scratch de 40 octets libérée immédiatement, et non le ColorMap. Les trois appels précédant SB_CHECK sont désormais distingués en cas d'erreur. Le stage 205 teste Bob 17 à (240,96), image 1 ; collision attendue 0/0. L'absence de ligne SB 205 dans le log original signifie une sortie préalable, pas un résultat de collision erroné.

AMOS : Lib Open/Lib Base/Lib Call/Execall/Areg, Deek/Leek selon le manuel AMOS Pro, chapitre 11.5 et annexe G. TypeOfMem -534/A1, VideoControl -708/A0,A1, tags GET identiques à la routine native. Source du garde : `src/native/m19_s3/M19_S3A2_POINTER_GUARD_MC68020.s`. La sonde ne désactive ni ne contourne aucun garde et ne confirme pas le premier branchement exact si le contexte a changé. Aucun changement des tests passés, de la Lib ou de LAST_GOOD. Préflight strict CI à relever ; pas de certification AMOS Runtime/Compiler de la sonde avant exécution.
