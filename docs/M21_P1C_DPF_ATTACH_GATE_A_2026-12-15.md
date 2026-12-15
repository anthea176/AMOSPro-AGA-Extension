# M21-P1c — DPF historique : raccordement, restauration et Gate A ciblée

**15 décembre 2026 — P1c SOURCE-ONLY qualifié en VASM/CPU MC68020 sous OS simulé ; aucun DPF visible testé.** Poursuite autorisée par « k next » après P1a/P1b. Branche **`main` uniquement**. Source [M21_P1C_DPF_ATTACH_MC68020.s](../src/native/m21/M21_P1C_DPF_ATTACH_MC68020.s), test [test_m21_p1c_native_cpu.py](../tools/test_m21_p1c_native_cpu.py). Un troisième module **isolé**, non lié à AP20 et sans nouvelle syntaxe AMOS.

## 1. Résultat vérifié en CI

- [**CI native M21 PASS, run 49614661645**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49614661645), sous Ubuntu 24.04 : VASM projet épinglé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, `-Fbin -m68020 -no-opt`, deux assemblages identiques.
- **P1c : 944 octets**, SHA256 `880452d6fca2b9fca455fe2a9758af0cd2ddad2ede42ee68b0aa6b6782a2243b` ; **8/8 tests MC68020 PASS** sous Unicorn 2.1.4 avec fonctions AmigaOS injectées.
- Régression du même run : P1a **360 octets + 7 tests source/modèle + 6 CPU PASS**, P1b **932 octets + 6 CPU PASS** ; tests CPU et chemins conservateurs PASS.
- Le premier banc P1c a échoué parce que le harnais remplaçait des instructions déjà exécutées à la **même adresse** dans Unicorn, laissant subsister une traduction obsolète. Correction : **P1b et P1c sont désormais placés à deux PC distincts** dans le modèle. Ce correctif n'a pas modifié le code natif P1c. La matrice sur les instructions réellement assemblées passe ensuite intégralement.

**Cette Gate A est ciblée à l'assemblage et à la simulation OS.** Elle ne contient pas de rendu réel, pas de test chipset, pas de résultat B Runtime ou C AMOS Compiler, et n'établit pas le comportement de la ROM utilisée dans WinUAE.

## 2. Provenance et compatibilité

- `0.15.0-alpha.28` active **inchangée et identique à LAST_GOOD** : 203680 octets, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`, Git blob `99d6dd029f828e66bc14088e746a89d5f2405015`.
- Aucun changement des `119` noms publics, `120` signatures, `263` unités AP20, tests actifs, banques ou builders hérités. Source alpha.28 : [builder exact](../tools/build_m19_g015_remaining_in_memory.py), blob `d190071ab81ac6c899c4ec4bef820cd78db040c3`, non utilisé pour injecter P1c.
- Bibliothèques OS attendues : `graphics.library` V39+, `intuition.library` V39+, base Exec système active ; minimum MC68020/68EC020.
- P1c exige un écran privé standard et un second bitmap/RasInfo **détaché** déjà préparés par [P1b](../src/native/m21/M21_P1B_DPF_PREPARE_MC68020.s). Les deux bibliothèques et le contexte d'au moins 96 octets sont empruntés au même appelant.

## 3. Contrat natif expérimental

| Appel local | Entrées | Sorties |
| --- | --- | --- |
| `M21C_ATTACH` offset +0 | `A0` contexte P1b `state=1`, `A5` intuition.library, `A6` graphics.library ; `ctx+60` ModeID DPF renvoyé par P1a | `D0=1,D1=0` publication demandée, `state=3` |
| `M21C_DETACH` offset +4 | Même contexte `state=3` ou `state=4` (rollback incertain) | `D0=1,D1=0` reconstruction standard, `state=1` |
| Refus propre | État, propriété des pointeurs, mode ou capacités incompatibles | `D0=0` et raison `D1=1` (état), `2` (mode), `3` (propriété), `4` (échec attach récupéré) |
| Incertitude de publication | `MakeScreen` ou `RethinkDisplay` échoue lors de la restauration, ou `RasInfo` modifié par un tiers | `D0=-211,D1=5`, `state=4`, **aucune libération** |

Tous les appels préservent `D2-D7/A0-A6` ; aucun argument AMOS `A3` ni token AP20. Les deux appels natifs n'existent **pas** dans la bibliothèque active.

La conversion est volontairement limitée au **ModeID historique complet dont le mot haut est nul**, à la fois pour l'écran standard et pour le candidat DPF. Le candidat doit être un identifiant explicitement fourni par l'inventaire P1a ; le code se contente de confirmer qu'il représente le même identifiant historique avec `DUALPF=$0400`, **il ne fabrique pas le candidat** et ne modifie aucun ModeID étendu. Il vérifie via `GetDisplayInfoData` le flag `DIPF_IS_DUALPF`, `NotAvailable=0`, l'exclusion HAM/EHB/foreign, et `DimensionInfo.MaxDepth` au moins égal à la somme des deux profondeurs. Au-delà de six plans, la propriété AGA est exigée. **Un PASS sur fixtures DPF 4+4 avec propriété AGA injectée ne prouve en rien l'existence de ce mode dans une vraie ROM.**

## 4. Transaction OS et récupération

1. Vérification du contexte P1b, du `ViewPort.RasInfo` possédé par le Screen, de la tête `RasInfo.Next=NULL`, du `RasInfo2.BitMap` et des modes. Un écran déjà DPF ou une liaison externe est refusé.
2. Passage en état conservateur **4** avant mutation, puis `Forbid`, seule paire d'écritures `RasInfo1.Next=&RasInfo2` et `ViewPort.Modes |= $0400`, puis `Permit`. **Aucun appel bloquant à Intuition ou graphics sous Forbid.**
3. `MakeScreen(Screen)` (-378), puis `RethinkDisplay()` (-390), avec contrôle `0=succès` (contrat V39+) et vérification de la tête RasInfo et du bit DPF. Après succès, état **3**. Aucune palette, base PF, priorité, fenêtre, cuivre matériel ou buffer double n'est modifié par la routine.
4. Si la construction échoue, tentative **immédiate** de détachement, `MakeScreen/RethinkDisplay`, contrôle des champs restaurés et **deux `WaitTOF`**. Récupération complète : retour `0,4` et `state=1`; sinon `-211,5` et `state=4` conservé pour diagnostic/réessai.
5. Le détachement normal supprime uniquement `V_DUALPF` : il préserve d'éventuelles modifications légitimes du système à `VP_HIDE` ou aux autres bits de `ViewPort.Modes`. Il vérifie la propriété de `RasInfo1.Next` avant de l'écraser et attend deux tops de trame après reconstruction. Si une étape échoue, il refuse de libérer le PF2.
6. **P1b `CLOSE` ne reconnaît pas les états 3/4** : aucun `FreeBitMap` possible après une publication ou une reconstruction douteuse. Il ne redevient autorisé que lorsque le détachement a confirmé `state=1`.

La réussite de `RethinkDisplay` et de deux `WaitTOF` constitue ici une **hypothèse de synchronisation à qualifier sur le chipset**. Elle n'est pas une preuve indépendante que le DMA a définitivement cessé toute lecture de la surface. Cette garantie sera vérifiée avant tout test de fermeture réelle ou mise en service.

## 5. Matrice CPU testée

Huit familles : répétitions attacher/détacher/fermer, profondeurs indépendantes 1+1/2+1/3+3/4+4 **simulées**, refus des ModeID étendus ou incohérents, refus des capacités/tailles/profondeurs invalides, échec de `MakeScreen` ou `RethinkDisplay` puis restauration, échec de restauration avec maintien des allocations, tentative de détachement interrompue puis réessayée, modifications de pointeurs externes non écrasées, conservation de `VP_HIDE`.

Les deux modules P1b/P1c sont exécutés à **deux adresses PC distinctes** dans le même environnement CPU pour exclure une réutilisation de code traduit par Unicorn. Le test vérifie les registres et la pile aux deux entrées, l'équilibre `Forbid/Permit`, l'ordre `MakeScreen/RethinkDisplay`, et l'absence de `FreeBitMap` avant détachement effectif dans le modèle.

## 6. Prochaine frontière : WinUAE / AmigaOS réel

**Non exécuté** : la machine de CI Linux ne fournit pas de ROM AmigaOS/Chipset. Avant toute intégration AMOS, construire une petite sonde AmigaOS native indépendante (en conservant VASM/MC68020, sans remplacer la Lib) qui :

1. Ouvre les bibliothèques et dresse le **journal des ModeID DPF réellement énumérés** par P1a (mot haut, `DIPF`, profondeur, résolution, cible legacy/AGA).
2. Sur un **mode historique DPF disponible** et compatible, enchaîne P1b PREPARE → P1c ATTACH → rend deux mires distinctes PF1/PF2 → P1c DETACH → P1b CLOSE. Vérifie écran, mouse, transparence, couleurs, PFBA, mémoire Chip/Fast, retour Workbench et répétition.
3. Injecte ensuite refus d'allocation et de reconstruction **sans mettre en danger le binaire stable**. Les refus `-211` imposent arrêt et conservation des ressources jusqu'à rétablissement OS, pas de forçage de Free.
4. Étudie seulement après cela les **ModeID AGA étendus + DPF + 4+4** via les appels publics OS. Aucun retrait opportuniste du garde du mode historique. Si la compatibilité n'est pas prouvée, la future API doit refuser ce mode, pas l'afficher approximativement.
5. N'envisage l'intégration AP20 et le banc AMOS Runtime/Compiler qu'après un résultat positif de la sonde indépendante, avec accord spécifique pour une Lib de test.

**Verdict : P1c Gate A ciblée PASS. P1 DPF réel et AGA 4+4 NON VALIDÉS ; aucune Gate B/C/D M21.**
