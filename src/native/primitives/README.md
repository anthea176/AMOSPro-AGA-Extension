# Primitives Line et Quad — Lib de test MC68020 alpha.31

Le 17 décembre 2026, l'auteur a validé les deux signatures ci-dessous.
La [Lib de test](../../../dist/AMOSPro_AGA.Lib) les exporte depuis alpha.29. Le chantier M21 est suspendu.

- `Aga Blit Line(X1,Y1,X2,Y2,Pen)` dessine les deux extrémités.
- `Aga Blit Quad(X1,Y1,X2,Y2,X3,Y3,X4,Y4,Pen)` remplit une face convexe opaque en un appel.

## Interface interne

Assembler [PRIMITIVES_MC68020.s](PRIMITIVES_MC68020.s) avec VASM
8b85ef6eb7d257bf29a56ddc63cf2be20a317256, syntaxe Motorola,
`-Fbin -m68020 -no-opt`, depuis la racine du dépôt. Base source
`adecd0e3f024ef7477c5467f24bb8413ac04f902`. Bloc de 1 280 octets,
SHA256 `f2dffdf6210c50cfabdfaf6c84a445529c9b4f89ca006d7da06ec7901a5ef634`.

| Registre ou entrée | Contrat |
|---|---|
| +0 / +4 | Line / Quad, appels en tâche utilisateur |
| A0 | BitMap standard vivant de la page arrière, 1 à 8 plans Chip |
| A1 | 4 ou 8 LONG signés contigus, dans l'ordre des paramètres |
| A6 | graphics.library ouverte et conservée, V39 minimum |
| D0 | Pen en entrée. Retour 1 si dessiné, 0 si refusé ou invisible |
| D1 / D2 | Largeur et hauteur logiques, chacune de 1 à 32767 |
| D3 | 1 uniquement après acquisition Safe d'une page propre |
| Préservation | D2–D7, A0–A6 et pile. D1 volatile |

L'appelant détient les allocations, garantit leur durée de vie et fournit la bonne page.
Le noyau ne consomme aucun message Safe. Le pont AMOS s'en charge en amont.
Les contrôles [GetBitMapAttr](https://d0.se/autodocs/graphics.library/GetBitMapAttr)
et [TypeOfMem](https://d0.se/autodocs/exec.library/TypeOfMem) vérifient format,
géométrie, profondeur et résidence Chip aux extrémités de chaque plan.
Ils ne permettent pas de prouver la taille réelle d'une allocation inconnue.
Coordonnées provisoires de −16383 à +16383 pour borner les produits et
différences signés sur 32 bits. Aucun Swap, aucune VBL ni allocation par appel.

## Rendu

[Line](LINE_MC68020.s) utilise OwnBlitter, WaitBlit, un lancement par plan et
DisownBlitter. La phase de Bresenham suit le tracé existant, égalité sans
avancer sur l'axe mineur. Un segment partiellement extérieur, de plus de
1024 pixels ou avec un pas incompatible avec BLTCMOD passe au CPU.
Référence matérielle, Amiga Hardware Reference Manual, 3e édition, chap. 6,
mode ligne, pages 190–192.

[Quad](QUAD_MC68020.s) vérifie les quatre produits vectoriels avant écriture.
Les deux sens de parcours sont admis. Un sommet répété, trois sommets alignés,
une concavité ou un croisement provoquent un refus. Les lignes sont échantillonnées
aux coordonnées entières. Chaque arête couvre [haut, bas[ et chaque segment
[plafond(gauche), plafond(droite)[. Les arêtes horizontales ne participent pas aux
intersections. Le rectangle (0,0) à (W,H) couvre ainsi la surface entière.
Le remplissage BFSET/BFCLR préserve le reste de chaque plan. Cette première
stratégie utilise une table locale de 44 octets et zéro tampon Chip supplémentaire.

## Comparaison Quad

La variante [Blitter](QUAD_BLITTER_MC68020.s) se sélectionne sur le noyau
isolé avec `-DPRIM_BLITTER=1`. A4 pointe vers un masque Chip pair, contigu,
exclusif et distinct des plans. D5 indique sa capacité en octets. La boîte
visible alignée sur les mots doit tenir dans 64 mots par 1024 lignes,
avec un modulo de destination de 0 à 32767. Sinon retour 0.
Le CPU marque les bornes, le Blitter remplit le masque en descendant
puis le combine avec chaque plan (HRM, chapitre 6, p. 186).

Cube synthétique 320 × 256, quatre plans, 12 poses de 0 à 330° par pas de 30°.
Chaque variante passe séparément les mêmes 1 452 appels contrôlés.

| Quad | Instructions médianes par pose | Lancements DMA cumulés | Mots DMA cumulés | Masque maximal observé |
|---|---:|---:|---:|---:|
| CPU | 18 962,5 | 0 | 0 | 0 |
| Blitter simulé | 13 875,5 | 192 | 69 840 | 440 octets |

Le comptage couvre uniquement le bloc natif, hors ROM, AMOS et attentes.
Les mots DMA excluent les accès mémoire du CPU. La réduction de 26,8 %
des instructions ne prédit pas le temps de rendu. La candidate conserve Quad
CPU pour éviter le tampon Chip et les synchronisations DMA supplémentaires
tant que le temps réel reste inconnu.

## Raccordement alpha.29

Le [pont](AMOS_BRIDGE_MC68020.s) lit Pen dans D3 et dépile les coordonnées
par A3. Retour entier D2=0 et D3=0 ou 1. Il cible la page arrière du DBState.
Si Safe est en attente, il tente GetMsg une fois et refuse en l'absence de
message. Un message reçu reste consommé même si la géométrie est ensuite
refusée. Aucun changement de page, de Disp ou de suivi DIRTY des BOB.

Le constructeur vérifie alpha.28 et LAST_GOOD puis reconstruit deux fois
en mémoire et compare le résultat à la Lib de test installable. Routes AP20 Line 264 et Quad 266 vers le
groupe 267. 268 unités, 121 noms, 122 signatures, 205 500 octets (+1 820).
SHA256 `3f3cc184aa99ae7024d8db885a2fd79359738780e37c55b62b96e371bef1a6a4`.
Les 218 appels du pont simulent les placements Runtime et compilé.

## Reproduction depuis la racine

```sh
python3 -B tools/test_primitive_line_cpu.py --vasm /chemin/vasmm68k_mot
python3 -B tools/test_primitive_quad_cpu.py --vasm /chemin/vasmm68k_mot
python3 -B tools/test_primitive_area_cpu.py --vasm /chemin/vasmm68k_mot
python3 -B tools/build_primitives_in_memory.py --vasm /chemin/vasmm68k_mot
python3 -B tools/test_primitive_bridge_cpu.py --vasm /chemin/vasmm68k_mot
```

Unicorn 2.1.4 MC68020, Capstone 5.0.9. Deux assemblages par cible.
450 cas Line avec registres Blitter modélisés et 1452 appels contrôlés du
bloc combiné, dont 988 faces sur 360 orientations d'un cube synthétique.
Oracle Quad par demi-plans, marges et sentinelles, refus, clipping, arête
commune et deux adresses de chargement. Aucune ressource privée.
Les essais ne couvrent pas le DMA réel, les Gates AMOS Runtime et Compiler,
ni le matériel physique. Mesurer ensuite le temps de rendu et de présentation
sur A1200 PAL 14 MHz sans JIT, séparément des appels AMOS de projection.

## P2 · Quad incrémental sur base alpha.29

Le commutateur VASM `-DPRIM_P2=1` sélectionne le noyau expérimental. Sans ce
commutateur la construction alpha.29 reste identique octet par octet. La
candidate CPU alpha.30 est reconstruite en mémoire à partir de la Lib alpha.29
vérifiée. Seuls le groupe AP20 267 et le titre changent. Les signatures,
le pont et les contrôles de page restent identiques. La Lib de test alpha.30 fait 205 712 octets (+212). LAST_GOOD reste en alpha.28. Reproduction depuis la racine du dépôt avec les
mêmes outils que ci-dessus.

```sh
python3 -B tools/test_primitive_p2_cpu.py --vasm /chemin/vasmm68k_mot
```

### Géométrie et plans

[Les arêtes](QUAD_P2_EDGES.s) utilisent le quotient inférieur q et le reste r
de dx/dy avec dy positif. Pour X égal au plafond de l'intersection, l'erreur
e = dy × (x réel − X) appartient à ]−dy, 0]. À chaque ligne on ajoute q à X
et r à e. Si e devient positif on incrémente X et on retranche dy à e.
L'initialisation au bord supérieur de l'écran calcule directement la première
intersection visible. Aucun arrondi fixe ne s'accumule.

Le [chemin quatre plans](QUAD_P2_PLANES.s) partage le calcul de largeur entre
quatre BFINS. Aux autres profondeurs, les mêmes arêtes incrémentales alimentent
la boucle BFSET/BFCLR existante. Largeur, hauteur, pas et adresses viennent du
BitMap validé. La pile locale passe de 44 à 128 octets pour le CPU. Aucun
tampon Chip supplémentaire. Les dimensions logiques restent de 1 à 32767 par
axe et les coordonnées de −16383 à +16383, comme en alpha.29.

160 appels couvrent les huit profondeurs (2 à 256 couleurs), y compris des
tailles impaires, 640 × 512, 1280 × 512, 1920 × 1080, 32767 × 4 et 32 × 32767.
Ce sont des surfaces simulées, sans garantie de disponibilité de ces modes
vidéo sur Amiga. Les essais traversent aussi des segments de 16383 pixels et
1100 lignes. La limite BLTSIZE du prototype DMA ne concerne pas la candidate
CPU. Le prototype DMA isolé demande en plus `-DPRIM_BLITTER=1` et un masque
Chip fourni par l'appelant. Ne pas le relier au pont AMOS actuel.

### Mesures sur les mêmes 360 poses HWARF

828 faces visibles, 4 plans, projection anticipée possible côté AMOS. Le test
rejoue les sommets du banc P1. Chaque tracé est comparé à l'oracle par
demi-plans, marges et sentinelles incluses. Comptage des instructions du bloc
natif émulé, hors pont AMOS, code des services système, temps des attentes et
temps DMA. Le pas de ligne du test comporte quatre octets de garde supplémentaires.

| Variante | Contrôles et retour | Géométrie et boucle | Segments et fin | Total | DIVS.W inclus |
|---|---:|---:|---:|---:|---:|
| alpha.29 CPU | 163 116 | 3 907 821 | 4 244 842 | 8 315 779 | 114 992 |
| P2 CPU | 163 116 | 3 757 441 | 2 608 676 | 6 529 233 | 3 200 |
| P2 DMA modélisé | 164 772 | 3 743 365 | 1 379 150 | 5 287 287 | 3 200 |

Le découpage est fait par adresse. La préparation du masque DMA est comptée
avec la fin du bloc. Le prototype DMA ajoute 4968 lancements, 4249440 mots
transférés et un masque maximal observé de 1696 octets. La baisse de 21,5 %
des instructions CPU de la candidate ne prédit pas la cadence vidéo.

Un appel groupé par pose réduirait 828 passages à 360. Même en éliminant les
197 instructions de contrôle par passage évité, le plafond sur ce seul poste
serait de 92196 instructions, soit 1,4 % de P2 CPU. Les vérifications de
coordonnées et de couleur resteraient nécessaires par face. Le coût des
appels AMOS et des services OS reste à mesurer avant tout ajout d'API.

Après installation de la Lib de test alpha.30, reprendre [P1](../../../tests/proto/hwarf_cracktro/HWARF_P1.asc)
dans les mêmes conditions A1200 PAL cycle-exact sans JIT. La référence
alpha.29 sur 360 swaps est de 720 ticks en direct, 648 en projection anticipée
et 646 en mode combiné. Refaire aussi les essais fonctionnels Runtime et
Compiler sur le nouveau binaire avant toute promotion.


## P3A — hybride alpha.31 (candidate en mémoire)

Voir [audit, preuves et protocole P3A](../../../docs/P3A_QUAD_HYBRID_ALPHA31.md). Les limites BLTSIZE ne limitent plus les figures acceptées par la candidate : repli CPU P2. Le masque Chip est temporaire par appel, sans changement de cycle de vie écran. Ne pas installer sans autorisation.


## P3B — alpha.32 (candidate source)

Voir [rapport et banc comparatif](../../../docs/P3B_QUAD_REUSE_ALPHA32.md).
L'option PRIM_P3B utilise la capacité +48 et le masque contigu +52 du DBState.
Le helper CORE145 alloue après création des deux ScreenBuffers ; aucun AllocMem/FreeMem
dans Quad. PRIM_MANAGED reste disponible pour la reconstruction exacte alpha.31.
Le noyau P2, le fallback hybride et les gardes DMA restent inchangés.
