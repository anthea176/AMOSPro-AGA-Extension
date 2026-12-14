# 0.15 — G0 sur alpha.26, filiation des routines et préparation B/C groupée

**14 décembre 2026 — audit de périmètre, pas une nouvelle qualification du moteur.** Projet `anthea176/AMOSPro-AGA-Extension`, **branche `main` uniquement**, cible native **MC68020/68EC020 minimum**. Lib active `0.15.0-alpha.26` SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be`, **201184 octets**, 260 unités AP20. `LAST_GOOD` et l'ASC actif sont protégés.

[**Banc G0 reproductible**](../tools/test_m19_g015_alpha26_api_lineage.py) · [**CI documentation/API 49366750132 — PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49366750132) · [**CI précédente du même banc 49366443670 — PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49366443670). La CI vérifie les empreintes exactes de l'alpha.20 historique, de l'alpha.26, de la Lib protégée, du seul ASC actif et des deux journaux originaux Runtime/Compiler ; aucun binaire n'est construit, installé ou modifié par ce rapport.

## 1. G0 — export et étendue exacte du test B/C courant

| Observable G0 | Mesure |
| --- | ---: |
| Alpha.20 historique, source du [source et tests historiques](GENERALISATION_API_0_15.md) | 118 commandes nommées, 119 signatures, 257 unités AP20 |
| Alpha.26 active | **119 commandes nommées, 120 signatures**, 260 unités AP20 |
| Nouveau nom/signature entre alpha.20 et alpha.26 | **`Aga Copper RGB` / `00,0` seulement** |
| Unités AP20 communes, *même index et mêmes octets* | **232 / 257** |
| Unités AP20 communes différentes | **25 / 257** |
| Unités AP20 supplémentaires sur alpha.26 | **3** |
| Commandes de l'API *référencées lexicalement* dans le seul [ASC actif](../tests/current/G5_G6_ALPHA26.asc) | **28 / 119** |
| Commandes non référencées dans cet ASC | **91 / 119** |

**Attention aux déductions :** « référence dans l'ASC » ne prouve pas qu'un chemin a été exécuté, ni son résultat pixel. Inversement, les **91 commandes absentes** de ce test particulier peuvent disposer de bancs historiques, de CI CPU ou de qualifications d'autres versions ; ce ne sont **pas 91 régressions**. Les unités AP20 inchangées prouvent l'identité de leurs octets, **pas** la compatibilité Intuition/DMA ni l'identité de leur environnement/runtime.

Le [test G5/G6 B/C du 14/12](M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md) a exécuté exactement **320×256×8 et 352×288×8** sous **WinUAE Runtime B et véritable AMOS Compiler C**, avec le rendu déclaré OK et les journaux originaux archivés. **Ni 1–7 plans, ni les autres commandes ne bénéficient d'une nouvelle preuve B/C alpha.26** par le seul journal actuel. Le SHA imprimé dans l'ASC est un libellé attendu, **pas une mesure de la Lib réellement installée**.

### Périmètre statique par famille (classification de travail G0)

| Famille | Noms exportés | Référencés dans ASC actif | Absents de cet ASC | Lecture du résultat |
| --- | ---: | ---: | ---: | --- |
| G1 : Screen, primitives, entrée, palette | 48 | 10 | 38 | Beaucoup de fonctions historiques non rejouées en B/C alpha.26 |
| G2 : Fast Icons, cache Chip | 8 | **0** | **8** | Première priorité de couverture multi-plans |
| G3 : C2P et IFF | 7 | **0** | **7** | Deuxième priorité, dépend de `c2p.library` réelle |
| G4 : Sprites, collisions | 19 | 5 | 14 | Priorité géométrie, limite et collision |
| G5 : AGBO/Bobs, CBlock, images | 30 | 7 | 23 | CPU étendu PASS, B/C actuelle limitée aux opérations du banc |
| G6 : Copper | 7 | 6 | 1 | `Aga Copper Move` RGB4 absent de l'ASC RGB24 alpha.26 |

Cette répartition est un **classement pratique par nom** et non une prétention de tester tous les comportements de chaque groupe.

## 2. Filiation binaire ciblée : G2 et G3

Le banc G0 suit pour **chaque nom G2/G3** la signature AMOS, l'index d'entrée AP20, les octets du relais et l'intégralité du groupe natif visé. Il sépare :

| Sources alpha.20 → alpha.26 | Entrée + groupe cible identiques octet pour octet | Relais public identique, groupe cible modifié ailleurs |
| --- | ---: | --- |
| **G2 : Fast Icons** | **3 / 8** | **5 / 8** |
| **G3 : C2P / IFF** | **6 / 7** | **1 / 7** |

Les routes G2 dont le groupe cible diffère sont : `Aga Cache Blit` (**BOBS 248**), `Aga F Chip Bank Create`, `Aga F Chip Stage`, `Aga F Icon Bank Create` et `Aga F Icon Bank Put` (**CORE 145**). La route G3 concernée est `Aga Iff Load` (**CORE 145**). Leur **entrée publique est identique**. Le nouveau contrôle de fenêtre native compare, pour chacune des six routes, le code depuis la destination du relais AP20 jusqu'au prochain point d'entrée AP20 : les six fenêtres sont **octet pour octet identiques** entre alpha.20 et alpha.26, de longueurs respectives **3178, 366, 2520, 316, 972 et 2204 octets**. Le groupe partagé est modifié **en dehors** de ces fenêtres. Cela réduit le soupçon de régression locale ; **ce n'est pas une analyse complète du graphe des appels privés** ni une preuve B/C, car une routine inchangée peut appeler un helper qui a évolué.

Les **trois autres G2** et **six autres G3** conservent **l'entrée et le groupe complet** identiques entre alpha.20 et alpha.26. Les [CI historiques G2](GENERALISATION_API_0_15.md#7-g2-p3--fast-icons-groupés-gate-a-ciblée-pass-07122026) et [G3](GENERALISATION_API_0_15.md#8-g3-p4--c2p-dimensions-dynamiques-gate-a-cpu-ciblée-pass-07122026) expliquent les correctifs 1–8 plans / dimensions dynamiques, mais restent des preuves de **leur candidate source et de leur modèle CPU**, pas un PASS B/C alpha.26 transféré.

**Décision immédiate :** conserver les **15** routes et leurs fenêtres, auditer les **appels vers les helpers privés** des six routes partagées avant de conclure à l'absence de changement de comportement. Concentrer ensuite les oracles pixel/ABI sur les scénarios utiles. Ne pas réécrire G2/G3 uniquement parce que CORE145 ou BOBS248 évolue ailleurs.

## 3. Prochaine campagne groupée B/C — un seul programme, deux exécutions

**Statut : spécification PREPARE uniquement. Aucun nouvel ASC actif ni exécutable Compiler créé.** Ne préparer l'unique ASC transversal qu'après validation automatique de ses ressources et du code source exact. L'ASC demeure sous `tests/design/` pendant sa préparation ; ne remplacer **`tests/current/G5_G6_ALPHA26.asc`** que sur accord distinct et après préflight complet, sans modifier la Lib ni la banque ABK actuelle.

| Bloc d'essai | Cas groupés utiles | Oracle et refus à observer | Préconditions |
| --- | --- | --- | --- |
| G1 : écran et palette | 320×200×**1** plan, 320×256×**4** plans, puis 352×288×**8** plans ; Double Buffer, Blit Fill/Copy/Clear, Plot/Draw/Box, Palette Set/Get, boucle Open/Close. | Pixels à bords/coins, couleur indexée `0..2^Depth−1`, RC, Safe/Disp, nettoyage Chip/Fast par cycle. | ModeID PAL adapté vérifié, dimensions réellement acceptées ; ne pas coder un mode non documenté. |
| G2 : Fast Icons | Icônes historiques **16×16** avec destination 1/4/8 plans ; F Icon, F Blit, capture, Create/Put/Stage, masque et couleur haute non représentable. | Identité pixel opaque/transparence, zéro opaque, haute couleur refusée **avant** dessin/Swap, staging Chip renouvelé après modification. | Formats FICON8/FICHIP8 compatibles, banques libres, ressources d'essai certifiées ; pas de format compact inventé. |
| G3 : C2P/IFF | Petit ILBM réel (largeur non alignée), images 1/4/8 plans, résolution non 320×256, C2P Open/Blit/Zoom/Convert/Close, Iff To Chunky. | BMHD/stride/Rows, limites W×H, palette, conversion pixel réelle, refus/déallocation sur mauvais format et absence de ressource. | Version réelle `c2p.library` + interface Autodoc compatibles ; tests 640×256 uniquement après choix d'un ModeID OS validé. |
| G4 : Sprites | Sprite simple + attaché si canaux réellement libres, déplacement/clipping à quatre bords, limites, Getters, Flip, collisions. | Contrôle visuel, pas de dégradation curseur OS, pas de clignotement lié au Copper, absence de DMA hors champ. | Conserver **sept classiques conditionnels / trois attachés**, aucun S3a.3/S3c. |
| G5 : Bobs / banque | AGBO 1/4/8 plans, masques, 64 objets max, collision/Flip/Update, Get/Bank/Free, puis deux banques 10/11 et `BANK SWAP` avec **réenregistrement avant Draw** selon la politique choisie. | Pixel oracle sur front/back, 65e refusée, priorité, invalidation de banque, `DIRTY` implique Swap refusé, Close réparateur. | Éviter les destructions de banques à chaud dans la même frame ; revenir à un écran neuf après échec DIRTY. |
| G6 : Copper | RGB24 déjà connu et **RGB4 `Aga Copper Move`** en séquences séparées, Wait dépendant de hauteur réelle, coexistence contrôlée avec Sprite classique. | Couleurs/raster observés, RC Off refusé tant que Sprite actif, ressources UCopList rendues. | **Ne jamais relancer `OS_COPPER_REBUILD`**, ni S3c, ni commande exclusive abandonnée. |

**Réduire le temps manuel :** les combinaisons supplémentaires de stride, axes 4096/4097/32767, rejets de troncatures, 255/256/257 banques, 16 Mio et l'essentiel des oracles 1–8 plans restent **en CI source/CPU**, pas dans une longue démonstration WinUAE. Le programme B/C doit privilégier **les transitions entre familles et le retour propre**. Ajouter un écran HiRes seulement après contrôle de la compatibilité mode/profondeur ; ne pas supposer que toutes les combinaisons sont possibles.

### Contrat des deux journaux réels

- **Même ASC exact et même Lib alpha.26 SHA vérifié sur l'installation WinUAE**, démarrage AMOS frais, Chip/Fast/OS/JIT consignés. `SOURCE_TAG` nouveau unique et vérifié par CI, identique dans les deux journaux ; le SHA attendu imprimé n'est jamais présenté comme mesuré.
- **Gate B :** programme fusionné depuis ASCII sous AMOS Professional, `PRG_STATE=1` ; un journal distinct, observable par famille et par mode, `RESULT 1 ERR 0 CLEAN_ERR 0`, transitions sans Guru ni freeze.
- **Gate C :** nouveau véritable exécutable AMOS Compiler créé **depuis exactement cet ASC**, `PRG_STATE=-1` ; même matrice de résultats, journal distinct et retour Workbench/AMOS propre.
- **Compteurs :** nombre de modes valides, appels réussis/refus attendus, Swaps réussis, corrections, Open/Close/Close_Returned et identification de la première étape défaillante. Mesures `MEM PRE_AGA`, `MEM POST_CLOSE` et delta Chip/Fast, en séparant le coût du fichier journal ; une différence non nulle déclenche une analyse, **pas** une preuve de fuite automatique.
- **Périmètre exclu :** `PRG_STATE=0` strict, WinUAE sans JIT ni cycle exact si non observés, toutes les profondeurs non réellement ouvertes, Amiga physique D, endurance longue et publication de la 0.15.

## 4. Conditions de passage G7 / prochaine action automatisée

La [matrice de généralisation générale](GENERALISATION_API_0_15.md) impose une preuve propre à la **candidate exacte**, non des déductions depuis des ancêtres. Ordre de travail recommandé :

1. **G0/G2/G3 :** les six fenêtres sont authentifiées ; identifier leurs appels sortants et leur dépendance aux helpers CORE145/BOBS248, puis reprendre les régressions CPU ciblées qui servent réellement l'API active.
2. **G1/G4/G5/G6 :** compléter les cas d'échec à profondeur basse, clipping, callbacks et ownership par CPU. Aucune augmentation des 64 Bobs, des capacités acceptées ni modification d'architecture sans accord préalable sur coûts et risques.
3. **G7 :** ensuite seulement figer **un ASC unique** en design, passer le préflight AMOS, confirmer les signatures sur la Lib exacte, regrouper dans **deux passages B/C**. Ne pas changer le `dist/` ou promouvoir `LAST_GOOD` sans autorisation expresse.

**Contraintes de conservation :** 64 Bobs persistants, 256 banques préparées, 4096 images par banque, 16 Mio par banque, 4 194 304 pixels par image et 2 Mio par fond B8 restent les budgets acceptés ; **224 octets de marge BOBS**. Le rapport G0 n'autorise aucun élargissement de capacité, nouvelle Lib, nouveau token, nouvelle branche, release ni modification de tests déjà passés.


## 5. Checkpoint de qualification CPU G2/G3 — alpha.26 exacte

**14/12/2026 — GATE A ciblée PASS.** [CI 49377157414](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49377157414), commit `a81f2ea1719ef0a8356abcf7e1833bf1d61e4ae1`, [banc G23](../tools/test_m19_g015_alpha26_g23_cpu.py). Journaux CPU contrôlés : la reconstruction source P2e reproduit la Lib nommée alpha.26 (201184 octets, SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be`). Aucun nouveau binaire ni ASC.

- Les treize corps source (7 Fast Icons/FICHIP et 6 C2P/IFF) sont identiques aux routes actives. IFF Load est exécuté via le CORE145 exact, y compris le helper SafePort hors fenêtre. Le graphe direct de Cache Blit reste local à BOBS248 ; les autres fenêtres et leur dépendance IFF sont inchangées.
- Deux placements CPU MC68020 : 64 Bobs actifs, création des banques FICON8/FICHIP8 distinctes, deux refus sur banques AGBO occupées, deux exécutions du callback natif Bnk.Change, Stage sans notification, deux renouvellements paresseux Chip, pixels exacts et Close. AMOS/Exec/Gfx sont **modélisés** ; ce n'est pas une preuve de l'exécution réelle de Bnk.Change sous AMOS.
- Résultats de la CI : FICON/FICHIP supplémentaires 152 ; C2P Open 101, Convert 74, Blit 194, Zoom 290 ; IFF To Chunky 51 ; C2P Close/réouverture 8 ; IFF Load/SafePort 160. **1030 cas comptabilisés PASS**, hors contrôles additionnels de formats, création/stage/put et deux intégrations 64 Bobs. Ne pas additionner aveuglément ces nombres aux anciens compteurs G5/G6.
- Limite restante G2 : **Aga Cache Blit** ne prend en charge que les snapshots AGPC masqués 16x16x8, y compris en mode opaque. Sa route publique 208 -> BOBS248+$1464 (1818 octets avec helper) refuse une destination de profondeur autre que 8. Ce contrat n'a pas été modifié. Les refus 1..7 plans ne constituent pas une généralisation à ces profondeurs.

### Campagne G1/G2 — GATE A ciblée PASS

[Script G12](../tools/test_m19_g015_alpha26_g12_cpu.py) et [workflow isolé](../.github/workflows/m19-g015-alpha26-g1-g2.yml), commit `58df95e44f24d310a2242d49ea6aaf5b1d3de051`. Prévisions : 142 cas Cache Blit (84 positifs/no-op, 30 refus, 28 refus bas plans), 704 cas Plot/Draw/Box/Copy/Fill/Clear, 288 Set/Get palette, 160 Back Fill et 192 Screen Pattern. **1486 scénarios PASS** selon les deux jobs du run final, logs vérifiés. [Premier run 49379266115](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49379266115) échoué dans les fixtures (builder historique R82 non reconnu sur alpha.26 et ABI RastPort de Fill absente du mock historique). Correction de l'outillage uniquement, [nouveau run 49379661286](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49379661286). **SUCCESS**, jobs `151974541092` et `151974541956` : identité du corps Cache Blit de 1818 o SHA256 `ec34e03e1c747370a50d2034a2c48529413ac930e59d1c6c872c160aa3227683`, 84 positifs/no-op + 30 refus + 28 refus bas plans ; primitives 704, palette 288, Back Fill 160 et Pattern 192 PASS. Vérification SHA/chemins protégés réussie avant et après. **2516 cas PASS comptabilisés sur G23/G12**, hors contrôles additionnels déjà indiqués, pas un taux de couverture des 119 commandes. G1 primitives et palette testées 1..8 plans avec OS mocké ; la fixture Pattern/Back Fill utilise 17x2, pas un vrai écran ouvert. Cache Blit n'est pas généralisé aux basses profondeurs.

Le prochain périmètre est G1 Screen Open/Double Buffer/Close/Swap avec changements de dimensions/profondeurs, puis G4 et les autres routes restant non couvertes. Le banc G6 historique `tools/test_m19_g6_bob_blit_reopen_cpu.py` possède déjà un cycle public Close/Open/DB dans une VM ; vérifier sa provenance avant adaptation. Ni le passage CPU actuel, ni l'ancienne campagne B/C limitée à G5/G6 ne qualifie l'intégralité des 119 commandes. Conserver **une seule future campagne B/C transversale** et aucune promotion implicite.


## 6. G14 — cycle écran et Sprite sur alpha.26 exacte

[Script G14](../tools/test_m19_g015_alpha26_g14_cpu.py) · [CI 49381605848](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49381605848) · commit test `b56dfc66c460a9afb6b0579cba5a681f4fc817be`. **G1 cycle écran Gate A ciblée PASS** : job `151981462365`, 42 scénarios, identité des 260 unités/token alpha.26 confirmée. Politique CPU/livraison et source P2e PASS. G4 Sprite : PASS, job `151981461534`, 6 cycles, 66 positions, 72 paires collision, 36 refus, 8 échecs allocation. Les deux jobs G14 sont verts. Ne pas assimiler ces tests à un vrai B/C/D. Le modèle AGSP/G6 historique qualifié est isolé en scratch ; reconstruction alpha.25, reliaison P2e, comparaison des 260 unités et des tokens avec alpha.26 active avant exécution. Aucun changement de toolchain ni de code de production.

- G1 : 16 cycles même VM, 1..8 plans, trois géométries, deux placements, stride pair avec/sans padding ; 14 refus Open invalides ; 10 scénarios de rollback DB sur 5 échecs OS injectés par placement, suivis d'un retry ; 2 fermetures sans DB. Contrôles de Safe/Disp, refus de Swap OS, double DB/Close, ownership et ordre CloseWindow/CloseScreen.
- G4 : 6 cycles simples+attachés, profondeurs écran 4/8 plans avec ColorMap de 256 entrées dans le modèle, 66 positions, 72 paires de comparaisons de collisions (rectangle/pixels, deux directions), 36 refus et 8 injections d'échec ExtSprite. Contrôles de clipping, Flip/Limit, pointeur système et nettoyage natif Close/End. Ce premier banc intégré réutilise des images Sprite de largeur 16 ; la couverture des largeurs 32/64 et de l'édition de banque AGSP reste distincte.
- Suite après preuve G14 : compléter G4 Get/Bank/Free/Hotspot/Del/Ins/Palette/Playfield et capacité conditionnelle 7 classiques/3 attachés, les commandes G1 entrée/texte/palette avancée/cercle et les voies G5/G6 résiduelles. Ne pas confondre nombre de scénarios et couverture des 119 commandes. Pas de nouvelle Lib, ASC actif, B/C ou D ; un seul futur ASC transversal en design.

## 7. Compléments G1 et G4 — alpha.26 exacte

**14/12/2026 — géométrie et palettes G1 : Gate A ciblée PASS.**

- [Banc géométrie](../tools/test_m19_g015_alpha26_g1_geometry_cpu.py), [CI 49383876222 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49383876222), commit `109f01b8d867e88b1afc0bf5fab87736e10bf253`, job `151989555527` : **2056 cas** (Circle 448, Hotspot Hit 584, Rect Overlap 1024). Circle 1..8 plans, deux placements CPU, clipping, comparaison des pixels et protection du FRONT ; coordonnées limites et intersections vérifiées par oracles indépendants.
- [Banc palettes](../tools/test_m19_g015_alpha26_g1_palette_cpu.py), [CI 49384463050 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49384463050), commit `070d54f0ddb484dc1f3d1a50dad5524c40af2dad`, job `151991642811` : **598 cas** (Init 12, Capture 64, Apply 64, Fade To Bank 96, Black 96, White 96, Cycle 128, refus 42). AGAPAL par pointeur, 1..8 plans, DDA exact, RGB32 y compris fractions, conservation des couleurs hors plage, tests d'échec d'allocation ; OS modélisé. Les routes par numéro de banque `Aga Bank Palette *` restent à vérifier séparément.
- **5212 cas comptabilisés PASS** : 2516 G23/G12 + 42 G14 écran + 2056 géométrie + 598 palettes. Compteurs G14 Sprite et autres anciennes campagnes séparés ; ce total ne mesure ni le taux de couverture des 119 commandes, ni la validation réelle Runtime/Compiler.

### G4 — nouvelle matrice AGSP banque/capture/largeurs

[Banc G4](../tools/test_m19_g015_alpha26_g4_bank_cpu.py), [CI 49384115555](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49384115555), commit `6c510211a8a4276b7c6b2cd37a1b2c02b572f5c2`. Trois jobs indépendants, reconstruction P2e et identité alpha.26 exigées. Reprise des fixtures historiques qualifiées en scratch ; choix du banc de capture corrigé avant résultat, de S1 à S2c/S2d pour le contrat 3..15 couleurs opaques et largeurs 16/32/64. Aucun correctif moteur. Périmètres : édition et palette AGSP, rollback et références vivantes, capture, clipping/collision sur 32/64, capacité conditionnelle 7 simples ou 3 attachés + 1 simple. Les compteurs de cette nouvelle matrice ne sont pas inclus dans les 5212.

Etat CI constaté au checkpoint : exact-cpu (wide) : in_progress (job 151990624453) ; exact-cpu (capture) : in_progress (job 151990625157) ; exact-cpu (bank) : in_progress (job 151990625283). Relever les logs finaux avant toute déclaration PASS.

Reste : routes palette par numéro de banque, chargement/sauvegarde palette, texte/polices/entrée et autres commandes G1 non couvertes ; G4 Playfield et coexistence Sprite/Bob exacte, puis voies G5/G6 résiduelles et matrice finale par commande. Préparer ensuite un ASC transversal unique en design, sans activation ni tests manuels supplémentaires isolés. Lib alpha.26, LAST_GOOD, ASC/ABK actifs, sources natives et archives inchangés. Aucun nouveau B/C/D ni promotion.

## 8. Entrées, textes, palettes par numéro et G4 complémentaire

**14/12/2026 — G1 I/O Gate A ciblée PASS.** [Script](../tools/test_m19_g015_alpha26_g1_io_cpu.py) · [CI 49388428648 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49388428648), commit `9f2402d68f25c7c0050b211b463a76603fbef3eb`. Quatre jobs verts, logs contrôlés :

- Entrées 216 (position 96, boutons 20, fronts 44, clavier 42, curseur 14) : état CORE145 +0x1c2, FIFO +0x30e8, 144 octets, ordre RAWKEY et acquittement IDCMP, bascule focus, échecs input.device, alloc/restitution curseur. Le cleanup curseur testé est le helper natif CloseWindow +0x660a, pas le Close/End public avec curseur actif.
- Texte et police 192 (128 dessins acceptés avec OS mock, 60 refus, 4 cycles de sélection, remplacement, échecs et reset). 1..8 plans, deux placements, Safe/Disp, police disque et banque AMCAF copiée en Chip ; la rasterisation réelle des glyphes reste un service Gfx modélisé.
- AGAPAL par numéro 160 (32 chacun Init/Capture/Apply/Fade et 32 refus). Exécution des véritables wrappers Bnk.GetAdr sur les sites source authentifiés, services AMOS simulés. L'autre voie AGAPIC de Bank Palette Apply/Fade n'est pas couverte par ces compteurs.
- Palette IFF 88 (64 Save/Load, 12 fichiers invalides et 12 échecs export), 1..8 plans, roundtrip exact, cleanup DOS/Exec ; pas de modification des bitplanes.

**656 scénarios G1 nouveaux PASS.** G4 largeur/capture [CI 49384115555](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49384115555) : 114 captures étroites (57 par modèle) + 232 larges (116 par modèle), 4 cycles larges, 6 saturations simples et 6 attachés + canal 1 conditionnel, **362 cas nouveaux PASS**. Les deux jobs correspondants sont verts ; l'édition de banque n'est pas comptée avant preuve. État de la matrice : exact-cpu (wide): success (job 151990624453); exact-cpu (capture): success (job 151990625157); exact-cpu (bank): in_progress (job 151990625283).

**6230 cas comptabilisés PASS** = 5212 + 656 + 362, hors compteurs spécifiques G14 Sprite, anciennes campagnes et nouvelles suites non terminées. Ces compteurs ne mesurent pas la couverture complète des 119 commandes.

**G4 Playfield / mixte natif** : commit `0e4009ffba482c993d43a4c76e3743f16c6b0290`. [Banc Playfield](../tools/test_m19_g015_alpha26_g4_playfield_cpu.py) · [CI 49388998161](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49388998161) : exact-cpu: success (job 152007723202). [Banc Sprite/Bob mixte](../tools/test_m19_g015_alpha26_g4_mixed_cpu.py) · [CI 49388998147](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49388998147) : exact-cpu (mixed): in_progress (job 152007721990). Playfield garde strictement le contrat PAL 320x256x8 avant DB, registry et Copper utilisateur ; vérification GET/SET/LOF et rollback. Le mixte réutilise le cycle P11 et la preuve G14/P2e exacte, capture, mask, collisions Sprite/Bob, limites, flip, deux pages B8, refus Safe et Close/End. Relever les résultats finaux et ne pas les déclarer PASS avant logs.

Suite : finir les jobs G4 (sharder banque si timeout), dresser la matrice précise des commandes et traiter les derniers chemins non couverts de G1 (notamment AGAPIC palette et cycle curseur/police Close), G5 AGBO/AGAPIC et G6, puis préparer la seule campagne B/C transversale en design. Aucun changement de Lib, LAST_GOOD, ASC/ABK actifs, source native, archive, contrat API, branche ou promotion. Services OS/AMOS/DMA simulés ; pas de nouveau B/C/D.

Playfield : **124 cas PASS** (28 modes, 76 gardes, 20 rollback), job 152007723202, logs vérifiés, CI 49388998161 SUCCESS. **6354 cas comptabilisés PASS** = 6230 + 124, hors compteurs spécifiques antérieurs. Banque AGSP et mixte natif encore sans résultat final au relevé.


## 9. G4 mixte, fin G5/G6 et matrice des signatures

**14/12/2026 — alpha.26 exacte, MC68020, toujours main.** Mixte Sprite/Bob [CI 49388998147 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49388998147), job 152007721990 : 2 cycles 352x288x4 et 640x480x8, deux placements, masques, clipping, collisions, restauration des buffers, Close/End. Banc banque AGSP initial 49384115555 / 151990625283 arrêté à la limite 30 min après 7/12 configurations terminées sans assertion moteur ; les 1603 contrôles partiels ne sont pas ajoutés au total (éviter doublons). Nouveau découpage 6 jobs (largeur x placement, V39/V40 dans chaque job), commit `1eed3d0c0105a2b82764e30b5356299538dd7e47`, 458 contrôles par job.

G5 : [script images](../tools/test_m19_g015_alpha26_g5_images_cpu.py), commit `b0b8b0e5cdc3bfb98ea974041c88797cbf76de44` ; palette AGAPIC v2 68, Batch 122 (256 descripteurs, préflight et sémantique d'écriture partielle si erreur tardive de source), CBlock 270 (54 chacun capture/recapture/draw/restore/refus, 1..8 plans, 3 méthodes, >4096, FRONT intact). G6 : [script capacité](../tools/test_m19_g015_alpha26_g6_capacity_cpu.py), commit `68633bf7e7c88e0fcf625400ba9c2dbd9ef1f5cc` : 2504 PASS, 1022 entrées RGB4 utiles et 170 groupes RGB24 complets par placement, CEND, refus de mixage et libération, franchissement ligne physique 255, OS merge modélisé.

bank: [CI 49390977149](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49390977149) ; images: [CI 49391567353](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49391567353) ; copper: [CI 49391922771](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49391922771)

- bank : exact-cpu (bank-compiled-16) success (job 152014788513, 458 PASS) ; exact-cpu (bank-compiled-32) success (job 152014789056, 458 PASS) ; exact-cpu (bank-runtime-64) in_progress (job 152014789089) ; exact-cpu (bank-compiled-64) in_progress (job 152014789101) ; exact-cpu (bank-runtime-32) in_progress (job 152014789337) ; exact-cpu (bank-runtime-16) success (job 152014789375, 458 PASS).
- images : exact-cpu (palette) success (job 152016898422, 68 PASS) ; exact-cpu (batch) success (job 152016899113, 122 PASS) ; exact-cpu (images) success (job 152016899122, 656 PASS) ; exact-cpu (cblock) success (job 152016899270, 270 PASS).
- copper : exact-cpu (capacity) success (job 152018139978, 2504 PASS).

**11350 cas comptabilisés PASS**, soit 6354 historiques de ce suivi + 2 mixtes + 4994 contrôles de jobs verts de cette étape ; pas de doublon avec les 7 configurations interrompues. Les compteurs des anciens bancs P2F et G14 Sprite restent séparés.

[Matrice API exhaustive alpha.26](G015_ALPHA26_API_MATRIX_2026-12-14.md) : 86 signatures A (public exact), 18 S (corps source identique), 5 P (matrice incomplète), 9 R (replay résiduel), 2 D (diagnostic). 104/120 preuves CPU ciblées recensées, 103/119 noms avec toutes signatures A/S ; aucun taux B/C n'en est déduit. Inventaire exact des 120 signatures et AP20, 28 noms présents lexicalement dans l'ASC. Choix conservateur : la forme Sprite 5 arguments reste R tant que son relais public exact n'est pas isolé dans une preuve, même si le stub privé historique a été testé.

Prochaine action : relever les jobs ouverts, puis terminer les voies R et les cycles de cleanup résiduels (curseur/police), mettre à jour la matrice. Aucun changement de Lib active, LAST_GOOD, ASC/ABK, source native ou archive. Pas de nouveau B/C/D et aucune promotion.


## 10. AGSP 6/6 PASS et lancement des voies résiduelles

**14/12/2026 — CI 49390977149 SUCCESS, six logs contrôlés.** Jobs 152014788513 (compiled 16), 152014789056 (compiled 32), 152014789089 (runtime 64), 152014789101 (compiled 64), 152014789337 (runtime 32), 152014789375 (runtime 16). Chacun atteste la reconstruction exacte des 260 unités, SHA alpha.26, 458 cas (384 RGB, 14 éditions, 8 hotspots, 40 refus, 8 rollbacks, 4 références vivantes), puis contrôle des chemins protégés. Total 2748, dont 1374 déjà comptés au §9 ; cumul **12724** (11350+1374), sans compter le timeout initial. Les cinq signatures P AGSP passent A : **109/120 A/S, 108/119 noms**. AMOS/OS modélisés.

Extension du banc CPU mixte existant : vrai relais public Sprite à cinq arguments (entrée177/groupe202, deux placements, trois largeurs, V39/V40, couches explicites, refus et pixels), No Mask/Blit (deux profondeurs, zero opaque/masqué, oracle pixels), Ins/Del/Bank Free (banque AGBO exacte, refus, rollback, conservation banque AMOS). Matrice CI séparée par placement, réutilisation G14/P2e, aucun nouveau builder ni source moteur. **Banc préparé, résultats non acquis** ; ne pas promouvoir R avant lecture des logs. Rejeu G1 résiduel et cleanup curseur/police restent ouverts. B/C existantes inchangées, aucune nouvelle B/C/D, aucun ASC actif ni Lib modifié.

**Complément G1 préparé** : extension du banc I/O existant, Detect (AttnFlags, bits Alice/Lisa, ouverture V39 et refus), Wait Vbl (instruction sans résultat, ABI complète, no-op fermé), Pic Info (huit champs, 1..8 plans, RAW/ByteRun1, modes CAMG, erreurs DOS/allocation/arguments, aucun dessin). Deux placements CPU, suites `detect-wait` et `pic-info`, identité alpha.26 imposée ; résultat à relever, aucun nouveau statut A avant preuve. Cleanup public curseur/police Close/End reste à traiter.

## 11. G1 résiduel, AGBO et cleanup public

**14/12/2026 — G1 [CI 49395196467](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49395196467) 6/6 PASS.** Nouveaux contrôles : Detect 80 et Wait Vbl 8 (job 152029764959), Pic Info 674 (640 champs, 30 invalides, 4 échecs allocation, job 152029765344) ; total 762. Anciennes suites I/O, font, bank, file rejouées sans double compte.

**G4/G5 [CI 49394821337](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49394821337) : 7/7 PASS, Sprite5 132 PASS (66 par placement).** AGBO masque/blit runtime et direct 4+4 cycles (152028426780/152028427397), insertion/suppression/libération runtime et direct 2+2 cycles (152028427393/152028427476). Les cinq voies AGBO passent A. Sprite5 runtime job 152028427386 : 12 show, 18 déplacements, 24 refus, 12 off. Direct job 152028427374 : mêmes 66 contrôles. Mixte 2 PASS, déjà compté. Cumul de suivi **13630 cas/cycles PASS** = 12724 + 762 + 12 + 132. Matrice **118/120 A/S, 117/119 noms** ; 2 D, aucun R. Les statuts S ne sont pas assimilés aux A.

**Cleanup intégré : préparé, non qualifié au relevé.** Commit `eeb61eb4c48dc1e168404d2f05405afb9bb1b792`, [CI 49395840691](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49395840691). Extension de G14 avec huit cycles prévus par placement : vraie sélection disque/BankFont, curseur masqué ou réaffiché, Close public ou callback End, états privés à zéro, CloseWindow avant FreeMem, StripFont avant FreeVec, banque intacte, double Close sans double libération. OS modélisé. Pas de nouvelle Lib, pas d'ASC transversal actif ou préparé à ce stade. Suite : relever ces résultats et, ensuite, préparer un seul ASC transversal en design. Aucun nouveau B/C/D, dist/, LAST_GOOD, current ASC/ABK, source moteur, archives et tests/passed protégés.

## 12. FAIL End/police alpha.26 et correctif alpha.27 en mémoire

**14/12/2026 — [CI alpha.26 49395840691](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49395840691)** : écran et Sprite PASS ; jobs cleanup-runtime 152032067864 et cleanup-direct 152032068690 FAIL à Intuition CloseScreen avec police disque encore détenue, après deux cas Close explicite PASS chacun (curseur masqué ou réaffiché). End traverse le `p2g_end_close` source S2b qui appelle `jsr -66(a6)` directement, à CORE145+$D00E ; Close public passe par le helper R83 +$52CA. Les deux appels et le helper sont identiques dans CORE142 de l'alpha.14 exacte. Dispatch End +$128, public +$886 ; cible public +$D026. Aucun cas BankFont atteint par ces jobs. Défaut de cleanup natif reproduit par CPU/OS modélisé ; pas de fuite mesurée sur Amiga réel. Les 13630 anciens contrôles A/S restent historiques sur alpha.26, sans double comptage.

**Correctif autorisé :** overlay source minimal `tools/m19_g015_alpha27_font_end_source.py` sur l'alpha.26 reconstruite par alpha25/P2e (260 unités exactes). Réassemble avec le VASM épinglé l'instruction de la source S2b et le helper R83 source-proven à leurs positions, vérifie les deux témoins SHA/Git et retarget End vers le même helper par `bsr.w` (PC16 -32070, $82BA) : 4 octets natifs, 2 de titre/$VER, taille 201184, CORE 158 octets libres, BOBS 224, tokens/API/stubs et autres unités inchangés. Le helper conserve A0/A2/A6 et renvoie le BOOL CloseScreen en D0 ; les gardes/retry/reclaim après l'appel restent inchangés. Aucun changement de toolchain ni de source historique figée ; aucune Lib écrite. Nouveau candidat alpha.27 prospectif en RAM, SHA et résultats à relever en CI.

Réutilisation du workflow G14 : 16 cycles cleanup, écran, Sprite, mixte, Copper capacité et quatre cycles avec 64 Bobs/2 pages, Sprite/RGB24, police/curseur actifs jusqu'à Close/End. Les résultats restent **NON ACQUIS** tant que les jobs n'ont pas terminé. Le dossier ASC transversal reste au stade design. Ne pas relancer G5/G6 B/C alpha.26, ni activer alpha.27 ou modifier LAST_GOOD sans autorisation explicite. Aucun nouveau B/C/D.

## 13. Alpha.27 — correctif CPU PASS et activation autorisée

[CI 49403443493](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49403443493), source `d498796c41899f7a85c371850ba186839601d329`, huit jobs et double reconstruction/source receipt par job : tous SHA256 `ffaa3172b4f3c4c4afa86f1de687ecb1a7c041f717d9f58342c7729b0573af82`, 201184 o, 4 octets natifs + 2 de titre. Screen 42, Sprite 188, mixed 2, Copper 2504, cleanup 16, coexistence 4 cycles PASS (comptages hétérogènes, ne pas additionner aux 13630 anciens cas comme couverture indépendante). Les 16 scénarios Close/End disque/BankFont et curseur passent. Quatre coexistences incluent 64 Bobs, deux pages pixel-exactes, Sprite/RGB24 et polices/curseur jusqu'à fermeture réelle du callback dans le modèle. Aucun nouveau B/C/D.

[Préflight 49405794074](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49405794074) : reçu source exact et ASC 47548 o SHA256 `1c0096e37dc8d2cf4c58dcdcbe31a05036b47bfde6037b314516ca18d683adce` blob `ee5e7612dc6f3b3319fc9a6f28ce72fca4f3303a` PASS. Autorisation auteur « ok pour la bascule » : activation unique alpha.27 blob `5260bb38bc85bfdb89969fc65dbfa73d83fdb934` et [ASC transversal](../tests/current/G015_ALPHA27_TRANSVERSAL.asc). Reprise V3 alpha.20, nouveau scénario mixte, deux politiques de rebind, refus isolé, End BankFont ; [protocole](../tests/current/README.md). Les six dépendances G2/G3 restent qualifiées par source/CPU (13 corps et chemins spécifiques), pas par assimilation des mocks à AMOS réel ; les anciennes preuves 118/120 restent historiques. READY_FOR_END n'est pas PASS après End. Les deux ABK et LAST_GOOD, sources natives, archives et preuves historiques sont protégées ; aucune promotion.

## 14. Résultat réel alpha.27 et promotion interne

[Rapport](G015_ALPHA27_LAST_GOOD_PROMOTION_2026-12-14.md) : journaux originaux B/C, rendu OK, EXPLICIT_PASS1 avec cinq Close, END_READY1. Runtime End FAIL observé, Compiler End PASS confirmé. L'auteur accepte de reporter l'anomalie et demande la promotion LAST_GOOD interne de l'image exacte. Chip stable, Fast Runtime -17024 o, Compiler0 avant End ; pas de preuve post-End. Réserves conservées, aucune release.
