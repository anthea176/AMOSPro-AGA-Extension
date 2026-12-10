# G5 / version 0.15 — un seul chantier, 128 Bobs maximum

**10/12/2026 — G5 Flip P2b couleur+masque natif (SOURCE, CI EN ATTENTE) :** dans l'unique root339 RAM, source-pinned P2b MC68020 de miroir des plans 1..8 et du masque 1-bit 9e plan, modes normal/H/V/HV, largeurs non multiples de 16 et jusqu'à 32767 selon budget AGBO d'origine. Le seul delta à l'émetteur P2b historique est la garde MAX_SIDE 4096→32767, deux comparaisons source-vérifiées sans déplacement de labels. Test CPU autonome avec oracle des pixels, padding et refus sans mutation ; contrôle des octets exacts dans la candidate AP20. **Pas encore raccordé à B7 / allocations Chip / hotspots source authentifiés / Col ; aucune commande publique Flip activée.** CI source/AP20 à relever ; Gates B/C/D et DMA réels non exécutés ; pas de Lib/ASC/ABK changée.

**10/12/2026 — G5 Planes B7 confirmé par CI :** [48592829427 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48592829427) et [politique CPU 48592829386 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48592829386), source `9c7287647305d2403016c8c088d3908d435431f0`. **76 CPU Planes** pixels exacts sur deux pages et 8 plans, **74 Limit**, 653 AP20 PASS, 38 dispatchs, 119 signatures. Reçu RAM **296064 octets /340 AP20 SHA256 `75a09d45ea1e3dbbb728d74c1565e66f270db540523776852cb43c826a7bf43e`**, racine native339. Toujours **19 routes +1 Bank /5 publiques non raccordées ; NON INSTALLABLE**. Reçu historique avant Flip source.

**10/12/2026 — G5 Planes 128 rendu B7 (source + test pixel, CI à relever) :** le builder RAM unique place la table P5d/B8 des 128 masques avant le peintre Priority, sans second propriétaire. Le mode destination est capturé selon owner+epoch, puis inscrit dans la portée B7 étendue à 20 octets, propriétaire armé en dernier et tout effacé au retour. Un second hook issu du P2c historique applique le masque 0..255 au vrai RastPort.Mask après InitRastPort, avec retour strict au P2c original quand la portée est absente. Aucun BitMap/Chip ou token supplémentaire, ni changement de logique Limit, hotspot ou Safe/Blitter. Le nouveau banc groupe249/339 vérifie quatre priorités, les deux BitMaps/8 plans, masques 0/$55/$81/$F0/$FF, ancien epoch et masque corrompu (DIRTY sans Swap). **B7 pixel et AP20 à valider en CI, ne pas qualifier par anticipation.** Flip (pixels et masque miroir), Col Flip, P5x et fermeture publique encore en attente ; candidate NON INSTALLABLE.

**10/12/2026 — CI Limit B7 `48543381935` : ÉCHEC DU BANC, avant le premier pixel.** La politique CPU `48543381789`, la syntaxe et les regressions privees (dont 102 CPU Col) passent ; le test lie group249/339 s'arrete sur `ValueError: test fixture only implements main-library calls` dans `amos_link_test_support.relocate`. La correction source du banc isole le marqueur P5ah Rjsr extension13 a son offset exact fourni par le builder, verifie le SHA du prefixe et les 6 octets, preserve le marqueur non execute, reloge les deux regions de part et d'autre et interdit son execution. **Aucun octet natif change par cette correction ; nouveau PASS pixel/AP20 a relever.** Vraie relocation Open/P5ah, B/C/D/DMA toujours non qualifiees. [CI en echec](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48543381935).

**10/12/2026 — delta source G5 Limit B7 rendu ordonné, CI à relever :** le builder RAM unique raccorde le peintre Priority au contexte Limit authentifié, via une portée temporaire B7 de 16 octets (owner/table/ID), effacée à chaque retour du vrai PAINT. Le raccord source modifie uniquement les 10 octets vérifiés de la tête P1d et ajoute un suffixe qui réutilise le véritable calcul P1d des coordonnées/étendues source-destination et le Blitter original. Sans portée, l'ancien chemin reste inchangé. Le nouveau test AP20 exécute les deux groupes de la candidate et compare les deux pages pixel à pixel (global, local, ID128, hotspots signés, epoch périmé, Safe refusé). **SOURCE PRÉPARÉE, PAS DE PASS NI NOUVEAU SHA RAM AVANT CI.** Les cinq routes publiques restent en attente; Priority/Limit/Col ne sont pas publiées, Flip/Planes, P5x et Open/End/Gates restent à finaliser. Aucun fichier dist/ASC/ABK/archives changé.

**10/12/2026 — G5 Col/Limit contexte écran réel qualifié :** [CI 48542111580 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48542111580), [politique CPU 48542111533 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48542111533), source `de751abfdfb8fe7ebd9f013bcee8828a039c0c18`. **102 contrôles CPU** chaîne collision, **46 CPU** géométrie, **653 AP20 PASS**, 38 dispatchs, 119 signatures. Reçu RAM **295400 octets /340 AP20 SHA256 `e168ed68e4c8f3eb1e29db5c11eae53c0f261fae90e33af0e27127f90faefb04`**, natif339. A0/A1/A4 externes ignorés ; dimensions et Limit issus du P5lb/B8 authentifié et recontrôlé. **19 routes +1 Bank /5 restantes ; NON INSTALLABLE**. Gate A intégrale/B/C/D/DMA non qualifiées. Reçu du parent avant le delta ci-dessus.

**10/12/2026 — G5 Col hotspots AGBO qualifiés :** [CI 48534052132 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48534052132), [politique CPU 48534051908 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48534051908), source `346daba4962fa023e6caee6455bbb954350a8f29`. **70 contrôles CPU** de la chaîne privée P0f/P0j/AGBO/P2a, 653 AP20 PASS, 38 dispatchs, 119 signatures. Reçu RAM **293692 octets /340 AP20 SHA256 `7fda7106b8edd4da1c6a0410d48a130281d8c3d08fa401cb4a98ef6c6f873f36`**, natif339. A1 externe ignoré, hotspots signés des banques originales et recontrôle natif. **19 routes +1 Bank /5 restantes ; NON INSTALLABLE**. Gate A intégrale/B/C/D/DMA non qualifiées. Ce reçu correspond au parent avant le delta ci-dessus.

**[ÉTAT COURANT G5/0.15 — 10/12/2026](G5_015_COL_SOURCE_CHAIN_2026-12-10.md)** : [CI 48497784278 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48497784278), **58 contrôles CPU MC68020** de la vraie chaîne privée P0f/P0j → descripteurs P2a → collision rectangle/masque → recontrôle P0f, **42 CPU** du formateur P2a, [politique CPU 48497784229 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48497784229). Candidate RAM **292808 octets /340 AP20**, racine native339, SHA256 `39dc46cd6046bb926d56996778c42cbb7860c91e5d34e20bcdcafcd0edad8294` ; **653 AP20 PASS, 38 dispatchs, 119 signatures AMOS inchangées, 128 Bobs MAX**. **19 routes préparées +1 Bank compatible /5 restantes** : Priority, Limit, Col, Flip, Planes. **Col encore PRIVÉ** : provenance native des hotspots AGBO, Limit/epoch et variantes Chip Flip non reliées. **NON INSTALLABLE**, Gate A intégrale/B/C/D/DMA non qualifiées ; Lib alpha.14/LAST_GOOD/ASC/ABK inchangés.


**[ÉTAT HISTORIQUE G5/0.15 — reçu CPU du 09/12/2026](G5_015_COL_FLIP_SOURCE_STAGE_2026-12-09.md)** : [CI 48418670924 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48418670924), 92 CPU Col pair source P0f, 136 CPU Planes, 70 CPU Limit intersection, 653 AP20 PASS, 38 dispatchs, 119 signatures ; **RAM 287140 octets /340 sections AP20**, SHA256 `2748bf1ddc1fe1e8112bdd9b5d7df7c0ac80fbf7017530d129e38f18d5c23c5d`. Flip mode et hotspot sont ajoutes apres ce reçu ([CI mode](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48419085540), [CI hotspot](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48419678062)) ; ne pas leur attribuer de PASS sans consulter leurs runs. Les cinq API finales restent publiques PENDING. **NON INSTALLABLE** ; aucune B/C/D/DMA reelle qualifiee ; binaires et tests proteges.


**[ÉTAT G5/0.15 AU 09/12/2026 — 19 routes préparées +1 Bank compatible /5 restantes](#)** : [CI native 48415526890 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48415526890), **130 CPU Limit Bob ID 0..128**, [CI 48415252612 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48415252612), **66 CPU Priority mode-aware Draw/Update/Swap +636 CPU tri (mode2 parcours inverse O(128)) +134 CPU peinture B7 128 Bobs**, **653 AP20 PASS, 38 dispatchs, 119 signatures AMOS**. RAM unique **285112 octets/340 AP20**, groupe339, SHA256 `3a8a879a0e3140eb683539a9d6fbd0cca93a8f0659a874d9d5b3e8054ccb71e4`. **Priority reste privée** tant que P5x AutoUpdate/End n'est pas branché ; **Limit reste privée** tant que B7 Safe/Col ne consomment pas le clipping. Les cinq pending sont Priority, Limit, Col, Flip, Planes. **NON INSTALLABLE**, Gates A intégrale/B/C/D/DMA réel non qualifiées, alpha.14/LAST_GOOD/ASC/ABK inchangés. [Rapport technique](G5_015_PRIORITY_LIMIT_STATE_2026-12-09.md).


**[ÉTAT HISTORIQUE G5/0.15 AU 09/12/2026 — 19 routes +1 Bank /5 restantes](#)** : [CI native 48409423234 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48409423234) : **636 CPU Priority privé (128 actifs, Y signé, égalités), 32 CPU Blit, 98 CPU Get/Make/No Mask pré-Open, 653 HUNK/AP20 PASS, 38 dispatchs**. Candidate RAM **281060 octets /340 AP20**, racine native339, SHA256 `7ed382ddf9c7b14335a4df0d03b023b1afb8826755514ca21e47aaea467799a2`, 119 signatures AMOS préservées. **Priority reste PENDING** : le tri privé n'est pas consommé par P5i ; Limit, Col, Flip, Planes également en attente. Plafond 128, unique P5d/B8. NON INSTALLABLE : véritable Open/End, relocation Runtime/Compiler, Gate A intégrale/B/C/D/DMA non qualifiés. Lib alpha.14/LAST_GOOD/ASC/ABK inchangés.


**[ÉTAT HISTORIQUE G5/0.15 AU 09/12/2026 — 19 routes +1 Bank compatible /5 restantes](#)** : [CI 48406244718 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48406244718) ; 32 CPU Blit, 98 CPU AGBO/masques pré-Open, 653 HUNK/AP20, 38 dispatchs PASS. Candidate RAM **280648 octets /340 AP20**, groupe339, SHA256 `98b389b99badc986fed0accf912a60e51a73ed807bdbc1d40aea0e58a395e87c` ; 119 signatures inchangées. Priorité/Limit/Col/Flip/Planes en attente. Source/CPU ciblés ≠ Gate A intégrale/B/C/D/DMA. NON INSTALLABLE, alpha.14/LAST_GOOD/ASC/ABK protégés. [Audit des cinq](G5_015_REMAINING_5_PUBLIC_API_AUDIT_2026-12-09.md).


**ÉTAT HISTORIQUE AU 09/12/2026 — [CI 48399812072 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48399812072) : 18 routes préparées P5d/B8, 1 compatible source (`Aga Bob Bank`), 6 encore non raccordées. 128 Bobs maximum ; candidate RAM NON INSTALLABLE.** Les précédents états 15/25, 14/25, 12/25 et 9/25 ci-dessous sont historiques. **Compatibilité avant Open des commandes de masque encore NON résolue.**

**ÉTAT HISTORIQUE AU 09/12/2026 — [CI 48394504761 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48394504761) : 15 routes P5d raccordées, 1 compatible source, 9 restantes sur 25. Limite définitive 128 Bobs. Candidate RAM non installable.** Les sections historiques qui suivent retracent les précédents états 9/25, 12/25 et 14/25, sans les rétablir comme état courant.

**ÉTAT QUALIFIÉ AU 09/12/2026 — [CI 48392175183 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48392175183) : 14 routes préparées + 1 compatible, 10 commandes en attente ; 128 Bobs maximum, UNE candidate RAM NON INSTALLABLE.** Le détail historique ci-dessous contient aussi les jalons antérieurs 9/25 et 12/25 ; seul le dernier reçu est l'état actif.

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


## Reprise G5/0.15 — 14 routes + banque source-compatible, 10 restantes

[CI unifiée 48392175183 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48392175183) au commit `bb8b1225ff53d0cf7d26eddd7da5b18d526b1e91` :
- **50 CPU MC68020 PASS** sur les **vraies fonctions AMOS `Aga Del Bob` et `Aga Ins Bob`** : nouveau suffixe natif [source](../tools/m19_g5_015_bob_image_edit_128_emit.py), [tests](../tools/test_m19_g5_015_bob_image_edit_128_cpu.py), aucun P1e bis. Adaptateurs de paramètres A3/D3, signatures `00,0,0` et `00,0,0,0,0`, marqueurs `GetP` AP20. Appels à la véritable source P5li déjà incluse dans l'unique propriétaire P5d/P0f/P5k/B8, avec retraite du cache B7 `WaitBlit`, contrôles de banque et publication via P5lg. Refus en READY et avec propriétaire étranger, suppression de la dernière image et insertion dans banque canonique vide testées, en deux placements natifs. **Limite : sur refus d'édition après retraite Chip, le cache reconstituable peut avoir été libéré ; le rollback du cache n'est pas atomique**.
- **114 CPU getters +63 CPU P5k B7 liés +643 AP20/HUNK/MC68020 PASS**, **28 dispatchs**, 119 signatures AMOS préservées, ancien corps `Aga Screen Open` groupe145/offset62656 et groupe B7 249 inchangés.
- **76 CPU MC68020 banque/mask source B7 liée PASS** en deux placements, [CI 48391270921 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48391270921) : `Get AGA Bob`, `Make AGA Bob Mask`, `No AGA Bob Mask` testés pendant que les Bobs 1,64,65,127,128 utilisent les mêmes banques. L'échange de génération AGBO rend les anciens stamps P0f invalides jusqu'à nouveau bind. **Cela ne valide pas encore leur cohérence avec les pages B8 en READY/les transitions DMA** ; ces trois commandes restent donc `pending`, pas `compatible` officiellement.
- [Politique CPU/chemins 48392175196 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48392175196). Tests ciblés, **pas** Gate A intégrale et **pas** Runtime/Compiler réels.

**Image source RAM exacte :** **274480 octets / 330 unités AP20**, SHA256 `c2a4af0de6f24265cc0c5c7dce48a6955cf2c5947930827266bd51136f10574b`, groupe natif **329** ; **14 routes préparées, 1 compatible inchangée (`Aga Bob Bank`), 10 restantes**. Source P5ah/Rjsr non exécuté toujours non qualifié Runtime/Compiler. Aucune Lib installable/promue, aucun nouveau test ASC/ABK.

**Reste précis :** `Aga Bob Bank Free`, `Get AGA Bob`, `Make AGA Bob Mask`, `No AGA Bob Mask`, `Aga Bob Blit`, `Aga Bob Priority`, `Aga Limit Bob`, `Aga Bob Col`, `Aga Bob Flip`, `Aga Bob Planes`.

**Analyse Bank Free :** la source historique [m19_b8_s1_bank_free_emit.py](../tools/m19_b8_s1_bank_free_emit.py) parcourt explicitement 64 slots avant `registry_free` ; elle n'est **pas compatible 128** par simple reconduction. La correction doit utiliser le propriétaire P5d 128 et le vrai B7 `registry_free` avec vérifications B8/B5, snapshot/Blitter, bank_active_state ; jamais relier l'ancien 64.


## Bank Free 128 — 15e route, même propriétaire et vraie source B7

**[CI unifiée 48394504761 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48394504761)** sur le commit `03bd71f05dc215c42cd458bd790ad384b240ce57` : nouveau [source MC68020](../tools/m19_g5_015_bob_bank_free_128_emit.py) et [banc CPU](../tools/test_m19_g5_015_bob_bank_free_128_cpu.py), **64 tests CPU PASS** en deux placements interprété/compilé modélisés. `Aga Bob Bank Free` conserve sa signature **instruction `I0`** : marqueur `GetP` AP20 329, stub330, **même racine native P5d/P0f/P5k/B8/P5li groupe331**.

La nouvelle source ne réutilise **pas** le parcours historique de 64 slots. Elle :
- vérifie l'ownership A5, le CPU MC68020, le vrai garde B8/P5lc et l'état B5 non DIRTY/READY ;
- dérive et authentifie depuis les mêmes sources P5s et B7 les pointeurs du registre Bank Select, du cache Chip, de `registry_free_entry`, ainsi que GfxBase et l'unique table P5d **128×24 = 3072 octets** ;
- effectue **une première passe de validation des 128 slots sans aucune écriture**, puis une seconde passe qui désactive **uniquement les Bobs actifs associés à la banque ciblée**, y compris les ID 65/128 ;
- annule la sélection B7 de cette banque ; conserve intégralement la banque AMOS AGBO et les autres Bobs/banques ;
- appelle la véritable routine B7 `registry_free_entry` (libération **de la seule banque** avec `checked_release/WaitBlit`) sans copie de la liste de cache. Sur refus de libération, les Bobs déjà désactivés **ne sont pas réactivés artificiellement** : arrêt en sécurité.

Le banc a testé refus avant Open, refus READY, propriétaire incorrect, dernier slot actif corrompu (refus **avant** désactivation), synchronisation du Blitter modélisé, maintien du cache/objet d'une autre banque, invalidation de sélection puis réassociation explicite. **Ce sont des modèles CPU et de services, pas la preuve DMA réelle.**

**Résultats cumulés de la [CI unique 48394504761](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48394504761) :** 64 Bank Free CPU +50 Del/Ins CPU +114 X/Y/I CPU +76 AGBO/masks source B7 CPU +63 P5k source B7 CPU +**645 source/HUNK/AP20 PASS**, **30 dispatchs MC68020** ; politiques natives et chemins [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48394504824). HUNK **RAM seulement 275476 octets, 332 unités AP20**, SHA256 `bab6509a22b510f9d510b5936159cc5cb1e8498453b6683d6a2299fc6fc048f5`, natif groupe331, **119 signatures inchangées**. La première [CI 48393726340](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48393726340) a signalé un attendu de test AP20 obsolète (ancienne racine 329 au lieu de 331) ; corrigé dans le banc, résultat final vert. Aucun binaire distribué.

**Neuf commandes non résolues :** `Get AGA Bob`, `Make AGA Bob Mask`, `No AGA Bob Mask`, `Aga Bob Blit`, `Aga Bob Priority`, `Aga Limit Bob`, `Aga Bob Col`, `Aga Bob Flip`, `Aga Bob Planes`. Les trois opérations AGBO disposent déjà d'un test source B7 positif (76 CPU), mais leurs interactions complètes avec B8/READY/DMA restent à prouver. Priority/Limit/Flip/Planes/Col requièrent un vrai parcours 128 et des effets consommateurs du même moteur P5i.

**BLOQUÉE POUR INSTALLATION :** la source présente une candidate de travail, **PAS** une Lib 0.15 qualifiée. Le vrai `Aga Screen Open`/End, la relocation `Rjsr` P5ah sous AMOS et Compiler, Gates A intégrale/B/C/D et la quiescence matérielle restent à qualifier. Aucun changement de Lib alpha.14/LAST_GOOD, ASC, ABK, archives ni des autres dépôts.


## Raccordement G5/0.15 — Get AGA Bob / Make Mask / No Mask avec B8

**Référence :** [CI unique 48399812072 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48399812072) sur le commit `83db9900f0ebb70310f1c7ddbdd9c0e87afcc536`. Politique MC68020 et chemins [SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48399812137). Aucun changement de branche et aucune installation.

La nouvelle passerelle [m19_g5_015_bob_agbo_b8_128_emit.py](../tools/m19_g5_015_bob_agbo_b8_128_emit.py) raccorde **dans la même candidate RAM** les commandes publiques **`Get AGA Bob`**, **`Make AGA Bob Mask`**, **`No AGA Bob Mask`** aux **vraies routines B7 historiques** `get_entry`, `mask_make_entry`, `mask_no_entry` **sans modifier les octets du B7**. Le builder [G5/0.15](../tools/build_m19_g5_015_bob_single_candidate_ram.py) dérive le callback P5i à partir du delta B7 **déjà vérifié dans P5k/P5aa** (pas d'adresse absolue ni de désassemblage). Les entrées AMOS préservent les signatures originales `I0,0,0,0,0`, `I0,0`, `I0` et consomment les paramètres sur A3, y compris en cas de refus.

**Avant toute mutation AGBO**, la passerelle exige P5d live, A5 propriétaire, B5 IDLE (refus DIRTY/READY), cohérence des deux pages B8/P5lc, banque AMOS sélectionnée encore identique, registre B7 et GfxBase authentifiés. Elle retire via la véritable `registry_free_entry` B7 le **seul cache Chip de la banque visée**, avec `checked_release/WaitBlit`, puis appelle la commande B7 originale qui remplace la banque AGBO. Les autres banques et leurs caches Chip restent inchangés. L'ancienne génération AGBO rend les stamps P0f des Bobs 1..128 périmés jusqu'à réassociation. Si l'opération B7 refuse après retraite du cache, le cache reconstituable n'est pas restauré artificiellement.

**Tests et limites exactes :** [test CPU B8/AGBO](../tools/test_m19_g5_015_bob_agbo_b8_128_cpu.py) **80 contrôles MC68020 PASS**, deux placements (interprété/compilé *modélisés*), refus avant Open, READY, propriétaire étranger, publication Get, Make/No Mask, conservation des caches d'une autre banque et invalidation des stamps P0f. Banc B7 source historique lié **76 PASS**, Bank Free128 **64 PASS**, Del/Ins **50 PASS**, X/Y/I **114 PASS**, P5k lié **63 PASS**. [Banc de fermeture HUNK/AP20](../tools/test_m19_g5_015_bob_single_candidate_cpu_ap20.py) **651 PASS / 36 dispatchs** ; **119 signatures AMOS inchangées**, B7 groupe249 et Open origine groupe145 intacts.

**Image RAM finale de ce jalon :** **278132 octets /338 unités AP20**, native groupe **337**, SHA256 `abca837b5b2ab80719e320b5288f4fa7ce70b69e3ce14d2342a401c7a6768bfe` ; **18 routes préparées +1 compatible inchangée +6 restantes sur 25**, plafonnement fonctionnel **ID 1..128**. Le registre de fermeture [m19_g5_015_bob_public_closure.py](../tools/m19_g5_015_bob_public_closure.py) refuse explicitement de conclure à l'installabilité.

**ATTENTION : régression non résolue.** Les commandes de masque pouvaient être appelées avant `Aga Screen Open` sur la voie source ancienne, mais les wrappers 128 exigent aujourd'hui un propriétaire P5d actif et **les refusent avant l'ouverture**. Cet usage doit être restauré et qualifié, en conservant la sécurité du B7/Compiler et sans contourner B8. **Ne pas promouvoir cette candidate**, même si l'API est comptée « raccordée » : ce terme signifie **source publique préparée et tests CPU ciblés PASS**, **pas compatibilité comportementale intégrale**.

**Six API toujours non raccordées à la racine 128 :** `Aga Bob Blit`, `Aga Bob Priority`, `Aga Limit Bob`, `Aga Bob Col`, `Aga Bob Flip`, `Aga Bob Planes`. La vieille famille 64 et les limites de géométrie non justifiées restent à revoir ; le test lexical des 10 fichiers historiques 64 n'est pas le nombre de commandes restantes. **Vrai Open/End, relocation Runtime et vrai Compiler, qualification Gate A intégrale/B/C/D et DMA matériel : NON EXÉCUTÉS**. La Lib alpha.14, LAST_GOOD, l'unique ASC et son ABK sont inchangés.

## 09/12/2026 — validation pré-Open et Blit dans l'unique candidate

### Reçu qualifié



- [CI G5 48406244718 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48406244718) : **19 routes préparées +1 sélecteur Bank source-compatible / 5 encore pending** sur 25 ; **653 contrôles AP20/HUNK**, 38 dispatchs ; 32 CPU Blit, 98 CPU AGBO/masques pré-Open, 114 CPU getters, 64 Bank Free, 50 Del/Ins, 76 AGBO source, 63 P5k ; **119 signatures AMOS identiques**.
- **Un seul** [builder RAM](../tools/build_m19_g5_015_bob_single_candidate_ram.py) et [registre de fermeture](../tools/m19_g5_015_bob_public_closure.py), 128 objets persistants **ID 1..128, jamais 256**, P5d 128×24=3072 octets, propriétaire unique P5d/P0f/P5k/B8, deux pages physiques.
- RAM **280648 octets, 340 sections AP20**, racine native339, SHA256 `98b389b99badc986fed0accf912a60e51a73ed807bdbc1d40aea0e58a395e87c`. Les anciens groupes source 145 (Open) et 249 (B7) sont conservés.
- Les masques **avant Open** utilisent un témoin P5ah **Rjsr non exécuté**. Sa relocation est **injectée par le banc**, pas réalisée sous AMOS réel. `Aga Bob Blit` utilise le même garde B8/P5d et le même peintre B7 Safe, sans Swap implicite ; seulement **32 scénarios CPU ciblés**, pas une preuve de DMA réel.
- **Gates non acquises sur cette image** : Gate A intégrale, B vraie Runtime/Interpreter, C vrai AMOS Compiler, D Amiga physique, Safe/Disp/DMA matériel. **Aucune modification de `dist/AMOSPro_AGA.Lib`, LAST_GOOD, ASC Sprite annulé, ABK, archives.**

Les cinq commandes restantes sont auditées dans [le plan de fermeture](G5_015_REMAINING_5_PUBLIC_API_AUDIT_2026-12-09.md). Les mots « préparées » et « PASS CPU » ne désignent ni une Lib installable ni une Gate B/C obtenue.

## 09/12/2026 — Priority privé, stress 128/128 PASS (historique traçable)

[CI 48409423234 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48409423234), commit [`e792e1c4`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/e792e1c4e8c60e231a85f5e17ee23eb2eded058f) : [émetteur](../tools/m19_g5_015_priority_plan_128_emit.py) et [test MC68020](../tools/test_m19_g5_015_priority_plan_128_cpu.py), **636 contrôles CPU privés** avec 128 Bobs simultanés (2 banques), quatre modes ID/Y, Y signés 32 bits, égalités Y de tous les ID, aucun dessin, refus propriétaire étranger/flag corrompu et table P5d intacte. Premier test [48408177393 FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48408177393) : `CMP` du mode écrasait les indicateurs du `CMP` de Y, corrigé au commit [`9829bf0`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/9829bf0001bf860f2b51c6a01403dda238ab86a2) et qualifié par [48408546922 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48408546922). Le planificateur **append-only** écrit uniquement un scratch éphémère fourni par l'appelant (1 028 octets) et ne possède **aucune seconde table d'objets** ; **le peintre P5i/P5ld ne le consomme pas**. `Aga Bob Priority` reste donc **PENDING**, sans promesse de tri visuel. L'algorithme d'insertion actuel est potentiellement quadratique et n'a **aucune mesure de cycles réelle sur 68020** ; vérifier/optimiser avant de le mettre en boucle de frame.

**Image RAM exacte** : 281 060 octets/340 sections AP20, natif groupe339, SHA256 `7ed382ddf9c7b14335a4df0d03b023b1afb8826755514ca21e47aaea467799a2` ; **653 AP20 PASS, 38 dispatchs, 119 signatures**, 19 routes préparées +1 Bank compatible /5 restantes ; aucun export installable, aucune Gate A intégrale/B/C/D/DMA réel. Alpha.14, LAST_GOOD et campagne Sprite conservées.
