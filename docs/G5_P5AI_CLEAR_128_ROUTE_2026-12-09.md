# G5-P5ai — septième route AMOS « Aga Bob Clear » vers P5lo 128

**09/12/2026 — MC68020/68EC020 minimum. RAM ONLY / NON INSTALLABLE.**

Base exacte : G5-P5ah, **273920 octets / 316 unités AP20**, SHA256
`1132fdf22f5bbebd6c35ac781576c1f99b25f3ef7ff7f211618bd511133e8470`.
Le builder source conserve cette provenance épinglée et ne reconstruit pas de source de production depuis la Lib binaire.

## Routage AP20 expérimental

La source 128 G5-P5s contient déjà l'entrée native P5lo
`p5lo_clear_recover_back_128_entry` et ses gardes B5/B8. La candidate
construite **en mémoire seulement** insère un relais RBSR à l'index **315**
et décale la racine native P5ah **315 vers 316**, sans changer ses octets.
Elle rebase les **six routes publiques existantes**
(Bob/Off/Draw/Auto Update/Swap/Close) et **deux relais privés**
(P5aa index304 et P5ah index314) : **huit références connues**.
Le jeton fonction sans paramètre `Aga Bob Clear`, signature `0`,
vise le nouveau relais exclusivement dans l'image RAM.
Les 119 signatures AMOS restent inchangées ; Open public reste
fonction index12/groupe145/offset62656.

## Sources et preuves

- [Builder RAM AP20](../tools/build_m19_g5_p5ai_clear_128_route_in_memory.py)
- [Banc de test source/MC68020](../tools/test_m19_g5_p5ai_clear_128_route_cpu_ap20.py)
- [Workflow CI ciblé](../.github/workflows/m19-g5-p5ai-clear-128-route.yml)
- [Premier run 48374998765 — FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48374998765) : relais privé index304 omis par le premier audit.
- [Correction du rebase privé](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/19fb5e04d7c59beff6139c8bf0b32ee6441ae9d5).
- [Deuxième run 48375517763 — FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48375517763) : banc d'identité ne tenant pas compte du déplacement de la native315 à 316.
- [Correctif du banc ca23bdb](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/ca23bdbb2170871331a97c0fe03d3bacd7ea9f34).
- [CI finale 48376067142 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48376067142) : **544 vérifications ciblées PASS**, dont deux placements du dispatcher MC68020, **661 régressions P5ah PASS** ; audit des dix familles64 attendu BLOCKED et fichiers protégés PASS.
- **Reçu HUNK RAM** : **273924 octets /317 sections AP20**, SHA256 `e4fc3b60165a3344275f386b0e7728cbcb3f7009f17e52c7f01053f5d8e518d1`. Les **119 signatures AMOS** sont inchangées.

## Limites de qualification

Ce routage n'est pas une preuve de `Aga Bob Clear` exécuté sous WinUAE.
Vrai Open/End 128 non raccordés, dix consommateurs publics historiques
64 objets toujours bloqués ; relocation effective du témoin Rjsr P5ah
sous AMOS Runtime et AMOS Compiler non démontrée.
**Gate A intégrale, Gates B/C/D et preuve DMA réelle NON TESTÉES.**
Alpha.14, LAST_GOOD, ASC, ABK, tests passés et archives protégés.
Aucune campagne Sprite/Copper ni essai manuel isolé demandé.
