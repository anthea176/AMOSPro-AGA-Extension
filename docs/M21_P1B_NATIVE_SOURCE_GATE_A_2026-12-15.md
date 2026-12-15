# M21-P1 — VASM MC68020 et préparation de deux surfaces : Gate A ciblée

**15/12/2026 — P1a et P1b source isolée, vérifications VASM/CPU hôte PASS, DPF affiché non testé.** Autorisation auteur « va y » après M21-P1a. Dépôt `anthea176/AMOSPro-AGA-Extension`, **`main` uniquement**. Aucune nouvelle commande publique, aucune entrée AP20, aucun nouveau bin installable, aucun changement de `tests/current`, aucune promotion ni substitution de `LAST_GOOD`.

## Socle et preuves protégés

- `0.15.0-alpha.28` active **identique** à `LAST_GOOD` : 203680 octets, blob Git `99d6dd029f828e66bc14088e746a89d5f2405015`, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`.
- ASC courant `tests/current/G015_ALPHA28_RESIDUAL.asc` : blob Git `d034ca90b18a6f3ba3dcc37462818ca7974086b1`, aucune modification.
- Source parent déjà qualifiée par [builder exact alpha.28](../tools/build_m19_g015_remaining_in_memory.py) (blob `d190071ab81ac6c899c4ec4bef820cd78db040c3`) ; **le builder existant n'est pas réexécuté depuis la Lib alpha.28 promue**. Les nouveaux modules ne sont pas inclus dans le binaire AP20.
- Cible des deux nouvelles unités isolées : `AGA_NATIVE_MIN_CPU: MC68020`, VASM projet épinglé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, `-Fbin -m68020 -no-opt`, code relogeable en position d'appel et sans route Main.

## Livrables et résultats réels

| Lot | Source / tests | VASM reproduit deux fois | CPU MC68020 exécuté sous Unicorn 2.1.4 (OS mocké) |
| --- | --- | --- | --- |
| **P1a** : ModeID / propriétés | [source](../src/native/m21/M21_P1A_DPF_MODE_SCAN_MC68020.s) · [tests modèle/source](../tools/test_m21_p1a_source.py) · [tests CPU](../tools/test_m21_p1a_native_cpu.py) | **360 octets**, SHA256 `2714e4605e628232e81ff3c1bbe8352a9a4bc380af969958df804682ce3dd11d` | **6/6 PASS** ; 7/7 tests source/modèle PASS |
| **P1b** : écran standard et second PF **détaché** | [source](../src/native/m21/M21_P1B_DPF_PREPARE_MC68020.s) · [tests CPU](../tools/test_m21_p1b_native_cpu.py) | **932 octets**, SHA256 `9944fe14e5717b02f41f1e81e7e176056f2cb1f01234eab5c2d7a9c90edff3d8` | **6/6 PASS** sur une matrice de scénarios positifs et d'échecs |
| Chaîne et politique | [Workflow M21](../.github/workflows/m21-p1a-native-gate-a.yml) · workflow CPU existant | [CI M21 P1 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49609516202) | [CI CPU/delivery sur main](https://github.com/anthea176/AMOSPro-AGA-Extension/actions) ; aucune écriture `dist/` ou `tests/current/` |

**Niveau de preuve :** ces tests **exécutent les instructions 68020 assemblées**, avec des fonctions système **simulées** et des résultats injectés. Ils vérifient les registres, offsets, conventions d'appel, la pile, les flux de refus et la reproductibilité, **mais PAS** les routines Intuition réelles, les listes Copper, le DMA, un écran ouvert sur WinUAE, AMOS Runtime ou AMOS Compiler. La « Gate A » est **ciblée aux deux modules**, pas une Gate A d'intégration AP20 complète.

## P1a — validation de l'inventaire des modes

- `NextDisplayInfo` (-732) et `GetDisplayInfoData` (-756), `DTAG_DISP` et `DTAG_DIMS` : identifiant traité comme **ULONG 32 bits**, `PropertyFlags`, `NotAvailable`, `MaxDepth`, filtres DPF vs HAM/EHB/foreign.
- Limites : 1..64 enregistrements (12 octets), 1024 IDs au plus, tampon `DimensionInfo` de 88 octets, absence de mutation de l'affichage.
- Tests : modes à mot haut nul et modes étendus, frontières de capacité, flags, tailles de réponses, mode inaccessible et identifiant répété. Un doublon n'augmente pas `D1` (ID unique examiné).
- Aucun ModeID 4+4 n'a été observé sur une véritable ROM : les fixtures OS mockées **ne sont pas des preuves de compatibilité vidéo**.

## P1b — allocation préparatoire, sans publication DPF

Le module privé [M21_P1B_DPF_PREPARE_MC68020.s](../src/native/m21/M21_P1B_DPF_PREPARE_MC68020.s) expose **deux entrées natives locales à offsets 0 et +4**, `PREPARE` et `CLOSE`, **sans syntaxe AMOS**.

**Contrat d'appel :** `A0` pointe sur un contexte persistant et alloué d'au moins **96 octets** ; `A5` contient une base `intuition.library` V39+ déjà détenue ; `A6` une base `graphics.library` V39+ déjà détenue. Préserve `D2-D7/A0-A6`. Le caller doit assurer la validité réelle de la plage de contexte, l'unicité de propriétaire, la durée de vie des deux bibliothèques et l'absence de concurrence sur ce contexte.

Dans le contexte : `+32` ModeID **standard** complet, `+36/+40/+44` dimensions/profondeur PF1, `+48/+52/+56` allocation PF2 (dimensions et profondeur indépendantes), `+0` état, `+4` Screen*, `+8` BitMap2*, `+12` ViewPort*, `+16` RasInfo1*, `+64` RasInfo2 embarqué (12 octets), `+76..+92` attributs effectifs PF2, y compris le stride.

Séquence positive :
1. Valider dimensions 16..32767 pour la largeur PF1, hauteurs et profondeur 1..4 par PF, largeur/hauteur PF2 au moins égales à la fenêtre PF1 et somme des profondeurs au plus 8. **Aucune résolution ou profondeur unique imposée.**
2. `OpenScreenTagList` (-612) avec les vrais tags `SA_Width`, `SA_Height`, `SA_Depth`, `SA_DisplayID`, `SA_Title`, `SA_Quiet`. Le Screen et PF1 sont possédés par **Intuition**.
3. Vérifier `GetVPModeID` (-792) complet, refuser un ViewPort déjà `DUALPF`, capturer `ViewPort.RasInfo` de l'OS et exiger `RasInfo.Next=NULL`.
4. `AllocBitMap` (-918) indépendant : `BMF_CLEAR|BMF_DISPLAYABLE`, friend `NULL` ; vérifier largeur/hauteur/profondeur/flags avec `GetBitMapAttr` (-960), et la représentation `STANDARD` planaire Chip avant de lire `BytesPerRow`.
5. Initialiser le second `RasInfo` persistant (`Next=0`, `BitMap=PF2`, offsets XY=0) **sans le raccorder au RasInfo1 ni toucher aux Modes ou au Copper**. Retour `D0=1,D1=0`.

Protocole de fermeture : `CloseScreen` (-66) d'abord ; **si refus**, retour `D0=-211,D1=6` et conservation complète des pointeurs/allocations, avec possibilité de réessayer CLOSE. Après fermeture réussie, `WaitBlit` (-228), `FreeBitMap` (-924) du **seul PF2 possédé par M21**, remise à zéro des champs actifs et `D0=1`. Une erreur de préparation ayant déjà ouvert l'écran lance le **même rollback**. Refus propre = `D0=0` avec raison `D1=1..5`.

La CI CPU a exécuté : succès multi géométries, deux réouvertures, requêtes invalides sans appel OS, écran DPF préexistant refusé, ModeID incohérent, échecs Open/Alloc/attributs, fermeture refusée suivie d'un retry réussi, rollback d'un échec Alloc lorsque CloseScreen échoue aussi. Aucun double FreeBitMap sur ces scénarios.

## Ce qui reste **bloquant** avant P1c / affichage

1. **ModeID étendu + DPF** : le [manuel Intuition](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens) n'autorise la manipulation directe de `ViewPort.Modes` dans son exemple DualPF que si le mot haut du ModeID est nul. **Ne pas effacer ce mot haut ni inventer un DPF ModeID PAL.** Les modes réellement énumérés par P1a doivent être observés sur une ROM AGA V39/V40 ou AmigaOS 3.2.
2. **P1b ne rattache pas RasInfo2** au ViewPort. Le transfert d'ownership OS/DMA et un rollback après `MakeScreen`/`RethinkDisplay` ne sont pas implémentés. La validation CPU P1b ne prouve donc pas deux playfields visibles.
3. Déterminer les bases palette, le transparent 0, l'ordre PF1/PF2 et l'éventuelle priorité sprite via `VideoControl`, avec sauvetage et restitution, avant une mire DPF. Les modifications de palette restent interdites en P1b.
4. Mettre au point un **banc natif indépendant** capable d'appeler ces deux entrées sur WinUAE sans activer de nouvelle Lib. Faire les tests V39/V40/3.2, 68020 sans JIT, ouvertures/fermetures répétées, mémoire Chip/Fast et échecs contrôlés. Ensuite seulement préparer les Gates B Runtime/C Compiler pour une éventuelle nouvelle API, sur accord de bascule explicite.
5. Le DB simultané des deux PF et `ChangeVPBitMap` ne sont **pas** démontrés atomiques. Ils relèvent de P4, jamais d'une hypothèse P1.

**Verdict : P1a/P1b Gate A source et CPU mock PASS ; P1c DPF visible NON FAIT.** Le chemin single-PF 256 couleurs et la Lib alpha.28 restent intacts.
