# S2g-P2 — qualification Runtime et Compiler de l'alpha.5

Date : 29 novembre 2026. Auteur : « rendu parfait ». Clôture fonctionnelle autorisée (« oui »), sans promotion de LAST_GOOD.

## Provenance

- [Livraison exacte 51a7306](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/51a7306c4356aecf321557241e409d442ca354a3), Lib active 164252 octets, SHA256 `8b80ee88ec0221097972191571fab73cc80e6f2429c707cfd6c9d69e0e2544e1`, blob `a93cf9576e5ac0a233afcf60ebc2eccefd55c98d`.
- ASC 17282 octets, SHA256 `8d2d03c08a9aa729a76cf795d513f5f58cac156fc782ff287449d6db0949f9ee`, blob `5029092184db59e9c37ea2f547f072d8c4d38d96` ; ABK 6836 octets, SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a`. Même couple de fichiers, aucune correction après essai.
- [Gate A complète](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46202813799) 12 jobs PASS (11 suites et contrôle final) ; [Gate A ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46203326440) 100 cas natifs sur les deux layouts AP20. Source et builder MC68020, 106 noms, 107 signatures, 224 entrées.
- Attribution des essais à l'alpha.5 sur la base du contexte de livraison et du SOURCE_TAG M19_PLAYFIELD_NATIVE_V1 ; la Lib installée sur la machine de l'auteur n'est pas hachée dans le journal. graphics.library V40.24, MODEID $00021000, DISPLAY_FLAGS $001CEBE0, deux VP masquées, aucune autre visible. Versions exactes de WinUAE/Compiler non imprimées.

## Journaux originaux

| Mode | Fichier | Taille | SHA256 | Blob Git |
| --- | --- | ---: | --- | --- |
| Runtime | [M19_S2GPF_NATIVE_RUNTIME.TXT](evidence/M19_S2GPF_NATIVE_RUNTIME.TXT) | 7643 | `2b2f3af04a946731855e86a38675ccbfac9c28fe6311f5e4c62e05823507aa46` | `8075a33e5115aa4018020fac83930c9c1f80765e` |
| Compiler | [M19_S2GPF_NATIVE_COMPILED.TXT](evidence/M19_S2GPF_NATIVE_COMPILED.TXT) | 7650 | `7161d6b2a6ac0b0fd22799f12b3447437277c405ed5dc3d51ca45c006472e054` | `3b7ec701cf6ce6533d36feca0f1fed579f7fcab4` |

214 lignes CRLF chacun ; blobs Git identiques aux originaux transmis, aucun nettoyage ni conversion. PRG_STATE 1 et -1 respectivement.

| Mode | PF1/PF2 | VP_PRI | BPLCON2 après Native, DB/Swap, Show (B et C) |
| ---: | --- | --- | --- |
| 0 | 4/1 | $0C | $020C |
| 1 | 4/2 | $14 | $0214 |
| 2 | 4/3 | $1C | $021C |
| 3 | 4/4 | $24 | $0224 |

Pour chaque Open, BASE PF1=4 PF2=4 VP_PRI=$24 BPLCON2=$0224. 16 observations Copper valides par essai, dont quatre bases. Le mode 3 utilise la liste de base (pas de reconstruction nécessaire). Pour chaque mode les trois Show sont RC=1. Le source exige aussi refus des modes invalides et des changements après DB et Show ; RESULT=1 implique que ces conditions n'ont pas déclenché l'erreur.

| Indicateur | Runtime | Compiler |
| --- | ---: | ---: |
| TRIALS / APPLIED / COP_TRIALS / POST_GET | 4 / 4 / 4 / 4 | 4 / 4 / 4 / 4 |
| OPENED / CLOSED / DISPLAYS / SWAPS | 4 / 4 / 4 / 4 | 4 / 4 / 4 / 4 |
| SHOWN / MOVED / OFF | 12 / 624 / 12 | 12 / 624 / 12 |
| BANK_OWN / CLOSE_RETURNED | 0 / 1 | 0 / 1 |
| Chip avant/après | 1793432 / 1793432 | 1757680 / 1757680 |
| Fast avant/après | 138077680 / 138070400 | 137770904 / 137763624 |
| RESULT / ERR / CLEAN_ERR | 1 / 0 / 0 | 1 / 0 / 0 |

Les deux journaux se terminent par VISUAL_CONFIRMATION_REQUIRED ; le retour auteur confirme le rendu global. Pas de mesure pixel automatique ni de captures de chacun des modes sur alpha.5. Le delta Fast de -7280o est compatible avec la taille du journal encore ouvert (7643/7650o) ; pas de mesure après suppression ni de preuve générale d'absence de fuite. Aucun FPS mesuré.

## Clôture et CI

A/B/C PASS dans le périmètre testé sur V40.24 ; D physique et V39 réelle non testées. Les cas V39 en CI sont modélisés. Les changements de priorité avec DB ou sprite actif restent refusés et les swaps répétés ne sont pas qualifiés par ce banc. Les suites historiques post-activation ont échoué sur des listes SHA obsolètes, un compteur AP20, le format compact des logs et un avertissement de boucle gardée. Les correctifs de validation ne changent ni le binaire ni le banc testé. La campagne active est conservée octet pour octet. Le nom de journal INTERPRETED dépasse 30 caractères ; PRG_STATE=0 est explicitement hors du périmètre (le fichier peut échouer à l'ouverture avant le refus prévu). Ce point sera corrigé avec une prochaine campagne, pas en réécrivant celle déjà validée. Le contrôle de boucle est une revue liée au SHA exact de l'ASC et à la ligne 696 ; toute modification des octets réactive l'avertissement.

LAST_GOOD L2b protégée (136708o SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`). Aucun changement d'archive, de branche, de version native ou de publication. Le [tableau de bord Actions](https://github.com/anthea176/AMOSPro-AGA-Extension/actions) reste l'autorité pour les relances post-correction.
