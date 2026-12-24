# M21-P4b R3 — diagnostic différentiel A / B / C

Accord auteur « ok go pour P4b R3 sur main uniquement ».
Parent distant `4b4d12146e17735364e8b1a9d45360d326ac0df0`.
[R2 FAIL visuel et journal](M21_P4B_R2_REBUILD_2026-12-23.md#retour-auteur--23122026--fail-visuel).
Lib alpha.35 SHA256 `b509a8e53f55f59dd9b7260f961d7efc4fc4faeecf36f80fcf9f07925b1f0208`,
builder `tools/build_quad_compiler_alpha35.py` et LAST_GOOD alpha.28 intacts.
Sonde autonome MC68020, AmigaOS V39+, AGA PAL 4+4 ; VASM existant.

## Principe

**Diagnostic, pas nouveau correctif.** Les chemins de publication PF1
(ChangeScreenBuffer + ScrollVPort + Safe/Disp) et PF2 (MakeScreen /
RethinkDisplay + deux WaitTOF + contrôle LOF) de R2 sont inchangés.
Trois écrans successifs, même allocation et mêmes mires, deux secondes
de retour à l'écran précédent entre les phases. Avant chaque phase,
deux swaps PF1 contrôlés initialisent les deux pages ; les images
transitoires de préparation ne font pas partie des 256 observations.
Les pages PF2 sont toujours immuables après Attach.

| Phase | PF1 | PF2 | Itérations | Swaps PF1 observés | Reconstructions PF2 |
|---|---|---|---:|---:|---:|
| A (premier écran) | Barre bleue mobile | Quadrilatère orange fixe | 256 | 256 | 0 |
| B (deuxième écran) | Barre bleue fixe | Deux mires orange alternées | 256 | 0 | 32 |
| C (troisième écran) | Barre bleue mobile | Deux mires orange alternées | 256 | 256 | 32 |

Deux pages PF1 initialisées avant chaque phase par le chemin R2 ; retour sur
la page PF1 originale au début et à la fin de chaque phase. PF2 change
toutes les huit itérations en B/C, nombre pair, restauration finale
incluse. Même temporisation DOS de deux ticks par itération ; la durée
réelle varie selon le travail effectué. Aucun benchmark FPS. Aucune
écriture ni échange PF1 dans B après les deux swaps de préparation.
Les deux PF2 alloués également en A afin de garder la même topologie.
Chaque écran est détaché et fermé avant le suivant, aucune réutilisation
d'un bitmap issu d'un écran précédent.

## Gate A locale PASS

[Wrapper](../src/native/m21/M21_P4B_R3_QUALIFY_MC68020.s),
[modèle CPU](../tools/test_m21_p4b_r3_hunk.py).
M21P4BR3 15960 octets SHA256
`f300a8f24bf12b71ab735002fe0b5aaf4f3b094118bd1e0e483bf83d6cc1ad53`.
Double assemblage VASM identique. Historiques P4a R1/R2 et P4b R1/R2 reconstruits bit-identiques.
Compteurs observés dans le modèle : 3 × 256 observations, 6 swaps de préparation,
518 swaps PF1 totaux / 1036 accusés Safe+Disp, 64 reconstructions PF2 /
128 WaitTOF, 3 CLEAN. Deux refus propres, deux rétentions. Le modèle contrôle codes et pixels,
aucune écriture B après préparation, séparation des phases et
rétention si MakeScreen B ou témoin Copper C échoue.
Le modèle OS n'émule pas le timing du bus AGA ni le Copper réel.

## Test unique

Artefact CI `m21-p4b-r3-differential-qualification`, fichier M21P4BR3.
A1200 PAL 68020 cycle-exact noJIT, snapshot jetable.

```
Protect M21P4BR3 +e
M21P4BR3 >RAM:M21P4BR3.TXT
```

Noter visuellement A, B, C séparément, même si le journal annonce
`P4BR3 PHASE COMPLETE: 256 ITERATIONS; ORIGINALS RESTORED`.
A = barre mobile / PF2 fixe ; B = barre fixe / PF2 alternatif ;
C = les deux. Les premières deux images d'initialisation sont hors phase,
mais tout artefact pendant cette préparation peut être signalé à part.
Envoyer le TXT et les trois résultats visuels. En cas d'UNSAFE RETIRE
reset du snapshot, ne pas forcer une sortie. Ne pas rejouer R1/R2.

Si A (sans changement PF2) échoue, investiguer le chemin PF1. Si B
échoue, investiguer la publication PF2. Si A/B sont stables mais C
échoue, investiguer l'interaction. Résultats visuels négatifs ou positifs
sur une exécution n'excluent pas un défaut rare. Aucun changement de Lib,
AP20, ASC ni passage automatique à une nouvelle architecture.

## Retour auteur — 23/12/2026 — FAIL visuel / rétention C

A : une corruption observée, 256 échanges terminés ; B : aucune anomalie
observée, 32 reconstructions terminées ; A/B : détachement, fermeture,
CLEAN. Les cinq échantillons mémoire disponibles sont identiques
(Chip `$001D6C88`, Fast `$08626DD0`). C : arrêt sur image au premier
changement PF2 probable, après huit READBACK positifs depuis le marqueur C.
Le journal se termine par UNCERTAIN et UNSAFE RETIRE : rétention
volontaire sur garde échouée, pas de preuve de crash CPU ni du test exact
ayant échoué. Aucun message de mismatch Copper. La preuve visuelle est
cohérente avec l'alternance PF2, mais ne situe pas précisément la panne.
C n'est pas clôturée et sa mémoire n'est pas déclarée libérée.
CI R3 3/3 PASS ; Gate visuelle FAIL.

- [TXT original](evidence/M21P4BR3_WINUAE_FAIL_2026-12-23.TXT)
  SHA256 `41d8dacb8a77ca16c99d529c6a63dbefdd7895c7b394baae729fcc2042cc54ed`.
- [Capture originale](evidence/M21P4BR3_PHASE_C_HOLD_2026-12-23.webp)
  SHA256 `c7945fd6ea1a4fd33772354cfe49736dfe2d0d8100e04312c6c5a152f81f7799`.

Suite autorisée : [R4](M21_P4B_R4_GUARDED_REFRESH_2026-12-24.md).
