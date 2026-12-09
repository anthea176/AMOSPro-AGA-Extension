# G5 / 0.15 — audit des cinq API Bob encore non raccordées (128 objets)

**[ÉTAT G5/0.15 AU 09/12/2026 — 19 routes +1 Bank /5 restantes](G5_015_BOBS_128_SINGLE_CANDIDATE.md)** : [CI native 48409423234 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48409423234) : **636 CPU Priority privé (128 actifs, Y signé, égalités), 32 CPU Blit, 98 CPU Get/Make/No Mask pré-Open, 653 HUNK/AP20 PASS, 38 dispatchs**. Candidate RAM **281060 octets /340 AP20**, racine native339, SHA256 `7ed382ddf9c7b14335a4df0d03b023b1afb8826755514ca21e47aaea467799a2`, 119 signatures AMOS préservées. **Priority reste PENDING** : le tri privé n'est pas consommé par P5i ; Limit, Col, Flip, Planes également en attente. Plafond 128, unique P5d/B8. NON INSTALLABLE : véritable Open/End, relocation Runtime/Compiler, Gate A intégrale/B/C/D/DMA non qualifiés. Lib alpha.14/LAST_GOOD/ASC/ABK inchangés.


État source au **09/12/2026**, branche **`main`**, après le commit [`e3cb35bf`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/e3cb35bf51b13c7003e30378fea27d36dcf4be59). Cet audit est **une analyse et un protocole**, **pas** une validation des cinq API ni une autorisation d'installer un binaire.

## Référence réellement qualifiée

- [CI G5 48406244718 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48406244718) : **19 routes préparées +1 sélecteur Bank source-compatible / 5 encore pending** sur 25 ; **653 contrôles AP20/HUNK**, 38 dispatchs ; 32 CPU Blit, 98 CPU AGBO/masques pré-Open, 114 CPU getters, 64 Bank Free, 50 Del/Ins, 76 AGBO source, 63 P5k ; **119 signatures AMOS identiques**.
- **Un seul** [builder RAM](../tools/build_m19_g5_015_bob_single_candidate_ram.py) et [registre de fermeture](../tools/m19_g5_015_bob_public_closure.py), 128 objets persistants **ID 1..128, jamais 256**, P5d 128×24=3072 octets, propriétaire unique P5d/P0f/P5k/B8, deux pages physiques.
- RAM **280648 octets, 340 sections AP20**, racine native339, SHA256 `98b389b99badc986fed0accf912a60e51a73ed807bdbc1d40aea0e58a395e87c`. Les anciens groupes source 145 (Open) et 249 (B7) sont conservés.
- Les masques **avant Open** utilisent un témoin P5ah **Rjsr non exécuté**. Sa relocation est **injectée par le banc**, pas réalisée sous AMOS réel. `Aga Bob Blit` utilise le même garde B8/P5d et le même peintre B7 Safe, sans Swap implicite ; seulement **32 scénarios CPU ciblés**, pas une preuve de DMA réel.
- **Gates non acquises sur cette image** : Gate A intégrale, B vraie Runtime/Interpreter, C vrai AMOS Compiler, D Amiga physique, Safe/Disp/DMA matériel. **Aucune modification de `dist/AMOSPro_AGA.Lib`, LAST_GOOD, ASC Sprite annulé, ABK, archives.**

## Écart exact par commande

| API existante | Contrat à préserver | Source historique contrôlée | Blocage sur le moteur P5d/B8 actuel |
|---|---|---|---|
| `Aga Bob Priority(Mode)` | 0 = ID croissant ; 1 = Y puis ID croissants ; 2 = ID décroissant ; 3 = Y puis ID décroissants. Mode initial 0 après Open. | [P1c](../tools/m19_p1c_bob_priority_emit.py), `PriorityTraversal`, utilise `MAX_BOBS=64` provenant de [P0j](../tools/m19_p0j_explicit_safe_draw_emit.py). | Le [P5i](../tools/m19_g5_frame_paint_128_emit.py) parcourt 128 en ordre ID ; il **ne lit pas** l'ancien contexte de tri P1c. Un setter seul serait un faux raccordement. |
| `Aga Limit Bob(N,X,Y,W,H)` | N=0 global / 1..128 local ; rectangle pixels `[X,X+W)×[Y,Y+H)`, limites globales et individuelles combinées ; zéros effacent. | [P1d](../tools/m19_p1d_limit_bob_emit.py) : `SLOTS=65`, 16 octets/slot, clipping dans l'ancien peintre P1d. | Table 0..64 et consommateurs Blitter historiques, pas de configuration de clipping par ID 65..128 sur le vrai P5i/B7/B8 ; éviter de créer une table concurrente des objets. |
| `Aga Bob Col(A,B,Mode)` | N distincts actifs 1..128 ; 0 collision rectangles visibles clippés, 1 collision masques opaques par pixel ; retour 1/0/-1. | [P2a public](../tools/m19_p2a_public_bob_col_emit.py), [P2a pairs](../tools/m19_p2a_pair_checked_read_emit.py) refuse explicitement les ID `>64`. | Doit lire les objets **P5d/P0f**, les banques AGBO vivantes et la géométrie *effectivement* utilisée par les nouvelles limites et orientations. Réutiliser la vieille paire 64 serait incorrect. |
| `Aga Bob Flip(N,Mode)` | Mode 0 normal, 1 horizontal, 2 vertical, 3 combiné ; hotspot et dessin/collision identiques ; variantes Chip invalidées à bon escient. | [P2b](../tools/m19_p2b_bob_flip_emit.py) : `SLOT_BYTES=64`, cache de **64 objets** et purge de 64 slots. | Les variantes/orientations ne sont pas consommées par le nouveau peintre P5i. Nécessite gestion 128, provenance AGBO, masque indépendant et retraite Chip **après** synchronisation Blitter. |
| `Aga Bob Planes(N,Mask)` | 0..255, défaut 255, 0 ne modifie aucun plan, bits0..7 ; profondeur écran réelle 1..8. | [P2c](../tools/m19_p2c_bob_planes_emit.py) : garde de dessin `cmp 64` ; masque RastPort privé, offset `RP_MASK=24`. | La sélection des plans n'est pas injectée dans le **B7 Safe Blitter effectivement exécuté** par P5i ; changer la valeur de garde ne suffirait pas. |

La présence des **dix fichiers historiques** signalés par [l'audit 64](../tools/m19_g5_b7_128_dependency_audit.py) est une sentinelle de dette, **pas** une preuve de dix routes publiques encore actives. Les cinq API ci-dessus sont en attente selon le **registre exhaustif** ; aucune n'est déclarée compatible ou préparée.

## Ordre de réalisation retenu pour la même candidate RAM

1. **Priority 128** : ajouter le mode d'écran (0..3, retour/refus non mutateur, reset Open/Close) et modifier **le parcours réellement consommé** par P5i/P5ld : tri stable signed-Y puis ID, y compris ID 65/128. Tester les deux pages B8, les 4 modes, égalités de Y et aucune peinture avant préflight total. Ne pas dupliquer P5d ni fournir seulement une API qui retourne 1.
2. **Limit 128** : contexte global +128 rectangles, réinitialisation Open/Close ; intersection signée sans débordement avec la géométrie effective de chaque image et de chaque page, y compris X impair et masque. Pas de plafond 320×256×8.
3. **Flip et Planes** : même identité P5d/P0f, mêmes effets entre `Draw`, `Update` et collision ; cache Chip de variants cohérent avec Bank Free/édition AGBO/Close et WaitBlit ; appliquer les plans **au vrai peintre B7** et non à un ancien RastPort non exécuté.
4. **Col 128** : collision read-only après stabilisation du rectangle effectivement clippé et de l'orientation, avec mode pixel masqué, cas 65/128, bank stale, aucun Swap ni DMA non demandé.
5. **Fermeture de toutes les routes** : registre 25/25 cohérent, unique propriétaire, vraie relocation P5ah de l'AMOS n°13, Open/End/Close/rollback/SafePort et Gate A intégrale sur SHA **exact**. Une seule campagne transversale Runtime B + vrai Compiler C ensuite ; Gate D physique séparée.

## Invariants bloquants

Une CI CPU **SUCCESS** ne vaut pas ouverture/fermeture réelles ni Compiler. La candidate demeure **NON INSTALLABLE** jusqu'à validation transversale, même lorsque le registre atteindra 25/25. Toute amélioration doit rester sur **`main`**, alimenter **l'unique builder G5** et ses tests, conserver la borne de 128, et ne jamais promouvoir ni écraser la Lib alpha.14, LAST_GOOD ou les ressources Sprite sans autorisation expresse.
