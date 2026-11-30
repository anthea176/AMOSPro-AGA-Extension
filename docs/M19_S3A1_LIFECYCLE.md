# M19 S3a.1 P2b.1 — acquisition et retrait indépendants

**30/11/2026 — P2b.2/P2c/P3 engagées ensemble (auteur « ok next jusqu a la lib tu traine »).** Cible alpha.10, sans validation intermédiaire demandée à l'auteur ; activation du couple exact uniquement après Gate A et contrôle de livraison. [Builder intégré](../tools/build_m19_s3a1_in_memory.py) reconstruit P1b exact, réassemble les sources Sprite/Close/Lifecycle v11, raccorde planner/palette/rang, Show/Move/Change et pré-Get mono-canal, garde voisin impair publié non authentifié, remappe les stubs AP20, contrôle taille/relocation/réserve. [Banc intégré](../tools/test_m19_s3a1_integrated_gate_a.py) et [CI](../.github/workflows/m19-s3a1-integrated-gate-a.yml), 10 shards. Aucun verdict anticipé ; compilation/liaison, couverture de régression et future ASC à confirmer. Alpha.9 et LAST_GOOD inchangées ; aucune promotion. Aucun travail dans une autre branche.

**30/11/2026 — P2b.1 Gate A ciblée PASS.** [CI 46494909577](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46494909577), commit `290fc99` : blank/Get 579 cas ; vrai registre/drain/Retire/Reclaim v11, V39/V40, deux implantations, 750 retraits de layouts et 420 cas complémentaires. Bundle 4614o SHA256 `250caf4a71aa3fb23aefbcdd9d212d7669c4ec7684ea66b4f79d18f58245fe88`. [Régression P2a PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46494909626). OS modélisé, B/C/D non testées.

**30/11/2026 — P2a Gate A ciblée PASS.** [CI 46493687916](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46493687916), commit `fab7efe` : deux assemblages déterministes, bundle v10 1776o / v11 2570o (+794o), SHA256 v11 `8be3b328d857f90cb9638f82d4c0b506ba9ddf1ebcaf71872055c02e1ef6f9d5` ; deux implantations CPU, chacune 125 layouts, 375 retraits modélisés et 26 corruptions refusées. Marge UNIT142 estimée 1322o, non preuve de liaison finale. Le registre et le drain sont exécutés nativement, seulement les callbacks Retire/Reclaim restent modélisés pour P2a. Aucune activation, B/C/D non testées. Alpha.9 et paire active inchangées.

**30/11/2026 — P2b.1 engagée (accord auteur « next »).** source-only, un blank et un Get pour chaque simple (2..7, état5), attachés toujours paire alignée (état7). Adaptation du corps de retrait compact P1b, masque relatif bit0 pour un simple même impair, journal v11 et garde du voisin, scans de toutes les références et deux WaitTOF conservés. Banc CPU avec vrais Retire/Reclaim reliés au drain v11, appels OS modélisés ; publication Show/Move/Change encore fixture, pas d'intégration AP20. P2b.2 reste à faire (Show/Move/Change/échange/Drop Stage et pré-Get public, V39/V40). Nouvelle CI ciblée à relever, aucune Gate A PASS anticipée, aucune nouvelle Lib/ASC/ABK. P2c/P3 non engagées.

## Contrat interne

| Phase | Simple v11 | Attaché v11 |
| --- | --- | --- |
| Alloc blank | D0 descriptor, D1=0 | D0/D1 deux descriptors |
| Canaux | 2..7 | 2/3, 4/5, 6/7 |
| Get confirmé | 5 | 7 |
| Publication logique | 15/31 | 15/31 |
| Masque physique confirmé avant retrait | 1 | 3 (1 si partiel) |
| Retrait consommé | 4 | 5 puis 4 (ou 4) |
| Retiré / terminal reclaim | 20 / 32 | 20 / 32 |

Le registre v11 garde ses offsets 228o/1484o. Pour un simple, les trois champs relatifs impairs +8/+56/+76 restent nuls. Le bit0 est relatif au canal réel du record, y compris canal impair. Un état incertain/quarantaine n'autorise aucune récupération spéculative. L'emprunteur garantit provenance, pinning, contexte, palette, stabilité des références et des allocations. Aucune commande publique ajoutée.

## Source

[Overlay de cycle de vie](../tools/m19_s3a1_lifecycle_source.py) applique des substitutions exactes (assertions d'unicité) sur [blank/Get S2d](../src/native/m19_s2/M19_S2D_EXT_BLANK_CHANNELS_MC68020.s) et [émetteur compact P1b](../tools/emit_m19_s2d_ext_close_slice.py). L'ancien code reste intact. Cible MC68020+.
- ALLOC : un seul appel AllocSpriteDataA en simple ; OOM ne crée pas de deuxième allocation ; attaché conserve le chemin V39 de réparation et rollback.
- ACQUIRE : masque 1 ou 3, canal 2..7 avec alignement pair uniquement pour attaché, largeur commune, preuve du numéro/masque, pas de second Get en simple. Refus/retour incohérent gardent les receipts sticky existants. Un voisin réservé n'empêche pas un simple si la largeur est compatible.
- RETIRE : même corps compact, vérification de l'état/journal issue du source P2a avec labels locaux, même contrôle des spans et des numéros, masques relatifs corrects. Le compagnon n'est pas vérifié comme propriété du simple. Les checks structurels des huit entrées Copper et la recherche en lecture seule de toute référence à nos allocations sur les huit canaux restent nécessaires. Le retrait ne modifie que les canaux confirmés ; jamais de FreeSprite sur un canal étranger. Deux WaitTOF et stabilité des listes conservés, aucune libération de donnée si une référence résiduelle est observée.
- RECLAIM : appels FreeSpriteData natifs après preuve de retrait, exactement une fois par pointeur, puis cache/record effacés par le vrai drain v11. Pour l'état privé zéro, absence d'exposition au DMA reste une obligation de l'appelant.

## Gate A ciblée prévue

[Banc CPU](../tools/test_m19_s3a1_lifecycle_gate_a.py) et [CI](../.github/workflows/m19-s3a1-lifecycle-gate-a.yml). Parent P1b exact et SHA du fragment P2a inchangé en mode par défaut. Le banc P2a gagne une option de liaison du vrai corps, aucun changement de ses scénarios ni de la sortie par défaut. Assemblage double des fragments. Test de blank/Get sur V39/V40, trois largeurs, six canaux simples/ trois paires, largeur/voisins/erreurs d'OS et quarantaine. Le banc relie les vrais Retire/Reclaim au registre v11 pour les 125 layouts à deux adresses (V39 et V40), hauteur et stage variés, retrait sélectif, contrôle des peers, cas partiels et drift des références/WaitTOF, Close collectif. Appels OS seulement modélisés. Les images déjà publiées sont **fixtures** dans le banc de retrait : l'acquisition et la publication ne forment pas encore une chaîne continue dans ce banc. Ne pas assimiler cette preuve à la validation DMA réelle ou à l'intégration AP20.
 
## Suite et limites

P2b.2 doit adapter les consommateurs des anciennes phases/masques par paire dans First Show, Move, Exchange, Drop Stage et les helpers de pré-Get. Les appels OS MoveSprite/ChangeExtSpriteA doivent aussi être vérifiés quant aux effets sur le voisin, spécialement pour un canal pair avec un voisin impair appartenant à un autre client. Préserver les checks V39/V40 et les chemins de quarantaine ; pas de contournement par écriture directe des structures OS. P2c raccorde le planner, le registre et le cycle de vie aux clients Sprite/Close et vérifie le budget/PC16. P3 reste l'intégralité sur l'image exacte. Aucun test WinUAE demandé à P2b.1.

**Statut : en qualification CI, aucune Gate A PASS anticipée.** Alpha.9, LAST_GOOD, ASC, ABK, archives et autres dépôts inchangés. Branche main uniquement.
