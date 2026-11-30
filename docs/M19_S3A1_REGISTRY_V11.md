# M19 S3a.1 P2a — registre commun v11

**30/11/2026 — P2a Gate A ciblée PASS.** [CI 46493687916](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46493687916), commit `fab7efe` : deux assemblages déterministes, bundle v10 1776o / v11 2570o (+794o), SHA256 v11 `8be3b328d857f90cb9638f82d4c0b506ba9ddf1ebcaf71872055c02e1ef6f9d5` ; deux implantations CPU, chacune 125 layouts, 375 retraits modélisés et 26 corruptions refusées. Marge UNIT142 estimée 1322o, non preuve de liaison finale. Le registre et le drain sont exécutés nativement, seulement les callbacks Retire/Reclaim restent modélisés pour P2a. Aucune activation, B/C/D non testées. Alpha.9 et paire active inchangées.

**30/11/2026 — P2a premier run FAIL à l'assemblage.** [CI 46492325693](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46492325693), commit `7577eac` : reconstruction parent P1b effectuée, VASM error 2029, `beq.s s3a_reg_clean_state` hors portée (ligne 41) ; pas de verdict CPU v11 ni mesure de taille. Correctif autorisé (« allons y ») : les 11 branches courtes du validateur d'états v11 passent en WORD, sans changement des cibles ou conditions. Relecture préventive du banc : après le dernier Off réussi, la durée de vie est déjà détachée ; le drain live supplémentaire doit refuser sans mutation. Seul le layout initialement vide nécessite un premier drain. Les scénarios et gardes restent en place. Nouvelle CI requise ; P2b non engagée, alpha.9 / ASC / ABK / LAST_GOOD inchangés.

**30/11/2026 — P1b Gate A ciblée PASS 4/4.** [CI 46484484425](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46484484425), commit `ed71b2c` : reconstruction double, trois layouts CPU (Runtime, Compiler direct, relais), chacun 576 mouvements, 576 changements, 87 négatifs, 51 cycles de nettoyage, 24 Close/End indépendants, 375 appels Lifecycle. Image mémoire 175312o SHA256 `2f888968ae7393c648fc425f63134bf14bf9bed9ed1db1c29943b08069cb9652`, UNIT142 63418o / 2116 libres (gain 1644o), Lifecycle 1754o, 249 AP20, 118/119. Gate A ciblée seulement ; B/C/D non testées, en particulier le chargement Compiler Close/End sans référence Sprite. Alpha.9 et paire active inchangées.

**30/11/2026 — P2a engagée (accord auteur « va y continue »).** overlay commun source-only des registres/transactions v10 vérifiés, 1484o, six slots 228o, refus v10, masques libres par canal, validation des états transitoires, des ID, des caches et des plages de descripteurs/streams utilisées. Drain hérité adapté à six records, ABI de retrait/reclaim modélisée exclusivement dans le banc ; P2b doit fournir les vrais corps v11 avant toute liaison intégrée. CI ciblée à relever, aucune Gate A PASS anticipée, aucune nouvelle Lib/ASC/ABK. Budget UNIT142 à vérifier sur la future liaison réelle. P2b, P2c, P3 non engagées.

## Disposition privée proposée

| Champ | v10 | v11 |
| --- | ---: | ---: |
| En-tête nommé | 56 | 56 |
| Records de 228o (root+52) | 3 | 6 |
| Limites globales LR/TB (root) | 736/740 | 1420/1424 |
| Taille root seul | 744 | 1428 |
| Taille allocation nommée | 800 | 1484 |
| Magic/version-tail | AGSP/$000a0320 | AGSP/$000b05cc |

Même namespace de semaphore privé et emprunt exclusif. L'ancien format est refusé avant le contrôle d'étendue supplémentaire ; aucune conversion destructive ni récupération de mémoire v10. Le masque libre du scan a six bits (bit 0 = canal 2), sans proposer le compagnon d'un attaché. Les slots vides et le compagnon d'un attaché doivent être entièrement nuls. Les champs record restent à leurs offsets v10.

## Sources et frontière P2b

- [Overlay commun](../tools/m19_s3a1_registry_source.py) part de l'overlay v10 effectivement utilisé par le builder S2d/S2k, sans modifier ce dernier. Les futurs clients Sprite et Close/End devront tous deux utiliser ce même overlay. Scan/drain, emprunt et nettoyage de caches hérités ; deux labels Retire/Reclaim à résoudre par le futur cycle de vie v11.
- [Contrôles MC68020](../src/native/m19_s3/M19_S3A1_REGISTRY_CHECK_MC68020.s) : vérification du header emprunté, états 0/4/5/15/20/31 pour les simples (7 réservé aux attachés), journal sticky 84 cohérent avec le kind. **15/31 sont des phases logiques en v11 : pour un simple le masque physique relatif est uniquement le bit 0, même dans un slot impair.** P2b devra adapter tous les consommateurs qui interprètent les bits de v10 directement. Les états transitoires valides doivent rester drainables ; le planificateur P1 continue de refuser les nouvelles allocations hors état31.
- Vérification en lecture seule de l'ensemble des descripteurs (en-tête utilisé 12o), spans Chip (hauteur/largeur et alignement hérités), caches (taille/métadonnées héritées), et disjonction des plages utilisées entre elles et le root nommé, avant le drain. TypeOfMem sur les bornes reste une condition nécessaire, jamais une preuve d'allocation exacte : l'emprunteur garantit provenance et pinning. Les références Gfx/VP/table/CopInit, masques OS, barrières WaitTOF, acquisitions et DMA restent à prouver par le cycle de vie P2b.
- Le scan utilise un scratch stack-only borné (680o pour au plus 85 intervalles). Coût CPU et budget stack devront être vérifiés au raccord public ; aucune affirmation de performance ni allègement des checks avant preuve. Le test de taille compare les deux fragments assemblés à la marge P1b, pas une preuve de liaison finale.
- Le drain vérifie le registre global avant la première opération ; retire/reclaim par record, Off/Bank Free sélectifs et Close collectif, échec préservant le record incertain ; nettoyage des caches via le helper réel et effacement seulement après succès Reclaim. **Aucune réutilisation du cycle v10 par paire pour un simple v11.**

## Qualification ciblée

[Banc](../tools/test_m19_s3a1_registry_gate_a.py) et [workflow](../.github/workflows/m19-s3a1-registry-gate-a.yml) : reconstruction exacte P1b, deux assemblages v10/v11 chacun, deux adresses CPU, 125 dispositions mixtes par adresse, largeurs 16/32/64 et hauteurs 1/16/256, records en stage, recherche ID et masques, retraits sélectifs, corruption des métadonnées et alias/recouvrements, refus v10 sans lecture hors allocation, verrous, modes de drain et limites. Deux callbacks de retraite **modélisés dans le banc uniquement** ; les corps de production restent non liés tant que P2b n'existe pas. Le banc n'atteste ni l'OS réel ni le DMA, ni la migration effective AP20. Statut **Gate A ciblée PASS** (voir preuve ci-dessus).

P2a source-only ; aucune installation ni modification de dist, LAST_GOOD, ASC, ABK, tests passés, branche ou autre dépôt. Après PASS ciblée, P2b implémente et qualifie le cycle mono-canal ; P2c raccorde les deux clients au vrai v11 et requalifie la taille/PC16. P3 reste la Gate A intégrale exacte avant éventuelle activation autorisée.
