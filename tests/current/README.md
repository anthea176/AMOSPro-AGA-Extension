# Alpha.15 — M19 S3a.3 — diagnostic actif après B FAIL

**Pas une nouvelle bibliothèque.** La Lib active reste [alpha.15](../../dist/AMOSPro_AGA.Lib), 244288 octets, SHA256 `c7f0bd6ebaa159a9e051cb600bbf32be981f8dba937696c233a368c265fbe6eb`. [Gate A historique PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47542253861), source `ceb10eb4df15079e39fcce9c43a0ffcaa4178cd6`. Runtime de la campagne complète FAIL, -206 au premier bas exclusif, nettoyage FAIL. [Analyse et plan](../../docs/M19_S3A3_ALPHA15_NATIVE_CAMPAIGN.md). C/D suspendues.

- [SPRITE_PUBLIC.asc](SPRITE_PUBLIC.asc) : diagnostic unique, SOURCE_TAG M19_S3A3_DIAG_V2, 19942 octets, SHA256 `acbb5930875e6a9128b309049a39005b53e148b1f50e75b5313efb11c212918f`, blob `a38997d5ae9c03374bca2fda833983a9f7e7701e`.
- [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) : inchangée, obligatoire, 8308 octets (charge 8288), SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`.
- LAST_GOOD P2d-L2b protégée ; aucune activation de nouveau binaire.

**Diagnostic V1 : échec avant animation** (journal SHA256 `425c4df5dc53852e3a2f62c8ac25fd1bffa129f836e2bf4446561426cea54f9a`). Création classique 7 RC1, stage311 RC0, CLASS_FRAMES0, EX_LOW_COUNT0. Bank Free/cursor RC1, Close Mouse X -1, trois banques libérées, Chip delta0, Fast -2304o journal encore ouvert. V1 regroupait getters et deux dessins/Swap successifs sans attente Safe ; le RC0 exact n'est pas isolé. V2 supprime les dessins de présentation (les pages classiques sont déjà effacées), journalise les quatre getters et l'opération précise en échec, et attend deux VBL après chaque Swap d'animation. Aucun retry ni changement de Lib. Le premier refus exclusif initial -206 reste à expliquer. [CI V1 native FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47552697339) : le nouveau test CPU ABK réelle n'atteint pas STOP dans le budget de 2M instructions ; le validateur parcourt chaque pixel des 30 images. Budget borné de 20M uniquement pour cette fixture, avec PC d'arrêt en cas d'échec ; cause exacte du dépassement encore non démontrée. Les tests existants restent inchangés. CI V2 à constater.

## Test demandé

Redémarrer AMOS avec la même alpha.15, **Merge ASCII** dans un programme vierge et lancer en Runtime (PRG_STATE 1) sur le même WinUAE. Le fichier ABK reste au même emplacement. Banques 24 et 29 libres, une banque scratch 100..255 libre. Les ressources d'un échec précédent ne doivent pas être effacées de force dans un contexte encore actif.

1. Classique, largeur 16 : sept simples **tous maintenus actifs**, 100 trames déplacement/images/Flip/Swap. Le sprite 7 se déplace en bas, les six autres également. Observer s'il disparaît avant la fin de la phase. Les getters du 7 sont contrôlés avant et après Swap.
2. Après fermeture classique et recharge AGSP : sélection exclusive, Open, DB, palette identique, sélection Bob/Sprite, six hauts, puis premier bas `Aga Sprite(7,16,200,25)` et second si réussite. Au premier refus, trace GfxBase/View/VP, masque OS, CopInit, table, état génération/DB V40 et préfixe/pointeurs de la liste fusionnée, puis nettoyage. Relevés post-échec, non atomiques ; pas de mesure directe du raster de publication ni de retry aveugle.
3. Renvoyer **RAM:M19_S3A3_DIAG_RUNTIME.TXT** intégral et le constat visuel du septième sprite. Aucun Compiler pour le moment.

Si le test atteint `CLASS_FRAMES 100 EX_LOW_COUNT 2` et RESULT 1, c'est un succès du diagnostic court seulement, avec confirmation visuelle requise. Les largeurs 32/64, attachés, cycle complet, focus et D restent à qualifier. Un échec initial ou un nettoyage incertain préserve les banques potentiellement référencées ; le témoin Close est indirect et les mesures mémoire incluent le coût du journal ouvert.

La campagne intégrale est conservée à [0f4293d](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/0f4293de8bbb67027ba7e5e1364dc0a45d77cff6/tests/current/SPRITE_PUBLIC.asc) et n'est pas à relancer maintenant. Le test CPU ajouté modélise le refus de première publication avec l'ABK réelle ; il ne valide pas le timing matériel. CI post-modification à constater.
