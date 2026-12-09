# G5-P5s — handoff privé entre Open terminé et End B7 (128 Bobs)

**09/12/2026 — MC68020/68EC020 minimum.** Source, test CPU et
builder AP20 **uniquement en RAM**, sans modifier les tokens publics,
la Lib alpha.14, LAST_GOOD ni l'ASC/ABK actif.

## Provenance et preuves parent

[G5-P5r](G5_P5R_STAGED_PRIVATE_END_CALLBACK_128_2026-12-09.md)
a passé la [CI 48280019101](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48280019101) :
132 tests CPU P5r, 162 régressions P5q et 23 tests AP20.
Parent RAM **227608 octets**,
SHA256 `cdbdfc4cf5c843eee69f140ffc19a9f14454676223dc9202f013e53a1200c5d1`,
286 sections AP20, groupe natif 263 **31750 octets**,
PC16 max **31920**, 119 signatures AMOS inchangées.

Source P5r épinglée à son blob Git
`a4c1e7cbb024e02f60daf63fe5315ec2edb75f0c`.
[Émetteur P5s](../tools/m19_g5_p5s_open_end_handoff_128_emit.py) ·
[Tests CPU MC68020](../tools/test_m19_g5_p5s_open_end_handoff_128_cpu.py) ·
[Builder AP20 RAM](../tools/build_m19_g5_p5s_open_end_handoff_128_private_in_memory.py) ·
[Test AP20/PC16](../tools/test_m19_g5_p5s_open_end_handoff_128_ap20_link.py) ·
[Workflow](../.github/workflows/m19-g5-p5s-open-end-handoff-128.yml).

## Transaction après Screen Open effectif

L'entrée privée `p5s_completed_open_end_handoff_128_entry` reçoit A0
(callback B7 source P5i) et A5 (AMOS owner) **après** la réussite du
véritable B7 Screen Open.

1. **Avant allocation :** vérifier A5, AGA State à A5+$1C8 et
   AGA End exact à `State-$168` (zones mappées, trois longs de
   signature P0c), puis les deux callbacks A5+$1CC/$1D0 encore
   égaux à cette entrée AGA d'origine. Ne jamais écraser un hook
   étranger ou une paire partiellement changée.
2. Appeler P5lm : allouer une seule table P5d/P0f pour 128 objets et
   les **deux snapshots B8** via les builders source exacts. Si
   P5lm échoue, son rollback B7/P5ll reste responsable de la fermeture.
3. Vérifier de nouveau la paire AGA End, puis calculer `b7_end_entry`
   depuis le callback P5i enregistré et le delta B7 source. Valider
   les deux extrémités mappées et le prologue natif B7.
4. Mettre **temporairement** les deux callbacks sur B7 End, puis
   appeler `p5r_end_hook_arm_128_entry`. P5r exige P5d et B8 au
   même owner, epoch cohérente et B5 IDLE ; l'armement réussi publie
   le callback End P5r sous ses propres gardes.
5. Si P5r refuse après staging B7, restaurer les deux callbacks AGA
   seulement s'ils sont **encore exactement B7**, puis passer par
   `p5q_checked_close_128_entry` pour l'authentique Close B7 et
   le nettoyage B8/P5d/P5k. Si le refus est survenu **avant**
   staging B7 (p. ex. signature B7 invalide après allocation),
   n'appeler P5q qu'avec les deux callbacks encore **AGA End**.
   Jamais de retour Open=1 avec End non armé.
6. Si un callback devient étranger ou incohérent, refuser de le
   remplacer ou de déclencher une fermeture forcée ; ce cas exige
   une récupération supervisée et interdit la publication.

## Qualification ciblée

Banc source MC68020 sur deux placements simulés : véritable chaîne
P5lm → P5r → **B7/P0c/AGA End**, double snapshot et libération
P5d exactement une fois ; refus de faux callback P5i, paire End AGA
étrangère ou half-patched, signature AGA altérée, 1re ou 2e
allocation B8 échouée, conflit d'armement P5r et **corruption de
l'entrée B7 End après allocation** (rollback P5q obligatoire).
Builder AP20 : source-pinning P5r, conservation intégrale des anciens
stubs/tokens, bornes PC16/HUNK et 119 signatures AMOS.

**[CI P5s 48281876441 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48281876441)** sur le commit source/test exact `bf0fdc83` : **138 contrôles MC68020 P5s PASS**, régressions **132 P5r et 162 P5q PASS**, **15 tests AP20/HUNK/PC16 PASS**. Candidate RAM **228104 octets**, SHA256 `4babf900d7ce0c8f641425fdeab6d78937c7447793b3feb6509aecba97bdf4f5`, **287 sections**, groupe privé 263 **32238 octets**, PC16 maximal **32416**, stub privé 286 pointant sur l'offset natif 31716, **119 signatures AMOS inchangées**. La taille natif source émise est 32204 octets dont **488 octets append-only P5s**. Le blocage par les **10 consommateurs publics 64** reste confirmé. Les échecs de première/seconde allocation, la corruption B7 End *après allocation* et le conflit de registrar provoquent le retour de fermeture source prévu ; aucune activation de commandes publiques.

## Bloqueurs non résolus

- Pas de branchement public `Aga Screen Open` ; uniquement un service
  privé appelé **après** le vrai Screen Open.
- End avec B5 **DIRTY/READY/BUSY** encore refusé par P5r.
- Close explicite avec End P5r installé exige une désinscription
  unifiée, pas encore démontrée.
- Dix consommateurs historiques publics restés à 64.
- Groupe natif et PC16 proches de leurs limites. Aucun dépassement
  n'est permis par le builder.
- Gate A intégrale, B AMOS Runtime, C vrai AMOS Compiler, D
  Amiga physique, DMA matériel et réentrance ne sont pas prouvés.

Aucun nouvel essai manuel n'est demandé. Garder une seule candidate
groupée et une seule campagne ASC B/C lorsque le système sera
effectivement intégrable.
