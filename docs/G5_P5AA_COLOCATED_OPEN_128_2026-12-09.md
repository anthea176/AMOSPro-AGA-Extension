# G5-P5aa — co-localisation native P5s/P5z 128 Bobs, mémoire seule

**09/12/2026 — MC68020/68EC020 minimum. Aucune Lib installable.**

- [Émetteur source natif](../tools/m19_g5_p5aa_colocated_open_128_emit.py)
- [Builder RAM AP20](../tools/build_m19_g5_p5aa_colocated_open_128_in_memory.py)
- [Essais CPU natifs](../tools/test_m19_g5_p5aa_colocated_open_128_cpu.py)
- [AP20/HUNK et dispatcher MC68020](../tools/test_m19_g5_p5aa_colocated_open_128_ap20_link.py)
- [Workflow CI](../.github/workflows/m19-g5-p5aa-colocated-open-128.yml)
- **[CI 48348334724 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48348334724)**

## Objectif et réalisation effective

G5-P5z savait, **après** P5s, armer le callback End P5t-b et
faire appel au vrai P5t-a Close si ARM refusait. Mais P5s et P5z
appartenaient aux groupes AP20 séparés : **P5s groupe 268** et
**P5z groupe 294**, après l'insertion P5u. On ne peut pas faire
un BSR.W natif arbitraire entre deux groupes dont le chargement AMOS
Runtime et Compiler peut être indépendant.

G5-P5aa **recompose une nouvelle unité native privée unique** en
juxtaposant les **sources émises exactes** :
- **P5s : 32204 octets**, callbacks End P5r, table P5d 128 et deux
  snapshots B8 ;
- **P5z : 5390 octets**, préfixe P5t-b/P5y/P5x et armement End final ;
- **relais ajouté : 44 octets**, deux vrais BSR.W internes :
  `p5s_completed_open_end_handoff_128_entry` puis
  `p5z_after_source_p5s_open_arm_or_rollback_128_entry`.

Sur échec P5s, P5z n'est pas appelé et le rollback P5s existant reste
responsable. Sur refus d'ARM, P5z utilise le **vrai Close P5t-a**,
ne falsifie pas de succès Open et ne libère rien prématurément si
BUSY/callback étranger/timeout. Succès numérique seulement si l'End
P5t-b a réellement été armé. A3 et les registres hors D2/D3 sont
préservés. **Le Screen Open AGA originel doit déjà avoir eu lieu**.

Aucune ancienne routine ou donnée native n'est modifiée. Les copies
co-localisées ont leurs **racines P5k/B8/End privées distinctes** des
unités historiques. Ce n'est pas encore une nouvelle ouverture publique.

## Provenance source — détail important de l'échec initial

Le parent P5z est **exactement** la RAM 235020 octets/303 sections,
SHA256 `474b9dbface5c6ebacc83bb44831f7a62390c5e2f22c64d720b00df64bcde87c`.

P5s doit être reconstruit avec les **sept déplacements produits par
le builder source P4b/P5k** : `selected_bank_delta`,
`b5_guard_delta`, et les cinq deltas du callback B7 tirés de
`parent_report["bob_geometry_source"]["symbols"]`. L'émetteur
P5s initialement choisi avec les deltas du banc CPU avait **la même
taille mais des octets différents** (groupe268 HUNK : 32238 octets
incluant dispatcher, SHA256
`f1ab10d6330c3be7e0242d1d2052e77865e6f1d964730e60d19c237fce0b5c06`).
Le constructeur a été corrigé pour émettre lui-même les octets P4b
autoritatives et **exiger l'égalité octet pour octet** avec le groupe
268. Aucun désassemblage de Lib ni clonage arbitraire ne sert de
source de production.

Provenance épinglée :
- source P5s Git blob `09c83271fd16463382beb3107c75d659fa0fd2e7` ;
- source P5z Git blob `168d47fede109b4899f0fc2e814ca853cd4469dd` ;
- source native P5z SHA256
  `0e1a20c5bbb0fefa7d5dd9a8e784099274989d2f3625cfbc5f955c1ad9aebceb`.

**Variante HUNK P4b** : 37638 octets natifs, SHA256
`42fe2c4d92add119725c256f2cfadf3482e31d29725ec6bc5f907659f46ed7c1`.

**Variante source du banc CPU autonome** : même géométrie, labels
et mêmes 44 octets de relais, mais paramètres B7 émis du banc ;
37638 octets natifs, SHA256
`9416690af9a741e1225e1c03270afccbbfaf87eb4cd383dcb4a18322ba01d477`.
Les tests CPU de ce jalon exécutent cette variante autonome ;
les vérifications AP20/HUNK valident les octets **exacts** de P4b.
**Ne pas confondre ces deux qualifications** ; la variante HUNK
n'a pas été exécutée sous le véritable AMOS Runtime/Compiler.

## Image AP20 RAM vérifiée

Nouvelle **unité native 304**, nouveau relais privé **303**, placé
**immédiatement avant** l'unité afin de préserver le BSR.W signé
AMOS GRouB. Le relais pointe dans le groupe304 à l'offset
**37594**, correctement interprété comme un **UWORD non signé**
par le dispatcher V2 (et non comme un ADDA.W signé). Le déplacement
PC16 du relais vaut **+6**.

- HUNK RAM : **272688 octets / 305 sections**.
- SHA256 image :
  `9e771709cfb701282ab176c900d478f23b663c71a4392b7c0b2ba265e9164936`.
- PC16 maximal : **32416**, sous la limite 32766.
- **119 signatures AMOS**, tous les tokens publics et toutes les
  **303 sections antérieures** demeurent **octet pour octet identiques**.
- Les groupes268 et 294 d'origine restent présents, non remplacés ;
  le nouvel ensemble de racines ne leur est pas automatiquement partagé.

## Preuves réellement exécutées — CI 48348334724

| Contrôle | Résultat |
|---|---:|
| MC68020 P5aa source autonome, deux placements | **132 PASS** |
| Régressions P5z, armement / rollback End | **152 PASS** |
| Régressions P5y, fermeture publique RAM | **115 PASS** |
| AP20 HUNK source P4b, relocations PC16, signatures et deux dispatchers CPU modèles | **516 PASS** |
| Références historiques 64 encore bloquantes | **10** |

Les essais CPU P5aa comprennent Bob **ID128**, snapshots B8, P5s
puis P5z par **les vrais appels internes natifs**, double Open refusé,
allocation B8 échouée avant ARM sans appel P5z, DIRTY/READY après
P5s avec Close P5t-a réel, BUSY conservant P5r et ressources,
callbacks End étrangers, End original B7/P0c/AGA et fermeture P5y.
Les appels AmigaOS/Blitter/DMA sont modélisés. Les deux placements
du banc CPU ne constituent **ni Runtime B ni Compiler C**.

## Bloqueurs / prochaine intégration

**NON INSTALLABLE.** Le vrai `Aga Screen Open` reste la fonction
signature `00,0,0,0` à l'index **12**, entrée groupe **145**,
offset **62656**. Son exécution réelle n'est pas encore raccordée
à la nouvelle unité 304.

Surtout, **Bob/Off/Draw, Auto Update/Swap et Close publics** de la
candidate P5z continuent de viser leurs groupes originaux. Les
raccorder uniquement à une partie du nouveau groupe304 provoquerait
**deux racines P5k/B8/End distinctes**. Les futurs liens publics doivent
tous cibler **la même unité et le même propriétaire**, avec
GetP/argument ABI et PC16 réellement vérifiés ; les **dix
consommateurs historiques 64** doivent également être résolus.
Aucune activation prématurée du token Open.

La **Gate A intégrale**, la véritable AMOS Runtime **B**, le véritable
AMOS Compiler **C**, Amiga physique **D** et le vrai DMA ne sont
**pas exécutés** pour cette candidate. Aucune conclusion hardware.

`dist/AMOSPro_AGA.Lib` alpha.14,
`dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/`,
`tests/passed/`, ASC/ABK et archives inchangés.
