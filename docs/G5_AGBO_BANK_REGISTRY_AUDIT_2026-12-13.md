# G5 — Audit AGBO, registre de banques et budgets mémoire (13/12/2026)

## Statut et périmètre

**Audit statique sur `main` à la révision `3616086e437722cd43391bed01c686b45b6b7e85`.** Aucune modification du code natif, des builders, de `dist/AMOSPro_AGA.Lib`, de `LAST_GOOD`, des ASC/ABK ni des tests qualifiés. Ce document est une **proposition de corrections et de contrôles** : aucune nouvelle Gate A, B, C ou D n'est revendiquée.

- Candidate active : **0.15.0-alpha.25**, 199 216 octets, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. Le parcours G6 V1 est historiquement B/C PASS ; le témoin G6 V2 Runtime transmis le 13/12/2026 est PASS, sans baisse Chip/Fast entre les deux mesures de référence après clôture du journal. Le nouveau Compiler V2 et l'endurance ne sont **pas demandés** par l'auteur.
- La chaîne G5-P1/P2/P3/P4b a des **preuves CPU ciblées et CI historiques**. Les premiers lots étaient des candidats en mémoire ; ne jamais confondre leur Gate A avec la validation de toutes les limites de l'alpha.25. [G5 Bob](G5_BOB_GEOMETRY_2026-12-07.md), [G5 AGAPIC](G5_AGAPIC_GEOMETRY_2026-12-07.md), [G5 Batch P4b](G5_BATCH_WORD_CAPACITY_2026-12-08.md).
- Cible native : **MC68020/68EC020 minimum**. Rester exclusivement sur `main`. Les changements de code, de capacité, d'architecture et toute bascule binaire nécessitent un accord distinct.

## 1. Contrats et tailles vérifiés dans les sources

| Élément | Limite conservée | Ancrage et interprétation |
| --- | ---: | --- |
| Bobs persistants | **64** | Table privée, **24 octets par slot**, soit 1 536 octets de données de slots, hors racine et autre état ; [source](../tools/m19_p0e_object_table_emit.py). Ce n'est pas une allocation Chip par Bob. |
| Registre Chip des banques AGBO | **256 nœuds** | `MAX_NODES=256` et `NODE_SIZE=32` ; **8 192 octets de métadonnées** pour 256 nœuds, hors surcoûts Exec, contextes et copies Chip ; [source](../tools/m19_p0c_bank_registry_emit.py). |
| Nombre / ID d'images AGBO | **4 096** | IDs 1..4096, tri croissant et unicité ; limite de format/capacité retenue par l'auteur, à maintenir. |
| En-tête / entrée AGBO v1 | **32 / 40 octets** | Entête `AGBO`, répertoire de `N` entrées. Taille maximale de répertoire avec en-tête : **32 + 40 × 4096 = 163 872 octets** ; [modèle de format](../tools/m19_p0a_multi_bob_abk.py). |
| Banque AMOS AGBO | **16 Mio** | **16 777 216 octets** de payload AGBO maximum, dont répertoire et données ; l'enveloppe AMOS et les allocations temporaires s'ajoutent. |
| Aire image | **4 194 304 pixels** | Produit largeur × hauteur, conservé dans les validateurs/stagers. Différent d'une limite d'axe. |
| Géométrie Bob G5 | Axes **1..32767**, profondeur **1..8** | Stride AGBO compact = `2 × ceil(W/16)` octets/ligne, ≤4096 ; stride destination paire ≤28670 dans le chemin graphics/Blitter, borne conservatrice issue de V40 ; [contrat](G5_BOB_GEOMETRY_2026-12-07.md). |
| Fonds B8 | **2 Mio par page** | Budget maximal de sauvegarde sur une page, **pas** une réservation garantie ; double buffering et contraintes Chip restent à contrôler. |
| Batch BOB1 | Indépendant des 64 Bobs | P4b accepte un `Count` jusqu'à **65535** dans son garde MC68020, avant vérification stricte de la banque `16 + 20×Count`. À 65535 : **1 310 716 octets**. Une réussite de 65535 dessins et une Gate B/C pour cette limite **ne sont pas démontrées**. |

Pour une image planaire AGBO sans masque, les données occupent `stride × H × profondeur`. Avec masque 1 bit, ajouter `stride × H`. Le total du payload est `32 + 40×N + somme(données images et masques)`, sous le plafond de 16 Mio. Les budgets imposent des **refus propres** lorsque les ressources effectives sont insuffisantes ; ils n'impliquent pas qu'une grosse banque puisse être intégralement préparée en Chip sur toute machine AGA.

**Provenance :** [source du format et du modèle](../tools/m19_p0a_multi_bob_abk.py), [validateur et stage Chip](../tools/m19_p0c_checked_bank_stage_emit.py), [capture/transaction AMOS](../tools/m19_p0a_get_bob_emit.py), [réécriture d'une banque](../tools/m19_p1e_bank_repack_emit.py), [G5-P1](G5_BOB_GEOMETRY_2026-12-07.md), [G5-P4b](G5_BATCH_WORD_CAPACITY_2026-12-08.md). Ne pas confondre AGBO, AGAPIC, AGACBLK et BOB1.

## 2. Point P1 — 257e banque : défaut de garde confirmé statiquement

**Source examinée :** [`m19_p0c_bank_registry_emit.py` lignes 205–232](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/3616086e437722cd43391bed01c686b45b6b7e85/tools/m19_p0c_bank_registry_emit.py#L205-L232), [préparation lignes 103–146](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/3616086e437722cd43391bed01c686b45b6b7e85/tools/m19_p0c_bank_registry_emit.py#L103-L146), [fermeture lignes 177–202](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/3616086e437722cd43391bed01c686b45b6b7e85/tools/m19_p0c_bank_registry_emit.py#L177-L202) et [préparation explicite P0j lignes 89–108](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/3616086e437722cd43391bed01c686b45b6b7e85/tools/m19_p0j_explicit_bank_stage_emit.py#L89-L108).

**Raisonnement sur le source actuel :**

1. `registry_find` initialise `count=256` et `bad=0`. À chaque nœud présent, il vérifie `count`, le décrémente, puis compare le numéro de banque.
2. Après 256 nœuds valides et une **recherche infructueuse**, `count` est à zéro. Au passage suivant, la routine teste **d'abord `node==0`** et saute vers `registry_find_exit` ; elle ne pose donc pas `bad=1`.
3. Le chemin `registry_prepare_entry`, ainsi que `explicit_registry_prepare_entry` de P0j, voient « banque absente et recherche non cassée », puis peuvent allouer/publier **un 257e nœud**.
4. `registry_close_entry` n'effectue que **256 itérations au maximum**. En présence du 257e nœud, un reliquat de registre/cache devient possible lors de la fermeture. L'impact réel sur la mémoire et le fonctionnement d'AMOS **n'a pas été reproduit**.

**Qualification du constat :** défaut **déduit directement du contrôle de flux source** ; présence effective d'un 257e nœud, fuite Chip, Guru ou corruption **NON TESTÉS**. Ne pas utiliser le résultat mémoire G6 (deux banques seulement) pour écarter ce scénario.

**Correctif proposé (non codé) :** avant toute insertion, distinguer explicitement les trois états `FOUND`, `ABSENT_WITH_CAPACITY`, `FULL_OR_CORRUPT`. Quand le dernier nœud a consommé le budget de 256 et qu'aucune banque ne correspond, **refuser avant `AllocVec` et avant staging Chip**. La recherche d'une banque déjà présente au 256e nœud doit rester positive. Les deux chemins P0c et P0j doivent partager le même résultat. Préserver les gardes ownership/cycles/CPU et les mécanismes de rollback, sans suppression du garde 256.

**Impact provisoire :** pas de changement de format, signature AP20, plafond ou allocation permanente en fonctionnement normal. Code natif supplémentaire probablement limité à quelques instructions, mais **taille exacte, portée PC16, éventuel trampoline et coût 68020 à mesurer après émission source** ; ne pas annoncer un delta en octets tant que la reconstruction n'existe pas. Un nœud refusé évite jusqu'à 32 octets de métadonnées plus contexte/cache Chip éventuel et frais Exec, sans pouvoir quantifier ces derniers.

## 3. Points à vérifier, sans défaut Runtime déclaré

| ID | Nature / source | Risque ou question | Vérification demandée |
| --- | --- | --- | --- |
| AGBO-02 | Identité banque/caches : [`m19_p0f_bank_stamp_emit.py`](../tools/m19_p0f_bank_stamp_emit.py) et [P0j lookup](../tools/m19_p0j_explicit_bank_lookup_emit.py) | Le stamp reconnaît lui-même ne **pas** prouver l'époque d'allocation en cas de réutilisation ABA avec même adresse, génération et données. Ce n'est pas une corruption observée. | `Erase/Load/Reserve`, changements de génération, réemploi d'adresse contrôlé, échec sans ancien pointeur DMA utilisé, reprise après restage. |
| AGBO-03 | Banque et page : [stage Chip P0c](../tools/m19_p0c_checked_bank_stage_emit.py), [G5-P1](G5_BOB_GEOMETRY_2026-12-07.md) | Une banque AGBO valide en Fast peut ne pas tenir en Chip ; la limite 16 Mio de fichier n'est pas une capacité Chip. | Injection d'échecs `AllocVec` et `WaitBlit`, conservation de l'ancienne sélection/cache, aucun Swap ni DMA après refus ; mesures Chip/Fast séparées. |
| AGBO-04 | Image/format : [P0a](../tools/m19_p0a_multi_bob_abk.py), [G5-P1](G5_BOB_GEOMETRY_2026-12-07.md) | Vérifier les frontières de tailles et de répertoire avec toutes les variantes profondeur/masque, sans supprimer les bornes retenues. | 4095/4096/4097 IDs, aire 4 Mi-pixels et 4 Mi+1, 16 Mio exact et dépassement, offsets/padding et retour non destructif. |
| AGBO-05 | Objets/pages B8 : [table 64 slots](../tools/m19_p0e_object_table_emit.py), [lifecycle End](../tools/m19_p0j_end_lifecycle_emit.py) | Références objet→banque, ressources d'arrière-plan par page et états READY/DIRTY pendant Bank Free, Close ou End. | 64/65 slots, 1 et 2 pages, budget 2 Mio/page, refus en attente DMA, 2 cycles de fermeture et réouverture ; pas de front modifié. |
| AGBO-06 | Batch : [P4b](G5_BATCH_WORD_CAPACITY_2026-12-08.md) | `Count` BOB1 distinct des Bobs persistants, borné par `MULU.W` et la taille réelle de la DATA bank. | 513, 1024, 4097, 65535 avec banque insuffisante, 65536/0/-1 refusés avant lecture ; mesurer le coût temporel. |

Le modèle `TypeOfMem` sur les bornes d'une plage **ne prouve pas** à lui seul l'appartenance de tous ses octets à une allocation unique. Auditer les spans par allocation, les canaris et le rollback avant de déclarer robuste une nouvelle durée de vie. [Inventaire NAT-03](FUTURE_LIMITS_OS_COMPATIBILITY.md).

## 4. Campagne CPU/CI à concevoir avant toute modification native

**Cible :** vrai code MC68020 émis depuis les fournisseurs source autoritatifs, deux placements AP20 relocalisés, services Exec/AMOS/graphics simulés et banque source à contenu déterministe. Gate A ciblée uniquement.

| Cas | Résultat requis |
| --- | --- |
| Recherche registre vide / banque neuve | Préparation réussie, un seul nœud publié. |
| 255e puis 256e banque distincte | Succès ; compte borné à 256. |
| Recherche de la banque située en **256e position** | Succès sans allocation supplémentaire. |
| 257e banque **absente** | **Refus sans allocation, sans nouveau nœud, sans changement de sélection et sans perte de cache**. |
| `Aga Bob Bank N` et chemin P0j explicite | Même refus à capacité pleine ; aucun dessin ni Swap. |
| Libération d'une banque puis insertion d'une nouvelle | Succès, compte de nouveau 256 ; autres caches inchangés. |
| 256 banques puis Close et End | Libération de tous les nœuds et de leurs allocations Chip, propriétaire nettoyé, deuxième appel idempotent. |
| 257e nœud artificiellement injecté ou chaîne cyclique | Refus sûr, jamais de parcours infini ni sortie de zone ; signalement de l'état non nettoyé plutôt qu'un faux PASS. |
| Échec de staging, `AllocVec`, `FreeVec` ou contexte étranger | Rollback exact, pas d'écrasement d'ancien cache, pas de pointeur Chip publié invalide. |
| Bornes format/mémoire §3 | Refus avant écriture ou, pour Batch, BACK partiel explicitement DIRTY et jamais présenté. |

**Critères obligatoires avant intégration :** source et parent SHA vérifiés, aucune transformation issue d'un désassemblage de `.Lib`, différences natives localisées, ABI/AP20 et PC16, canaris mémoire, libération après `WaitBlit`, politique MC68020, regressions G5/G6 et contrôle de l'intégrité de `LAST_GOOD`. Qualifier ensuite le seul binaire candidat regroupé selon les Gates nécessaires ; **aucun nouveau test Compiler G6 V2 ni endurance n'est demandé**.

## 5. Ordre des corrections proposé, non encore autorisé

1. **G5 — registre plein (P1)** : corriger uniquement le refus de la 257e banque dans la source vérifiée commune P0c/P0j ; coût machine faible *à mesurer* ; aucune évolution de capacité.
2. **G5 — frontières des payloads (P1/P2)** : rejouer les cas AGBO de 4096 images, 4 Mi-pixels, 16 Mio, stage Chip et 2 Mio/page. Corriger uniquement les écarts prouvés ; coût mémoire nul si seuls des tests sont ajoutés.
3. **G5 — identité et cycle de vie (P2)** : investiguer ABA, Bank Free/Close/End et transaction des fonds sur deux pages. Ne pas introduire silencieusement une nouvelle architecture ou un registre supplémentaire.

**Stop avant code :** demander l'accord explicite de l'auteur avec un périmètre/delta source et estimation de coût consolidés, suivant `EXTENSION_SOURCE_RULES.md`. Aucune construction de nouvelle Lib ni promotion par le présent audit.
