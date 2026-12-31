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
