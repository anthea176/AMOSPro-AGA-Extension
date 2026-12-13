# G5 — Audit AGBO, registre de banques et budgets mémoire (13/12/2026)

## Qualification complémentaire — images, 16 Mio et B8

**Gate A ciblée PASS** : [rapport détaillé G5 — frontières AGBO et mémoire](G5_AGBO_PAYLOAD_MEMORY_BOUNDS_2026-12-13.md), [CI 49136502271](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49136502271) et [CI complète B8 49136626024](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49136626024). **39 groupes d'assertions hôte + 94 groupes CPU P0c + 70 groupes CPU B8**, avec régressions historiques P0c **120 cas** et B8 **52 cas**, tous PASS dans leurs exécutions respectives. 4096 images, last-entry corruption, 4194304 pixels et rollback Chip sont vérifiés en CPU modélisé ; la banque **16 Mio exacte** est vérifiée **au format hôte**, sans preuve de stage réel 16 Mio. Les **2 Mio/page B8** correspondent à deux snapshots CPU, non à une réservation de Chip. Aucun nouveau WinUAE ou Compiler.

**Cartographie alpha.25 et modèle HOST qualifiés** : [rapport G5](G5_AGBO_ALPHA25_AXIS_ROUTING_2026-12-13.md), [CI 45 fenêtres natives](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49139809487) et [CI format/Chip/B8](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49139795613) : **37/37 fenêtres G5 + 8/8 comparaisons Get P0a G4 déjà généralisées** dans l'alpha.25. Le seul décalage d'axes repéré dans le modèle Python est maintenant **corrigé côté HOST** : `_geometry()` utilise `HOST_MAX_SIDE=32767`, tandis que `MAX_SIDE=4096` historique des émetteurs MC68020 est inchangé. Aucun source natif, binaire alpha.25 ou `LAST_GOOD` modifié.
## Qualification obtenue — 13 décembre 2026

**G5 : Gate A MC68020 ciblée PASS** sur [la CI 49135776236](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49135776236), revision [4b2962c](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/4b2962cefbb00228cd3b4da02c697c8390158b22). **64 scénarios P0c historiques + 46 contrôles P0j historiques + 90 nouveaux contrôles ciblés** sur deux placements mémoire de véritables instructions MC68020 ; AMOS/Exec/graphics et mémoire Chip simulés. Les placements « interpreted »/« compiled » ne sont pas des Gates B/C AMOS.

- [Émetteur source du correctif](../tools/m19_g5_agbo_registry_full_source.py) : source P0c historique épinglée à son blob Git, remplacement limité à la fenêtre source de recherche dans Bob248 ; aucune modification des fournisseurs historiques.
- [Banc CPU](../tools/test_m19_g5_agbo_registry_capacity_cpu.py) : **256 banques AMOS AGBO réelles** créées, images capturées, copies Chip simulées ; 257e refusée **sans allocation**, recherche/réutilisation du 256e nœud, libération/réinsertion et Close des 256 allocations + Close idempotent. Sur P0j, **254 nœuds de remplissage sont des fixtures**, deux vrais stages supplémentaires, puis refus de la 257e banque sans toucher à la sélection.
- [CI dédiée](../.github/workflows/m19-g5-agbo-registry-capacity.yml) : construit les références de test historiques en répertoire temporaire, sans modifier la Lib canonique.
- **Identité exacte** : parent alpha.25 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12` ; candidate **RAM uniquement** `e053be3c468ca7c70070b173e357947ce52ac49a09c49a7fa5599b0cc198f382`, **199 216 octets**, **11 octets modifiés**, fenêtre Bob248 **[17902,17960)**, **260 AP20 / 120 signatures / PC16 inchangés**. `dist/AMOSPro_AGA.Lib`, `LAST_GOOD`, ASC/ABK et archives inchangés.
- **Non testé sur cette SHA** : Gate A intégrale, WinUAE Runtime B, véritable AMOS Compiler C, Amiga physique D et synchronisation DMA réelle. Le correctif n'est **pas installé**.

Les listes cycliques/corrompues restent à qualifier. Les [tests ABA et de cycle de vie G5](G5_AGBO_ABA_CHIP_LIFECYCLE_2026-12-13.md) ont ensuite montré une **acceptation erronée d'un cache sous ABA forcé** en P0f/P0c/P0j, tandis que Free/Close passent en CPU modélisé et End B7 passe ses régressions historiques ; cela ne valide ni une nouvelle Lib ni une séquence de réallocation exécutée sous AMOS.

---
## Statut et périmètre

**Audit statique initial sur `main` à la révision `3616086e437722cd43391bed01c686b45b6b7e85`.** Depuis cet audit, la variante source G5 a été développée et sa Gate A CPU ciblée est PASS. Aucune Lib installable, aucun `LAST_GOOD`, ASC/ABK ou source historique n'a changé ; B/C/D pour la candidate G5 ne sont pas exécutées.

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

## 2. Point P1 — 257e banque : diagnostic historique et correction source

**Source examinée :** [`m19_p0c_bank_registry_emit.py` lignes 205–232](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/3616086e437722cd43391bed01c686b45b6b7e85/tools/m19_p0c_bank_registry_emit.py#L205-L232), [préparation lignes 103–146](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/3616086e437722cd43391bed01c686b45b6b7e85/tools/m19_p0c_bank_registry_emit.py#L103-L146), [fermeture lignes 177–202](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/3616086e437722cd43391bed01c686b45b6b7e85/tools/m19_p0c_bank_registry_emit.py#L177-L202) et [préparation explicite P0j lignes 89–108](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/3616086e437722cd43391bed01c686b45b6b7e85/tools/m19_p0j_explicit_bank_stage_emit.py#L89-L108).

**Raisonnement sur le source historique non corrigé :**

1. `registry_find` initialise `count=256` et `bad=0`. À chaque nœud présent, il vérifie `count`, le décrémente, puis compare le numéro de banque.
2. Après 256 nœuds valides et une **recherche infructueuse**, `count` est à zéro. Au passage suivant, la routine teste **d'abord `node==0`** et saute vers `registry_find_exit` ; elle ne pose donc pas `bad=1`.
3. Le chemin `registry_prepare_entry`, ainsi que `explicit_registry_prepare_entry` de P0j, voient « banque absente et recherche non cassée », puis peuvent allouer/publier **un 257e nœud**.
4. `registry_close_entry` n'effectue que **256 itérations au maximum**. En présence du 257e nœud, un reliquat de registre/cache devient possible lors de la fermeture. L'impact réel sur la mémoire et le fonctionnement d'AMOS **n'a pas été reproduit**.

**Qualification du constat :** défaut **déduit directement du contrôle de flux source** ; présence effective d'un 257e nœud, fuite Chip, Guru ou corruption **NON TESTÉS**. Ne pas utiliser le résultat mémoire G6 (deux banques seulement) pour écarter ce scénario.

**Correctif source exécuté :** dans `registry_find`, tester `count==0` avant `node==0` pour refuser une 257e banque absente avant toute allocation. La recherche de la banque en position 256 reste positive. P0c et P0j partagent ce parcours ; les gardes owner/CPU, les seuils et le rollback sont conservés.

**Impact source vérifié :** 11 octets modifiés dans Bob248, **0 octet de croissance**, 260 sections AP20 / 120 signatures publiques / PC16 inchangés. Coût en cycles sur un vrai MC68020 non mesuré. Le refus empêche une nouvelle métadonnée de 32 octets et un cache Chip éventuel ; coût exact des allocations Exec non établi.

## 3. Points à vérifier, sans défaut Runtime déclaré

| ID | Nature / source | Risque ou question | Vérification demandée |
| --- | --- | --- | --- |
| AGBO-02 | **ABA P1 OUVERT** : [rapport et banc MC68020](G5_AGBO_ABA_CHIP_LIFECYCLE_2026-12-13.md) | Avec une adresse, génération, liste AMOS et taille **réutilisées à l'identique**, une banque de pixels différents est acceptée à tort par le stamp P0f, un objet P0f, le cache P0c et P0j explicite ; reproduction **en fixture forcée**, pas sur Amiga réel. | Toute solution exige un contrat fiable de notification/invalidation et d'époque d'allocation, à étudier avant code natif ; ne pas conclure ABA sûr depuis la seule Gate A. |
| AGBO-03 | Banque et page : [stage Chip P0c](../tools/m19_p0c_checked_bank_stage_emit.py), [G5-P1](G5_BOB_GEOMETRY_2026-12-07.md) | Une banque AGBO valide en Fast peut ne pas tenir en Chip ; la limite 16 Mio de fichier n'est pas une capacité Chip. | Injection d'échecs `AllocVec` et `WaitBlit`, conservation de l'ancienne sélection/cache, aucun Swap ni DMA après refus ; mesures Chip/Fast séparées. |
| AGBO-04 | Image/format : [P0a](../tools/m19_p0a_multi_bob_abk.py), [G5-P1](G5_BOB_GEOMETRY_2026-12-07.md) | Vérifier les frontières de tailles et de répertoire avec toutes les variantes profondeur/masque, sans supprimer les bornes retenues. | 4095/4096/4097 IDs, aire 4 Mi-pixels et 4 Mi+1, 16 Mio exact et dépassement, offsets/padding et retour non destructif. |
| AGBO-05 | **Cycle de vie ciblé** : [P0c Free/Close et P0j End historiques](G5_AGBO_ABA_CHIP_LIFECYCLE_2026-12-13.md) | Deux banques, gardes propriétaire et GfxBase, échec AllocVec, WaitBlit puis Free, Close idempotent et réouverture **PASS dans les modèles CPU** ; End B7 historique 88/793 PASS. | Pas de preuve d'un End complet de la candidate G5 nouvelle, de DMA matériel ni de Load/Erase/Reserve réels ; transitions des objets et caches à protéger en cas de réallocation ABA. |
| AGBO-06 | Batch : [P4b](G5_BATCH_WORD_CAPACITY_2026-12-08.md) | `Count` BOB1 distinct des Bobs persistants, borné par `MULU.W` et la taille réelle de la DATA bank. | 513, 1024, 4097, 65535 avec banque insuffisante, 65536/0/-1 refusés avant lecture ; mesurer le coût temporel. |

Le modèle `TypeOfMem` sur les bornes d'une plage **ne prouve pas** à lui seul l'appartenance de tous ses octets à une allocation unique. Auditer les spans par allocation, les canaris et le rollback avant de déclarer robuste une nouvelle durée de vie. [Inventaire NAT-03](FUTURE_LIMITS_OS_COMPATIBILITY.md).

## 4. Campagne CPU/CI : résultats et compléments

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

## 5. Suite du chantier après la correction source

1. **G5 — registre plein (P1) : source et Gate A ciblée PASS.** Correctif non activé ; coût en cycles MC68020 à mesurer, aucune évolution de capacité.
2. **G5 — frontières et axes du modèle HOST, Gate A ciblée PASS** : 4096 images et 4 Mi-pixels vérifiés ; 16 Mio exact accepté en format hôte, 2 Mio/page B8 et retour sûr après allocation Chip simulée vérifiés. **Stage Chip natif d'une banque 16 Mio non exécuté**. [Banc HOST 32767 et cartographie](G5_AGBO_ALPHA25_AXIS_ROUTING_2026-12-13.md) : 6 tests de dimensions/ABK/masque, 45 fenêtres G4/G5 non modifiées ; ancienne limite 4096 hôte résolue.
3. **G5 — identité et cycle de vie (P1 ABA)** : [128 assertions ciblées et 881 contrôles End historiques PASS](G5_AGBO_ABA_CHIP_LIFECYCLE_2026-12-13.md) pour les chemins testés, **mais ABA forcé reproduit avec copie Chip périmée** ; correction native d'époque/invalidation à concevoir et autoriser séparément, sans aucune Lib installée.

**Stop avant installation :** l'accord « ok go » porte sur cette correction source et ses tests. Toute nouvelle Lib, promotion ou extension de périmètre exige une décision distincte. L'alpha.25 installable et `LAST_GOOD` restent inchangées.
