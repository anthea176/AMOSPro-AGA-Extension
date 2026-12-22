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

## Proposition à valider avant écriture native

Deux nouvelles fonctions entières (noms/signatures proposés, aucun token ajouté) :

- `_OK=Aga Dual Playfield Open(_W,_H,_COL1,_COL2,_MODEID)` : dimensions logiques communes initiales de l'écran visible, couleurs 2/4/8/16 par PF selon combinaison et mode réellement acceptés par OS/chipset ; ModeID opaque vérifié. Chaque bitmap conserve dimensions d'allocation et stride effectifs indépendants. Retour 1 après ouverture effective ; 0 en refus propre. Si rollback incertain, préserver ownership pour Close/réessai, sans prétendre qu'un nouvel Open est possible.
- `_OK=Aga Playfield Select(_PF)` : 1 ou 2, retourne 1 sur sélection acceptée, 0 sans modifier la sélection précédente sur refus. PF1 initial ; reset au Close réussi. En single-PF, 1 peut être accepté sans effet, 2 refusé. Ne dessine pas, ne change pas les palettes ni la présentation.

Réutiliser les quatre signatures Fill/Clear/Line/Quad sans argument additionnel ;
les mêmes retours 1/0 et les conventions de clipping historiques restent.
Les couleurs sont des indices locaux 0..2^depth-1 ; PF2 pen 0 transparent à
l'affichage (son bitplane est effectivement écrit). En single-PF : 1–8 plans
comme avant. P2a ne change ni Open ni Close existants, ni l'API publiée.

### Prototype suivant (après accord)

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
- Aucun nouveau noyau DPF, aucun changement de Lib et aucun test natif P2a
  avant validation des signatures ; tests ci-dessus ne prouvent pas le DPF.
- Suivi Fast P1g : écart isolé -1040 octets à surveiller au prochain HUNK,
  sans attribution à une fuite. Ne pas redemander les tests P1g.
