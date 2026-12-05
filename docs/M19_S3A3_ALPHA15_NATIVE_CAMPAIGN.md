# M19 S3a.3 — préparation de la campagne alpha.15

## État de départ

- Source qualifiée : [ea13ec2](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/ea13ec22f34442b13887e562c66dcc0e99a32ba7), [CI 47532371697 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47532371697).
- Image en mémoire SHA256 `9cd5fc7f9328fbdbb297a5866053be9f9aecbb8062fc630e46d3d26f9e6b583a`.
- Alpha.14 reste active, LAST_GOOD protégé. Aucune nouvelle Lib installable et aucun ASC actif modifiés.
- Reçu de préparation : `M19_ALPHA15_PREVIEW_PASS`, produit par la CI après reconstruction source exacte. Seul le titre de la future Lib change, les unités et tokens sont identiques. La CI du reçu doit réussir.

## Campagne unique prévue après autorisation d'activation

Le générateur source `tools/m19_s3a3_alpha15_receipt.py` conserve le programme classique exact de l'alpha.14 (rendu, palette, Bob/Sprite, cache après Erase, 6/7 sprites). Il ajoute une phase exclusive après fermeture du premier écran. Il génère les octets du futur `tests/current/SPRITE_PUBLIC.asc` et les vérifie dans un répertoire temporaire ; aucun second ASC n'est livré. L'ABK `AGSP_HOTSPOT_TEST.ABK` est inchangée. Réutiliser les banques 24, 29 et une banque scratch libre. Le marqueur futur est `M19_S3A3_EXCLUSIVE_V1`.

Pour chaque largeur 16, 32, 64, une nouvelle ouverture exclusive PAL 320x256x256 avec DB activé avant les sprites :

| Étape | Attendu |
|---|---|
| 410 | Sélection `Aga Sprite Exclusive(1)`, Open et DB réussis. Curseur masqué par le mode exclusif. |
| 411 | Six simples sur les paires hautes, deux simples AUTO rang 0, neuvième refusé ; visuel huit objets. |
| 412 | Quatre cycles de changement de frame, Flip, getters, collisions séparées avec Sprite/Bob, Bob Auto Update et vrai Swap. |
| 413 | Off des deux bas, Swap en Pair10, réarmement et retour des deux bas. |
| 414 | AMOS au premier plan pendant 150 VBL sans appel AGA, puis retour : aucun sprite privé parasite sur AMOS, pointeur normal ; même écran exclusif, Move puis Swap. |
| 415 | Off des huit, quatre attachés, changement de frame/Flip bas, cinquième refusé ; visuel quatre objets. |
| 416 | Close avec les quatre attachés actifs, retour AMOS/pointeur, getters absents ; ouverture suivante possible. |

Compteurs supplémentaires attendus : `EX8 3 EX4 3 EX_DB 12 EX_REARM 3 EX_FOCUS 3 EX_CLOSE 3 EX_VIS 12`. Les compteurs classiques restent ceux d'alpha.14. Aucun succès déduit d'un refus ni de la seule présence du titre. Conserver le premier code et l'étape d'échec. Pas de retry automatique d'une erreur incertaine ; le journal propriétaire reste protégé.

## Protocole natif

**Pas de test manuel demandé avant activation autorisée et reçu exact.** Ensuite WinUAE AGA PAL 68030/JIT ON pour B Runtime (PRG_STATE 1) et C vrai exécutable Compiler (-1). Vérifier que la Lib installée a exactement le SHA du reçu, relancer AMOS et réimporter le nouvel ASC unique, recompiler impérativement. Journaux `RAM:M19_S3A3_RUNTIME.TXT` et `RAM:M19_S3A3_COMPILED.TXT`. Noter version graphics.library, CPU/JIT et observations visuelles pour toutes les largeurs. Strict interprété 0 distinct. La fenêtre raster courte, les deux avancées VBL et les modèles CPU ne prouvent pas le DMA physique. Benchmark 68020 sans JIT après B/C, sans confondre cadence et temps CPU. D physique à faire séparément.

La reprise d'un journal sticky après publication incertaine et la fermeture pendant un contexte non prouvé restent volontairement non autorisées : conserver les allocations, ne jamais relancer aveuglément une opération destructive. La campagne prévue teste un retour de focus valide, pas une récupération arbitraire. Ni promotion LAST_GOOD ni publication de release automatique.
