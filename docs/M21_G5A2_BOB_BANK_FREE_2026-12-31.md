# M21-G5A2 — libération ciblée du cache Bob DPF

31/12/2026 — contrat auteur approuvé, source candidate uniquement. Parent
alpha.51G5A1 (HEAD b3afb66b95bcecba95e6cfb63a3fc40c3219ef29),
262716 o SHA256 7f26ac53097fa657e1190e6507b4c1c701311a868a34eeeb6c89c101f9393de2.
Lib active, LAST_GOOD alpha.28, ASC G5A1 et archives intacts.

## Route et contrat

* Instruction `Aga Bob Bank Free N`, D3=N 5..65535, aucun argument A3,
  aucun retour public. Stub 245 key 00FAEFE2. Route unit 280 offset 2302,
  cible historique de refus 1372 remplacée par 44824. Mono PF group 250
  offset EFE2 inchangé. Pas de nouveau token (126 noms/127 signatures/283 AP20).
* Contexte DPF type 3, propriétaire A5, base native relogée et GfxBase
  non nuls. Aucun grant DB/PF requis. Refus si propriétaire variant étranger
  ou shadow de la banque demandée associé à un autre head.
* Core exact `p2b_bank_free` (group 250, 43480, base relative 43446),
  registre 18124, sélection 8354, propriétaire variant 44144.
  Source-verified byte ranges: 15774..18132, 43480..44014, 44144..44148.
  Nœud 32 o, contrôle CPU/range/owner, recherche bornée 256, cookie CHIP et
  TypeOfMem aux deux bornes, WaitBlit puis FreeVec Chip, unlink puis FreeVec
  métadonnées. Purge de variantes historiques seulement pour owner identique
  (64 slots). Aucun Erase de banque AMOS, aucun Bnk.Change.
* Shadow sélectionné N effacé seulement après succès; autre sélection
  inchangée. No-op répétable, cache absent admis. Re-sélection puis
  Blit restage à la demande. M21_BOB_USED, callback et epoch conservés.
  Aucun accès pixels, palette, page grants ou snapshot scrolling. PF2 scellé
  autorise libération mais pas Blit. Persistent Bob reste refusé.

## Identité source candidate

`0.15.0-alpha.52G5A2` — 262848 o, SHA256
`e4212bd7b673cbce3e34914c4857275c820eb208f4514cafb6d3a5f7e6610100`.
Double reconstruction VASM identique; 130 o de code append-only dans unit
280 (44824 -> 44954), seul delta ancien: displacement 2306..2309.
Aucune RAM permanente/allocation nouvelle, aucun coût par frame.
Mémoire libérée selon taille réelle payload Chip + 32 o par banque;
pas de mesure cycle/DMA. Builder `tools/build_m21_g5a2_in_memory.py`.

## Gates

- A locale: double reconstruction SHA, contrôle AP20/ABI source et 32 cas
  CPU Unicorn 68020, dispatcher Runtime/direct et Exec/Gfx simulés.
  Libération tête/milieu/dernier, autre sélection préservée, absent/invalides,
  propriétaire registre/variant/shadow étranger, mauvais cookie, mémoire
  non-Chip, Gfx absent, mauvais type de contexte, répétition, fallback mono.
  Vérification ordre Wait puis Free, contexte et registre hors cible intacts.
- A CI: workflow source dédié, intégration 8 paires layout/profondeur et
  régressions G5A1/G4/G3/G2/scroll à exécuter. Modèle machine68k absent du
  workspace local; intégration locale non exécutée.
- B/C et visuel non testés: après autorisation de bascule distincte,
  préparer unique ASC (banques multiples, libération/rechargement, parité
  pixels PF1/PF2, Swap, scrolling, fermeture/réouverture et mémoire).
  Runtime Prg State 1 et Compiler -1 sans Include Error Messages.
- D, strict0 et timing physique non testés.

Pas de changement des fichiers actifs, des archives ou de LAST_GOOD.

## CI source — 31/12/2026

[Workflow G5A2 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52947749796), commit `b2f8136c99a2ac9af95226272e76774c08ed3521` : double reconstruction exacte, 32 cas natifs, 8 couples layout/profondeur intégrés, G5A1 (32 cas), G4/G3/G2 et scrolling (208 frames IRQ, 32 Open/Close, huit cycles AP20, 200 swaps) PASS. CI documentation du premier commit FAIL uniquement par dépassement roadmap de 41 caractères ; correction `f033bef76441b0a399cedb6dfd1a8ce5834288cf`, documentation PASS. Au pointage : 14/15 workflows non documentaires PASS ; DPF2A historique en cours. Gate B/C/visuel/D non testées, pas de bascule.

## Bascule TEST autorisée

15/15 workflows techniques de la source PASS ; contrôle documentaire corrigé PASS. Auteur « va y » : installation de la seule Lib canonique alpha.52G5A2 (e4212bd7b673cbce3e34914c4857275c820eb208f4514cafb6d3a5f7e6610100), nouveau banc unique `tests/current/M21_G5A2_BOB_BANK_FREE.asc` SHA256 `9fb3eb6f9f856af800f5a189e0676b2246774a067d61f46903aa68c00d3d0969`, preflight strict PASS. G5A1 conservé byte-identique dans tests/passed, aucune archive préexistante ni LAST_GOOD modifiée. Attendu : 6 cas, 10 frees, 12 no-ops, 15 pixels, 6 refus, 3 swaps/close, 1 scrolling. B Runtime/C Compiler sans Include Error Messages et visuel à qualifier, D et strict0 non testés.

## Runtime V1 FAIL / correction du banc V2

[Log Runtime V1](evidence/M21_G5A2_RUNTIME_V1_FAIL_2026-12-31.TXT), SHA256 `fe96e9d592b66fd2d8246899c863a1bdc0a51c01e4f13c20ad26d5de60ba2337` : Prg State 1, ERR29 STAGE26 PASS1 PF0, CASES/FREES/PIXELS/SWAPS 0, CLOSE_RETURNED 1, Chip/Fast delta 0. Le refus précède la première commande Free ; aucune conclusion B sur G5A2. Le code de m21_scroll_start impose M21DB_PF2FRONT non nul. V1 tentait Start avant la première publication. Le banc V2 déplace le test scrolling après le premier Swap et les cas PF2 ; met en cache la banque 26, démarre le scroll, libère son cache, effectue un Swap supplémentaire, attend 120 VBL, vérifie position et Stop. SOURCE_TAG M21_G5A2_V2 ; ASC SHA256 `cf964cfa8324ef34b75831827d562b091b081e212a83fb451ab23e1d052c1566` ; préflight strict PASS, vérification livraison et modes logs PASS. Attendu maintenant SWAPS=4, autres compteurs inchangés. Aucun changement de Lib, natives, LAST_GOOD ou archives. Runtime/Compiler V2 à qualifier.

## Clôture B/C et visuelle — 31/12/2026

[CI V2 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52952720647), 13/13 workflows PASS sur `3a4a0a1f4d7ec95161324594165a500b484e0a0d`. Auteur : « ras ». SOURCE_TAG M21_G5A2_V2, alpha.52G5A2, CPU_ATTNFLAGS 32823 dans les deux modes.

| Contrôle | Runtime (1) | Compiler (-1) |
| --- | ---: | ---: |
| RESULT / ERR / CHECK | 1 / 0 / 0 | 1 / 0 / 0 |
| CASES / FREES / NOOPS | 6 / 10 / 12 | 6 / 10 / 12 |
| PIXELS / REFUSALS | 15 / 6 | 15 / 6 |
| SWAPS / CLOSE_RETURNED / SCROLLS | 4 / 3 / 1 | 4 / 3 / 1 |
| CHIP_DELTA / FAST_DELTA | 0 / 0 | 0 / 0 |
| VERDICT | PASS | PASS |

- [Runtime V2](evidence/M21_G5A2_RUNTIME_V2_2026-12-31.TXT), SHA256 `1fa8364dd11b6f1ea8b320c115c877de4dea282cbf31b678b7e5ca81acf6a16b`.
- [Compiler V2](evidence/M21_G5A2_COMPILED_V2_2026-12-31.TXT), SHA256 `e12aee19e9877d427158ad2bb286fd4c997261466f553163a35b267e126d56d2`.

G5A2 clos fonctionnellement, visuel auteur PASS. D, strict0 et timing physique non testés. Aucun changement de Lib active, ASC, LAST_GOOD ou archives. Suite : audit et contrat détaillé G5B (Bobs persistants/animation et routes associées) avant toute implémentation.
