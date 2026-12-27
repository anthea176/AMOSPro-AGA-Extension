# M21-P4b R5 — reconstruction PF2 sur page PF1 originale

Accord auteur « ok go pour P4b R5 sur main uniquement ».
Parent distant `3e2eff15f3cd7136d37cd499d689913e9f4fcaf7`
(archives ajoutées par l'auteur après R4, préservées).
[R4 retour auteur](M21_P4B_R4_GUARDED_REFRESH_2026-12-24.md#retour-auteur--26122026--rétention-c-confirmée) :
C à ITER=9 WHERE=26 GUARD=7, PF1 attendu alternate, réel différent.
A/B terminées ; 269 recalculs sur 269 swaps. Aucune modification
alpha.35/LAST_GOOD, ASC, AP20, API, toolchain. HUNK MC68020 V39+ AGA PAL 4+4.

## Correctif expérimental

Seul changement de cadence : B/C reconstruisent PF2 sur les compteurs
internes 8,16,...,256 (au lieu de 9,17,...,257). Deux swaps
de préparation, puis 256 observations ; PF1 originale de nouveau front
après tout nombre pair de swaps acceptés. En B PF1 reste fixe ; en C
la publication PF2 a lieu avant le dessin/échange suivant ; aucune
nouvelle opération de swap ni écriture PF2. 32 reconstructions par B/C.
Garde supplémentaire WHERE=29 : refuser toute reconstruction si
m21p4_front != 0, puis garde existante vérifiant le vrai RasInfo.
Pas de correction forcée des pointeurs OS et pas de mise à jour
optimiste des index. R4 probe conditionnel de ScrollVPort, Safe/Disp,
WaitBlit, WaitBOVP, MakeScreen/RethinkDisplay et deux WaitTOF conservés.
Rétention intégrale si une garde échoue ; pas de grant ni de Free.
Hypothèse ciblée : si l'OS réinstalle la page originale en reconstruisant
les listes, elle est déjà attendue. Le journal R4 prouve un écart
post-rebuild mais pas le mécanisme interne de l'OS. R5 ne traite pas
indépendamment un artefact transitoire PF1 en A ; le modèle ne valide
pas le Copper réel, les interruptions, la fluidité ou le matériel.

## Gate A locale PASS

[Wrapper](../src/native/m21/M21_P4B_R5_QUALIFY_MC68020.s),
[test](../tools/test_m21_p4b_r5_hunk.py).
Double VASM identique, historiques P4a R1/R2 et P4b R1/R2/R3/R4
bit-identiques. M21P4BR5 17076 octets SHA256
`5ddd4362b20c7bb3c7b90be2bac8eb446148bdaaa594e81f8ee98ec451b174f8`.
Modèle : chaque CSB exige recalcul comme sur R4 WinUAE ; chaque
reconstruction PF2 simule la réinstallation de PF1 originale. Contrôles :
518 échanges (6 préparation), 1036 Safe/Disp, 64 reconstructions
sur original et ports vides, B sans écritures PF1 après préparation ;
deux défauts injectés (MakeScreen B, bitmap PF1 inattendu C).
CPU PASS : 518 recalculs, 64 reconstructions et 2 rétentions sûres ;
politique CPU, chemins de livraison et roadmap PASS.
Pas de changement des mires, durée d'observation ou dimensions.

## Test unique

Artefact CI `m21-p4b-r5-original-pf1-qualification`, fichier M21P4BR5.
A1200 PAL 68020 cycle-exact noJIT, snapshot jetable. HDD inscriptible :

```
Protect M21P4BR5 +e
M21P4BR5 >M21P4BR5.TXT
```

A PF1 mobile/PF2 fixe ; B PF1 fixe/PF2 alterné ; C les deux. Vérifier
visuellement les trois phases, mêmes mires, 256 observations chacune.
Attendus trois `P4BR5 PHASE COMPLETE: 256 ITERATIONS; ORIGINALS RESTORED`
et trois CLEAN. En cas UNSAFE RETIRE, reset du snapshot, ne pas forcer
la sortie. Transmettre le TXT, signaler toute corruption ou blocage.
R5 WinUAE non testé ; pas de Gates AMOS B/C/D, aucun remplacement de Lib.

## Retour auteur — 26/12/2026 : PASS WinUAE

« pas de corruption ». [Journal original](evidence/M21P4BR5_WINUAE_PASS_2026-12-26.TXT)
SHA256 `2737f66bc2e75d37ab39fcc59267de9bb155055f5386004c9a02f3ca69a4352f`.
Trois phases de 256 observations terminées, trois restaurations et CLEAN,
518 swaps avec REFRESH, 64 reconstructions PF2 ; les six relevés sont
identiques (Chip $001D6320, Fast $0862C850). Vidéo originale auteur
85,117 s, conservée dans la Library, SHA256
`c4c9bba53a9458bb9329e6a62eeb774877a17218d233e80fcd9a79bb019a7844`.
Le test CLI n'est pas un test de l'API AMOS.
Décision auteur : intégration alpha.36 sur main, P5 omis, Lib active
intouchable avant validation.
