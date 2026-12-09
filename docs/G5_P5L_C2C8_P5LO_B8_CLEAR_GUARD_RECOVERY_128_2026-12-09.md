# G5-P5l-c2c8 — B8 Clear BACK 128, récupération privée B5 DIRTY/READY

**09/12/2026 — MC68020/68EC020 minimum. Aucune activation publique ni publication de Lib.**

**Révision de sûreté P5lo sur main (`2f6b1370`) :** la première version P5lo
a passé [la CI CPU/AP20 48258323920](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48258323920)
(80 CPU, 12 AP20, 226216 octets RAM, SHA256
`c3ebd5f30ce7fbc055404ee89bf779f9bd8a5adbf69c5b7837f65f0e4378131a`).
Cet ancien PASS **ne couvre pas** la révision actuelle. Pour réduire le
risque de réentrance, la récupération DIRTY/READY n'expose plus B5 IDLE :
elle pose un statut interne **BUSY=3**, appelle directement le service natif
`b8_service_safe_restore_entry` déjà inclus et source-épinglé dans le même
groupe AP20, puis efface B5 seulement après succès. Sur échec elle rétablit
DIRTY et conserve son identité ; un appel P5lo déjà BUSY est refusé. Le
chemin IDLE conserve P5ln. Le banc CPU intercepte l'entrée du restaurateur
pour mesurer BUSY et injecte un échec réel de la voie GetMsg modélisée.
**Révision BUSY QUALIFIÉE [CI 48261825441 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48261825441) sur `2f6b1370` : 84 CPU MC68020 + 12 AP20/HUNK/PC16 PASS, RAM 226216 octets, 283 sections, groupe263 30388 octets, PC16 max30534, SHA256 `3602c7a7b547d97ade04cd512a9dfae1d107e6a12de18ba919c8d51f936d1b5c`.**
Ce durcissement ne dispense pas de garantir la sérialisation du dispatcher
public, le cycle de vie OS et la quiescence physique DMA.

## Parent verrouillé

La [CI c2c7 48255002564 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48255002564) prouve **88 tests MC68020 CPU PASS** et **12 AP20/HUNK/PC16 PASS** pour P5ln ; les essais couvrent 1/4/8 bitplanes et géométries/strides variables. Candidate RAM **225356 octets**, SHA256 `9d6749789d7bcaaf12a1a8c304799fb95f3455145096110b9fc503a4918c16bf`, 282 sections, groupe263 29550 octets, PC16 max29688, stub privé281, **119 signatures AMOS identiques**. Source P5ln verrouillée par blob Git `63b2a0a100cf2301164891efca0105541da3d7a5`.

## Nouveau service P5lo

- [Émetteur](../tools/m19_g5_p5lo_b8_clear_guard_recover_128_emit.py), append-only au source P5ln exact, **un seul état P5d/P0f 128 et deux snapshots B8 existants**, aucun nouveau propriétaire.
- [Tests CPU MC68020](../tools/test_m19_g5_p5lo_b8_clear_guard_recover_128_cpu.py), deux placements modélisés, DIRTY et READY, deux pages physiques, identité du garde, mauvais propriétaire, epoch périmé, absence de snapshot et échec SafePort.
- [Builder RAM AP20](../tools/build_m19_g5_p5lo_ap20_128_private_in_memory.py), [tests HUNK/PC16/API](../tools/test_m19_g5_p5lo_ap20_private_link.py), [workflow](../.github/workflows/m19-g5-p5lh-chip-retire.yml) : P5ln parent exact, groupe263 append-only, stub privé282, **119 signatures publiques historiques inchangées**.

### Contrat de `p5lo_clear_recover_back_128_entry`

Le service est destiné à **un seul appel atomique et sérialisé par la tâche AMOS**, pas à un groupe d'instructions exposées à l'utilisateur :

1. Reprend les contrôles de contexte documentés dans le source B7 `frame_guard_context_entry` **dans l'unité privée P5lo** (lecture A5+0x1c8, `TypeOfMem`, `Screen*`, `DBState*`, `front`). **Le code B7 est dans une autre unité AP20 : aucun BSR local vers cette routine.** Le `life_preflight` P5d source protège l'unique table 128.
2. Authentifie `P5k.callback` par marqueur/prologue B7 source et `TypeOfMem`, puis `P5k.guard_ptr` via **delta `callback - guard_delta` dérivé des labels B7 sources** et mémoire mappée ; confronte ensuite owner/epoch/Screen/DB/BitMaps entre P5lb et B8. Vérifie que le snapshot de la vraie page physique BACK est déjà valide.
3. En B5 DIRTY ou READY, valide les cinq champs de garde (owner, state, db, front, screen), **sans accepter un garde étranger/stale**. Un garde vide IDLE suit le P5ln classique.
4. En DIRTY/READY, pose le statut interne **BUSY=3** (jamais IDLE), puis appelle le **B8 original SafePort + WaitBlit + restauration BACK** directement dans la même unité native ; en IDLE, conserve P5ln. Aucun Swap.
5. **Uniquement après succès confirmé**, efface les six champs du garde. Si la restauration échoue, remet le statut **DIRTY** et conserve l'identité du garde. Aucun FreeMem, aucun changement front, aucune mutation des 128 Bobs.

**Point de sécurité :** BUSY évite l'exposition transitoire d'IDLE aux chemins vérifiant B5, mais ne constitue pas un verrou global. L'étape 4 exige toujours la sérialisation du dispatcher AMOS et une durée de vie OS stable. Les tests CPU modélisent le DMA : la quiescence physique reste à démontrer. Les chemins publics 64 historiques restent bloquants. Cette primitive seule n'est **pas** un `Aga Bob Clear` public complet.

## Qualification

**CI initiale 48258323920 PASS sur `48daaece` (historique). Révision BUSY `2f6b1370` : [CI 48261825441 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48261825441) — 84 CPU +12 AP20.** Gates A intégrale publication/B vrai AMOS Runtime/C vrai AMOS Compiler/D physique non exécutées. `dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, ASC/ABK et `tests/passed/` inchangés.
