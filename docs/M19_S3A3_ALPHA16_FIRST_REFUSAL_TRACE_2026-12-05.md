# M19 S3a.3 alpha.16 — trace du premier refus

05/12/2026. [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47563492757/job/145809897713), source exacte `9fb2d2c1a4cde68a0225cf8cfc6d1350242c7a7a`. 6 rollback, 44 raster/trace, 4 nettoyage caractérisés, suites restantes et reçu final PASS. Source SHA256 `7c57385a831b79ffacbcbb0aeb7e2e1c7368326d1c45ee6114c854937e7263d7`, Lib installable active 244848o SHA256 `c95734ae2f61c20e68450400b5d4d20eb7cd1f3f3694d6bfc703ba473c452f78`, ABK/ASC/LAST_GOOD inchangés.

## Charge du scan et correction ViewPort — résultats CPU

**06/12/2026 — alpha.17 prospective, Gate A intégrale PASS, NON ACTIVÉE.** [Run 47583245897 / job 145872298550](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47583245897/job/145872298550), source exacte `8b8ef1bb0c7a5b9f9605c6f246aecd714edcec9a`. Reçu en mémoire : 245660o, SHA256 `5469476eee75b7b36a6104de333beb2392b74dcf3cf1c0638ee736f1085e4d94`, blob calculé `485356fd41953b158ded197bcb79280a0a01ca87` (objet Git non livré). Image source SHA256 `8108f47ff2c25a711ee54a211307af8ad2a75d68de018a1e95207ac198a40458`, seul groupe AP20 production145 différent, 119 noms / 120 signatures / 252 entrées, CORE libre6o, LIFE libre8938o. LOF538 : 30519 → 6693 instructions (-78,1 %) ; LOF10 : 3255 → 3317 (+1,9 %). 50 raster/trace, 194 helper + 4 publics, 36 nettoyage, 54 acquisitions, 54 mutations, 72 upper retirés, 120 DB retirés, 108 focus, 42 Bob+swap, 72 DB, 144 rearm, 6690 backend et régressions privées/publiques PASS sur la même image combinée. Palette complète avec premier retard : RC1 après [7,0,1] ; trois retards : RC-206, rollback propre, sur les deux relocations. Politique CPU et chemins PASS sur la source et sur `bd0f93ebf489dc686b678acc9067ba8cf96e2af0`. Aucun binaire alpha.17 exporté ni livré ; aucune autorisation de bascule. Alpha.16 reste active, B FAIL historique ; B/C/D alpha.17 NON TESTÉES. La mesure d'instructions ne prouve pas la cause du refus WinUAE. Prochaine étape sur autorisation explicite : reconstruire/exporter uniquement les octets du reçu exact, vérifier indépendamment leur SHA/blob, puis basculer le seul binaire actif avec ASC V2/ABK inchangés. LAST_GOOD intangible.

Reçu original `M19_COMBINED_IN_MEMORY_RECEIPT` (CI, avant export historique alpha.16) :

```json
{
  "active": false,
  "candidate": {
    "bytes": 245660,
    "git_blob": "485356fd41953b158ded197bcb79280a0a01ca87",
    "sha256": "5469476eee75b7b36a6104de333beb2392b74dcf3cf1c0638ee736f1085e4d94"
  },
  "changed_groups": [
    145
  ],
  "commands": 119,
  "compiler_tested": false,
  "entries": 252,
  "gate_a": true,
  "installable": false,
  "lifecycle_free": 8938,
  "parent": {
    "bytes": 244848,
    "git_blob": "4105f0aee8220a3985ab02154ff36e1f1e365529",
    "sha256": "c95734ae2f61c20e68450400b5d4d20eb7cd1f3f3694d6bfc703ba473c452f78"
  },
  "physical_tested": false,
  "promoted": false,
  "protected": {
    "dist/AMOSPro_AGA.Lib": {
      "bytes": 244848,
      "git_blob": "4105f0aee8220a3985ab02154ff36e1f1e365529",
      "sha256": "c95734ae2f61c20e68450400b5d4d20eb7cd1f3f3694d6bfc703ba473c452f78"
    },
    "dist/AMOSPro_AGA_LAST_GOOD.Lib": {
      "bytes": 136708,
      "git_blob": "2809b4b409eea9e234df1b96bf2b08bd393d8c85",
      "sha256": "a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc"
    },
    "tests/current/AGSP_HOTSPOT_TEST.ABK": {
      "bytes": 8308,
      "git_blob": "5ad12021ff9dda32dd23b1ffe15695dc1abd43b6",
      "sha256": "b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0"
    },
    "tests/current/SPRITE_PUBLIC.asc": {
      "bytes": 19942,
      "git_blob": "a38997d5ae9c03374bca2fda833983a9f7e7701e",
      "sha256": "acbb5930875e6a9128b309049a39005b53e148b1f50e75b5313efb11c212918f"
    }
  },
  "retired_hook": 51662,
  "runtime_tested": false,
  "scan_hooks": [
    7960,
    10864,
    18236,
    21214,
    28608,
    31582
  ],
  "signatures": 120,
  "source_image": {
    "bytes": 245660,
    "git_blob": "fe0230904b302efe9077c30345634e6bb4be9f26",
    "sha256": "8108f47ff2c25a711ee54a211307af8ad2a75d68de018a1e95207ac198a40458"
  },
  "source_ref": "8b8ef1bb0c7a5b9f9605c6f246aecd714edcec9a",
  "stage": "alpha.17-preview-in-memory",
  "unit142_free": 6
}
```

[CI ciblée 47573714433 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47573714433/job/145842145734) sur `5b8527e0b5405c99bd1b9eadf9f6cf8a2a2262fa` : source combinée SHA256 `8108f47ff2c25a711ee54a211307af8ad2a75d68de018a1e95207ac198a40458`, LIFE56596o (8938o libres). 6693 instructions LIFE pour LOF538 contre 30519 (-78,1 %) sur chacune des deux relocations ; 194 helper / 4 publics, 36 nettoyage et régressions ciblées PASS. Aucun changement de seuil raster. La qualification intégrale de l'image combinée est engagée, les suites antérieures étaient réparties entre l'image combinée et ses parents. Le nouveau reçu prospectif alpha.17 est calculé uniquement en mémoire après ces suites. Aucun remplacement de la Lib active autorisé ; le motif exact du refus natif reste inconnu.

[CI 47567885815 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47567885815/job/145823705820) sur `4b4b4c2ed3ac05836bae2f421a3b9403b0a76d70`. Deux relocations identiques : LOF10 = 3255 instructions LIFE, LOF538 = 30519, entre dernier WaitTOF et premier VBeamPos. 46 raster/trace, 36 nettoyage ViewPort et 6 rollback PASS. Delta ViewPort source SHA256 `d8f06f914cdd9171d5c360d4fe1c4cea7fc7932092038c7ebaab64828cc56f33`, LIFE libre9672o. Ces valeurs ne sont pas un temps machine. La charge du scan est démontrée ; le motif natif initial reste non mesuré. Le nouveau delta de scan dans le builder existant est distinct, non installable et en attente de qualification.

## Contrat palette réel (lecture des octets)

Blob ABK `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`, 8308o / 30 entrées AGSP. Lecture du répertoire conforme à HEADER32/ENTRY48 dans `tools/m19_s1_agsp_bank.py`. Comparaison à l'ASC V2 exact, lignes 551–630 et 406–421 :

| Image | Couche | Pens RGB24 attendus | ABK |
|---|---:|---|---|
| 1 | 1 | 21,22,23 | FF2020 / FF9020 / FFFF00 |
| 3 | 2 | 25,26,27 | 0040FF / 00DFFF / FFFFFF |
| 5 | 3 | 29,30,31 | 00B000 / 80FF00 / FF00FF |
| 25 | 0 | 17,18,19 | D02050 / 8040FF / 004080 |

Ces 4 palettes correspondent aux valeurs demandées par l'ASC. Le [journal Runtime V2](evidence/M19_S3A3_ALPHA16_DIAG_RUNTIME_2026-12-05.TXT) contient RGB_17_18_19 = 13639760 / 8405247 / 16512, soit exactement D02050 / 8040FF / 004080. **Pas d'erreur de palette demandée/ABK démontrée**. Ce journal est post-rollback ; ne prouve ni le retour VideoControl, ni ses quatre GET, ni les six reçus hauts, ni les valeurs RGB avant refus. Le modèle FirstLowLate utilise les vrais pixels/cache de l'image25 mais des reçus hauts synthétiques et VideoControl/RGB simulés. Les défauts palette et raster injectés ne sont pas des causes natives mesurées.

**Rectification du diagnostic V2 (lecture source, pas nouvelle exécution).** La ligne historique `CM_TYPE 1` ne mesure pas `ColorMap.Type` : [ASC V2 L715–718](../tests/current/SPRITE_PUBLIC.asc#L715-L718) lit `Peek(_DCM+18)`. Dans le [layout assembleur V40](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/view.i#L56-L75) (blob `a866e7899d8bffef7de7164a33ebec66ffecc75d`), +1 est `cm_Type`, +17 `cm_SpriteResolution`, +18 `cm_SpriteResDefault`. La valeur 1 (140 ns) satisfait donc après rollback la garde `cmpi.b #1,18(a5)` de `s3x_lr_palette`. Le [VideoControl V40 de référence](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/d/videocontrol.c#L328-L391) (blob `9c6de307e702ab8981aa60f68c5bd8afeb482ae4`) confirme que les quatre GET mutent les tags en SET et placent les valeurs dans `ti_Data` : bases even/odd, résolution demandée (UBYTE, défaut $ff), priorité PF1 (masque 7). `PRI 36` ($24) implique PF1=4 après rollback. Les deux bases, la résolution demandée, le type réel, le RC de VideoControl et les six reçus hauts avant refus restent non mesurés. Ne pas relâcher la garde palette ni conclure que -206 est raster. Source V40 historique : confirmation de layout et de sémantique, pas exécution ROM. Journal original et ASC exact inchangés.

## Trace avant rollback, source exacte

Groupe AP20 production 145, dispatcher 34o. Les offsets sont relatifs, **pas des adresses absolues WinUAE**. Corps = payload - 34. Obtenir l'adresse chargée du payload LIFE depuis le contexte Runtime réel, corroborer l'identité des octets et de la Lib, ne pas déduire une base de la vue CPU 143. Aucun breakpoint dans la fenêtre critique IRQ lors d'une mesure raster (arrêt debugger perturbe timing). Le point `s3x_fl_first_return` intervient après le retour de la première tentative native mais avant l'effacement des preuves par le rollback : à ce point A0 est le root typé, D0 retour interne, root+1676 Pair, +1836 READY, +1824 génération front (CTL+28), +1844 journal. Ces offsets sont vérifiés dans la source du rollback / owner, pas des variables AMOS publiques. D0=0/Pair4/READY0 indique refus avant lease ou lease non consommée ; D0=0/Pair4/READY1 indique lease obtenue mais pas de publication confirmée. READY seul ne nomme pas la cause, utiliser la trace des branches. Aucun appel OS ou écriture dans les listes pour lire ces valeurs.

| Symbole | Corps | Payload | Mot initial |
|---|---:|---:|---|
| `AGSP_S3A3_FRAME` | `$9CC2` | `$9CE4` | `48e7` |
| `AGSP_S3A3_LEASE` | `$9784` | `$97A6` | `48e7` |
| `AGSP_S3A3_LOGICAL` | `$B02C` | `$B04E` | `48e7` |
| `i3c16_i2h_id_no` | `$35A4` | `$35C6` | `7000` |
| `i3c16_i2h_irq_late` | `$2FD6` | `$2FF8` | `60ff` |
| `i3c16_i2h_no` | `$301C` | `$303E` | `7000` |
| `i3c16_i2h_pending` | `$300E` | `$3030` | `203c` |
| `i3c16_s3w_lost` | `$1686` | `$16A8` | `2abc` |
| `s3x_fl_first_return` | `$D7D2` | `$D7F4` | `4a80` |
| `s3x_fr_build_no` | `$A080` | `$A0A2` | `7000` |
| `s3x_fr_geometry` | `$9DD4` | `$9DF6` | `202c` |
| `s3x_fr_no` | `$9F84` | `$9FA6` | `7000` |
| `s3x_fr_out` | `$9F86` | `$9FA8` | `defc` |
| `s3x_fr_pack_guard` | `$9E54` | `$9E76` | `61ff` |
| `s3x_fr_packed` | `$9EC8` | `$9EEA` | `297c` |
| `s3x_fr_try` | `$9ED0` | `$9EF2` | `0cac` |
| `s3x_le_guard_no` | `$9B0E` | `$9B30` | `7000` |
| `s3x_le_out` | `$99B0` | `$99D2` | `4cdf` |
| `s3x_lr_discard` | `$B212` | `$B234` | `0cac` |
| `s3x_lr_lease` | `$B11A` | `$B13C` | `202c` |
| `s3x_lr_no` | `$B280` | `$B2A2` | `7000` |
| `s3x_lr_out` | `$B282` | `$B2A4` | `defc` |
| `s3x_lr_pal_no` | `$AFB0` | `$AFD2` | `7000` |
| `s3x_lr_palette` | `$AE86` | `$AEA8` | `48e7` |
| `s3x_lr_pending` | `$B272` | `$B294` | `08ec` |
| `s3x_lr_send` | `$B152` | `$B174` | `204c` |
| `s3x_lr_stage_no` | `$B56A` | `$B58C` | `7000` |
| `s3x_lr_stage_record` | `$B334` | `$B356` | `48e7` |
| `s3x_lr_x_no` | `$B32C` | `$B34E` | `7000` |
| `s3x_lr_xbase` | `$B2B2` | `$B2D4` | `48e7` |

La table vient du marqueur CI M19_FIRST_LOW_TRACE_MAP, pas d'un désassemblage de la Lib. Avant tout essai natif, vérifier adresse chargée et mot initial ; pas de relance du V2 inchangé demandée dans cette étape. B FAIL, C/D suspendues. Le delta de nettoyage masqué est séparé et ne change pas cette table pour l'alpha.16 actuelle.
