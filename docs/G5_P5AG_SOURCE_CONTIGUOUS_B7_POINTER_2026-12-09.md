# G5-P5ag — recherche du getter B7 depuis le layout AP20 Runtime (privé)

**09/12/2026 — source MC68020/68EC020 minimum. RAM ONLY / NON INSTALLABLE.**

**[CI ciblée 48369471162 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48369471162)** : **262 contrôles G5-P5ag PASS** (31 scénarios CPU/2 layouts contigus/3 négatifs), **255 P5af PASS**, **149 P5ae PASS**, audit des dix consommateurs 64 et protection des artefacts **PASS**. Cette preuve est SOURCE/CPU/AP20, pas un vrai Runtime ni Compiler.

## Objectif et limite importante

G5-P5af sait retrouver l'Open original depuis le `State` AGA,
mais demande encore **A1 = pointeur natif du getter B7/P5ad**.

G5-P5ag remplace, **uniquement dans la disposition contiguë AP20 du
Runtime interprété**, cette entrée extérieure par un pointeur calculé
depuis le `State` AGA connu. Il ne faut **pas** en déduire
qu'AMOS Compiler conserve cette disposition.

## Sources et preuve de structure

1. **Extension actuelle** :
   `src/native/m19_p2d/M19_UNIT142_INIT_ENTRY_MC68020.s`
   confirme `move.l a0,456(a5)` où `a0` pointe sur
   `State` du groupe AGA. Ce `State` est à **$1C2**
   du groupe145, dispatcher V2 inclus. G5-P5af vérifie déjà
   Open **62690** du groupe145 et `Open=State+62240`.
2. **Interpréteur AMOS** :
   [`+B.s`, `Library_Load`](https://github.com/lorddoomicus/AMOSPro/blob/master/%2BB.s),
   Git blob `c595c6a25dc86cec6a48c350616141864fc580b8`.
   Son `Library_Load` calcule les débuts de routines en incrémentant
   une adresse commune de `2 * taille_mots` pour chaque entrée
   AP20 et lit ensuite toute la section native dans cette zone.
3. **Compiler AMOS** :
   [`compiler/+APComp.s`, `Load_Routines`](https://github.com/lorddoomicus/AMOSPro/blob/master/compiler/%2BAPComp.s),
   Git blob `b6d777e185474df6b75827e6b0620697934ab226`.
   Le Compiler établit une sélection de routines à charger,
   recopie seulement ces routines et les reloge. Leur topologie
   peut différer de l'image AP20 interprétée.

**Nature des sources AMOS externes :** lecture source comparative ;
ce dépôt tiers ne certifie pas les octets précis d'AMOS Runtime ou
du Compiler installés par l'auteur. Les Gates réelles restent
nécessaires.

## Calcul exact — jamais une adresse fixe

Le builder RAM G5-P5ag repart du **HUNK P5af exact** :
273520 octets, SHA256
`34bc4f2fa033bbd9d023306e0528c9ca56bf6bc2a3b0ce6b0207df059a26e78b`.

Le code source P5ad authentifie dans l'unité B7 **groupe249** :

- callback `P5I!` à l'offset groupe **63346** ;
- getter à l'offset groupe **63986** ;
- getter source à dix octets :
  `41 FA FD 7E 76 01 74 00 4E 75`.
  La `LEA d16(PC),A0` ramène bien à callback63346.

Le builder détermine en mémoire (en octets) :

```text
delta = SUM(longueur_AP20[g], g=145..248)
        + 63986
        - 0x1C2

getter_candidat = pointeur_State_en_A5_plus_0x1C8 + delta
```

**Valeur mesurée sur la source AP20 exacte : +179616 octets**.
Le delta est calculé avec les **longueurs exactes des sections
de la candidate**, pas inscrit comme adresse absolue. Il ne vaut
que si les groupes sont réellement contigus et dans cet ordre.

Avant de lancer le getter ou l'Open, le relais privé contrôle :
`A5` et `A5+$1C8`, les adresses et leurs bornes via
`Exec TypeOfMem`, les dix octets source du getter, le
marqueur `P5I!` et le prologue original du callback B7.
Tout refus retourne `D2=0,D3=0`, sans changer `A3` ni ouvrir
d'écran. En cas de succès, il transmet **A1=getter authentifié**
au relais source **P5af**, puis **P5ae** garde son séquencement
B7 AVANT Open, Open original et completion P5aa/rollback.

Le **Compiler peut très légitimement refuser** : si ses groupes
sont copiés ailleurs, le getter calculé n'est pas valide.
**Ce mécanisme ne doit donc pas être relié au token Open public.**

## Code et qualification

- [Emitter native MC68020](../tools/m19_g5_p5ag_contiguous_b7_getter_128_emit.py)
- [Builder AP20 RAM fail-closed](../tools/build_m19_g5_p5ag_contiguous_b7_getter_in_memory.py)
- [Banc CPU source-exact](../tools/test_m19_g5_p5ag_contiguous_b7_getter_cpu_ap20.py)
- [CI ciblée](../.github/workflows/m19-g5-p5ag-contiguous-b7-getter.yml)

Le builder ajoute **un seul wrapper privé append-only de 298 octets** à la
racine native P5aa **groupe315** et ne recible que le stub AP20
**privé314**. Le groupe145 (Open original), le groupe249 (B7 getter),
tous les tokens publics et les six routes publiques P5aa restent
octet-identiques. Le format HUNK et les 119 signatures sont
contrôlés fail-closed. **HUNK RAM : 273832 octets / 316 sections**, SHA256
`18be97194125dd4914e47dc6facf35cb75057cda577f090b8a6d2d6bae820ee2`.
La portée AP20 PC16 reste **32416 octets** au maximum.

Le banc reconstruit le vrai HUNK depuis les emitters et exécute
les octets natifs P5ag, P5af, P5ae et le getter P5ad sur MC68020.
Il prévoit 14 scénarios sur chacun de deux chargements AP20
**contigus** (succès, Open/Complete refusés, pointeurs invalides,
corruptions source, non-débordement) et trois scénarios de
groupes **indépendamment placés**, qui doivent refuser
**sans getter exécuté, sans Open et sans progression de A3**.

Le vrai corps Open AmigaOS, le corps P5aa et `TypeOfMem`
restent **mockés** dans le banc CPU ; ni le Runtime WinUAE,
ni le vrai AMOS Compiler, ni le DMA physique n'y sont exécutés.

**[CI G5-P5ag 48369471162 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48369471162)** :
**262 contrôles** source/CPU/AP20 PASS, dont **28 scénarios contigus**
et **3 scénarios négatifs à groupes séparés** ; régressions
**G5-P5af 255 PASS** et **G5-P5ae 149 PASS** ; audit des
**dix familles64 maintenues BLOCKED**, fichiers protégés PASS.
Aucun vrai Compiler ni Runtime n'a été exécuté.

## Statut de livraison et étapes suivantes

**NON INSTALLABLE.** Le public `Aga Screen Open` reste fonction12,
groupe145/offset RBSR62656. Les six routes Bob/Off/Draw/Auto Update/
Swap/Close restent sur leur même propriétaire natif. Les **dix
consommateurs historiques 64 objets** restent bloquants.

Pour rendre l'Open transparent en **Runtime ET Compiler**, il faut
un mécanisme source-authentifié fournissant l'adresse réellement
relocalisée du getter B7 **indépendamment du placement et du choix
des groupes** ; cette qualification n'est pas obtenue par G5-P5ag.
Les Gates A intégrale/B/C/D/DMA réel restent distinctes.

Aucun changement de `dist/AMOSPro_AGA.Lib`,
`dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current`,
`tests/passed` ou archives. Branche `main` uniquement.
