# G5 / version 0.15 — un seul chantier, 128 Bobs maximum

**Décision auteur du 09/12/2026 : capacité fixe de 128 Bobs (ID 1..128), non extensible à 256 et non dynamique. Les 128 Bobs restent dans le périmètre de la 0.15.** Cette capacité est une limite fonctionnelle explicitement acceptée ; les autres règles de géométrie, profondeur, stride, sécurité et OS demeurent applicables.

**Un seul builder de travail RAM :** [build_m19_g5_015_bob_single_candidate_ram.py](../tools/build_m19_g5_015_bob_single_candidate_ram.py), [inventaire obligatoire des commandes](../tools/m19_g5_015_bob_public_closure.py) et [banc de test](../tools/test_m19_g5_015_bob_single_candidate_cpu_ap20.py). Les anciens jalons P5xx ne doivent plus être prolongés un par un. Les futurs raccordements doivent alimenter **cette même candidate** et sa matrice de fermeture, sans seconde table P5d, autre branche ou nouveau binaire installé.

## Provenance vérifiée et premier raccordement

La source P5aj est reconstruite depuis le builder autoritatif, exactement : HUNK **273 928 octets/318 sections AP20**, SHA256 `6833d3c3a9edfae1aca6e2fce1b478a3898a641b1df7dd6e4b2892a0c64d5efd`. Le nouveau builder préserve le code natif P5ah/P5d/P5k/B8 octet pour octet et ajoute seulement deux sections AP20 :

- marqueur `GetP` groupe **317** ;
- relais RBSR `Aga Screen Open` groupe **318** vers la même racine native déplacée **317→319** ;
- **dix anciennes références** (six routes publiques initiales, deux privées, Clear, Update) rebasées sur 319 sans perte d'offset ;
- corps original d'Open **groupe145/offset62656 intact**, toujours nécessaire à P5af ; le jeton public passe vers le nouveau relais **en RAM seulement** ;
- marqueur `Rjsr` P5ah vers B7 groupe249 conservé, **non exécuté**. Relocation AMOS réelle toujours à prouver.

**La création de cette route ne prouve pas que le vrai Open fonctionne sous AMOS Runtime ou Compiler.** En particulier P5ah dépend d'une relocation réelle que les modèles MC68020 injectent artificiellement ; ne jamais livrer une Lib sur cette seule preuve.

## Périmètre exhaustif et fermeture obligatoire

Le manuel FR alpha.14 énumère **22 commandes Bob, numéros 062..083**, et trois commandes de contexte : `Aga Screen Open`, `Aga Screen Close`, `Aga Swap`. L'inventaire logiciel vérifie **25 noms et 119 signatures AMOS**, avec une exigence de route native commune pour les commandes marquées « préparées ».

**9 routes préparées dans la RAM :** `Aga Bob`, `Aga Bob Off`, `Aga Bob Draw`, `Aga Bob Clear`, `Aga Bob Update`, `Aga Bob Auto Update`, `Aga Screen Open`, `Aga Screen Close`, `Aga Swap`.

**16 commandes encore non raccordées ou non justifiées sur la nouvelle racine :** `Aga Bob Bank`, `Aga Bob Bank Free`, `Get AGA Bob`, `Make AGA Bob Mask`, `No AGA Bob Mask`, `Aga Bob Blit`, `Aga Bob Priority`, `Aga Limit Bob`, `Aga Del Bob`, `Aga Ins Bob`, `Aga Bob Col`, `Aga Bob Flip`, `Aga Bob Planes`, `Aga X Bob`, `Aga Y Bob`, `Aga I Bob`.

Les fonctions indépendantes de la table des objets ne réclament pas nécessairement un nouveau moteur natif : elles doivent néanmoins être **auditées et reliées ou explicitement démontrées compatibles avec P5d** avant de sortir de « pending ». Les getters, limites, priorité, flip, plans et collision ont encore des plafonds/états 64 dans leurs sources historiques. Ne jamais marquer une commande comme terminée sur la seule présence d'une vieille entrée 64.

L'audit historique [m19_g5_b7_128_dependency_audit.py](../tools/m19_g5_b7_128_dependency_audit.py) trouve toujours dix **fichiers sources** historiques 64 ; cette liste n'est **pas** un inventaire exhaustif des commandes, ni une preuve que les dix chemins restent appelables dans la nouvelle image.

## Reçu GitHub Actions ciblé

**[CI candidate unique 48381504162 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48381504162)**, code du commit `4036a3f786e1fa61fb952ea349674fd54e567dc6` :
- **633 vérifications source/HUNK/AP20/MC68020 PASS**, **18 dispatchs** sur deux configurations mémoire pour les neuf routes ;
- **25 commandes identifiées**, 9 routes préparées, 16 encore non résolues, capacité 128, table P5d 128×24 = 3072 octets ;
- **119 signatures AMOS préservées**, anciennes unités 145 et 249 intactes ;
- HUNK **RAM seulement 273 964 octets / 320 unités AP20**, SHA256 `1148625b29de5659b6840b113a4b3094129896c572960b141a91961503f8b888` ;
- dix fichiers historiques 64 signalés **BLOCKED_PUBLIC_128** ; fichiers de distribution et de tests conservés ;
- [CI politique CPU/chemins 48381504165 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48381504165).
Un premier workflow [48381324947](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48381324947) a échoué avant tout job à cause d'un nom d'étape YAML non échappé ; corrigé au commit `4036a3f`. Cet échec n'était ni un défaut du code 68k ni une qualification source.

## Critères de fin — sans prolifération de prototypes

1. **Un seul propriétaire P5d 128, une seule transaction B8 deux pages, aucune nouvelle table 64/256** ; identité, offsets et allocation/désallocation vérifiés.
2. **25 API examinées** : toutes les commandes nécessitant P5d portent la même identité ; les fonctions autonomes restent compatibles sans doublon d'état. Plus aucune route historique 64 accessible pour un Bob 65..128.
3. **Open/End/Close intégrés** : sérialisation des appels, récupération de refus Safe/Disp, rollback, extinction après End et libération des deux snapshots vérifiées.
4. **Gate A intégrale sur l'image exacte**, puis **une campagne transversale** AMOS Runtime B et véritable AMOS Compiler C ; Gate D matériel séparée. Garde explicite sur la relocation réelle du témoin Rjsr P5ah et sur la sécurité DMA/Blitter.
5. Aucune activation de `dist/AMOSPro_AGA.Lib`, aucune promotion `LAST_GOOD`, aucun ASC actif ni campagne Sprite sans autorisation explicite.

**État actuel : NON INSTALLABLE** malgré les 633 PASS ciblés. Le builder est désormais le point de convergence unique, pas une livraison de version 0.15.


## 09/12/2026 — X/Y/I natifs 128 + banque B7 inchangée prouvée

**Même builder RAM**, pas de deuxième moteur ni nouvelle version. Source `m19_g5_015_bob_getters_128_emit.py` append-only à la racine P5ah/P5d/P0f/P5k. `Aga X Bob`, `Aga Y Bob`, `Aga I Bob` lisent la vraie table P5d 128×24 après `life_preflight` (CPU 68020/owner/allocation), vérification de la registration P5k, puis `identity_check_entry` P0f (banque AGBO vivante et stamp). Les lectures ne modifient pas les fonds et restent possibles lorsque B5 est READY ; refus/identifiant absent/stamp invalide → sentinelle `-32769`, D2=0, A3 conservé.

Trois marqueurs **GetP** requis par les signatures AMOS **`00`** : marqueurs AP20 **319,321,323**, stubs getters **320,322,324**, racine native originale 317→**325** avec préfixe P5ah byte-exact. Open reste GetP317/stub318, dix anciens stubs pointent vers la même racine. Original Open groupe145/offset62656 et groupe B7 249 intacts. Le témoin Rjsr P5ah non exécuté demeure dans le préfixe : sa relocation réelle sous AMOS est toujours non prouvée.

**[CI source/CPU 48384017113 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48384017113)** au commit `7fca9237d05da7215b0a41a0f0bfa01dcf4793b2` : **114 scénarios CPU getter** (ID 0/1/64/65/127/128/129, Bob inactif, owner étranger, stamps incohérents, B5 READY, deux placements) et **639 contrôles AP20/source**, 24 dispatchs, 119 signatures préservées. Première [CI 48383405948](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48383405948) FAIL sur la signature getter `00`/marqueurs GetP manquants, **corrigée**, 114 CPU getters y avaient déjà PASS. 

**[CI de confirmation 48384766727 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48384766727)** au commit `ddf6f8ca9920aa468df22bbcd67c926e108ea8e4` : mêmes **114 CPU getters +639 AP20**, plus **63 contrôles natifs P5k liés**, dont **42 scénarios** où la vraie unité B7 Bank Select est utilisée avec **128 Bobs simultanément actifs**. L'original `Aga Bob Bank` reste donc **compatible inchangé**, son token RBSR et B7 groupe249 byte-exacts, et P5k utilise le même `bank_active_state` original. **Il s'agit d'une compatibilité démontrée, pas d'un 13e relais P5.** [Politiques CPU et chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48384766732).

**Image exacte RAM** : **274276 octets /326 sections AP20**, SHA256 `07fa13d8f036dc2fd40d12a78d55bc8dba80f9727fec79238f42dc6fbd50a839`, groupe natif **325**, **12 routes préparées +1 route source-compatible inchangée +12 commandes en attente = 25**. Les dix fichiers historiques limités à 64 sont toujours surveillés comme fichiers sources ; leur existence ne démontre ni l'activation d'un chemin 64 ni la fermeture des douze commandes restantes. **NON INSTALLABLE, Gates A intégrale/B/C/D/DMA réel NON EXÉCUTÉS**.

### Douze commandes restantes : ordre de travail sans sous-candidates

- **Gestion des banques/images (7)** : `Aga Bob Bank Free`, `Get AGA Bob`, `Make AGA Bob Mask`, `No AGA Bob Mask`, `Aga Bob Blit`, `Aga Del Bob`, `Aga Ins Bob`. Contrôler identité P0f, publication P1e/P5li, cache Chip B7 et fonds physiques B8. Ne pas considérer une fonction indépendante comme compatible sans preuve d'absence d'effet de bord sur les 128 Bobs.
- **État graphique par Bob (4)** : `Aga Bob Priority`, `Aga Limit Bob`, `Aga Bob Flip`, `Aga Bob Planes`. Les sources P1c/P1d/P2b/P2c conservent leurs listes/slots 64 et le nouveau peintre P5i ne consomme pas automatiquement ces états. Nécessite une intégration réelle des 128, pas seulement la suppression d'une comparaison `64`.
- **Collision (1)** : `Aga Bob Col` ; le contrôle de paire historique P2a refuse au-delà de 64. Lier à l'identité P5d/P0f et à la géométrie effective sans recréer de table.

Les vrais Open/End, la sérialisation des callbacks, Compiler B/C, les traces DMA restent des exigences **transversales**, indépendantes de ce décompte de commandes. La **limite définitive reste 128** : aucun développement prévu au-delà.
