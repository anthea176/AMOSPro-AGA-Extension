# M21-P4b R4 — témoin post-CSB et diagnostic de rétention

Accord auteur : « ok go ». Main uniquement, parent distant
`232f9ac09fd0763951e1e8fccafef38ff297dc60`.
[R3 FAIL A/C, B visuel OK sur un passage](M21_P4B_R3_DIFFERENTIAL_2026-12-23.md#retour-auteur--23122026--fail-visuel--rétention-c).
Aucune modification de la Lib alpha.35, LAST_GOOD, ASC, AP20 ou du contrat
AMOS. HUNK autonome MC68020, AmigaOS V39+, AGA PAL 4+4.

## Modification ciblée

R3 appelle ScrollVPort après chaque ChangeScreenBuffer accepté, même
lorsque les huit pointeurs et deux modulos sont déjà corrects.
R4 conserve WaitBOVP, scellement + WaitBlit, OS propriétaire et Safe/Disp.
Après CSB accepté, observer la chaîne RasInfo et le premier groupe LOF
complet sous Forbid/Permit ; si cohérent, ne pas appeler ScrollVPort.
Si le groupe est complet mais les pointeurs ou modulos divergent, conserver
le recalcul R2. Si chaîne incohérente ou groupe non observable, rétention
sans recalcul. Aucun accès en écriture au Copper. Ensuite, comme R3,
attendre Safe/Disp exacts, vérifier chaîne, palette, LOF, ports vides
avant toute autorisation de dessin. PF2 : publication complète MakeScreen
puis RethinkDisplay, deux WaitTOF, mêmes gardes ; journaliser le retour
de chaque appel séparément. Pages PF2 immuables après Attach.

Références : autodocs NDK V39 ChangeScreenBuffer, ChangeVPBitMap,
ScrollVPort, WaitBOVP, MakeScreen, RethinkDisplay. La liste fusionnée LOF
est un témoin logiciel, pas une preuve de l'état des registres DMA ou
du PC Copper. Forbid ne suspend pas les interruptions ni le DMA. Le
sondage ajoute un délai et ne prouve pas l'absence de corruption
transitoire. La cause matérielle/ROM du défaut R3 n'est pas établie.
Le changement est expérimental, pas un correctif déclaré validé.

## Journal R4

Chaque phase : `P4BR4 CSB MATCH=... REFRESH=...` (inclut 2 swaps de
préparation). A/C somme 258, B somme 2 en cas de succès. Le partage réel
entre MATCH et REFRESH dépend de l'OS. En cas de rétention : WHERE, GUARD,
OSRC, PHASE, ITER (compteur interne), PF1 EXPECTED/ACTUAL, COPPER_STAGE.
WHERE en hexadécimal :
- 10 début swap, 11 témoin post-CSB, 12 recalcul, 13 accusés,
  14 chaîne/palette, 15 LOF, 16 ports, 17 refus.
- 20 chaîne pré-PF2, 21 ports, 22 LOF pré-PF2, 23 LOF après WaitBOVP,
  24 MakeScreen, 25 RethinkDisplay, 26 chaîne/palette post-publication,
  27 LOF, 28 ports.
- GUARD 1 RasInfo racine, 2 modes, 3 second RasInfo, 4 bitmap PF2,
  5 fin de chaîne, 6 offsets PF2, 7 bitmap PF1, 8 palette.
  GUARD 0 : aucune garde de chaîne active ; les champs PF1 sont
  significatifs lorsque GUARD=7. COPPER_STAGE = dernière lecture :
  1 vue, 2 liste, 3 groupe incomplet, 4 pointeurs, 5 modulos.
  OSRC = dernier retour MakeScreen/RethinkDisplay.

## Gate A locale PASS

[Wrapper](../src/native/m21/M21_P4B_R4_QUALIFY_MC68020.s),
[diagnostic](../src/native/m21/M21_P4B_R4_DIAG_MC68020.s),
[test CPU](../tools/test_m21_p4b_r4_hunk.py).
M21P4BR4 17052 octets, SHA256
`7ea24bad14cb8fd46d16e47707d413b350b02e6e600ce6b51bcd10fef748099d`.
Double assemblage VASM bit-identique, P4a R1/R2 et P4b R1/R2/R3 historiques bit-identiques. CPU PASS : 518 swaps, 259 MATCH, 259 REFRESH, 64 reconstructions PF2, 3 rétentions sûres sur défaut injecté. Politique CPU, chemins de livraison et roadmap PASS.
Le modèle injecte un CSB correct sur deux et un écart de pointeur sur
l'autre ; cas séparés de liste inobservable, échec MakeScreen B et
discordance PF1 après RethinkDisplay C. Il ne reproduit pas WinUAE,
le bus AGA réel ni le timing des interruptions.

## Test unique

Artefact CI `m21-p4b-r4-guarded-refresh-qualification`, fichier M21P4BR4.
A1200 PAL 68020 cycle-exact noJIT, snapshot jetable. Depuis un répertoire
HDD inscriptible (pas RAM: afin de garder le journal après reset) :

```
Protect M21P4BR4 +e
M21P4BR4 >M21P4BR4.TXT
```

A : PF1 mobile/PF2 fixe ; B : PF1 fixe/PF2 alterné ; C : les deux.
256 observations par phase, mêmes mires R3. Noter toute corruption,
même unique, par phase ; envoyer le TXT. Si UNSAFE RETIRE, laisser les
pages et ports retenus et reset WinUAE depuis snapshot. Pas d'installation
de Lib, pas de benchmark FPS, pas de Gates AMOS B/C/D. R4 WinUAE non testé.

## Retour auteur — 26/12/2026 — rétention C confirmée

[Journal original](evidence/M21P4BR4_WINUAE_FAIL_2026-12-26.TXT),
12993 octets SHA256 `11d6e6004f367a38cae8af47c509b8374790d160162be0171c48f871c1e0732c`.
A et B terminées (256 observations chacune, 2 CLEAN) ; cinq échantillons
mémoire identiques, Chip `$001BE780`, Fast `$083F5408`.
C arrêtée lors du premier changement PF2 :

```
P4BR4 FAIL PHASE=$00000003 ITER=$00000009 WHERE=$00000026 GUARD=$00000007 OSRC=$00000000
P4BR4 PF1 EXPECTED=$403FC69C ACTUAL=$403F9C48 COPPER_STAGE=$00000005
P4BR4 CSB MATCH=$00000000 REFRESH=$00000009
```

WHERE 26 = contrôle de chaîne après MakeScreen/RethinkDisplay + deux
WaitTOF, GUARD 7 = bitmap PF1 inattendu. L'OS a renvoyé 0 ; COPPER_STAGE
5 est le dernier témoin antérieur et ne prouve pas l'état après le
rebuild. Rétention volontaire, sans libération C. Sur cette exécution,
269 swaps acceptés, tous avec REFRESH (258 + 2 + 9), aucun MATCH.
Vidéo auteur 99,45 s, SHA256
`3fb9e512468db2eba3a2094fb11f35cae6d9b18ca0f77735e526ad9f39a35e28` :
arrêt sur première mire alternée en C. [Image extraite à 56 s](evidence/M21P4BR4_PHASE_C_HOLD_2026-12-26.png) (réduite à 800 px). La vidéo reste en bibliothèque
auteur (pas de republication intégrale). Pas de certification visuelle
exhaustive A/B ni de mesure FPS. CI R4 3/3 PASS. L'OS a une chaîne PF1
incohérente après la séquence ; l'appel exact qui la modifie reste
indéterminé. R5 autorisée : [rebuild sur PF1 originale](M21_P4B_R5_ORIGINAL_PF1_2026-12-26.md).
