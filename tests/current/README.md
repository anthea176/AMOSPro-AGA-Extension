# M21-G3D — alpha.47G3D TEST

- Lib unique [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib), 260008 octets, SHA256 `e71bd05c87c41de36219a2fa7dcb94cd478c33423d65bd6473cae9a010d5c73f`, MC68020+.
- ASC unique [M21_G3D_BATCH.asc](M21_G3D_BATCH.asc), SHA256 `6706720e9e4c7275040c2d5690bbb98f2983f34fccec587ab12590fa5a0ef9bf`.
- Gate A source CI 11/11 PASS ; B/C et visuel auteur PASS ; D non testé. LAST_GOOD alpha.28 intacte.

1. Installer la Lib exacte dans APSystem et redémarrer AMOS. AGA/68020 minimum ; idéalement A1200 PAL cycle-exact, sans JIT. Banques 21 à 26 libres ; aucun ABK externe ni autre extension requis.
2. Project -> Merge ASCII. Lancer en Runtime (Prg State 1), récupérer `RAM:M21_G3D_RUNTIME.TXT`.
3. Compiler le même ASC **sans Include Error Messages**, lancer l'exécutable neuf (Prg State -1), récupérer `RAM:M21_G3D_COMPILED.TXT`.
4. Vérifier visuellement les motifs PF1 à gauche, PF2 à droite, clipping, absence de corruption et retour AMOS après trois écrans.

Attendu : RESULT 1, ERR 0, VERDICT PASS, PIXELS 54, REFUSALS 36, SWAPS 6, BATCHES 9, CASES 6, CLOSE_RETURNED 3. Chip/Fast deltas tracés avant ouverture des journaux ; zéro souhaité, non imposé dans le verdict.

Mire autonome AGAPIC v1/v2 et FICON8 : trois couples 16/4, 4/16, 4/4 ; ordre des quatre dessins, opaque/masqué, clipping, refus structurels sans dessin, échec tardif volontaire sur banque 26 absente (fond reconstruit avant Swap), PF2 figé après publication, PF1 continue.
[Rapport G3D](../../docs/M21_G3D_BATCH_2026-12-30.md) ; [G3C2 validé archivé](../passed/M21_G3C2_CACHE.asc).

**Résultats du 30/12/2026** : [Runtime](../../docs/evidence/M21_G3D_RUNTIME_2026-12-30.TXT) et [Compiler](../../docs/evidence/M21_G3D_COMPILED_2026-12-30.TXT) PASS, compteurs exacts, CHIP/FAST delta 0 chacun, aucune corruption signalée par l'auteur. G3D et G3 fonctionnellement clos ; ASC conservé jusqu'à la prochaine bascule autorisée.
