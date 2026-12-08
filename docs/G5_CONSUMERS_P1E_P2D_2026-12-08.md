# G5-P5e — Précontrôles privés P1e/P2d sur 128 Bobs externes

**8 décembre 2026 — SOURCE + CPU MC68020 ciblé PASS, lien public volontairement BLOQUÉ.**

## Reçu exact

- Base GitHub `main`, source de P5d-a (cycle de vie) et de P5d-b (128 signatures) authentifiée.
- [Émetteur privé](../tools/m19_g5_object_consumers_128_emit.py), [banc CPU](../tools/test_m19_g5_object_consumers_128_cpu.py), [audit des consommateurs restés à 64](../tools/m19_g5_b7_128_dependency_audit.py).
- [CI finale 48073888058 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48073888058), sur [`20273548`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/202735484087fc9fe89d468cf024951ef7bf086d). L'ancienne CI 48073798433 a refusé **un marqueur d'audit non conforme**, corrigé dans cette révision ; il ne s'agissait pas d'un échec du code natif CPU.
- **72 scénarios natifs CPU PASS** (deux placements), **86 scénarios P5d-a PASS**, contrôle de la Lib alpha.14 et politique CPU PASS.
- Module de test privé **5 426 octets**, SHA256 `c54c6fde84fc1f5b7af19275bbe8f545479bcaab773ac712d3e87982d7f56e91` ; suffixe de 73 instructions MC68020 désassemblées par Capstone. Le préfixe P5d-a de 1 446 octets, le noyau AGA original et les 3 246 octets P0f restent byte-exact.

## Nouvelles sondes native, sans effet graphique

| Entrée privée | Fonction | Retour D3 | Effet |
|---|---|---|---|
| `p2d_scan_128_entry` | Vérifie la table externe complète et les flags `active` | 0 = refus, 1 = aucun actif, 2 = au moins un actif | Aucun Swap, aucun pixel |
| `p1e_preflight_128_entry` | Vérifie pour chaque Bob actif associé à la banque D1 ses quatre LONGs de signature (adresse, génération, tête, taille) | 0 = refus, 1 = précontrôle cohérent | Aucune mutation de banque ou de signature |

Ces deux entrées passent par la validation native P5d-a **CPU/owner A5/pointeur racine/shadow/plage/TypeOfMem** avant lecture. Elles parcourent **128 × 24 octets** avec la table de **128 × 16 octets** de signatures P0f. Les registres AMOS sont préservés, à l'exception de D2=0 et D3=statut.

### Preuves CPU réellement exécutées

- Table vide, activations 1/64/65/127/128, banque cible/étrangère, lecture de la signature de l'ID128 ; détérioration du dernier stamp détectée.
- Flags `active` corrompus (2, `$FFFFFFFF`) refusés ; ID129 impossible dans P5d-a.
- Pointeurs racine/shadow divergents, propriétaire étranger, `TypeOfMem` échouant, reset, libération et nouvelles lectures refusées.
- Octets des 3 072 octets de records et des 2 048 octets de signatures inchangés par les précontrôles ; canaris conservés.
- AmigaOS/Exec **modélisé** par Unicorn ; pas de preuve de vrai Exec/WinUAE/Compiler/DMA.

## Blocage indépendant confirmé dans les sources du moteur public

L'[audit source SHA-pinné](../tools/m19_g5_b7_128_dependency_audit.py) confirme **10 fichiers consommateurs encore historiques 64 ou dépendants** :

1. **P0h** précontrôle de banque : itération `MAX_BOBS=64`.
2. **P0i** multi-bank Draw : parcours hérité de P0h limité à 64.
3. **P0j** précontrôle des images : parcours hérité limité à 64.
4. **P0j** rendu explicite Safe : parcours local limité à 64.
5. **P1e** édition de banque : objets `64*24`, stamps `64*16` et deux passes à 64.
6. **P2d** Scan/Swap : import `MAX_OBJECTS=64` et ancienne adresse de table inline.
7. **B7-m2 Close** : reset historique 64 objets.
8. **B8 Clear/Update** : appelle indirectement le précontrôle P0j limité à 64 avant toute copie.
9. **B8 Update enregistré** : délègue au moteur B7 original, limité à 64.
10. **B8 hooks Draw/Close/End** : route encore vers les wrappers B7 historiques.

**Verdict attendu de l'audit : `BLOCKED_PUBLIC_128`.** Un PASS de cet audit certifie seulement que les **blocages ont été détectés**, en aucun cas que l'API 128 est prête. Modifier l'un de ces fichiers imposera de requalifier son source et de mettre à jour l'audit plutôt que de masquer le delta.

## Suite nécessaire avant candidate AP20 complète

1. Refaire de manière cohérente les **vrais producteurs/consommateurs B7/P0h/P0i/P0j**, avec 128 Bobs, signature source et identité P0e externe, en conservant la prévalidation de toutes les images **avant le premier pixel** et en refusant tout dépassement de mémoire.
2. Relier P1e transactionnel aux 128 enregistrements + signatures : précontrôle de chaque image, refus atomique, commit de chaque référence ; aucune mise à jour après refus tardif.
3. Relier P2d/Update/Swap à la table externe et à B8 sur les **deux pages physiques** : capture, restitution, DIRTY/Clear/Retry sans Swap après échec.
4. Revoir Close/End : garder la table P0e vivante jusqu'à la fin des consommateurs et des sauvegardes B8, puis seulement appeler son `FreeMem` privé ; absence de double libération et de pointeurs pendants.
5. Construire **en RAM seulement** depuis le builder G5-P4b source-pinné ; vérifier groupe CORE145 V2, relais/PC16, AP20/ABI, 128 IDs et régressions CPU. Le budget 64 180 octets/1 354 libres reste **arithmétique uniquement**.

**Statut :** Gate A **ciblée** des sondes privées PASS ; Gate A globale, B Runtime, C vrai AMOS Compiler, D physique, Blitter/DMA et API publique 128 **non qualifiés**. Le plafond de 128 n'est pas la limite API générale prévue pour 0.15.

**Fichiers protégés inchangés :** `dist/AMOSPro_AGA.Lib` alpha.14, `LAST_GOOD`, `tests/current/`, `tests/passed/` et archives.
