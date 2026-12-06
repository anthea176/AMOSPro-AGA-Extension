# M19 S3a.3 — P7 : annulation d'une UCL B détachée avant publication

**06/12/2026 — SOURCE ONLY : aucune modification AP20, Lib, ASC, ABK, LAST_GOOD.** Suite de [P6 root v15](M19_S3A3_FIRST_LOW_P6_ROOT_V15_2026-12-06.md) et [P5 owner/UCL B](M19_S3A3_FIRST_LOW_P5_UCL_OWNER_2026-12-06.md), base Git `197f6d1d54d3130aae5e32c2ca896cdf06d1136a`.

## Pourquoi FreeCopList et pas FreeVPortCopLists

- [Autodoc Commodore `graphics.library/FreeCopList`](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_2._guide/node05A6.html) : LVO **-546**, **A0 = `struct CopList*`**, libère le CopList et les données de son programme intermédiaire. Ce n'est pas une fonction recevant `UCopList*`. [Table FD](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_2._guide/node0550.html).
- [Documentation officielle AmigaOS — User Copper Lists](https://wiki.amigaos.net/wiki/Classic_Graphics_Primitives#User_Copper_Lists) : une `UCopList` est une allocation utilisateur distincte ; `CINIT` crée un `CopList` et ses `CopIns`. Lorsqu'un `ViewPort` appartient à Intuition, son cycle de vie normal relève d'Intuition ; ne jamais détruire toutes ses Copper lists par `FreeVPortCopLists` (LVO -540) ni un `CprList` hardware (LVO -564) depuis ce prototype.
- Ici, la **seule** liste B libérable est un CopList privé de `UCopperListInit`, dans le reçu P5 en état `STAGED` (2) et contexte P2 encore `STAGED` (1). À cet instant, B **n'a jamais été passée à P2_OS / MakeScreen / RethinkDisplay** ; `ViewPort.UCopIns` doit encore référencer l'ancienne UCL A, et un contrôle sous Forbid reconfirme cette identité. Les streams Chip A/B restent propriétés des autres chemins et ne sont **jamais** libérés ici. Aucune identité CPU n'établit seule l'absence de DMA : l'absence de publication est un **contrat d'appel exclusive ownership et de sérialisation**, pas une preuve runtime matérielle.

## Livraison source

- [Routine MC68020 P7](../src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s) — wrapper source autour du [P5 inchangé](../src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s), blob P5 `17586aad81bbb61469372b53ff2b52c1556165e9` ; entrées **+0 P7_CANCEL, +4 P5_PREPARE, +8 P5_REQUEST, +12 P5_RETIRE**. Aucun nouveau token ni branch dans AP20.
- [Banc CPU avec échecs OS](../tools/test_m19_s3a3_first_low_ucl_cancel_cpu.py), repris de la vraie machine P5. Deux relocations, deux fronts, cas : absence de propriétaire, annulation simple/répétée, refus avant `CINIT`, `CINIT` partiel, UCL corrompue, alias de CopList, changement de root/VP/View, demande Intuition déjà émise ou ambiguë et course Forbid. Contrôle du pointeur passé à FreeCopList, de l'ordre FreeCopList→FreeVec(UCL)→FreeVec(owner), de la remise à zéro du seul root+2076, de l'ABI, de la non-mutation de la LOF / UCL A / Chip et de l'absence de double free.
- [CI P4/P5/P6/P7](../.github/workflows/m19-s3a3-first-low-os-bridge.yml) : source P5 et P4 authentifiée par SHA, VASM MC68020 épinglé, deux assemblages identiques, pas de changement de toolchain.

## Règles d'échec

| État | P7_CANCEL | Mémoire |
| --- | --- | --- |
| Aucun P5 propriétaire, root rejeté | **0** | Aucun effet |
| P5 **STAGED** et P2 **STAGED**, UCL B complètement privée, ctx identique | **1** | FreeCopList de B, puis FreeVec(UCL B) et FreeVec(owner); root pointer zéro |
| P5 **SENT** (OS demandé), **HELD** ou incertain | **-211** | Tout conservé |
| P5 STAGED mais contexte/liste/VP changés, Forbid conflictuel | **-211** | Propriétaire marqué HELD, tout conservé |
| Deuxième annulation après succès | **0** | Pas de double free |

**Attention :** `-211` laisse les allocations retenues ; ce n'est pas un cycle d'exploitation final sans fuite. Après `MakeScreen` et `RethinkDisplay`, aucun droit au FreeCopList/FreeMem n'est obtenu ici, même si le sprite n'est plus visible. La libération des anciennes UCL, streams et éventuels `CprList` fusionnés requiert un protocole OS/DMACON indépendant.

## Qualification

La CI mock CPU ne teste pas `graphics.library` V40 réelle et ne prouve ni le DMA, ni la fermeture Intuition en situation réelle. **CI exacte [47642790189 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47642790189/job/146060762996)** sur commit source `d9e0cf72109ab9c5a9897d9ab6d4bebdda2e9e60`. Assemblage VASM MC68020 **double, octets identiques**, image prototype 2782 octets SHA256 `81f8d8e3214481f3a804cb6f448b629dd1979c426aa30abc094a315ba949b908`. **108/108 cas CPU** (27 cas × deux adresses × deux fronts) : annulation et non-double-free, échecs avant et après CINIT, refus de mémoire aliasée, P5_SENT/P5_HELD, changement VP/View/Bank/Context, course Forbid, intégrité des anciens flux et LOF. P4 **64/64**, P5 **60/60**, P6 **32/32** toujours PASS. [CI CPU/politique 47642790128 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47642790128) ; [documentation/API 47642734310 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47642734310). Ancien workflow P12 DB2 [47642790138 FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47642790138), sans modification du prototype P12 ni des fichiers tests/proto ; une garde historique de diff étendue à des sondes P3 antérieures a déjà été identifiée dans [P5](M19_S3A3_FIRST_LOW_P5_UCL_OWNER_2026-12-06.md) et doit être qualifiée séparément. P7 n'est pas publié. Les preuves P3a/P3b/P3c WinUAE JIT ON (visuel) sont déjà acquises, sans demander de reprise. Alpha.17 **Gate B FAIL -206**, C/D non exécutées. Le refus raster original demeure.

## Suite

P8 : enquête et qualification de l'adoption effective de la seconde UCL **sans** confondre le code retour Intuition avec un frame adopté ; puis retrait sous contrat matériel OS/DMACON avant toute intégration publique. Pas d'alpha.18 ni de promotion de LAST_GOOD sans autorisation et Gates distinctes.
