# G6 RGB24 — validation WinUAE B/C de 0.15.0-alpha.25 (13/12/2026)

## Identités et portée

- Dépôt `anthea176/AMOSPro-AGA-Extension`, branche `main`; candidate installable de test `dist/AMOSPro_AGA.Lib`, 199216 octets, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. 119 noms / 120 signatures / 260 unités AP20.
- Banc unique `tests/current/G6_TRANSVERSAL.asc`, `G6_ALPHA25_RGB24_V1`, 15740 octets, SHA256 `0a7ddebd346c982fe619f6622a506134bb66a5e490ad99dbe520e4b97abeca3c`; banque `AGSP_HOTSPOT_TEST.ABK` inchangée.
- [Gate A ciblée : CI 49127475459](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49127475459), CPU MC68020 et services OS simulés. Ne remplace pas WinUAE.
- Journaux réels fournis par l'auteur puis transcrits en texte ASCII avec fins de lignes LF, et non recueillis directement par la CI sur WinUAE :
  - [Runtime](evidence/M19_G6_ALPHA25_RUNTIME_2026-12-13.TXT), 85479 octets normalisés, SHA256 `8a7b8e96e9d61bf7440fca590167ec28d556b599b679206ccf494c9df08be126`.
  - [AMOS Compiler](evidence/M19_G6_ALPHA25_COMPILED_2026-12-13.TXT), 4544 octets normalisés, SHA256 `0a7ca4ec5fac47d46955a11f1e1e013ca4af8ddc07e5a5fd5a99bca4b3ecafa3`.
- Les empreintes ci-dessus identifient les **transcriptions normalisées** archivées, pas les octets originaux des fichiers WinUAE. Le SHA imprimé après `EXPECTED LIB SHA256` est une identité **attendue**, pas une mesure de la bibliothèque chargée.

## Résultats

| Contrôle | B Runtime | C vrai Compiler |
| --- | --- | --- |
| `PRG_STATE` | `1` | `-1` |
| CPU relevé | 68030 | 68030 |
| Géométries, deux écrans à 256 couleurs | 320×256 et 352×288 PASS | 320×256 et 352×288 PASS |
| `Aga Copper On` / Sprites 17–18 / Bob Update | RC 1 | RC 1 |
| `Aga Copper Off` avec Sprites actifs | RC 0 attendu | RC 0 attendu |
| Swaps / refus attendus de Off | 6 / 2 | 6 / 2 |
| Ouvertures / fermetures revenues | 2 / 2 | 2 / 2 |
| `RESULT` / `ERR` / `CLEAN_ERR` | 1 / 0 / 0 | 1 / 0 / 0 |
| Chip avant → après | 1653688 → 1653688 | 1900000 → 1900000 |
| Fast avant → après | 134850936 → 134760232 (**−90704**) | 140424800 → 140419352 (**−5448**) |

**Gate B fonctionnelle PASS ; Gate C fonctionnelle PASS** sur les journaux fournis. Le véritable exécutable compilé est distingué du Runtime par `PRG_STATE=-1`. Configuration JIT et SHA mesuré en RAM non consignés : ne pas les inférer.

## Listes Copper réelles

Le Runtime contient six états `D25 FIELD` bornés par CEND (avant On, après On, après trois Swaps), contrôlés au mot LONG complet :

| Mode | Phase 0 | Phases 1 et 2 |
| --- | --- | --- |
| 320×256 | 559 LONG, CEND 558, capacité 571 | 596 LONG, CEND 595, capacité 608 |
| 352×288 | 559 LONG, CEND 558, capacité 571 | 602 LONG, CEND 601, capacité 614 |

- Couleurs RGB24 vérifiées avec leurs deux écritures COLOR00 (nibbles hauts et bas) et la restauration de BPLCON3 : rouge `$E72539`, vert `$36D872`, bleu `$274BEB`, orange `$FF9A27`, violet `$9835D2`, blanc cassé `$FEFCEA`. La septième, turquoise `$16CADE`, est présente uniquement en 352×288 à la ligne locale 256.
- Franchissement de la ligne physique 255→256 : WAIT **`$FFD9FFFE`**, LONG **582**, confirmé dans les **quatre** listes fusionnées (2 modes × phases 1 et 2). Aucun retour prématuré à la couleur haute dans la séquence contrôlée.
- Après les Swaps, le suffixe RGB24 fusionné demeure identique ; les préfixes OS/Sprites peuvent évoluer normalement. Les lectures ne sont pas atomiques vis-à-vis du DMA.
- L'auteur confirme sur capture les bandes, deux Sprites et le Bob blanc. La capture n'est pas archivée ici et n'établit pas à elle seule une validation D sur Amiga physique.

La [CI alpha.25](../.github/workflows/m19-g6-alpha25-integrated.yml) réexécute le [contrôleur de ces preuves](../tests/proto/g6_rgb24/check_g6_alpha25_field_evidence.py) : SHA des deux transcriptions, séquence exacte des LONG, WAIT, contexte BPLCON3, valeurs RGB24 hautes/basses, phases, succès B/C et deux altérations négatives. Elle **rejoue les preuves**, elle ne lance pas WinUAE et ne doit pas revendiquer une nouvelle Gate B/C.

## Mémoire et décisions

La baisse Fast de 90704 octets en Runtime est mesurée avec l'écriture du journal `RAM:` et de nombreux relevés D25 ; celle de 5448 octets en Compiler est identique à l'alpha.22. Une observation unique ne démontre ni fuite ni absence de fuite. Étape suivante : [protocole d'endurance mémoire](M19_G6_ALPHA25_MEMORY_ENDURANCE_2026-12-13.md), avec comparaison entre runs et mesure hors journal RAM.

**Gate D physique NON TESTÉE.** Aucune modification native, aucun changement de Lib/ASC/ABK, aucune promotion `LAST_GOOD`, archive ou release n'est impliquée par ce relevé.
