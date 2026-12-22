# M21-P2a — audit des cibles de dessin et proposition d'API

22/12/2026 — main uniquement, suite au PASS WinUAE [P1g 4+4](M21_P1G_QUALIFICATION_2026-12-22.md).
Base exacte `74e0a7141d42790ccdacc3dff1707268a39a7471` : alpha.35,
216308 octets, SHA256 `b509a8e53f55f59dd9b7260f961d7efc4fc4faeecf36f80fcf9f07925b1f0208`.
Builder `tools/build_quad_compiler_alpha35.py` reproduit le binaire deux fois.
LAST_GOOD alpha.28, ASC Mixed Depth et deux unités AP20 finales vides préservés.
Cible future MC68020, VASM existant, OS coopératif V39+.

## Audit des routes actives

Reçu exact (entrée AP20, groupe V2, offset relatif au dispatcher) :
[contrôle automatisé](../tools/test_m21_p2a_alpha35_routes.py).
Le groupe 146 est celui de l'alpha.35, pas le groupe 145 de la fixture historique alpha.26.

| Commande | Entrée / groupe / offset | Dépendance / décision |
| --- | --- | --- |
| Fill | 33 / 146 / 9022 | State et DBState uniques ; RastPort temporaire + RectFill, SetRast seulement si rectangle physique entier, WaitBlit avant retraite. Extraire seulement le corps paramétré sur une surface validée, sans modifier la sémantique du rectangle entièrement inclus. |
| Clear | 35 / 146 / 9570 | Wrapper Fill avec pen 0. Réutiliser ce contrat, pas une deuxième routine. |
| Line | 266 / 269 / 0 | Pont AP20 unique + contrôle Safe puis noyau Line : BitMap, dimensions, pen, Chip, DMA/CPU selon géométrie. Réutiliser le noyau. |
| Quad | 268 / 269 / 4 | Même pont, Quad incrémental CPU P2. Ne pas substituer la variante DMA expérimentale sans mesure/qualification séparées. |
| Text | 63 / 146 / 12878 | RastPort/fonte et cible back ; audit séparé avant adaptation. |
| Open / Close | 12 / 146 / 62656 ; 229 / 250 / 30984 | État single-PF et cycle B8. Ne pas enlever sa garde DPF ; futur chemin distinct. |
| Double Buffer / Swap | 18 / 146 / 2654 ; 228 / 250 / 48532 | ScreenBuffer, Safe/Disp existants ne certifient pas un second RasInfo. Ne pas simuler un Safe PF2. |
| Bank Image Draw | 105 / 145 / 5128 | Import du logo AGAPIC, à adapter après preuve de la cible. |
| Palette Set | 67 / 146 / 14850 | Indices ColorMap historiques ; sur DPF mapping par PF après readback réel de la base. |

Sources : [Fill R56](../tools/m17_r56_rastport_emit.py),
[Clear R15](../tools/build_m6_blit_clear_r15.py),
[pont Line/Quad](../src/native/primitives/AMOS_BRIDGE_MC68020.s),
[noyau](../src/native/primitives/PRIMITIVES_MC68020.s),
[arêtes P2](../src/native/primitives/QUAD_P2_EDGES.s),
[plans P2](../src/native/primitives/QUAD_P2_PLANES.s),
[Prepare](../src/native/m21/M21_P1B_DPF_PREPARE_MC68020.s) et
[Attach](../src/native/m21/M21_P1C_DPF_ATTACH_MC68020.s).
Fill vérifie State, les bornes, la profondeur et la page inactive ; il n'est pas
un noyau autonome. Line/Quad peuvent déjà rendre dans un BitMap standard
vivant, fourni par l'appelant, sans connaître AMOS. Le drapeau D3=1 est une
précondition de propriété/Safe, pas un moyen de contourner le DMA.
Les prototypes P1 écrivent volontairement les bitmaps visibles : cette
permission ne se transmet pas aux primitives de production.

## Signatures approuvées par l’auteur (« oui », 22/12/2026)

Deux nouvelles fonctions entières (signatures approuvées, aucun token ajouté à ce stade) :

- `_OK=Aga Dual Playfield Open(_W,_H,_COL1,_COL2,_MODEID)` : dimensions logiques communes initiales de l'écran visible, couleurs 2/4/8/16 par PF selon combinaison et mode réellement acceptés par OS/chipset ; ModeID opaque vérifié. Chaque bitmap conserve dimensions d'allocation et stride effectifs indépendants. Retour 1 après ouverture effective ; 0 en refus propre. Si rollback incertain, préserver ownership pour Close/réessai, sans prétendre qu'un nouvel Open est possible.
- `_OK=Aga Playfield Select(_PF)` : 1 ou 2, retourne 1 sur sélection acceptée, 0 sans modifier la sélection précédente sur refus. PF1 initial ; reset au Close réussi. En single-PF, 1 peut être accepté sans effet, 2 refusé. Ne dessine pas, ne change pas les palettes ni la présentation.

Réutiliser les quatre signatures Fill/Clear/Line/Quad sans argument additionnel ;
les mêmes retours 1/0 et les conventions de clipping historiques restent.
Les couleurs sont des indices locaux 0..2^depth-1 ; PF2 pen 0 transparent à
l'affichage (son bitplane est effectivement écrit). En single-PF : 1–8 plans
comme avant. P2a ne change ni Open ni Close existants, ni l'API publiée.

### Plan du prototype approuvé

1. Construire un résolveur privé de cible à partir de deux descripteurs propriétaires :
   BitMap, limites logiques, profondeur, stride, génération, état de la page.
   Choix PF1/PF2 explicite, sans écraser State ni bricoler DBState.
   Tester les deux allocations indépendantes dans une même VM ; une cible
   sélectionnée ne doit jamais peindre l'autre, ni toucher padding ou sentinelles.
2. Appeler les noyaux exacts Line/Quad sur une page hors affichage appartenant
   au propriétaire ; tester le corps rectangle partagé (RectFill/SetRast,
   Clear pen 0), puis refus propres, coordonnées/pen invalides, page non-Safe,
   état fermé/détaché incertain, alignement, stride et taille contrôlés. Géométries
   impaires, 320 × 256 et HiRes, profondeurs PF 1..4 en couples variés, single-PF
   1..8 ; configurations synthétiques ne prouvent aucun mode matériel.
3. D'abord source privée et CPU MC68020/VASM ; rattacher au chemin P1g après
   preuve, pas d'AP20 au stade noyau. Une seule nouvelle candidate en mémoire
   après les étapes de présentation et d'intégration. Deux dernières unités
   AP20 réservées vides ; nouveaux stubs/helpers avant elles, checks PC16,
   tokens, ABI et Compiler erreurs Yes/No.
4. P4 : étudier en priorité un PF1 double-bufferisé (cube) + PF2 fixe (logo
   devant le cube), puis possibilité de DB indépendant et politique Swap.
   Ne pas assigner à un front affiché la propriété Safe. Le logo fixe peut
   être créé avant publication ; édition ultérieure exige un protocole propre.
   P2a ne promet ni scroll indépendant réel ni double-buffer atomique.
5. Pour HWARF : logo fixe sans Bob de composition ; cube via Quad, texte
   défilant à cadence propre. Un scroll global de PF2 déplacerait aussi
   le logo ; ne pas le présenter comme solution au ticker. Étude de zone
   séparée et rythme 50 Hz du texte, puis objectif 50 FPS global mesuré
   en Compiler A1200 PAL 68020 cycle-exact noJIT (comparatif V8). Le débit
   reste inconnu.

Budget prévisionnel, non mesuré : résolveur et adaptation des quatre routes
de l'ordre de 1–3 Kio code, descripteurs de l'ordre de 100–200 octets Fast,
pas de masque Chip ni tampon par appel à P2a. Le coût de l'affichage dépend
des bitmaps réels : stride × rows × profondeur par page (hors overhead OS).
Exemple arithmétique 320×256, stride 40, 4+4 : 81920 octets pour deux PF
simples, +40960 pour une deuxième page PF1, hors alignement/allocations OS.
Les estimations de code et mémoire ne constituent ni plafond ni garantie.
Risque principal : état Safe et ownership, pas le nombre de pixels.

## Vérification de la base

- Rebuild alpha.35 exact PASS ; 15 routes AP20 vérifiées.
- Test pont Line/Quad alpha.35 : 218 appels CPU PASS, deux modes de sélection
  Compiler simulés ; aucun véritable AMOS Compiler exécuté.
- Régression G1 alpha.35 : **704 appels CPU PASS**. Test repris de l'alpha.26, groupe attendu
  paramétré (145 par défaut historique, 146 pour alpha.35). Vérifie les pixels,
  Safe, ABI, pages avant, 1..8 plans de Plot/Draw/Box/Copy/Fill/Clear.
- Les tests ci-dessus constituent la base single-PF avant développement ; ils ne prouvent pas le DPF.
- Suivi Fast P1g : écart isolé -1040 octets à surveiller au prochain HUNK,
  sans attribution à une fuite. Ne pas redemander les tests P1g.

## Livraison P2a — noyau privé MC68020 Gate A ciblée

Source [M21_P2A_DRAW_TARGET_MC68020.s](../src/native/m21/M21_P2A_DRAW_TARGET_MC68020.s),
[banc CPU](../tools/test_m21_p2a_draw_target_cpu.py).
VASM -Fbin -m68020 -no-opt -DPRIM_P2=1 : deux assemblages identiques,
2544 octets SHA256 `77be0a313e4eb8bb3ee731c8f3555e1f8b935e504115caef3c469f3f6d04285d`.
Le suffixe de 1494 octets est **strictement identique** au noyau P2 du groupe
AP20 269 alpha.35 reconstruit, SHA256
`b37badfb47c1ac54878fa76f1facbe44490ecbdfd7e9ae15c74884f38f9c0a66`.
Surcoût privé 1050 octets, contexte 84 octets fourni par le propriétaire,
RastPort temporaire 128 octets sur pile (Fill/Clear), zéro allocation Chip
supplémentaire par appel. Aucun nouveau binaire dans dist.

Entrées privées Select/Line/Quad/Fill/Clear à +0/+4/+8/+12/+16.
Select écrit seulement le champ PF après contrôle de l'état et des générations.
Deux descripteurs de 36 octets contiennent BitMap, largeur/hauteur logique,
profondeur, stride, Rows, capacité uniforme par plan, génération, état Safe.
Draw vérifie les deux métadonnées et les plages du PF choisi contre lui-même
et les plages de l'autre PF, sans toucher à la sélection ou au bitmap adverse.
La capacité est une attestation du propriétaire, pas une taille déduite de
TypeOfMem. Le propriétaire doit garantir les pointeurs vivants, la véritable
capacité et la non-aliasance avec les autres allocations non représentées.
Aucun verrou inter-tâche : tâche propriétaire sérialisée.

Line/Quad utilisent les entrées checked existantes, avec contrôle des
attributs et de la résidence Chip de la zone logique ; Fill/Clear vérifient
tous les plans et extrémités de leur capacité, puis reprennent le corps
R56 InitRastPort/SetRast ou RectFill/JAM1/WaitBlit. SetRast seulement pour
la couverture physique intégrale ; padding et lignes hors logique préservés.
Clear force le pen 0. Le chemin rectangle refuse les coordonnées invalides
plutôt que de les clipper. Aucune commande ne rend une page Safe,
ne consomme de message, n'attend une VBL, ne publie de bitmap ni ne réalise
un swap. Le propriétaire devra réellement garantir le statut non-visible.

**1378 appels CPU PASS** (Unicorn MC68020, deux adresses de chargement).
Les 16 couples de profondeur 1..4 sont reproduits dans chaque placement.
Géométries 319×201/640×256 avec stride indépendant, 320×256/641×513,
1×1 et 17×1, rectangle physique exact/paddé. Oracle indépendant par pixel
et garde intégrale des deux allocations ; Line CPU clippée et Line DMA
à partir des registres matériels modélisés, Quad incrémental exact,
Fill/Clear avec blit OS écrit seulement lors de WaitBlit.
Refus : pen hors profondeur, longueur/signe/bornes rectangle, état fermé
ou incertain, sélection invalide, génération obsolète, page non-Safe,
capacité/pitch/depth/rows invalides, alias partiel ou exact du PF cible,
plan nul/overflow, Gfx/Chip refusés, mauvais pointeurs, géométrie Line/Quad.
Les alternances prouvent que PF1 reste writable quand PF2 est indisponible,
mais que sélectionner PF2 n'accorde aucun Safe. Pile et registres préservés.

Commande de reproduction :
```sh
python3 -B tools/test_m21_p2a_draw_target_cpu.py --vasm /chemin/vasmm68k_mot
```

**Limites** : les allocations et flags Safe sont fournis par la fixture,
l'OS et le DMA sont modélisés. Les mesures de cadence réelles n'existent
pas encore. Pas de public Open/Select AP20, pas de test AMOS B/C, WinUAE
ou matériel D pour P2a. Aucune preuve de synchronisation réelle PF2.
P1g WinUAE reste qualifié, pas de nouveau test manuel à demander.

**NEXT P2b** : relier les descripteurs au propriétaire P1g (préparer,
génération, retrait de droit avant publication, refus pendant attachement
et retraite) ; sonde native hors écran avant affichage, restituer les deux
mêmes motifs avec primitives, puis assurer rollback. P4 : PF1 double
bufferisé et PF2 statique, sans contourner Safe. Public AP20 et activation
de Lib uniquement après preuve et accord de bascule distinct.
