# Alpha.16 — M19 S3a.3 — diagnostic actif

**05/12/2026 — alpha.16 candidate de TEST active sur main, livraison demandée par l'auteur.** [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47558134077/job/145792965664), source exacte `6546bee8997dd47f1f5b10aca56522ba0a4288a9`, 38 scénarios raster + 6 rollback PASS, suites publiques et privées PASS. Artifact `15949481363` téléchargé, Lib exacte 244848o SHA256 `c95734ae2f61c20e68450400b5d4d20eb7cd1f3f3694d6bfc703ba473c452f78`, blob `4105f0aee8220a3985ab02154ff36e1f1e365529` ; SHA256 calculé sur l'artifact puis indépendamment sur les octets transmis, blob Git confirmé. Image source SHA256 `7c57385a831b79ffacbcbb0aeb7e2e1c7368326d1c45ee6114c854937e7263d7`. ASC V2 19942o SHA256 `acbb5930875e6a9128b309049a39005b53e148b1f50e75b5313efb11c212918f`, ABK 8308o SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0` inchangés. LAST_GOOD P2d-L2b protégée (136708o SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`). 119 noms / 120 signatures / 252 AP20, CORE libre6o, LIFE libre9752o. Aucun changement de source native, activation du binaire exact déjà qualifié en CI ; pas de promotion, archive ni release. B/C/D et visuel alpha.16 NON TESTÉS. Runtime V2 attendu CLASS_FRAMES100 EX_LOW_COUNT2, CLEAN_ERR0, RESULT1 avec confirmation visuelle. Alpha.15 B FAIL historique ; la cause temporelle réelle reste à confirmer.

- [AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) : alpha.16, 244848 octets.
- [SPRITE_PUBLIC.asc](SPRITE_PUBLIC.asc) : diagnostic V2 inchangé.
- [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) : inchangée, obligatoire.

[Historique de la campagne et des diagnostics alpha.15](../../docs/M19_S3A3_ALPHA15_NATIVE_CAMPAIGN.md).

## Test demandé

Redémarrer AMOS avec la nouvelle alpha.16, **Merge ASCII** dans un programme vierge et lancer en Runtime (PRG_STATE 1) sur le même WinUAE. Le fichier ABK reste au même emplacement. Banques 24 et 29 libres, une banque scratch 100..255 libre. Les ressources d'un échec précédent ne doivent pas être effacées de force dans un contexte encore actif.

1. Classique, largeur 16 : sept simples **tous maintenus actifs**, 100 trames déplacement/images/Flip/Swap. Le sprite 7 se déplace en bas, les six autres également. Observer s'il disparaît avant la fin de la phase. Les getters du 7 sont contrôlés avant et après Swap.
2. Après fermeture classique et recharge AGSP : sélection exclusive, Open, DB, palette identique, sélection Bob/Sprite, six hauts, puis premier bas `Aga Sprite(7,16,200,25)` et second si réussite. Au premier refus, trace GfxBase/View/VP, masque OS, CopInit, table, état génération/DB V40 et préfixe/pointeurs de la liste fusionnée, puis nettoyage. Relevés post-échec, non atomiques ; pas de mesure directe du raster de publication ni de retry aveugle.
3. Renvoyer **RAM:M19_S3A3_DIAG_RUNTIME.TXT** intégral et le constat visuel du septième sprite. Aucun Compiler pour le moment.

Si le test atteint `CLASS_FRAMES 100 EX_LOW_COUNT 2` et RESULT 1, c'est un succès du diagnostic court seulement, avec confirmation visuelle requise. Les largeurs 32/64, attachés, cycle complet, focus et D restent à qualifier. Un échec initial ou un nettoyage incertain préserve les banques potentiellement référencées ; le témoin Close est indirect et les mesures mémoire incluent le coût du journal ouvert.

La campagne intégrale est conservée à [0f4293d](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/0f4293de8bbb67027ba7e5e1364dc0a45d77cff6/tests/current/SPRITE_PUBLIC.asc) et n'est pas à relancer maintenant. Le test CPU ajouté modélise le refus de première publication avec l'ABK réelle ; il ne valide pas le timing matériel. Gate A alpha.16 PASS ; Runtime à réaliser.
