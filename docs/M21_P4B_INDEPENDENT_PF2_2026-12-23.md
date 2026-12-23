# M21-P4b — publication indépendante PF2, deux pages immuables

Accord auteur « ok go pour P4b », main uniquement, base
`e0f5e308e3bbf333cbaf80c634b6483f9a17de8b`. [P4a R2 validé](M21_P4A_R2_COPPER_2026-12-23.md).
Lib alpha.35 et LAST_GOOD inchangées ; aucune API, AP20, ASC ou ABK modifiée.
Cible MC68020, AmigaOS V39+, sonde privée HUNK, AGA PAL 4+4.
La source de la Lib reste [builder alpha.35](../tools/build_quad_compiler_alpha35.py),
SHA256 `b509a8e53f55f59dd9b7260f961d7efc4fc4faeecf36f80fcf9f07925b1f0208` ;
aucun nouveau binaire Lib produit.

## Contrat et limite

[ChangeVPBitMap](https://d0.se/autodocs/graphics.library/ChangeVPBitMap)
modifie RasInfo primaire et décrit la synchronisation de ce bitmap ;
une notification Safe PF1 n'est pas une autorisation d'écrire l'ancien PF2.
[ScrollVPort](https://www.theflatnet.de/pub/cbm/amiga/AmigaDevDocs/graphics.html)
recalcule listes matérielles/intermédiaires depuis les RasInfo, également
en cas de modification du bitmap. Ce n'est pas un accusé Safe PF2.

Le discriminant P4b est donc volontairement **publication de deux pages
PF2 indépendantes, sans réécriture après Attach**. PF1 reste un vrai
double buffer Safe/Disp (P4a R2). L'autre page PF2 est allouée avec
AllocBitMap CLEAR|DISPLAYABLE, dimensions/depth depuis le contexte P1b,
stride et Rows identiques au PF2 initial ; descriptor P2a/P2b, disjonction
des quatre allocations (PF1 original/alt, PF2 original/alt), contrôles Chip
aux extrémités de tous les plans avant dessin. Préparation détachée de la
seconde mire (bandeau plein et rectangle orange avec trou transparent).
Coût additionnel nominal : 44 × 224 × 4 = 39 424 octets Chip de pixels,
plus structures et éventuelles surallocations OS. Le 320×200 et 4+4
de cette mire ne sont pas un nouveau plafond API.

Pendant l'animation PF1, aux frames 8,16,24, échange PF2 **seul** :
vérification chaîne/ports/Copper, WaitBlit, WaitBOVP, revérification
Copper, publication du seul RasInfo2.Bitmap via Forbid/Permit,
ScrollVPort, deux WaitTOF de stabilisation visuelle, contrôle de 8
pointeurs + 2 modulos. Le propriétaire initial (contexte +8) reste
inchangé. Les surfaces PF2 restent en lecture seule jusqu'au Close.
La restauration finale PF2 seule est le quatrième échange ; restauration
PF1, FreeScreenBuffer, DETACH et CLOSE comme P4a R2, puis WaitBlit et
FreeBitMap de l'alternate PF2 après fermeture confirmée. Tout état
incertain retient pages/ports/HUNK sans nouvelle écriture ni free.
Ni écriture Copper directe, ni prise de contrôle matériel.

Les deux WaitTOF et le témoin LOF ne prouvent pas que l'ancienne PF2 soit
réutilisable pour une écriture. **Pas encore de DB PF2 dynamique avec
recyclage**, ni de transaction de deux pages simultanées ; ne pas
extrapoler aux 50 FPS. La scène HWARF bénéficie déjà du PF2 fixe et ne
requiert pas forcément un DB PF2 complet. Le prochain lot doit choisir
sur mesures le besoin réel (scroll, logo fixe, dessin PF2 dynamique).

## Gate A ciblée

[Wrapper](../src/native/m21/M21_P4B_QUALIFY_MC68020.s),
[helper](../src/native/m21/M21_P4B_PF2_MC68020.s) ;
[test HUNK relogé MC68020](../tools/test_m21_p4b_hunk.py).
M21P4B, 15668 octets SHA256
`7f7ec0a00412258050f3dafa99bea7fdb2f6abc9145226764f133789e4ed36f1`.
Deux builds VASM identiques. P4a R1 et R2 reconstruits bit-identiques.
64 swaps PF1 (128 accusés), 8 échanges PF2 indépendants, 16 WaitTOF,
oracles des deux images, 5 refus propres et 6 rétentions incl. Copper
PF2 incorrect après publication. Modèle OS, non preuve DMA physique.
CI : [workflow M21](../.github/workflows/m21-p1a-native-gate-a.yml).

## Essai WinUAE unique

Artefact CI `m21-p4b-independent-pf2-qualification`, fichier M21P4B.
A1200 PAL 68020 cycle-exact sans JIT, snapshot jetable.

```
Protect M21P4B +e
M21P4B >RAM:M21P4B.TXT
```

Barre PF1 bleue mobile, alternance de deux mires PF2 orange, trous
transparents, aucun artefact. Deux fois
`P4B 32 PF1 SWAPS SAFE+DISP; 4 PF2 SWITCHES; ORIGINALS RESTORED`
puis CLEAN ; vérifier mémoire Chip/Fast stable.
UNSAFE RETIRE : reset du snapshot, ne pas forcer une sortie.
Pas de rejeu P4a. Visuel réel, timing, endurance et B/C/D à qualifier.

## Retour auteur — 23/12/2026 : FAIL visuel

[Journal original](evidence/M21P4B_R1_WINUAE_VISUAL_FAIL_2026-12-23.TXT),
5109 octets, SHA256 `7bd9b89c4dda96d043fc7b79bc7b21365ffd54d523d981e6dafa89e345c7ddad`.
Deux cycles complets, 64 swaps Safe/Disp, 8 changements PF2, deux CLEAN,
quatre relevés identiques Chip $001D6EC8 / Fast $08632560.
Aucun MISMATCH/UNSAFE. **Le journal ne démontre pas la stabilité graphique.**

Retour auteur : « corruption gfx a environ 10 sec de la video ».
[Image extraite à 10,700 s](evidence/M21P4B_R1_FRAME_10s700_2026-12-23.png)
(frame 642, vidéo 60 fps, PNG SHA256
`1a8aa6433a292813ff18a3affc0c9b01b11d550133037354853e50fcecf74275`).
Image normale à 10,683 et 10,717 s ; bandes parasites à 10,700 s,
alors que la mire PF2 alternative est stable depuis ~10,4 s.
Source vidéo auteur « 2026-12-23 16-22-33.mp4 », durée 15,75 s,
SHA256 `d613dd02b0bb996c96cebab62756f4776903cfbf9cf3b10621702de2d42e2296`,
original conservé dans la bibliothèque auteur (non dupliqué dans Git).
Le moment exact des appels OS n'est pas tracé ; l'anomalie est compatible
avec une incohérence transitoire Copper pendant les swaps PF1, non une
preuve de la cause ROM.

R1 reste FAIL historique. Sur accord auteur, [P4b R2](M21_P4B_R2_REBUILD_2026-12-23.md)
remplace uniquement la publication PF2 par une reconstruction Intuition
complète et prolonge le banc. Ne pas retester R1.
