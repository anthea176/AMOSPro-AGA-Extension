# G5-P5l-c2c3 — pont prive 128 Bob Update / Swap avec B8 deux pages

**08/12/2026 — MC68020/68EC020+. Candidate de code en RAM uniquement, aucun token public rebinde, aucune Lib installee.**

## Objectif

Raccorder **le chemin P2d Update BACK 128** au **Swap protege original B7** sur la meme table de **128 Bobs P5d/P0f** et les **deux pages physiques B8**, sans copier de moteur de dessin ou toucher aux anciens consommateurs 64 Bobs.

- [Source P5lj](../tools/m19_g5_p5lj_p2d_update_swap_128_emit.py) : prolongement append-only de [P5li](../tools/m19_g5_p5li_p1e_retire_then_edit_128_emit.py) ancre sur le blob Git `81e4a6db0c85729e7827afb7cf83ad177da04467`.
- [Tests CPU MC68020](../tools/test_m19_g5_p5lj_p2d_update_swap_128_cpu.py), deux placements **simules**, OS/AMOS/graphics/Blitter modelises.
- [Builder AP20 RAM P5lj](../tools/build_m19_g5_p5lj_ap20_128_private_in_memory.py), [controle HUNK/PC16/ABI](../tools/test_m19_g5_p5lj_ap20_private_link.py), [workflow CI](../.github/workflows/m19-g5-p5lh-chip-retire.yml).

L'appel prive `p5lj_p2d_update_then_swap_128_entry` execute d'abord le vrai source natif **P5ld** (validations owner, 128 flags/stamps/AGBO, capture ou restauration du BACK, B7 Safe Blitter, B5 READY seulement apres dessin integral). Si Update refuse, **aucun Swap** n'est tente ; si un echec suit une ecriture partielle, **B5 DIRTY** reste interdit de presentation. Si Update reussit, l'entree retrouve le **guarded_swap_entry ORIGINAL B7** par delta de labels source depuis le callback B7 enregistre P5k, controle ses extremites TypeOfMem et son prologue, puis l'invoque sans patcher de pointeur systeme. Le statut de Swap est transmis.

Le builder source construit le parent P5li de **223716 octets**, SHA256 `b654f9a9a0bc710ff22663306257ec695553f117fb5f7c9301de45bb3bd13f1a`, puis appende le suffixe natif P5lj dans l'unite 263 et un **stub prive277**. Exigences : ancienne API publique et **119 signatures AMOS identiques**, prefixe natif et stubs 264..276 inchanges, PC16 dans les bornes, paquet AP20 HUNK/V2 coherent, construction deterministe.

## Qualification et limites

La CI doit etablir le resultat exact des tests MC68020 et AP20 avant tout PASS. Les tests de politique CPU ne prouvent pas la surete du DMA physique. **Gates B (AMOS Runtime), C (vrai Compiler) et D (Amiga reel) non executees.** Le workflow conserve le verdict attendu **BLOCKED_PUBLIC_128** tant que les dix consommateurs historiques a 64 ne sont pas remplaces.

Ce pont est une premiere reunion privee Update/Swap **et NON une implementation publique complete** : aucun raccordement public Open/Close/End ni garantie physique du cycle de vie B7/B8 ; ces verrous bloquent encore toute activation 128 en production.

**Intouchables** : `dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/SPRITE_PUBLIC.asc`, `tests/current/AGSP_HOTSPOT_TEST.ABK`, `tests/passed/` et archives.
