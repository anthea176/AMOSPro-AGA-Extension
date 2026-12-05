# M19 S3a.3 — échec alpha.15 et diagnostic

**Diagnostic V1 : échec avant animation** (journal SHA256 `425c4df5dc53852e3a2f62c8ac25fd1bffa129f836e2bf4446561426cea54f9a`). Création classique 7 RC1, stage311 RC0, CLASS_FRAMES0, EX_LOW_COUNT0. Bank Free/cursor RC1, Close Mouse X -1, trois banques libérées, Chip delta0, Fast -2304o journal encore ouvert. V1 regroupait getters et deux dessins/Swap successifs sans attente Safe ; le RC0 exact n'est pas isolé. V2 supprime les dessins de présentation (les pages classiques sont déjà effacées), journalise les quatre getters et l'opération précise en échec, et attend deux VBL après chaque Swap d'animation. Aucun retry ni changement de Lib. Le premier refus exclusif initial -206 reste à expliquer. [CI V1 native FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47552697339) : le nouveau test CPU ABK réelle n'atteint pas STOP dans le budget de 2M instructions ; le validateur parcourt chaque pixel des 30 images. Budget borné de 20M uniquement pour cette fixture, avec PC d'arrêt en cas d'échec ; cause exacte du dépassement encore non démontrée. Les tests existants restent inchangés. CI V2 à constater.

ASC diagnostic V2 : 19942 octets SHA256 `acbb5930875e6a9128b309049a39005b53e148b1f50e75b5313efb11c212918f`, blob `a38997d5ae9c03374bca2fda833983a9f7e7701e`. V1 reste disponible au commit [923ee9d](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/923ee9dd716edc4bd58bf5e56e9f506ff02a756d/tests/current/SPRITE_PUBLIC.asc).

**05/12/2026 — alpha.15 Gate B FAIL ; reprise diagnostic après audit Codex.** Journal Runtime original (2163 octets, SHA256 `d0dd6a6a89c2d29f310856eb456bad0bb710f15bbaa3b9664db6e42e7f6a92a8`) : PRG_STATE 1, CHANNEL_OK 216, PTR_OK/PTR_MIX_OK 3/3, EX WIDTH 16 LOW ID 7 RC -206, RESULT 0 ERR 411 CLEAN_ERR 1, trois banques retenues, Chip delta 0, Fast -19608. L'auteur observe une disparition du septième sprite en mouvement ; l'ancien banc éteignait le 7 avant la boucle 1..6 (cause de scénario établie, régression native non encore prouvée). Les banques conservées expliquent au moins 17232o de données ; pas une preuve de fuite native. Hypothèse prioritaire : refus temporel avant publication après WaitTOF (pré <=6, post <10), non établi par le journal. Asymétrie première acquisition / première publication refusée à examiner. Aucun élargissement de garde, aucune modification native ni promotion. **Seul ASC actif** devient le diagnostic court 16px, `M19_S3A3_DIAG_V1`, 19237o, SHA256 `23db9c8c17e9823a7911e5951dfc56308420a7abe3be6a43b5101c36a0296e3b`, blob `a4ca81a3af6d83bf4e0ce8863b07e2dc66004e75`. Ancienne campagne corrigée figée à [0f4293d](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/0f4293de8bbb67027ba7e5e1364dc0a45d77cff6/tests/current/SPRITE_PUBLIC.asc), reçu et builder originaux préservés. Lib/ABK/LAST_GOOD inchangées. Diagnostic : 100 trames des sept classiques, six hauts puis premier bas exclusif, trace lecture seule des structures Gfx/Copper après échec, code Bank Free et nettoyage séparés, pas de retry -211. La trace post-refus n'est ni atomique ni mesure du raster de publication. Nouveau test CPU : ABK exacte et coordonnées 16,200, injection ligne7 vs contrôle, deux relocations, recettes hautes modélisées bank30 ; ne pas assimiler à preuve WinUAE. CI à constater ; C/D suspendues. [Protocole](../tests/current/README.md).

La campagne complète décrite plus bas est suspendue ; elle reste une référence historique et sera reprise après correction et qualification.

**05/12/2026 — correctif ASC après échec de syntaxe AMOS.** Le reçu original de 31419 octets est historique : un `\n` littéral joint deux Print ligne 1185. L'ASC actif corrigé contient un seul LF à la place, 31418 octets, SHA256 `6d0ed6148ea0a656c80070f6c174c2fac2b8159a57d6daeafc803f7c520a1b37`, blob `cd10cd285ad857bae5b9bd2bc74169213b510c4b`. Le générateur reproduit exactement la correction ; le vérificateur authentifie le reçu original et le delta. Lib alpha.15, ABK et LAST_GOOD inchangées. Préflight et CI post-correctif à constater ; aucun PASS B/C/D. Réimporter l'ASC corrigé et recompiler.

**05/12/2026 — M19 S3a.3 0.15.0-alpha.15 : candidate de TEST active sur main (autorisation auteur « GO »).** [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47542253861), source exacte `ceb10eb4df15079e39fcce9c43a0ffcaa4178cd6`. [Reçu exact PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47544516058/job/145750003455) : 160 blocs Lib + 21 ASC recomposés, SHA256 recalculés indépendamment et blobs Git confirmés. Lib 244288o SHA256 `c7f0bd6ebaa159a9e051cb600bbf32be981f8dba937696c233a368c265fbe6eb`, blob `97f58878f6531250d540e4e6927e86e30796a8a0` ; ASC unique 31419o SHA256 `1aa3a2e40fb4856dc2fefacd52d7854ed9271ba5c2ba3216215e28c5c68df880`, blob `cc368a5c3fb1f64a6a1e17bfc7fd0a7b4507472e` ; ABK inchangée 8308o SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`, blob `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`. LAST_GOOD P2d-L2b protégée (136708o SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, blob `2809b4b409eea9e234df1b96bf2b08bd393d8c85`). 119 noms / 120 signatures / 252 AP20, CORE libre 6o, LIFE libre 10312o, MC68020+. Aucun changement des sources natives ni du builder qualifié ; reconstruction depuis la révision source épinglée, pas depuis la paire activée. Campagne native : B Runtime, C vrai Compiler, visuel, D physique, PRG_STATE 0 et benchmark 68020 NON TESTÉS ; focus passif et timing DMA non prouvés, fermeture sticky non résolue. CI post-activation à constater. Aucune promotion LAST_GOOD, archive ou release.

Les identités et le protocole de préparation historiques restent conservés ci-dessous.

## État de départ historique (avant activation)

- Source qualifiée : [ea13ec2](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/ea13ec22f34442b13887e562c66dcc0e99a32ba7), [CI 47532371697 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47532371697).
- Image en mémoire SHA256 `9cd5fc7f9328fbdbb297a5866053be9f9aecbb8062fc630e46d3d26f9e6b583a`.
- Alpha.14 reste active, LAST_GOOD protégé. Aucune nouvelle Lib installable et aucun ASC actif modifiés.
- Reçu de préparation : `M19_ALPHA15_PREVIEW_PASS`, produit par la CI après reconstruction source exacte. Seul le titre de la future Lib change, les unités et tokens sont identiques. [CI finale PASS 47542253861](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47542253861/job/145742945983) sur `ceb10eb4df15079e39fcce9c43a0ffcaa4178cd6` ; [CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47542253849). Preflight AMOS PASS sans avertissement ; régressions intégrales. La préparation est terminée.

## Identités exactes du reçu Gate A

| Élément | Octets | SHA256 |
|---|---:|---|
| Lib alpha.15 (en mémoire) | 244288 | `c7f0bd6ebaa159a9e051cb600bbf32be981f8dba937696c233a368c265fbe6eb` |
| ASC futur | 31419 | `1aa3a2e40fb4856dc2fefacd52d7854ed9271ba5c2ba3216215e28c5c68df880` |
| ABK identique | 8308 | `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0` |

Blobs calculés : Lib `97f58878f6531250d540e4e6927e86e30796a8a0`, ASC `cc368a5c3fb1f64a6a1e17bfc7fd0a7b4507472e`, ABK `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`. 119 commandes, 120 signatures, 252 entrées ; CORE 6o libres, LIFE 10312o libres. Les deux nouveaux blobs ne sont pas livrés. Aucune activation ni preuve B/C/D.

## Campagne unique active après activation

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

**Activation autorisée et reçu exact PASS :** WinUAE AGA PAL 68030/JIT ON pour B Runtime (PRG_STATE 1) et C vrai exécutable Compiler (-1). Vérifier que la Lib installée a exactement le SHA du reçu, relancer AMOS et réimporter le nouvel ASC unique, recompiler impérativement. Journaux `RAM:M19_S3A3_RUNTIME.TXT` et `RAM:M19_S3A3_COMPILED.TXT`. Noter version graphics.library, CPU/JIT et observations visuelles pour toutes les largeurs. Strict interprété 0 distinct. La fenêtre raster courte, les deux avancées VBL et les modèles CPU ne prouvent pas le DMA physique. Benchmark 68020 sans JIT après B/C, sans confondre cadence et temps CPU. D physique à faire séparément.

La reprise d'un journal sticky après publication incertaine et la fermeture pendant un contexte non prouvé restent volontairement non autorisées : conserver les allocations, ne jamais relancer aveuglément une opération destructive. La campagne prévue teste un retour de focus valide, pas une récupération arbitraire. Ni promotion LAST_GOOD ni publication de release automatique.
