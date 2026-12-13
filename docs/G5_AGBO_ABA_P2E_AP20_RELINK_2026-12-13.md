# G5-ABA P2e — Reliaison AP20 exacte alpha.25, source native et Gate A

**13 décembre 2026 — P2e PRIVÉ, source MC68020, candidat AP20 reconstruit UNIQUEMENT EN MÉMOIRE.** La demande « ok go » autorise ce travail source, pas le remplacement de la Lib de test ou la promotion de LAST_GOOD. Branche unique **`main`**. Aucune modification de `dist/`, `tests/current/`, `tests/passed/`, `src/native/` ni des émetteurs historiques.

## Source et identité des binaires

| Élément | Taille (octets) | SHA256 |
|---|---:|---|
| Lib de test canonique 0.15.0-alpha.25 | **199 216** | `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12` |
| `AMOSPro_AGA_LAST_GOOD.Lib` conservée | **136 708** | `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc` |
| **Candidate P2e AP20 complète, uniquement en mémoire** | **201 184** | `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe` |
| Code P2d/ABA natif EXACT extrait de cette candidate | **55 858** | `a52932b48cf94eabeb0fd9912832aacff22840ec19951903aab396f17e23dec2` |

La candidate conserve le titre et les tokens de l'alpha.25 **pour la qualification en mémoire** : elle n'a **pas de numéro distinct et n'est pas distribuable ni installable en l'état**. Une future Lib de TEST exige une version/identité distincte et un accord de bascule séparé.

## Construction source et protections héritées

[Émetteur/éditeur P2e en mémoire](../tools/m19_g5_aba_p2e_source_link.py) :
- Réémet le vrai P2d source de **53 890 octets** SHA256 `b1b36ed6d5ad04d3129ca0947636b5dfa8529800f397b4bc9de01c1393018c1b` via [la chaîne P2d complète](../tools/m19_g5_aba_p2d_full_layout_probe.py), avec l'ABA P2a/P2b intégré **dans le Draw P0j/B7-m1 déjà existant**, **sans troisième parcours des 64 Bobs**.
- Conserve les sources B7-m1 End/Close/Safe/Disp/WaitBlit/B7 DIRTY–READY, P1b Hotspot, P1c priorité, P1e banque, P2a collision, P2b Flip, P2c Plans et P2d Auto Update. **+1 968 octets source**, natif **55 858** au lieu de **53 890**.
- [Réapplique les 13 corrections géométriques G5](../tools/m19_g5_aba_p2d_geometry_overlay.py) à **37 fenêtres de code vérifiées**, **117 octets modifiés**, sans changement de longueur, et conserve la correction source du refus de la 257e banque.
- Réapplique **16 octets G4 Get AGA Bob** depuis `emit_g4_p0a_get_bob`, puis **2 octets du correctif G6 ERR262** depuis ses labels `public_blit_arm` et `b8_b7_arm_end_nodraw_entry`. L'ancienne alpha.25 était contrôlée exactement à chacun de ces emplacements.
- Identifie le branchement **L2 SafePort** depuis le vrai source : branche d'échec à l'ancien groupe BOBS `$C07A`, racine `p2d_service_root` à `$DA10`. Le nouveau BNE est réémis vers le nouvel emplacement du suffixe. Les branches PC-relative sont assemblées à l'aide de **vrais labels** dans une section temporaire, pas d'un `EQU` numérique ni d'un bricolage d'offset binaire.
- **Réassemble via le vasm Motorola MC68020 déjà épinglé par le projet**, commit `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, les **80 octets L2** et **2 334 octets G4/S2k**. L'assemblage source de chaque suffixe doit d'abord **reproduire exactement les octets de l'alpha.25** avant que les callbacks G4/S2k soient relocalisés depuis les labels P2d réémis.
- **Relie les 27 RBSR AP20 publics pointant sur BOBS**, avec **19 cibles modifiées** et huit stubs byte-exact conservés. Les six getters de l'unité de service incluent cinq offsets source-relatifs et un label source exact (index 243). Les offsets non pris en charge provoquent un refus de construction.
- Repère la vraie unité Sprite par les signatures `aga sprite`, `aga sprite bob col` et `get aga bob`, plutôt que de conserver l'ancien index historique 194. **Sprite unité 202**, **BOBS unité 248**. Réémet l'unique RBSR interne du Sprite natif vers le début du nouveau suffixe G4/S2k ; tous les autres octets Sprite restent identiques.

### Budget Compiler AP20

| Dimension | Source réelle / candidate |
|---|---:|
| Unité BOBS AP20 index 248 initiale | **63 342 o** |
| Ajout source ABA mono-parcours | **1 968 o** |
| **BOBS AP20 reconstruite dans la candidate** | **65 310 o** |
| Plafond réel AP20 Compiler V2 | **65 534 o** |
| **Réserve après reliaison** | **224 o** |
| Unités AP20 totales | **260**, inchangées |
| Signatures publiques | **120**, inchangées |
| RBSR BOBS publics | **27**, dont **19** relocalisés |
| RBSR Sprite–Bob interne | **1**, relocalisé |

Le constructeur vérifie le `repack_ap20` en aller-retour, l'audit AP20 officiel, les signatures/token GETP, les distances `pc16_displacements`, et que les **seules** modifications sont dans l'unité BOBS, les 19 stubs attendus et les huit octets de la référence mixte du Sprite. Les autres unités, notamment RGB24/Copper/Sprites classiques, sont **byte-exactes**, mais ce n'est pas une validation de leurs comportements sous AMOS.

## Preuves CI réalisées

- [**CI P2e AP20 + MC68020 exact 49151425699 — SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49151425699). La candidate AP20 SHA256 `0afc1183...` est produite **deux fois** à l'identique, depuis la même source/pinned vasm ; le code natif de **55 858 octets** en est extrait, sans jamais écrire de `.Lib`.
- [**Test CPU sur les octets EXACTS de la candidate**](../tools/test_m19_g5_aba_p2e_ap20_candidate_cpu.py) : **80/80 groupes d'assertions PASS**, deux placements Unicorn MC68020 (« interpreted » / « compiled » **simulés seulement**), vrais octets `a52932b4...`. Scénarios : ABA forcé au même pointeur avec nouveaux pixels visibles, deuxième frame, allocations stables, refus `AllocVec` sans ancien DMA, Swap bloqué sur DIRTY, Close libérant le Chip/détachant le callback, End différé Safe/Disp conservant le hook puis End réussi, et préflight invalide avant armement.
- Pour cette Gate A, la base historique R88 est isolée **dans un autre répertoire du runner**, afin de mocker AMOS/Exec/Gfx sans perturber l'alpha.25 canonique utilisée pour la construction. Le SHA de la candidate et de ses octets natifs est vérifié lors du transfert du seul code natif et de ses labels vers la fixture.
- [**CI source/ABA P2d 49148659348 — SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49148659348) : tests indépendants historiques P2a (callback), P2b (Chip), P2c (frame), P0c, P0f, B7 End/Safe/Disp, 793 checks multiframe et overlay G5.
- [**CI inventaire alpha.25 49150143938 — SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49150143938) : 52 fenêtres de différence/source P2d, 137 octets hérités précisément identifiés.

Il s'agit d'une **Gate A ciblée de source/AP20/CPU mock**, et non d'une qualification AMOS native complète. Ni ordinateur réel, ni OS réel, ni véritables appels Compiler V2 n'ont été exécutés pour cette candidate.

## Risques et prochaines décisions

1. **Avant installation : Gate A intégrale sur la candidate exacte** pour toutes les routes publiques AP20, notamment P1c ordre/priorité, 64 Bobs, Hotspot, collision Bob/Bob et mixte Sprite/Bob, Bob Flip/Plans, auto-update, GetP et 256 banques. Les 80 vérifications exécutent le code P2d extrait de la candidate via les labels natifs, pas tous les stubs publics AP20 ni les interactions RGB24/Copper/Sprite.
2. **Interruption et allocation** : confirmer avec vraie AMOS la notification `A5+468`, son ordre `PLOAD` (notification avant transfert), `BANK SHRINK` non notifié (taille validée), propriétaires/Close/End, et absence d'écriture sur pointeur Chip périmé. Les mutations silencieuses tierces sans notification et sans changement de taille restent hors garantie. Aucune garantie de concurrence asynchrone n'est apportée par le simple epoch global.
3. **Vraie build de test** : demander un **accord explicite et distinct** pour remplacer `dist/AMOSPro_AGA.Lib`, avec nouvelle version/test ASC validé et son SHA. **Ne jamais remplacer LAST_GOOD automatiquement**.
4. **Gates B/C** : WinUAE Runtime interprété **et vrai AMOS Compiler**, cycles de Close/End et RGB24/Sprite/Copper. **Gate D** physique séparée. Aucune de ces Gates n'a été exécutée sur P2e.
5. Le budget AP20 de **224 octets** est réel pour la source reconstruite actuelle, mais très serré pour de nouvelles protections à ajouter ; éviter les modifications cumulatives non vérifiées et ne pas présenter cette candidate comme installable sans nouvelle qualification.

**Bilan : reliaison AP20 source authentifiée et code natif exact exécuté en MC68020 sous mocks, 80/80 PASS ; candidate toujours privée en RAM, alpha.25 installée et LAST_GOOD inchangées.**
