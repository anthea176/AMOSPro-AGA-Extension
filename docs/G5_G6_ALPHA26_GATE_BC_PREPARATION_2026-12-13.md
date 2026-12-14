# G5/G6 — préparation de qualification alpha.26, Gate B / Gate C

**14/12/2026 — CAMPAGNE B/C EFFECTUÉE ET ARCHIVÉE : [rapport de qualification](M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md), [Runtime brut](evidence/G5G6_A26_RUNTIME_2026-12-14.TXT) et [Compiler brut](evidence/G5G6_A26_COMPILED_2026-12-14.TXT).** Les deux journaux du banc exact indiquent `VERDICT PASS`, `RESULT 1 ERR 0 CLEAN_ERR 0`, 64 Bobs par écran, six Swaps, deux fermetures, mémoire totale et fenêtre AGA delta Chip/Fast 0. Rendu OK déclaré par l'auteur. **Gates B et C fonctionnelles PASS ; Gate D et Gate A intégrale non testées.** Le reste de cette page documente le plan historique d'avant exécution, désormais clôturé, et n'autorise aucun nouveau changement de Lib.

**14 décembre 2026 — BASCULE alpha.26 AUTORISÉE EXPLICITEMENT PAR L'AUTEUR.** Livraison dans `dist/AMOSPro_AGA.Lib` comme **seule Lib installable de test** (201184 octets, SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be`), et **seul ASC actif** `tests/current/G5_G6_ALPHA26.asc` (11562 octets, Git blob `04bc675c15ffbebb130bc625d65e0dba9918971f`). [Protocole actuel](../tests/current/README.md), [vérificateur SHA/AP20](../tools/verify_g5_g6_alpha26_delivery.py). La Lib alpha.25 précédente reste récupérable à la révision Git historique `8e89d55` ; elle n'est plus la Lib de test active. **LAST_GOOD P2d-L2b, ABK et tests/passed protégés inchangés. Gate A ciblée 610 PASS ; vraies Gates B/C/D alpha.26 NON TESTÉES.** Les consignes plus bas `PREPARE, NON EXECUTE` et les interdictions de bascule reflètent exclusivement l'**état historique avant cet accord** ; le nouvel accord ne vaut pas promotion ni release. Le client WinUAE ne reçoit pas automatiquement cette installation GitHub.

**13 décembre 2026 — PREPARE, NON EXECUTE.** Périmètre `anthea176/AMOSPro-AGA-Extension`, branche `main` uniquement. Cette fiche n'autorise **aucune installation**, substitution de bibliothèque, modification de `LAST_GOOD`, archive ou changement de l'ASC actif.

**14 décembre 2026 — ASC de qualification préparé, NON ACTIF** : [`tests/design/g5_g6_alpha26/G5_G6_ALPHA26.asc`](../tests/design/g5_g6_alpha26/G5_G6_ALPHA26.asc) (11 555 octets, ASCII, 458 lignes), [mode d'emploi](../tests/design/g5_g6_alpha26/README.md). Dérivé du banc alpha.25 V2 : RGB24 / deux modes / Sprites 17-18 / 64 Bobs persistants / 3 Updates + Swaps par mode / journal disque par mode. Les diagnostics privés D25 sont supprimés pour éviter tout offset non vérifié de l'alpha.26. **Préflight AMOS statique PASS** dans le job [`49237120894`](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49237120894), distinct de la CI CPU complète et des Gates B/C. Ni l'ASC courant, ni le binaire alpha.25, ni l'ABK ne changent.

## 1. Identités à ne pas confondre

| Objet | Statut | Taille | SHA256 |
| --- | --- | ---: | --- |
| `dist/AMOSPro_AGA.Lib`, G6 alpha.25 | seule Lib de test installable sur `main` | 199216 o | `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12` |
| P2e source-linked (titre encore alpha.25) | candidate AP20 **en RAM seulement**, non installable | 201184 o | `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe` |
| Prévisualisation titrée `0.15.0-alpha.26` | **en RAM seulement**, identités de titre modifiées | 201184 o | `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be` |
| `dist/AMOSPro_AGA_LAST_GOOD.Lib` | référence protégée, indépendante | 136708 o | `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc` |

La reconstruction source G6 alpha.25 et le relink P2e sont vérifiés par [le builder P2e](../tools/m19_g5_aba_p2e_source_link.py) et [le test CPU SHA](../tools/test_m19_g5_aba_p2e_ap20_candidate_cpu.py). Un futur artefact installable doit être **identifié et qualifié sur son SHA réel**, jamais supposé égal à une prévisualisation.

**AP20 :** 260 unités, 120 signatures publiques stables, BOBS index 248 = 65310/65534 octets (**224 octets de marge**), 19 stubs RBSR rebasés et pont interne Sprite-Bob rebasé. Aucun ajout de token ou changement d'ABI autorisé dans cette campagne.

## 2. Couverture déjà acquise, et sa limite

- **G6 alpha.25 :** [Gate B Runtime et Gate C vrai Compiler V1 PASS](M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md). [Gate B Runtime V2, mémoire équilibrée PASS](M19_G6_ALPHA25_MEMORY_ENDURANCE_2026-12-13.md), sans Compiler V2 ni endurance supplémentaire.
- **G5/G6 P2e :** Gate A **ciblée** sur CPU MC68020 Unicorn, dont routes publiques RBSR et cohabitation 64 Bobs / Sprite / Copper RGB24 ; services AMOS, Exec, graphics.library, Intuition, Blitter, fusion Copper et DMA **modélisés**. Voir [rapport G5/G6](G5_AGBO_ABA_P2F_PUBLIC_64_BOBS_ALPHA26_2026-12-13.md) et [banc combiné](../tools/test_m19_g5_g6_p2h_positive_sprite_cpu.py).
- **Gates B/C/D de l'alpha.26 : NON TESTEES.** Ni une simulation dite `runtime/direct` ou `interpreted/compiled`, ni un journal de l'alpha.25 ne peut les qualifier. La Gate A **intégrale** doit elle aussi être délimitée, pas déduite des seules suites ciblées.

## 3. Préconditions avant toute bascule (accord auteur distinct)

1. CI et politique CPU vertes sur le **commit exact**, avec builder source, audit AP20/PC16, caractères de version, 120 signatures, taille/empreinte des binaires et absence de modification des artefacts protégés. Consigner les éventuelles régressions non rejouées ; ne pas appeler une Gate A ciblée « intégrale ».
2. Préparer en mémoire la **Lib de test 0.15.0-alpha.26** depuis le builder autoritatif, comparer ses octets et son SHA aux reçus ; vérifier la vraie identité de titre/`$VER` ; conserver `LAST_GOOD` distincte.
3. **Après demande explicite distincte de l'auteur seulement :** remplacer le seul `dist/AMOSPro_AGA.Lib` installable sur `main` et préparer **un unique** `tests/current/*.asc` pour la campagne ; ne pas laisser d'alternative à installer ni modifier les `tests/passed/`. Préparer les ressources nécessaires dans `tests/current/` sans déplacement des originaux historiques.
4. Relire le SHA de la Lib effectivement livrée après commit sur `main`, puis de la copie installée dans AMOS/WinUAE. Le SHA imprimé par un ASC comme `EXPECTED LIB SHA256` est une constante prévue, **pas** une mesure de la Lib chargée.
5. Le banc V2 actuel `tests/current/G6_TRANSVERSAL.asc` et `AGSP_HOTSPOT_TEST.ABK` restent **inchangés maintenant**. Un nouvel ASC alpha.26 doit être préflighté puis re-importé par `Project -> Merge ASCII` ; ne pas réutiliser une tokenisation d'une autre candidate.

## 4. Campagne manuelle minimale prévue : un seul ASC transversal

**Machine de référence :** WinUAE Amiga AGA, PAL, CPU 68030, cycle exact, JIT OFF, Chip/Fast renseignées ; préciser la version d'AMOS Professional 365 et du véritable AMOS Compiler réellement utilisés, ainsi que version de graphics.library/OS si disponible. Compiler uniquement après un passage Runtime fonctionnel. Pas de nouvelle sonde autonome Copper/OS à proposer à l'auteur.

Conserver **un seul ASC de qualification** sur le chemin courant après autorisation, dérivé de la syntaxe vérifiée du G6 V2 ; prévoir deux modes d'écran et la totalité des contrôles suivants dans chacun :

| Famille | Actions et observations prévues |
| --- | --- |
| Préparation | Test des banques libres, `AGSP_HOTSPOT_TEST.ABK` (banque Sprite 29) et **banque Bob 30** si libre ; capture AGBO, masque index explicite, 64 objets persistants, refus du Bob 65, aucun dessin avant Update. |
| Modes | `Aga Screen Open` 320×256×8 et 352×288×8, `Aga Double Buffer`, vérification retour; aucune hypothèse de dimensions/profondeur codée dans la Lib. |
| Copper RGB24 | Clear/Wait/RGB/End/On ; bandes incluant les lignes locales 230 et, en mode 352×288, 256 ; contrôle du franchissement physique 255→256, couleurs hautes/basses, BPLCON3 et listes fusionnées. |
| Sprite + Bobs | Sprites 17/18 avec Copper actif ; refus attendu de `Aga Copper Off` si Sprite actif ; 64 Bobs, `Aga Bob Update` et **au moins deux pages physiques** peintes/présentées par Swap ; pas de scintillement, traînées, pointeurs invalides ou corruption palette. |
| Bobs / ABA | Vérifier le contrat réel `Erase/Load/Reserve/Bank Swap` et notification `Bnk.Change`, puis cas ABA du même pointeur uniquement avec protocole et oracle autorisés ; contrôler refus/Dirty et absence de Swap en cas de problème. **Ne pas inventer une séquence de remplacement de banque dans l'ASC sans préflight et résultat CPU.** |
| Fin de vie | Sprite Off, Copper Off, Bob Off/Bank Free selon contrat, Close, retour à AMOS ; refaire un cycle pour détecter les corruptions et vérifier intégrité des banques non détruites. |

Les **valeurs attendues** doivent être fixées dans l'ASC exact après construction/préflight (codes RC, compteurs, comparaisons de pixels, mémoires). Il serait incorrect de recopier les compteurs G6 V2 alors que le nombre de Bobs, d'écrans et de Swaps change.

**Journal persistant, propre à chaque mode**, par exemple `SYS:G5G6_A26_RUNTIME.TXT` (`PRG_STATE=1`) et `SYS:G5G6_A26_COMPILED.TXT` (`PRG_STATE=-1`) ; choisir un vrai volume disque en écriture si `SYS:` n'est pas persistant. Prévoir aussi le suffixe `_INTERPRETED` pour `PRG_STATE=0`, sans prétendre exécuter ce troisième mode. Enregistrer étapes, RC/erreurs, résultat, fermeture, dernier repère, pixels/parité, Copper, nombre de Bobs, Chip/Fast avant et après fermeture du journal. Captures associées aux mêmes exécutables et aux deux géométries.

## 5. Critères d'acceptation et traitement du FAIL

- **Gate B PASS** seulement sur journal **Runtime réel** `PRG_STATE=1`, aucun Guru/freeze, aucun refus inattendu, pixels/couleurs/ordre visuellement cohérents, ressources et pointeur restaurés, Close revient, et mémoire correctement interprétée. Une mesure nulle n'établit pas l'absence universelle de fuite ; une baisse RAM exige enquête, pas une explication inventée.
- **Gate C PASS** seulement après création et lancement d'un **nouvel exécutable véritable AMOS Compiler** (`PRG_STATE=-1`), logs/captures distincts, mêmes résultats dans le périmètre, pas de réutilisation de la preuve alpha.25.
- **Gate D** physique restera NON TESTEE en l'absence d'essai matériel ; `PRG_STATE=0` strict n'est pas prouvé par le Runtime.
- **Tout FAIL :** conserver logs, captures, version, SHA, dernière étape, erreur/Guru et réglages WinUAE. Ne restaurer automatiquement ni alpha.25 dans `dist/AMOSPro_AGA.Lib`, ni `LAST_GOOD`, ni déplacer l'ASC vers `tests/passed/`.

**État de cette fiche :** seulement préparation documentée, pas de nouvelle Gate B/C. La prochaine décision requise est une **autorisation distincte** de fabriquer/installer la Lib alpha.26 et de basculer le banc unique, après réception des résultats de la CI élargie.
