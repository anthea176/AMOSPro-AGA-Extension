# G015 — clôture de la généralisation et promotion interne alpha.28

15 décembre 2026. **Accord auteur : « ok allons y »**, réponse à la proposition de promotion après les deux journaux PASS et demande de confirmation visuelle. Accord interprété comme autorisation de la promotion interne et du démarrage M21 ; aucun compte rendu visuel détaillé indépendant n'a été fourni. Aucun nouveau test demandé.

## Identité et décision

| Objet | Référence exacte |
| --- | --- |
| Branche | main uniquement |
| Parent avant promotion | `f25178a163e3c78ac49ae73e12ce9644d0189ad2` |
| Lib active et nouveau LAST_GOOD | 203680 octets, blob `99d6dd029f828e66bc14088e746a89d5f2405015`, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9` |
| Ancien LAST_GOOD alpha.27 | [Git figé](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/f25178a163e3c78ac49ae73e12ce9644d0189ad2/dist/AMOSPro_AGA_LAST_GOOD.Lib), 201184 octets, blob `5260bb38bc85bfdb89969fc65dbfa73d83fdb934` |
| ASC V2 exact | [source figée](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/f25178a163e3c78ac49ae73e12ce9644d0189ad2/tests/current/G015_ALPHA28_RESIDUAL.asc), 84237 octets, blob `d034ca90b18a6f3ba3dcc37462818ca7974086b1`, SHA256 `aeb103b736eb3b4cd93dd4908ad3313bdb6b06ef4d7d5f4e4fc19ddd9430c224` |
| ABK | les quatre ressources du [protocole](../tests/current/README.md), inchangées |

Promotion par réutilisation du blob existant, non par reconstruction ; aucune modification d'un octet de la Lib active. Garde de livraison limité à cette transition exacte ; historique source alpha.27 désormais lu dans Git figé. Pas de tag, release publique, branche, archive binaire supplémentaire ni bascule vers une alpha.29. Versions et noms de commandes inchangés.

## Preuves

- Gate A ciblée MC68020 : [2612 contrôles source/CPU](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49417348315). Modèles OS/AMOS/DMA, pas des exécutions WinUAE.
- V2 ASC : [préflight exact PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49594355416), [canonique PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49594355478), [documentation PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49594355375), [CPU/path policy PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49594355368).
- V1 Runtime FAIL [preuve](evidence/G015_A28_RUNTIME_V1_FAIL_2026-12-15.TXT). V2 corrige exclusivement le banc : staging de trois caches en Chip et journalisation. Les traces V2 montrent Load flags 0, Chip delta 0, Fast -384 par banque ; Reserve Chip Data flags 3, 384 octets Chip chacune. Les appels suivants et comparaisons de pixels réussissent. La commande exacte rejetée en V1 n'avait pas été journalisée.
- Journaux V2 transmis par auteur, préservés à l'octet et vérifiés contre les empreintes des fichiers reçus :

| Mode | Journal | Taille | SHA256 |
| --- | --- | ---: | --- |
| Runtime B, PRG_STATE 1 | [Original](evidence/G015_A28_RUNTIME_2026-12-15.TXT) | 19555 | `960a8a810a510493e98d9ab6c616b1affa987ddf9620205736abe588bc37e712` |
| Compiler C, PRG_STATE -1 | [Original](evidence/G015_A28_COMPILED_2026-12-15.TXT) | 19556 | `0f373f343d698c19f1ae5cb4ae39f4839ff14fe8796519b16a94c3aec8539466` |

498 lignes CRLF par fichier ; blobs respectifs `64de33d60da99bb43651b66f389193ddd98ca5f6` et `a423bbaa5557a866a7beb50fc1d6cb6bae589223`. Seules deux lignes diffèrent (mode et mémoire initiale). [Vérificateur](../tools/test_g015_alpha28_bc_evidence.py) : empreintes, chaque code retour, compteurs, comparaison des traces, verdict.

| Contrôle | B | C |
| --- | ---: | ---: |
| CHIP_BANKS_STAGED | 3 | 3 |
| PF_OK | 55 | 55 |
| PIXEL_OK | 76 | 76 |
| Cache Blit succès | 78 | 78 |
| Cache Blit refus attendus | 16 | 16 |
| SWAPS | 20 | 20 |
| VIS_SEQUENCE | 2 | 2 |
| OPENED / CLOSED | 11 / 11 | 11 / 11 |
| Chip / Fast delta (octets) | 0 / 0 | 0 / 0 |
| RESULT / ERR / CLEAN_ERR | 1 / 0 / 0 | 1 / 0 / 0 |

## Portée

Aga Cache Blit : écran indexé 1–8 plans, source AGPC 16×16×8 inchangée, masque indépendant, refus si couleurs non représentables ou ModeID v2 incompatible, clipping et deux pages. Aga Sprite Playfield : 11 configurations réellement ouvertes, PAL LowRes/HiRes et deux Lace ; modes 0–3 avant DB, refus après DB. Les deux scènes sprite sont exécutées ; le journal ne démontre ni les pixels effectivement visibles ni l'absence de scintillement. L'accord global autorise le socle interne, pas une mesure visuelle inventée.

La généralisation est clôturée au périmètre fonctionnel approuvé, pas une certification exhaustive des 120 signatures sur tous les modes. Les diagnostics Probe/Demo restent distincts. SHA imprimée par le banc = attendue, non mesurée dans la RAM Amiga ; réglages WinUAE précis non attestés dans les deux journaux. End Runtime automatique sur écran ouvert n'est pas résolu : `Aga Screen Close`, puis `Amos To Front`, puis End. Fast -17024 observé sur alpha.27 avant End reste historique ; V2 alpha.28 mesure 0/0 avec journal ouvert et fermetures explicites, pas une preuve d'endurance. Strict0 et Gate D non testés.

## Suite

[M21-P0](M21_P0_DUAL_PLAYFIELD_2026-12-15.md) ouvert, suivi de M20 ; aucune nouvelle campagne native installée. Les tests passés restent intacts ; ASC V2 gardé comme unique campagne de référence jusqu'à remplacement autorisé. CI post-promotion : [exact ASC/identité et preuves PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49597191197), [documentation PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49597192282), [policy promotion exacte PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49597190602). Le contrôle canonique initial [FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49597190887) a révélé l'ancien pin alpha.27 dans verify_artifacts.py ; correction unique de ce pin au commit `47a7bbf1515e1afcffa506388d7bcfa442d756e0`, aucune modification binaire ; [contrôle canonique PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49597435343) et [policy PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49597435313).
