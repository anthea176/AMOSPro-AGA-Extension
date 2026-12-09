# G5-P5ac — audit source Open public et passage du callback B7

**09/12/2026 — MC68020/68EC020 minimum. AUDIT SEULEMENT, NON INSTALLABLE.**

- [Script source/ABI](../tools/test_m19_g5_p5ac_open_source_abi_audit.py)
- [CI ciblée 48355836406 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48355836406)
- [CI de politique CPU/chemins 48355836491 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48355836491)
- [Source P5j : vrai callback B7](../tools/build_m19_g5_p5j_ap20_128_private_in_memory.py)
- [Source P5aa : finaliseur post-Open](../tools/m19_g5_p5aa_colocated_open_128_emit.py)
- [Parent G5-P5ab](G5_P5AB_SIX_PUBLIC_ROUTES_ONE_OWNER_2026-12-09.md)

## Contrat effectivement observé en CI

Le script reconstruit **depuis les émetteurs et builders de la source**
la candidate P4b→P5ab RAM, sans désassembler une Lib pour en faire un
nouveau source de production. Il conserve les unités et les tokens
existants et n'écrit **aucun** fichier binaire.

| Propriété | Preuve |
| --- | --- |
| `Aga Screen Open` | Fonction AMOS, signature exacte `00,0,0,0` |
| Relais public original | index **12**, groupe **145**, offset **62656** |
| Groupe natif original AGA | **64042 octets**, dispatcher V2 **34 octets** |
| Adresse de l'entrée à l'intérieur du groupe | **62690** (= 34 + 62656) |
| Premier code inspecté | `4ebb0170fffffbc0 0c8300000001...` (signature de l'image source P4b) |
| Callback B7 `P5I!` | groupe **248**, offset **63346** *inclusif du dispatcher V2* |
| Marqueur et prologue B7 | `50354921`, `48e7efee` |
| Groupe commun G5-P5ab | **313**, entrée privée P5aa à l'offset **37594** |
| Entrée de completion P5s | offset natif **31716** (dans le groupe313) |
| Tokens et racines publiques | six commandes P5ab sur313 ; Open **inchangé** |

Le décalage d'entrée native Open doit **ajouter 34 octets de
dispatcher** pour retrouver son code dans le segment AP20. À
l'inverse, les symboles B7 remontés par le builder P5j sont déjà
**relatifs au groupe complet** (dispatcher compris). Le premier audit
a décelé une erreur d'hypothèse sur l'emplacement du callback ; la
révision validée contrôle exactement `P5I!` à `63346-4` et
le prologue à `63346`, sans ajouter 34 deux fois.

Le véritable Open public commence par un relais natif puis vérifie
`D3=1`. Une boucle d'initialisation de **260 LONGs** est visible
dans son suffixe. **Ne pas réinterpréter la destination de cette
boucle** sans source symbolique dédiée : ce relevé d'instructions
n'en démontre pas à lui seul la nature. L'API Open prend quatre
paramètres, dont le ModeID AmigaOS ; ne pas tronquer la pile A3 ni
remplacer les validations vidéo par un mode fixe.

## Blocage technique de l'activation

G5-P5aa reçoit en **A0 l'adresse authentique de P5i dans le B7
groupe248**, après que l'Open original a réellement réussi. Cette
adresse n'est **PAS** un label local de l'unité P5aa groupe313 ;
le présent audit l'établit. Le Code 68020 des groupes AP20 peut être
chargé à des adresses **différentes** selon le Runtime et le Compiler.
Les offsets `63346` et `37594` sont relatifs à des unités
distinctes, **jamais** des pointeurs absolus à additionner entre
elles.

En conséquence, le rebinding de la fonction publique Open vers P5aa
est **interdit à ce stade** : il lui manque un export/hand-off
relocatable et source-authentifié fournissant le callback P5i/B7, et
la preuve que l'Open original, ses quatre arguments et son rollback
sont préservés. Un `JSR` direct sur un offset d'un autre groupe ou
la duplication du peintre B7 n'est pas une solution validée.

Prochaine intégration : définir et tester ce transfert d'adresse par
une **interface ABI explicite** sûre dans les deux modes AMOS,
sans inventer d'offset A5 libre, ni remplacer une routine OS, ni
déplacer la responsabilité DMA. Ensuite seulement préparer la
candidate Open+B7/P5aa RAM ; résoudre toujours les **dix
consommateurs publics historiques 64**, puis Gate A intégrale.

## Qualification et protection

**[CI 48355836406](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48355836406) SUCCESS** : audit exact du token, des sections
HUNK, des symboles P4b/P5j, du marqueur P5I, du prologue, de la
source native P5aa et des protections. Les essais CPU P5ab précédents
demeurent [distincts](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48352855420).

**NON EXÉCUTÉS** ici : Gate A intégrale du système 128, vraie
Runtime B, vraie Compiler C, Amiga physique D, DMA matériel.
La candidate G5-P5ab demeure **272768 octets / 314 sections**, SHA256
`9de862f97f74861c6f8630a38da595e0d51bd24e0e77f5ffebbbab9e3be5aa60`.

Lib alpha.14 `dist/AMOSPro_AGA.Lib`, LAST_GOOD, ASC/ABK,
`tests/current/`, `tests/passed/` et archives inchangés.
Aucune branche nouvelle, aucun export/installateur ni promotion.
