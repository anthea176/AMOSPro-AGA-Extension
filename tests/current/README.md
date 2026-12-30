# M21-G3C2 — alpha.46G3C2 TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 259348 octets, SHA256 `ec4fca29a35a34a6a9b331dca0e9fecbb0e7a52801d0ca8a47d4477fdcfadef9`, MC68020+.
- ASC unique [M21_G3C2_CACHE.asc](M21_G3C2_CACHE.asc), SHA256 `522b9610c9cd6aa752d24c2c877ed406ec8901b50900769b4b6af4221be57ded`.
- Gate A CI 14/14 + 7/7 ; B/C et rendu auteur PASS ; D non testé. LAST_GOOD alpha.28 intacte.

1. Installer la Lib exacte dans APSystem et redémarrer AMOS. AGA/68020 minimum ; idéalement A1200 PAL cycle-exact, sans JIT. Banques 21 à 25 libres, aucun ABK externe ni autre extension requis.
2. Project -> Merge ASCII. Lancer en Runtime (Prg State 1), récupérer `RAM:M21_G3C2_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G3C2_COMPILED.TXT`.
4. Vérifier visuellement les motifs et le clipping, la transparence distincte AGPC, et le retour AMOS après trois écrans.

Attendu : RESULT 1, ERR 0, VERDICT PASS, PIXELS 126, REFUSALS 39, SWAPS 6, CAPTURES 6, DRAWS 57, CASES 6, CLOSE_RETURNED 3. Chip/Fast deltas tracés avant ouverture des journaux, sans exiger zéro comme critère de verdict.

Mire AGPC incorporée : payload et nom exacts de G015_A28_AGPC_LOW_BANK10.ABK existante ; pen 0 opaque sous alpha visible, pen 1 masqué si alpha absent. FICON8/FICHIP8 construits en mémoire ; trois couples (16/4,4/16,4/4) ; PF2 figé après Swap, PF1 continue. Visuel : motifs PF1 à gauche et PF2 à droite, clipping aux bords.
[Rapport G3C2](../../docs/M21_G3C2_CACHE_2026-12-30.md) ; [G3C1 validé archivé](../passed/M21_G3C1_CBLOCK.asc).

**Résultats du 30/12/2026** : [Runtime](../../docs/evidence/M21_G3C2_RUNTIME_2026-12-30.TXT) et [Compiler](../../docs/evidence/M21_G3C2_COMPILED_2026-12-30.TXT) PASS, compteurs attendus exacts, CHIP/FAST delta 0 chacun, aucun problème graphique signalé par l'auteur.
