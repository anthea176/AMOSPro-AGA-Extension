# G5-P5l-c2c3 — pont prive 128 Bob Update / Swap avec B8 deux pages

**08/12/2026 — MC68020/68EC020+. Candidate de code en RAM uniquement, aucun token public rebinde, aucune Lib installee.**

## Objectif

Raccorder **le chemin P2d Update BACK 128** au **Swap protege original B7** sur la meme table de **128 Bobs P5d/P0f** et les **deux pages physiques B8**, sans copier de moteur de dessin ou toucher aux anciens consommateurs 64 Bobs.

- [Source P5lj](../tools/m19_g5_p5lj_p2d_update_swap_128_emit.py) : prolongement append-only de [P5li](../tools/m19_g5_p5li_p1e_retire_then_edit_128_emit.py) ancre sur le blob Git `81e4a6db0c85729e7827afb7cf83ad177da04467`.
- [Tests CPU MC68020](../tools/test_m19_g5_p5lj_p2d_update_swap_128_cpu.py), deux placements **simules**, OS/AMOS/graphics/Blitter modelises.
- [Builder AP20 RAM P5lj](../tools/build_m19_g5_p5lj_ap20_128_private_in_memory.py), [controle HUNK/PC16/ABI](../tools/test_m19_g5_p5lj_ap20_private_link.py), [workflow CI](../.github/workflows/m19-g5-p5lh-chip-retire.yml).

L'appel prive `p5lj_p2d_update_then_swap_128_entry` execute d'abord le vrai source natif **P5ld** (validations owner, 128 flags/stamps/AGBO, capture ou restauration du BACK, B7 Safe Blitter, B5 READY seulement apres dessin integral). Si Update refuse, **aucun Swap** n'est tente ; si un echec suit une ecriture partielle, **B5 DIRTY** reste interdit de presentation. Si Update reussit, l'entree retrouve le **guarded_swap_entry ORIGINAL B7** par delta de labels source depuis le callback B7 enregistre P5k, controle ses extremites TypeOfMem et son prologue, puis l'invoque sans patcher de pointeur systeme. Le statut de Swap est transmis.

Le builder source construit le parent P5li de **223716 octets**, SHA256 `b654f9a9a0bc710ff22663306257ec695553f117fb5f7c9301de45bb3bd13f1a`, puis appende le suffixe natif P5lj dans l'unite 263 et un **stub prive277**. Exigences : ancienne API publique et **119 signatures AMOS identiques**, prefixe natif et stubs 264..276 inchanges, PC16 dans les bornes, paquet AP20 HUNK/V2 coherent, construction deterministe.

## Preuves CI du 08/12/2026

[CI MC68020+AP20 48169729674 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48169729674), commit source+workflow [96620204](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/96620204469da61c6066a7a493594e1cf01b83a1).

- **60 tests P5lj MC68020 PASS**, deux placements simules, 128 objets et les deux pages B8 ; changements de page, de position Bob128, effacement Off, refus mauvais owner/stamp et preservation B5 DIRTY apres erreur B8/SafePort.
- **12 tests AP20 P5lj PASS** : 223908 octets, SHA256 **`2459e9d7b065f8063303f329b0a64413c8d27134ca093de0ce2bb1bb9f734a1e`**, 278 sections, groupe263 **28136 octets**, PC16 maximal **28242**, delta B7 guarded Swap source **35832**, stub prive277 et 119 signatures AMOS inchangees.
- **12 AP20 P5li PASS** sur sa propre candidate historique RAM 223716 octets, SHA256 `b654f9a9a0bc710ff22663306257ec695553f117fb5f7c9301de45bb3bd13f1a` ; les regressions source CPU B7/P5lh/P5li/P5lg/P5lf/P5le/P5ld/P5lc/P5lb/P5k sont PASS.
- Controle attendu **BLOCKED_PUBLIC_128** avec dix consommateurs publics historiques 64, fichiers dist/ et tests/current/ proteges inchanges.

**Gate A CIBLEE source/CPU/ABI/HUNK/AP20 PASS. Gate A INTEGRALE de publication non executee. Gates B/C/D et preuve DMA physique non executees.**

## Qualification et limites

La CI doit etablir le resultat exact des tests MC68020 et AP20 avant tout PASS. Les tests de politique CPU ne prouvent pas la surete du DMA physique. **Gates B (AMOS Runtime), C (vrai Compiler) et D (Amiga reel) non executees.** Le workflow conserve le verdict attendu **BLOCKED_PUBLIC_128** tant que les dix consommateurs historiques a 64 ne sont pas remplaces.

Ce pont est une premiere reunion privee Update/Swap **et NON une implementation publique complete** : aucun raccordement public Open/Close/End ni garantie physique du cycle de vie B7/B8 ; ces verrous bloquent encore toute activation 128 en production.

**Intouchables** : `dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/SPRITE_PUBLIC.asc`, `tests/current/AGSP_HOTSPOT_TEST.ABK`, `tests/passed/` et archives.
