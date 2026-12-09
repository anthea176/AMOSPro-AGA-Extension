# G5-P5ah — référence Rjsr non exécutée pour résoudre B7 sous Compiler

**09/12/2026 — cible MC68020/68EC020 minimum. RAM ONLY / NON INSTALLABLE.**

**[CI ciblée 48371970281 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48371970281)** : G5-P5ah **661 PASS** dont **88 scénarios MC68020** (44 contigus +44 indépendants) ; régressions **P5af 255 PASS** et **P5ae 149 PASS** ; audit des dix familles64 toujours BLOCKED, fichiers protégés PASS. **Preuve source/CPU/AP20, pas de vrai AMOS Runtime ou Compiler.**

## Objectif

G5-P5ag avait démontré le getter B7 source authentifié uniquement
lorsque les sections AP20 sont contiguës, hypothèse valable dans le
modèle d'interpréteur mais pas garantie par le vrai Compiler.

**G5-P5ah est un prototype distinct, reparti du HUNK G5-P5af exact**
(SHA256 `34bc4f2fa033bbd9d023306e0528c9ca56bf6bc2a3b0ce6b0207df059a26e78b`,
273520 octets/316 sections), **sans recopier le code G5-P5ag**.
Il s'appuie sur le mécanisme de relocation AMOS pour faire connaître
au linker le groupe B7, tout en refusant d'exécuter l'instruction
`Rjsr` historiquement problématique.

## Contrats source vérifiés — pas des hypothèses binaires

1. **AMOS source, macro officielle `Rjsr` :**
   [`+CEqu.s`](https://github.com/lorddoomicus/AMOSPro/blob/master/%2BCEqu.s)
   (Git blob `c1e131091cb894fbeafbf8a97ca08667f9c5e6e8`) :
   `Rjsr` s'encode en **six octets**
   `FE 11 F7 [extension.b] [routine.w]`.
2. **Interpréteur source `+B.s`, `GRouJ` :**
   [source](https://github.com/lorddoomicus/AMOSPro/blob/master/%2BB.s),
   Git blob `c595c6a25dc86cec6a48c350616141864fc580b8`.
   Son relocateur reconnaît le marqueur `Rjsr`, choisit la
   bibliothèque au moyen de l'octet `extension`, puis le convertit
   en `JSR absolute long` avec adresse de la routine réellement chargée.
3. **Compiler source `compiler/+APComp.s`, `LRouJ` et
   `Load_Routine` :**
   [source](https://github.com/lorddoomicus/AMOSPro/blob/master/compiler/%2BAPComp.s),
   Git blob `b6d777e185474df6b75827e6b0620697934ab226`.
   Le Compiler émet `JSR abs.l` avec relocation
   `Rel_Libraries`, et marque la routine référencée comme requise
   pour le chargement. Le linker parcourt la source de chaque unité.
4. **Extension AGA courante :**
   [`M19_UNIT142_INIT_ENTRY_MC68020.s`](../src/native/m19_p2d/M19_UNIT142_INIT_ENTRY_MC68020.s),
   blob `b2de0fc624e1c2451e9ceb53f71218963d967b46` :
   l'initialiseur retourne **`D0=13`** (numéro extension AGA)
   et écrit le pointeur State en `A5+$1C8`.
5. **HUNK actuel :** B7 est **groupe249** (native V2), avec
   callback `P5I!` offset **63346** et getter offset **63986** ;
   P5ae/P5af/P5aa sont dans le propriétaire **groupe315**.

**Important :** ces éléments décrivent la source AMOS connue et notre
HUNK. Ils ne constituent pas une Gate B ou C du Compiler effectivement
installé par l'auteur.

## Relocation expérimentale

L'encodeur place dans la **queue non exécutable** du propriétaire
natif315, après son `RTS`, cette séquence de six octets :

```text
FE 11 F7 0D 00 F9
Rjsr  extension13, groupe249
```

Selon les sources AMOS, le chargeur ou le linker doit la transformer
en `4E B9 + adresse du groupe249 sur 32 bits`, **sans que ce
`JSR` soit jamais exécuté par notre code**.

Le nouveau relais MC68020 localise le marqueur avec
`LEA displacement(PC),A4`, puis vérifie la présence de
`4EB9`. Il lit le LONG relogé à `2(A4)`, valide la plage
et la signature du **dispatcher V2 de groupe249**, et ajoute
l'offset source **63986** afin de retrouver le vrai getter B7.
Il vérifie le getter source exact
`41 FA FD 7E 76 01 74 00 4E 75`, puis le marqueur
`P5I!` et le prologue du callback à l'offset63346.

En cas d'invalidité, le code refuse avant Open : **D3=0, D2=0,
A3 inchangé**. Si tout correspond, il fournit
**A1=getter B7** au relais P5af, qui construit déjà A0=Open
depuis le State et passe à P5ae pour la transaction complète.

Ce nouveau mécanisme **ne dépend plus de la contiguïté
inter-groupes**, contrairement à G5-P5ag.

### Pourquoi ne pas utiliser Rlea ?

La macro `Rlea` sous `+CEqu.s` est également traitée par
`GRouJ/LRouJ`, mais ces chemins prennent explicitement
`d1=0` : ils ciblent la **librairie principale AMOS**,
pas le groupe249 de l'extension AGA.
`Rlea` ne résout donc pas ce lien intergroupes.

### Risque historique Rjsr

[Rapport M16/R50](M16_R50_FNONE_RJSR.md) :
un `Rjsr` exécuté pour la fonction AMOS `FnOne` a provoqué
**80000004** sous Runtime. Le témoin G5-P5ah est
**délibérément non exécuté**, mais cela ne démontre ni que le
chargeur acceptera la relocation ni que le vrai Compiler inclura
correctement le groupe249. Si le linker ne patche pas le
marqueur (ou le patche incorrectement), G5-P5ah doit refuser.

**Aucune livraison de Lib ni sollicitation d'essai manuel isolé
n'est autorisée à ce stade.**

## Fichiers

- [Émetteur source natif MC68020](../tools/m19_g5_p5ah_rjsr_witness_b7_getter_emit.py)
- [Builder RAM AP20](../tools/build_m19_g5_p5ah_rjsr_witness_b7_in_memory.py)
- [Banc source MC68020 + modèles de relocation](../tools/test_m19_g5_p5ah_rjsr_witness_b7_cpu_ap20.py)
- [Workflow CI](../.github/workflows/m19-g5-p5ah-rjsr-witness-b7.yml)

**Candidate HUNK RAM : 273920 octets / 316 sections AP20**,
SHA256 `1132fdf22f5bbebd6c35ac781576c1f99b25f3ef7ff7f211618bd511133e8470`.
La racine P5aa groupe315 est étendue **append-only de 388 octets**, dont le témoin Rjsr final non exécuté. Le PC16 maximum des relais AP20 reste **32416 octets**.

Le builder vérifie la provenance P5af et l'initialiseur AGA
`D0=13`, le groupe249, les signatures B7, les 119 signatures
AMOS, six routes publiques Bob/Off/Draw/Auto Update/Swap/Close
et les dix consommateurs historiques 64 objets toujours bloqués.

**Aucun token public n'est modifié** : `Aga Screen Open` reste
fonction index12/groupe145/RBSR offset62656. Seul le stub
**privé314** est reciblé vers l'entrée expérimentale append-only
du propriétaire315. Aucune autre unité source ne change.

## Test CPU et limites

Le banc reconstruit la candidate RAM source complète, puis
exécute les **vrais octets MC68020** de
P5ah/P5af/P5ae et du getter B7 dans les dispositions :
deux blocs AP20 contigus et deux implantations indépendantes
AGA/B7/P5aa comme un Compiler pourrait les produire.

**Ce que le banc simule explicitement** :
- transformation de `FE11F70D00F9` en `4EB9 + adresse B7` ;
- résultat de l'API `Exec TypeOfMem` ;
- comportement des vrais corps Open AmigaOS et P5aa completion.

Il vérifie surtout que le marqueur relogé **n'est jamais exécuté**
et que les marqueurs non patchés, pointeurs incorrects,
pointeurs nuls ou hors mémoire et signatures corrompues
refusent avant toute ouverture.

**Ce que le banc ne peut pas démontrer :**
que le vrai Runtime accepte effectivement le marqueur
et que le vrai Compiler charge/reloge le groupe249. Cela
nécessite des Gates **B et C réelles**, à regrouper avec la
future campagne transversale autorisée.

**[CI G5-P5ah 48371970281 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48371970281)** :
**661 contrôles** source/CPU/AP20 PASS, dont **88 scénarios**
(44 contigus, 44 placements source indépendants) ;
**255 P5af +149 P5ae** régressions PASS ;
dix familles64 maintenues BLOCKED ;
identité des binaires alpha.14 et LAST_GOOD PASS.

**Attention à la taille Compiler :** la référence à groupe249
est susceptible de faire charger toute son unité native (~64 Ko),
même si l'application n'utilise au départ qu'une partie des commandes.
La taille de l'exécutable réel n'a pas été mesurée.

## Statut et suite

**NON INSTALLABLE** et aucun rebinding de l'Open public.
La liaison marqueur source reste une **hypothèse à qualifier B/C**.
Les dix familles historiques 64 objets, Gate A intégrale,
Gate D et le DMA physique restent hors de ce jalon.

La Lib **alpha.14**, `LAST_GOOD`, les ASC/ABK,
`tests/passed` et archives ne changent pas.
Branche **`main` uniquement**.
