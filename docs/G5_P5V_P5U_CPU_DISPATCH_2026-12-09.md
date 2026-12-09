# G5-P5v — vérification CPU des routes AP20 de la candidate G5-P5u

**09/12/2026 — MC68020/68EC020 minimum. Image RAM non installable.**

- [Test source MC68020](../tools/test_m19_g5_p5v_p5u_cpu_dispatch.py)
- [Workflow](../.github/workflows/m19-g5-p5v-p5u-cpu-dispatch.yml)
- [CI ciblée 48327288469 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48327288469)
- Parent [G5-P5u](G5_P5U_P5TB_STAGED_BOB_ROUTES_2026-12-09.md), source-builde et SHA exact.

## Résultat CI exact

`G5_P5V_P5U_INTERPRETER_COMPILER_DISPATCH_MODELS_PASS 83`

- Image RAM source G5-P5u : **233840 octets**, SHA256
  `94b55af2897cd25b7045ffef59a75e8a0ac1cec68e332de653b4401e72b512eb`.
- **298 sections AP20**, 119 signatures AMOS inchangées.
- Routes provisoires : `Aga Bob` **264**, `Aga Bob Off` **266**,
  `Aga Bob Draw` **267**.
- Stubs privés du callback End : **295 ARM, 296 Close, 297 Recovery**.
- **33 anciens relais privés** vérifiés après translation des groupes,
  offset inchangé et cible native source-identique.
- **12 exécutions de dispatchers** sous modèle CPU MC68020 :
  6 chemins, chacun simulant BSR.W interpréteur et dispatch natif
  détaché façon Compiler.
- **PC16 maximum 32416**, dans la plage signée admise.
- Contrôles de non-modification des fichiers protégés PASS.
- **10 anciens consommateurs publics 64** encore bloquants.

La CI utilise Unicorn/Capstone/machine68k et VASM épinglé MC68020.
La qualification vérifie les véritables octets AP20 de la candidate
RAM pour le **dispatch**, pas le cycle fonctionnel complet des Bobs
en AMOS ni la fin réelle du DMA.

## Décision de sécurité

**NON INSTALLABLE, sans promotion.** Aucune nouvelle commande publiée,
aucune modification de `dist/AMOSPro_AGA.Lib`, de LAST_GOOD,
des tests ASC/ABK ni des archives. Ce PASS est une **Gate A ciblée**,
et non Gate A intégrale, Runtime B, AMOS Compiler C ou Amiga physique D.
Conserver G5-P5u/P5v comme preuves de la liaison avant unification
native et raccordement public des dix consommateurs historiques 64.

Prochaine tranche : construire le raccordement complet de
l'ouverture/fermeture B7-P5s-P5t-b et des commandes P1e/P2d/B8
sans chemins résiduels 64 ; vérifier propriétaires, callbacks, Safe/Disp,
DMA et rollback avant toute éventuelle Lib.
