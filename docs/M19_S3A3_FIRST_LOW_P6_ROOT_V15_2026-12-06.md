# M19 S3a.3 — P6 : root v15 et protections de fermeture

**06/12/2026 — SOURCE ONLY : préparation du schéma v15 et qualification CPU, pas de Lib installable.** Suite de [P5](M19_S3A3_FIRST_LOW_P5_UCL_OWNER_2026-12-06.md) après autorisation de poursuivre. Base main `a794530302d402e2e2b5d72091005a8d11e9fc39`. P4/P5 demande une fusion via Intuition sans établir le DMA ni le droit au FreeMem.

## Migration exacte à qualifier

Les transformations prennent les emitters source I3c.2a de `tools/m19_s3a3_slot0_source.py` (blob `a040f319a9f9dec0fb6b4366515f1c312eb427de`) et leurs entrées v13/v14, **jamais** les octets désassemblés d'une `.Lib`. Aucune mutation du builder de production.

| Élément | v14 | v15 prospective |
|---|---:|---:|
| Allocation nommée | 2132 o | **2136 o** |
| Root, hors en-tête 56 o | 2076 o | **2080 o** |
| Version / tag | `$000e0854` | `$000f0858` |
| 7 records legacy et globals | offsets préservés | offsets préservés |
| Slot0, 228 o | +1848..2075 | inchangé |
| Nouveau pointeur propriétaire P5 | absent | **+2076..2079** |
| Tail scanné depuis anchor+1712 | 420 o | **424 o** |

**Protection indispensable :** `s3x_tail_zero` v14 s'arrête à root+2075 ; `s3x_slot0_empty` inspecte l'ancienne dernière case et le slot0, sans le propriétaire +2076. P6 étend les deux scanners au dernier LONG. Dans la seconde garde, `DBRA` est inclusif : compteur `S3X_SLOT0_BYTES/4+1` pour parcourir le long réservé, les 57 longs du slot0 et le pointeur ajouté, sans altérer la taille ni l'offset de ce record.

## Fichiers et vérifications

- [Transformation root v15](../tools/m19_s3a3_v15_root_source.py) : `transform` ROOT/REG, `check_source`, `tail_source`, `guard_source`, `plan_source`, avec remplacements strictement uniques et conservation des huit slots. À réserver pour le raccord ultérieur des émetteurs.
- [Banc CPU MC68020](../tools/test_m19_s3a3_v15_root_cpu.py) : reconstruit ces textes depuis les vrais fichiers, vérifie le contrat des offsets, assemble **deux fois** le scanner + la garde et exécute les vrais corps 68020 dans Unicorn à deux adresses. Cas zero et propriétaires non nuls, session, long réservé, slot0 et dernier LONG ; non-écriture, pile et registres.
- [Workflow source P4/P5/P6](../.github/workflows/m19-s3a3-first-low-os-bridge.yml) : VASM existant, aucun nouvel automatisme ni binaire publiable.

Le registre v15 n'est **pas** branché aux builders/API AP20. Ces sources ne donnent pas la preuve d'une migration complète de toutes les zones, des offsets de tous les consumers ou de l'ABI AMOS/Compiler. Surtout, un refus de fermeture ne vaut pas une libération mémoire : une UCL B CINIT ayant été construite ou publiée demeure détenue jusqu'à un protocole prouvé.

**P6 ne corrige pas le -206 Runtime de l'alpha.17 et ne convertit pas un OS REQUEST en publication RC1.** Gate B alpha.17 FAIL, C/D non exécutées. Rien à redemander pour P3a/P3b/P3c, déjà WinUAE JIT ON/visuels PASS.


## Résultat CI exact (06/12/2026)

[Workflow P4/P5/P6 **47642168147 — PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47642168147/job/146058791626) sur source `c216cc18db3384a7d1eaf78be0d0f279fb29546f`. VASM épinglé, deux assemblages identiques : **70 octets**, SHA256 `9fd78f7bb31a088a0cff04b4a873a2a966e1e3ccd250e1d0ac491091dff482b2`. Contrat des vrais émetteurs ROOT/REG/CHECK/PLAN validé ; **32/32 appels des deux gardes MC68020 PASS** (deux relocations, 8 situations chacune, deux entrées). L'insertion du propriétaire refuse correctement les chemins empty (tail et slot0), la session non vide refuse le scan complet sans déclencher le scan local slot0 ; zéro écriture hors pile. Les régressions P4 **64/64** et P5 **60/60** restent PASS. [Politique CPU/chemins PASS 47642168184](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47642168184), [docs/API PASS 47642018195](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47642018195). Aucun WinUAE / Compiler exécuté pour P6.

## Suite

Qualifier la CI source puis traiter l'annulation d'une UCL B détachée, y compris les ressources de sa `CopList` produites par CINIT, avec une preuve d'absence de référence OS/DMA. Ensuite seulement préparer un montage du schéma v15 dans les emitters officiels et le dispatcher, Gate A intégrale avant une candidate. Aucune alpha.18, activation ou promotion de LAST_GOOD. `dist/AMOSPro_AGA.Lib`, LAST_GOOD, ASC et ABK inchangés.
