# G5-P5ab — six routes publiques vers une racine P5aa unique (RAM seulement)

**09/12/2026 — cible MC68020/68EC020 minimum. NON INSTALLABLE.**

- [Builder RAM AP20](../tools/build_m19_g5_p5ab_six_public_routes_one_root_in_memory.py)
- [Tests exacts AP20/dispatch MC68020](../tools/test_m19_g5_p5ab_six_public_routes_one_root_ap20_link.py)
- [CI ciblée 48352855420 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48352855420)
- [CI politique CPU/chemins 48352855668 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48352855668)
- [Parent G5-P5aa](G5_P5AA_COLOCATED_OPEN_128_2026-12-09.md)

## Modification effective

Base source-pinnée : G5-P5aa RAM **272688 octets/305 sections**, SHA256
`9e771709cfb701282ab176c900d478f23b663c71a4392b7c0b2ba265e9164936`.

Avant ce jalon, les six tokens publics déjà placés en RAM par P5u/P5x/P5y
pointaient vers les **anciennes copies distinctes** : P5s groupe268 et
P5z groupe294. La source commune G5-P5aa existait en groupe304,
mais n'était accessible que par son relais privé303.

Le builder G5-P5ab ajoute une île de **trois GetP + six RBSR** aux
indices304..312 **immédiatement avant** le groupe source co-localisé,
déplacé intact de **304 vers 313**. Le relais privé303 est rebasé sur
313, en conservant son offset d'entrée37594 UWORD. Les sections
originales0..302 sont octet pour octet inchangées, ainsi que l'unité
native P5aa et tous les anciens groupes source. Le déplacement
PC16 des nouveaux relais est vérifié sous la borne signée AMOS Compiler.

| Commande AMOS | Rôle | Relais précédent | Relais G5-P5ab |
| --- | --- | ---: | ---: |
| `Aga Bob` | Instruction | 264 | 305 |
| `Aga Bob Off` | Instruction | 266 | 307 |
| `Aga Bob Draw` | Fonction | 267 | 308 |
| `Aga Bob Auto Update` | Fonction | 299 | 310 |
| `Aga Swap` | Fonction | 300 | 311 |
| `Aga Screen Close` | Instruction | 301 | 312 |

**Toutes les six nouvelles entrées visent le seul groupe313** et des
offsets natifs reconstruits depuis les émetteurs P5s/P5z source-pinnés.
Aucun nom, signature, rôle, ordre de paramètres ni API AMOS public
n'a été modifié. Les **119 signatures** restent identiques.

## Reçu d'image RAM et preuves

- Image HUNK **272768 octets / 314 sections**.
- SHA256 **`9de862f97f74861c6f8630a38da595e0d51bd24e0e77f5ffebbbab9e3be5aa60`**.
- Unité source co-localisée inchangée : SHA256 natif
  `42fe2c4d92add119725c256f2cfadf3482e31d29725ec6bc5f907659f46ed7c1`.
- **588 contrôles** AP20/HUNK/PC16, dont **12 dispatchs MC68020**
  sur deux implantations, PASS.
- Régressions CPU natives des sources parentes :
  **132 P5aa + 152 P5z + 115 P5y PASS** (OS/Blitter/DMA modélisés).
- Politiques CPU, syntaxe Python, VASM épinglé, audit des
  dix consommateurs64, protection des fichiers binaires/ASC/ABK :
  **PASS** dans les jobs ciblés.

La CI exécute un modèle de dispatcher MC68020 ; **aucun exécutable
AMOS Compiler réel** n'a été produit ou exécuté. Ce n'est pas une
Gate A intégrale.

## Bloqueurs non résolus / suite

**NON INSTALLABLE.** Le véritable `Aga Screen Open` reste la
fonction publique index12, groupe145/offset62656, **inchangée et
non raccordée** à la completion P5aa. Le callback public End et les
**dix familles consommatrices historiques 64 objets** restent à
unifier sans créer de seconde racine P5k/B8/End. Avant le moindre
rebinding Open, il faut authentifier l'appel source original, sa
convention AMOS/AP20, le callback B7 transmis et le rollback sur
échec. Ne pas inventer d'appel inter-unités ni supposer un pointeur
absolu stable entre Runtime et Compiler.

**Gates :** CI CPU/AP20 ciblée PASS ; Gate A intégrale, Runtime B,
vrai Compiler C, matériel physique D et vrai DMA : **NON TESTÉS**.

`dist/AMOSPro_AGA.Lib` alpha.14 et
`dist/AMOSPro_AGA_LAST_GOOD.Lib` sont restées inchangées ; aucune
candidate installable, aucun ASC, ABK, test validé, archive ou autre
branche modifié. Aucune promotion ou nouvelle campagne manuelle.
