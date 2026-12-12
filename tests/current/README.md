# Alpha.20 — qualification transversale G2–G6

**12/12/2026 — alpha.20 de TEST, correctif ERR262.** Lib canonique 194888 octets, SHA256 `24905aa5b62a9468d91ec6f46a674c3b11b8253f820599361595ceaadc68a33d`, blob `b86926c5ef2954ebdc304c02b1370e1cf10f88bf` ; 118 noms/119 signatures/257 AP20. [CI exacte](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48990212190), job 150682781237, source `263e4f4d5a8e77d013c410c22830625469dd10d5` : reproduction de l'ancien refus avant Blitter en 2 et 16 couleurs, dans les deux placements CPU ; réouverture, B7 et B8 actifs, refus des callbacks étrangers/mixtes, nettoyage Close/End PASS avec le correctif. 967 régressions Bob/Sprite rejouées PASS. Deux octets natifs modifiés (BSR public_blit_arm : $EE28 → $1964), quatre octets de version ; taille, tokens, autres unités et budgets inchangés. Construction alpha.19 [5977 contrôles](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48983748718) et [21 routes exactes](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48986588820) historiques ; les chemins hors changement restent identiques. ASC V3 `123aef89f45480ca5519efd51e7a195ed8675cb4055addaed1e196e7b6b7e429`, 39035 octets, blob `fde9cd379d353050298035099633a1ed82fc231c`, mêmes tests et diagnostics V2, seuls titre, SHA attendu, tag et nom du fichier IFF temporaire changent. B/C/D et visuel alpha.20 NON TESTÉS ; alpha.19 B FAIL ERR262. LAST_GOOD et ABK inchangées. Copper RGB24 et coexistence publique Copper/Sprite non intégrés ; pas de promotion ni release. Source : reconstruire alpha.19 à d98c73d7 avec le parent alpha.14 exact, puis appliquer le constructeur source `tools/m19_g6_bob_blit_end_source.py` de la CI ci-dessus. Ne pas relancer aveuglément les workflows historiques avec une autre Lib active.

## Identité et qualification

- [Lib unique](../../dist/AMOSPro_AGA.Lib) : **0.15.0-alpha.20**, 194888 octets, SHA256 `24905aa5b62a9468d91ec6f46a674c3b11b8253f820599361595ceaadc68a33d`, blob `b86926c5ef2954ebdc304c02b1370e1cf10f88bf`.
- [G6_TRANSVERSAL.asc](G6_TRANSVERSAL.asc) : 39035 octets, SHA256 `123aef89f45480ca5519efd51e7a195ed8675cb4055addaed1e196e7b6b7e429`, blob `fde9cd379d353050298035099633a1ed82fc231c`. Unique ASC actif, SOURCE_TAG G6_ALPHA20_TRANSVERSAL_V3.
- [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) : 8308 octets, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`, blob `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`, inchangée.
- LAST_GOOD P2d-L2b : 136708 octets, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, inchangée.

**Historique alpha.19 :** [V1 et V2, journaux résumés et banc exact](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/32f03e3d54d444a226652dbb3f21b71e9a835255/tests/current/README.md). Runtime V1 ERR260, V2 ERR262. Get AGBO 16×16×1 valide ; Blit RC 0 avant le Bob persistant. Chip stable ; baisse Fast non expliquée. Aucun Compiler C demandé sur cette candidate en échec. La cause reproduite en CPU est le callback B7/B8, non la profondeur.

Les tests CPU modélisent les services AMOS/Exec/graphics et le Blitter ; ils ne sont pas un Runtime ou un Compiler réel. 118 noms/119 signatures/257 AP20, maximum d'unité 64042 octets, déplacement PC16 AP20 maximum 6390. Les suites historiques intégrales n'ont pas toutes été rejouées. Les preuves B/C historiques restent propres à leurs binaires.

Aucune coexistence publique Copper/Sprite RGB4, aucun RGB24 Copper, aucun Sprite exclusif. Les deux familles Copper et Sprite sont testées séparément. La limite des 64 Bobs persistants est conservée. L'analyse de la 257e banque AGBO reste ouverte et n'est pas couverte par ce banc.

## Exécution unique B puis C

WinUAE AGA, MC68020 minimum ; privilégier 68030/JIT ON pour ces essais fonctionnels, noter la configuration réelle (CPU, JIT, Chip/Fast, ROM, graphics.library). Installer c2p.library v1.9 dans LIBS:. Installer la Lib alpha.20 exacte dans APSystem et redémarrer AMOS. Mettre l'ASC et l'ABK dans le même dossier. Programme vierge, banques 11 à 17, 20, 24 et 29 libres. Aucun fichier RAM:G6_ALPHA20_FIXTURE.IFF préexistant.

1. Project → Merge ASCII : importer G6_TRANSVERSAL.asc. Set Buffer 200 est intégré.
2. Runtime, Prg State 1. Conserver RAM:G6_TEST_RUNTIME.TXT.
3. Seulement après PASS Runtime complet, compiler un nouvel exécutable avec la même Lib ; l'exécuter, Prg State -1. Conserver RAM:G6_TEST_COMPILED.TXT.

Le banc crée son petit ILBM RAW 17×3×1, contrôle ses 51 pixels et la sentinelle. Il ouvre successivement 320×200/16 couleurs, 640×256/2 couleurs et 320×200/256 couleurs. Fast Icons (1 slot), CBlock, AGAPIC v2, palette, 513 Batch, C2P dynamique, Bob ID64, Sprite classique et liste Copper >62 instructions sont contrôlés. Les retours et oracles FICON vérifient le rendu planarisé ; observer également le Sprite et le dégradé Copper. Les modes réellement ouverts et le SDK réel sont à confirmer.

Attendus : MODES 3, IFF_OK 1, ICON_OK 3, CBLOCK_OK 3, PIC_OK 3, C2P_OK 3, BATCH_OK 3, BOB_OK 3, SPR_OK 1, COP_OK 1, OPENED 3, CLOSED 3, CLOSE_RETURNED 3, RESULT 1, ERR 0, CLEAN_ERR 0, VERDICT FUNCTIONAL_PASS_VISUAL_CONFIRMATION_REQUIRED. Conserver le premier STAGE fautif en cas d'échec, le journal et une capture ou observation du rendu. Les compteurs mémoire sont diagnostiques, pas une preuve d'absence de fuite universelle.

Le [banc historique alpha.14](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/1a538c20f85e303776ebdd98a896f054a404ea9c/tests/current/SPRITE_PUBLIC.asc) reste dans Git, sans nouvelle campagne ni duplication dans l'arborescence. [Preuves B/C historiques](../../docs/M19_S3A2_NATIVE_BC_2026-12-02.md). Aucune promotion LAST_GOOD ni release.
