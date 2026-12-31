# M21 G5B1 — persistent Bob metadata, source candidate only

Author-approved 31/12/2026. Main only; no installation or archive movement.
Reference HEAD `02be04a4a2b57a37075ae09e559aeabffc949dbb`,
alpha.52G5A2 (262848 bytes, SHA256
`e4212bd7b673cbce3e34914c4857275c820eb208f4514cafb6d3a5f7e6610100`).
MC68020 minimum. Candidate `0.15.0-alpha.53G5B1` 264280 bytes, SHA256
`00bd6d09820cba97784adb3537dbc696ff02f37b70d0a133486c0d084676d57e`.
Builder `tools/build_m21_g5b1_in_memory.py`, exact G5A2 source parent.
126 tokens, 127 signatures, 283 AP20 entries unchanged; public group 280
44954 -> 46386 bytes; six route target changes and two context-size
immediates only in the old prefix. All other AP20 groups unchanged.

## Contract
- Aga Bob N,X,Y,I (instruction): create/replace slot 1..64 only with live
  DPF double buffer, PF1 selected, valid AGBO selection, image 1..4096
  present and source depth <= logical PF1. Signed coordinates -32768..32767.
  Invalid input leaves existing slot unchanged. No draw or Swap.
- Aga Bob Off N (instruction): deactivate slot, idempotent.
- Aga X/Y/I Bob(N): active matching owner/stamp/epoch yields x/y/image;
  invalid returns -32769 (legacy getter sentinel). Off/getters work with
  either PF selected; SET only PF1. No PF2 mutation.
- Aga Bob Bank Free: checked G5A2 release, then disable only matching
  bank's persistent slots, even if no Chip staging occurred. Public AGBO
  bank remains intact. No implicit draw or Swap.
- 64 x 32 byte CPU-only slots appended to cleared DPF owner (860 -> 2908
  bytes). No extra Chip allocation or DMA. Exact signed word layout:
  bank (0 inactive), image, x, y; 16-byte source stamp; epoch; reserved.
- Reuse source P0f stamp and relocated group250 P2a notification read/arm.
  Every getter revalidates the live bank, never dereferences a saved
  payload pointer. Any Bnk.Change invalidates **all prior registrations**
  conservatively, including other banks. Prepare all source banks first,
  then SET; re-register after any bank change. This avoids notified ABA
  even if address and generation are reused. Unnotified third-party ABA
  remains outside the guarantee; mapped size/header/stamp checks cover
  ordinary stale/erased/shrunk banks. No drawing of unvalidated data.
- Normal DPF Close/End frees the extended owner, releases existing cache,
  disarms the notification. No new callback slot or mono State edits.
- Draw/Clear/Update/other persistent controls remain refused as before.
  G5B2 will own detached-page restoration/dirty tracking; no legacy B7/B8
  transaction redirect. No change to sprite or scroll architecture.

## Gate A
Local: two source reconstructions identical; SHA and AP20 shape verified;
8 exact CPU cases (Runtime/direct layouts x four depth pairs), 64 slots,
multi-bank identity, limits, refusal, selective release, notified ABA,
header shrink, no visual write, no legacy route change and canary.
G5A2 32 native release/ABI cases PASS on G5B1. Policy self-test PASS.
ASC strict source preflight PASS. Full modeled integration and regression
CI pending (machine68k unavailable locally). B/C/D not executed.

## Candidate bench (not active)
[ASC](../tests/current/M21_G5B1_OBJECTS.asc), SHA256
`e5e92ad533cffdb3a9ec15d71d53efcf0738f56834972ee1c68db49ad2718d52`.
Only after explicit test activation: install the candidate, restart AMOS,
banks 26..29 free, Project -> Merge ASCII. No resource bank required.
Runtime (Prg State 1), then freshly compiled **without Include Error
Messages** (-1). Logs RAM:M21_G5B1_RUNTIME.TXT and
RAM:M21_G5B1_COMPILED.TXT (save each before reset). Expected 4 cases,
256 slots, 36 refusals, 4 swaps/close returns, ERR 0; no Bob drawn,
stationary yellow PF1 rectangle and blue PF2 lower half; no corruption.
Check Chip/Fast deltas; no performance claim.

Active library, LAST_GOOD, current ASC and existing archives unchanged.
Next: CI and separate authorization before test activation.

Correction CI : banc candidat déplacé byte-identique de tests/design vers tests/proto, conformément à la politique de livraison. Aucun fichier actif ou archivé modifié.

## CI ciblée PASS (31/12/2026)

[Native + intégration](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52963239596) et [politique CPU/livraison](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52963239561) 2/2 PASS sur `083e7ff15bee42caf1855340a0eb992f071c3993`. Même SHA cible ; 8 intégrations G5B1, 8 G5A2, 32 G5A1, scrolling (208 IRQ frames, 32 Open/Close, 8 cycles AP20, 400 champs/200 Swap) PASS. B/C/D non exécutées ; aucune bascule.

## Bascule TEST autorisée 31/12/2026

15/15 workflows techniques de la source PASS ; politique corrigée et CI G5B1 2/2 PASS ; documentation PASS. Lib active `dist/AMOSPro_AGA.Lib` de 264280 octets, blob `094d27addd6a1bd541ded633e6718328ca5338f8`, SHA256 inchangé. Banc déplacé byte-identique dans [tests/current/M21_G5B1_OBJECTS.asc](../tests/current/M21_G5B1_OBJECTS.asc), G5A2 archivé byte-identique dans tests/passed. LAST_GOOD et archives préexistantes protégés. B/C/D non exécutées. Prochaine validation : Runtime et Compiler sans Include Error Messages.

## Validation B/C — 31/12/2026

Auteur : « tous est bon ». Les journaux originaux CRLF (sans modification) :

- [RUNTIME](evidence/M21_G5B1_RUNTIME_2026-12-31.TXT) : 246 octets, SHA256 `379ae2f41582c10cb85e462e3045df6747494e32819cda641cc0f375ffbd8c28`, blob `40bcfd2a7a16f36749b3e8ba569c757fd8f8d94d`.
- [COMPILED](evidence/M21_G5B1_COMPILED_2026-12-31.TXT) : 247 octets, SHA256 `9fb7933299ce3da6aa634de5981e7223ad99a234a7970e6adbf1d892d21778df`, blob `5bd0a84640aa0fc3d5cdc311576dbd5b0f37cdc9`.

Les deux modes : SOURCE_TAG M21_G5B1_V1, VERSION 0.15.0-alpha.53G5B1, CPU_ATTNFLAGS 32823, RESULT 1, ERR 0, STAGE 40, PASS 5 (compteur après boucle), CASES 4, SLOTS 256, REFUSALS 36, SWAPS 4, CLOSE_RETURNED 4, VERDICT PASS, CHIP_DELTA 0, FAST_DELTA 0. Prg State 1 Runtime et -1 Compiler. Aucun problème signalé. Pas de preuve D, strict0 ni chronométrage ; identité binaire attendue, pas mesure SHA en RAM.

CI post-bascule `157b5cf9b67e07cd5896bc439441f1e758436c0a` : 19/21 PASS, dont G5B1 ; échec documentaire corrigé par `1c80e706d6106254ffb2133b7750560ea5c71244` (2/2 PASS). [Line/Quad historique](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52964676394) reste FAIL : `build_mixed_depth_release.py` ne descend pas de G5B1 à G5A2 avant comparaison alpha.34 (assertion finale). Ce contrôle reste à adapter et rejouer sur accord auteur. A ciblée, B/C et visuel PASS ; CI historique globale pas entièrement verte. Aucun changement de Lib, banc ou archives ; pas de promotion. G5B2 nécessite contrat et accord distincts.

## Correction du contrôle historique

Le commit [`a18c8fda`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/a18c8fda6f3292e1cdbb9deb2654b8d8c9bddc21) ajoute la vérification G5B1 puis G5A2 archivée dans le seul contrôle `build_mixed_depth_release.py`. Reconstruction locale alpha.34 et preuves PASS ; [CI Line/Quad](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52966153624) PASS ; 5/5 CI du correctif PASS. Les deux échecs historiques post-bascule ont été corrigés et rejoués avec succès. G5B1 clos fonctionnellement, D/strict0 et timing non testés. Aucun changement de Lib, banc ou archives.
