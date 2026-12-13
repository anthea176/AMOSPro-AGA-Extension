# G5 — ABA, identité AGBO et durée de vie Chip (13/12/2026)

## Conclusion technique

**Les remplacements normaux, `Free`, `Close` et les régressions historiques `End` fonctionnent sous émulation CPU MC68020 avec services AMOS/Exec/Gfx simulés. L'identité des caches n'est toutefois pas sûre contre une réutilisation ABA exacte.**

Le [banc ciblé](../tools/test_m19_g5_agbo_aba_lifecycle_cpu.py) reproduit **volontairement** ce cas dans les deux implantations CPU : une banque source est retirée de la liste AMOS puis une *nouvelle* banque de même numéro est allouée fictivement **à la même adresse**, avec les mêmes pointeurs de liste, génération et taille, mais des **pixels planaires différents**. Les routines P0f et P0c acceptent l'identité précédente. Le chemin P0j *explicite* accepte également son ancien cache et son Prepare retourne un succès sans refaire le staging. **C'est une limite source/CPU concrètement reproduite dans ce modèle, pas la preuve qu'AMOS ou Exec réalisent cette suite sur Amiga réel.**

**État : G5-ABA NON RÉSOLU, bloquant avant de déclarer robuste une nouvelle activation/native release.** Aucun correctif natif d'époque d'allocation n'a été conçu ni intégré sous couvert de cette campagne. Le correctif G5 distinct de **257e banque refusée** reste source-only. La Lib alpha.25 et `LAST_GOOD` sont inchangées.

## Contrats vérifiés dans les sources

- [P0f stamp](../tools/m19_p0f_bank_stamp_emit.py) : capture et vérifie exactement **4 LONGs** : **adresse des données, génération AGBO, `Cur_Banks` tête de liste, taille de payload**. Le source écrit lui-même que cette identité ne prouve **pas** une époque d'allocation contre une collision ABA exacte. Il rappelle l'absence de prise en charge de mutations arbitraires par `Poke`.
- [P0f identité persistante](../tools/m19_p0f_object_identity_emit.py) : le contrôle de Bob persistant repose sur le stamp de sa banque. Une nouvelle allocation indiscernable pour le stamp est donc indiscernable pour le Bob, tant que son slot reste actif.
- [P0c registre Chip](../tools/m19_p0c_bank_registry_emit.py) et [stage/lookup](../tools/m19_p0c_chip_stage_emit.py) : la recherche vérifie le numéro de banque, le contexte protégé, le pointeur et la génération. `Free` attend `WaitBlit` puis libère buffer et métadonnées ; `Close` parcourt la liste, nettoie le propriétaire et est idempotent.
- [P0j banque explicite](../tools/m19_p0j_explicit_bank_lookup_emit.py) et [P0j prepare](../tools/m19_p0j_explicit_bank_stage_emit.py) : un cache considéré valide peut être **réutilisé immédiatement** sans copie Chip. Ce chemin ne modifie pas la banque actuellement sélectionnée, mais dépend de la même identité sans époque d'allocation.
- [P0j/B7 End](../tools/m19_p0j_end_lifecycle_emit.py) : callbacks source et fermeture coopérative `Safe/Disp` ; distinction essentielle entre `End` réussi et attente/timeout avec écran encore actif.

## Résultats CPU — interprétations strictes

**CI ciblée [49141172079](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49141172079) : SUCCESS, 128 groupes d'assertions nouveaux** pour deux placements MC68020, après 50 cas de référence P0f stamp, 44 de l'identité objet et 64 du registre P0c ; le cycle historique End passe séparément 88+793 contrôles. Ces groupes comprennent volontairement des assertions de **défaut reproduit** et ne constituent pas une qualification de sécurité ABA.

| Cas discriminant | Résultat MC68020 / état |
| --- | --- |
| `Get AGA Bob` remplace normalement la banque par une **nouvelle adresse** | **PASS sécurité** : ancien stamp refusé et cache P0c non réutilisé. |
| Effacement simulé de la banque (tête de liste à zéro), sans réallocation | **PASS sécurité** : P0f et P0c refusent ; le buffer Chip reste détenu jusqu'à `Free/Close` explicite. |
| Nouvelle allocation simulée de **même adresse, même génération, même taille et même tête de liste**, avec un pixel valide différent | **DÉFAUT ABA REPRODUIT** : P0f `stamp_verify` accepte l'ancienne identité et le Bob P0f persistant reste vérifiable. |
| Même collision dans le registre P0c | **DÉFAUT ABA REPRODUIT** : `registry_lookup` retourne succès alors que les données Chip sauvegardées ne correspondent plus aux nouvelles données sources. |
| Même collision sur P0j explicite | **DÉFAUT ABA REPRODUIT** : lookup réussi, `explicit_registry_prepare` retourne succès **sans nouvelle allocation/copie Chip** ; sélection globale inchangée. |
| Modification de génération / remplacement normal | **PASS sécurité** : l'ancien cache est refusé ; après vrai restage, le nouveau buffer correspond à la source. |
| Échec de nouvelle `AllocVec(MEMF_CHIP)` | **PASS transactionnel** : l'ancien cache reste intact et la tentative ratée n'est **pas comptée comme un buffer acquis** (le mock incrémente son compteur d'appels `AllocVec` même lorsque son résultat est nul). |
| `Free` d'un cache alors que la banque source n'est plus accessible | **PASS** : refus conservateur sans `GfxBase`, puis `WaitBlit` et libération avec le contexte valide ; pas de double libération. |
| Deux caches, `Close` après effacement des banques source, `Close` bis, réouverture puis `Close` | **PASS** : garde de propriétaire, absence de libération prématurée pendant le DMA modélisé, allocations suivies équilibrées et propriétaire nettoyé. |
| `End` avec callbacks B7, notifications `Safe/Disp` retardées et reprise | **PASS historique distinct** : exécuté dans le banc P0j/B7 existant, non dans une nouvelle Lib alpha.25 corrigée ABA. |

La simulation de réutilisation adresse-pour-adresse est *un cas adversarial construit par le banc*, pas un appel réel à `Erase`, `Reserve As Data` ou `Load`. Le `Poke` non contractualisé reste hors garantie. Un vrai test de la séquence de réallocation par AMOS est nécessaire pour déterminer sa fréquence et ses conditions exactes. L'absence d'une époque d'allocation dans ces chemins, en revanche, ressort directement du source et des tests CPU.

## Exécution et preuves

- [GitHub Actions — G5 ABA / Free / Close / End](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49141172079) : [workflow](../.github/workflows/m19-g5-agbo-aba-lifecycle.yml) isolant l'ancien parent R88 dans un répertoire temporaire, préservant la vraie alpha.25.
- [Banc de réutilisation contrôlée](../tools/test_m19_g5_agbo_aba_lifecycle_cpu.py) : quatre familles (stamp P0f, Bob persistant P0f, cache P0c et P0j explicite, plus cycles Free/Close), deux positions d'adresse émulateur nommées « interpreted/compiled » **qui ne sont pas** l'AMOS Runtime/Compiler.
- Régressions source originales : [stamp P0f](../tools/test_m19_p0f_bank_stamp_native.py) (**50 cas**), [P0f objets](../tools/test_m19_p0f_object_identity_native.py) (**44 cas**), [P0c registre](../tools/test_m19_p0c_bank_registry_native.py) (**64 scénarios**).
- Régressions `End` : [P0j/B7](../tools/test_m19_p0j_end_lifecycle_gate_a.py) (**88 contrôles**), puis multiframe (**793 contrôles**, 120 frames) ; les deux vérifient les routines natives historiques avec services système modélisés. Le mode « compiled » du banc désigne une implantation mémoire de l'opcode, **pas** la Gate C.
- La [candidate source 257e refusée](../tools/m19_g5_agbo_registry_full_source.py) est liée à l'alpha.25 **en RAM seulement**, SHA256 `e053be3c468ca7c70070b173e357947ce52ac49a09c49a7fa5599b0cc198f382` ; aucune nouvelle bibliothèque n'est écrite.
- Le binaire installé actif reste `dist/AMOSPro_AGA.Lib`, alpha.25, **199216 octets**, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. `LAST_GOOD` n'est pas modifiée.

## Suites possibles avant une nouvelle Lib — non autorisées ici

**P1 : préciser le contrat d'identité après Erase/Reserve/Load.** Un compteur monotone de vie de banque, conservé en dehors de l'allocation AGBO, n'aide que si **toutes les opérations** susceptibles de remplacer une banque AMOS sont effectivement interceptables. Vérifier les points de notification réels `Lst.Del`, `Bnk.Change`, `Bnk.GetAdr`, les hooks AMOS pertinents, et les transitions d'objets, **avant** d'élire une stratégie. Une simple nouvelle signature fondée sur pointeur/taille ne résout pas l'ABA.

**Options à évaluer, pas à appliquer aveuglément** : invalidation vérifiable de tous les slots/cache lors de mutations AMOS ; génération externe pour le cycle de vie, protégée contre le réemploi ; revalidation des données avant exposition. Refaire `CopyMem` à chaque Draw ou relire/hacher jusqu'à 16 Mio par rendu impose des coûts CPU/DMA potentiellement rédhibitoires ; aucune option n'est retenue sans analyse de chemin public et mesures.

**Coûts et risques avant autorisation** : modification native et potentiellement d'état persistant à chiffrer (octets code/PC16/AP20, coût mémoire par banque/objet, CPU par Draw/Swap), risques de ruptures dans `Get`/`Erase`/`Load`, source ABI et coexistence Sprite/Bob. Une cellule réservée dans les nœuds de 32 octets n'est **pas automatiquement** un registre fiable d'époque de banque. Tests futurs : réallocation forcée/non forcée, erreurs partielles, 256 banques, Bobs persistants 1..64, `Safe/Disp`, `Free/Close/End`, remappage et appels propriétaires étrangers ; ensuite **Gate A intégrale et B/C groupées** si une Lib réellement nouvelle est autorisée. Gate D reste séparée.

**Décision à préserver** : l'auteur a autorisé cette **campagne d'audit et de tests**, pas un changement d'architecture de vie des banques ni la promotion d'une Lib. Ne rien modifier dans `dist/`, `LAST_GOOD`, `tests/current/`, `tests/passed/` ou les sources natives historiques sans consentement approprié.
