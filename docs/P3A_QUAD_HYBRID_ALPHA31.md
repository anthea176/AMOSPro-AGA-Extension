# P3A — Quad hybride / alpha.31 candidate de test autorisée

20/12/2026 — accord auteur P3A, uniquement main. Base alpha.30 B/C
(68020 cycle-exact noJIT, PAL A1200, 8+128 Mio Fast, selon auteur).
M21 suspendu. Bascule de test autorisée par l’auteur le 20/12/2026, après CI source 3/3 PASS (f2d26ec1). Lib alpha.31 active ; LAST_GOOD alpha.28 inchangée. B/C alpha.31 fonctionnelles PASS ; P1 réalisé (voir [preuves P3B](P3B_QUAD_REUSE_ALPHA32.md)). Gate D non testée.

## Preuves alpha.30

Journaux originaux conservés (CRLF, non retraités) :
- [Runtime](evidence/LQ_A30_RUNTIME.TXT), 2318 octets, SHA256 341b376b89f9e42306a637bc90e1a1bf0feb300ed61b6cb72d2715bfe9230569.
- [Compiler](evidence/LQ_A30_COMPILED.TXT), 2319 octets, SHA256 c2d1754800324bfa5d5b0e36bbd5f37b13026a2071bddddccbd26c3fd4e632ff.
- [P1 Runtime](evidence/HWARF_P1_A30_R.TXT), 1953 octets, SHA256 e53947e1cce7fb3c8c463aea9df245386b2d375de79149baf78b3cd482d350b7.

B/C : 576 mots, 4 swaps, deux Close, RESULT 1 ERR 0 VERDICT PASS.
La Lib attendue est déclarée dans le journal, non identifiée en RAM.
Configuration précisée par l'auteur ; CPU/JIT non détectés par l'ASC.
D physique non testé. Couverture B/C réelle limitée à 4 et 8 plans.

## Candidat

Le [builder](../tools/build_primitives_in_memory.py) reconstruit alpha.29,
alpha.30 et P3A en mémoire, depuis LAST_GOOD alpha.28. VASM MC68020
8b85ef6eb7d257bf29a56ddc63cf2be20a317256, -Fbin -no-opt.
Options P2, BLITTER, HYBRID, MANAGED. 206376 octets (+664) ;
SHA256 038162c55412a418cb6d27a9cd2ca47e7eb392b8546de91ed0b46407fc335ba4.
121 noms, 122 signatures, 268 AP20. Seul groupe 267 et titre changent ;
GetP, routes Line/Quad 264/266, ABI et autres unités inchangés.
Le nouveau source déclare AGA_NATIVE_MIN_CPU: MC68020.

- La validation Safe/BitMap/pen/convexité précède toute écriture.
- Les intersections P2 exactes alimentent soit le CPU générique, soit
  le masque de crossings. BFINS préservé en quatre plans, BFSET/BFCLR en
  1–8 plans. Identité de couverture [haut,bas[ et [ceil(gauche),ceil(droite)[.
- DMA uniquement si la boîte visible tient dans BLTSIZE historique
  (64 mots × 1024 lignes, modulo destination signé positif);
  sinon passage CPU, sans refus supplémentaire ni plafond de résolution.
- Le tampon exclusif est alloué avec Exec AllocMem(MEMF_CHIP |
  MEMF_NO_EXPUNGE), exactement pitch × hauteur (2 à 131072 octets selon
  la boîte visible), après contrôle de la géométrie DMA. Pas d'allocation
  pour une figure manifestement invisible, invalide ou hors format DMA.
  Vérifications de capacité, résidence, alignement, absence d'alias et
  débordements conservées. En cas d'échec, WaitBlit puis CPU.
- OwnBlitter, WaitBlit, effacement borné, WaitBlit, DisownBlitter ;
  CPU marque les crossings ; nouvelle acquisition, WaitBlit, fill
  exclusif descendant, WaitBlit, composition par plan avec attente par
  transfert, DisownBlitter ; FreeMem ensuite, même si la figure n'a
  finalement aucun pixel. Jamais de pointeur Chip persistant ni de banque
  AMOS réservée, aucune adoption de TmpRas ou champ privé OS.
- Aucun changement de Screen Open/Close/End, Swap ou VBL, ni nouvelle
  limite d'écran. Line conserve sa stratégie.

**Choix expérimental important :** allocation/libération par face.
La réutilisation d'une arène au niveau DBState est différée : le DBState
existant contient 48 octets et ses usages C2P, aucune arène propriétaire
libre n'est prouvée. Le bloc source d'allocation
`M19_UNIT142_BLOCK_00A80_MC68020.s` correspond exactement au bloc CORE
AP20 145 de la base, qui n'a que 158 octets disponibles. Ajouter un
tampon persistant imposerait de qualifier l'allocation de DBState,
les chemins de repli, les fermetures et End ; ne pas supposer que +44
est libre. P3A privilégie la sûreté et permet de mesurer le coût réel du
DMA avant cette extension de cycle de vie. Le coût AllocMem/FreeMem à
chaque face peut annuler le gain CPU, aucune accélération revendiquée.

Sources : [AllocMem](https://d0.se/autodocs/exec.library/AllocMem),
[FreeMem](https://d0.se/autodocs/exec.library/FreeMem),
[OwnBlitter](https://d0.se/autodocs/graphics.library/OwnBlitter),
[WaitBlit](https://d0.se/autodocs/graphics.library/WaitBlit),
[DisownBlitter](https://d0.se/autodocs/graphics.library/DisownBlitter),
[NDK exec/memory.h](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node062D.html),
HRM 3e éd., chapitre 6, Area Fill et Blitter Key Points.
Les modèles vérifient l'ABI et les effets mémoire des registres, pas
la ROM réelle, la contention Chip ni le temps de DMA.

## Gate A ciblée

`python tools/build_primitives_in_memory.py --vasm /chemin/vasmm68k_mot --p3a`
construit deux fois, vérifie les SHA et les routes AP20 ; aucune écriture de Lib.
`tools/test_primitive_p3a_cpu.py` : 1056 cas dont 304 DMA, 608 fallback,
138 cas de clipping/pen/largeur supplémentaires, oracle de demi-plans,
deux placements, 1..8 plans, surfaces larges et hautes.
`tools/test_primitive_p3a_bridge_cpu.py` : 320 appels AP20 réels sous
Unicorn (placements Runtime/direct simulés), Safe, deux pages, exactitude
des allocations/libérations, injection échec AllocMem et résidence, canaris,
respect des fences, Line inchangée. CI ciblée aga-primitives-gate-a
et politique native CPU PASS sur f2d26ec1 ; CI post-bascule à relever.

## Banc après autorisation de bascule

La paire de test est active : [LQ_ALPHA31.asc](../tests/current/LQ_ALPHA31.asc)
et [Lib alpha.31](../dist/AMOSPro_AGA.Lib). Re-Merge ASCII dans un programme
vierge, Runtime puis nouvelle compilation AMOS Compiler, 68020 cycle-exact
noJIT. Attendus identiques alpha.30, journaux SYS:LQ_A31_RUNTIME.TXT et
SYS:LQ_A31_COMPILED.TXT. Aucun résultat B/C/D anticipé.

[Banc P1 alpha.31](../tests/proto/hwarf_cracktro/HWARF_P1_A31.asc) :
mêmes 6 phases, mêmes données, compteurs, 360 swaps par phase,
828 faces par phase cube, seules chaînes de version et fichier changent ;
aucun clic requis. Lancer en Runtime, A1200 PAL AGA 68020 14 MHz
cycle-exact noJIT, même mémoire 8+128 Mio Fast et même profil audio/vidéo
que la référence. Sauvegarder SYS:HWARF_P1_A31_R.TXT. Comparer ticks,
DRAW et GAP avec alpha.30 et non une mesure JIT.

| Mode | Ticks A30 | FPS A30 |
|---|---:|---:|
| 0 Clear seul | 363 | 49,58 |
| 1 Direct | 721 | 24,96 |
| 2 Projection anticipée | 616 | 29,22 |
| 3 Reprises Fill | 782 | 23,01 |
| 4 Reprises Swap | 721 | 24,96 |
| 5 Combiné | 606 | 29,70 |

Objectif HWARF : 50 images/s et 25 poses/s à terme ; aucune extrapolation
du modèle CPU au temps DMA réel. P3A n'est pas une promotion LAST_GOOD.
