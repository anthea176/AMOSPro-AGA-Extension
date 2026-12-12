# Alpha.19 — qualification transversale G2–G6

**12/12/2026 — Runtime B V1 : FAIL ERR260.** Journal auteur `G6_TEST_RUNTIME.TXT`, PRG_STATE 1, RESULT 0, CLEAN_ERR 0, OPENED 2, CLOSED 2 ; MODES 1, IFF_OK 1, ICON_OK 2, CBLOCK_OK 2, PIC_OK 2, C2P_OK 2, BATCH_OK 2, BOB_OK 1, SPR_OK 0, COP_OK 0. Chip 1791072 → 1791072 ; Fast 137792048 → 137772720 (-19328, cause non établie). Échec dans la séquence AGBO 640×256/2 couleurs ; appel fautif indéterminé. Les stages Sprite/Copper n'ont pas été atteints. Compiler C non demandé avant isolation. [ASC V1 exact](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/c5b27537743af5de5bf6fc968746659760e8277d/tests/current/G6_TRANSVERSAL.asc). Le SHA affiché dans le journal est celui attendu, pas une mesure de la Lib chargée.

**V2 diagnostic, même Lib alpha.19 et même campagne.** SOURCE_TAG G6_ALPHA19_TRANSVERSAL_V2 ; ASC 39042 octets SHA256 `68012c54eb21412d3d5f5a6484c34c8398617955a6afb38e00c2052b77a06f02`, blob `740f128e81ec2cd0af82725db7f9ae5161b0d085`. Les stages Bob 160–167, 260–267 et 360–367 distinguent sélection, Get, Blit, capture FICON/valeurs relues, Set/getters, Update, Swap et Off. Lecture bornée de l'entête AGBO et du premier plan capturé ; aucune modification des opérations de dessin, des conditions de refus ni des géométries. Un seul nouveau passage Runtime, conserver RAM:G6_TEST_RUNTIME.TXT ; ne pas relancer Compiler à ce stade. Lib, ABK, LAST_GOOD et sources natives inchangées.

## Identité et qualification

- [Lib unique](../../dist/AMOSPro_AGA.Lib) : **0.15.0-alpha.19**, 194888 octets, SHA256 `e447ba6dc039d7405eed1b7ba4f71a059214c832fc5eeeaf50db817d249fc3b7`, blob `94d1fb7e5bd8184a09cb7fb37aa829fdd90695b1`.
- [G6_TRANSVERSAL.asc](G6_TRANSVERSAL.asc) : 39042 octets, SHA256 `68012c54eb21412d3d5f5a6484c34c8398617955a6afb38e00c2052b77a06f02`, blob `740f128e81ec2cd0af82725db7f9ae5161b0d085`. Unique ASC actif.
- [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) : 8308 octets, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`, blob `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`, inchangée.
- LAST_GOOD P2d-L2b : 136708 octets, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, inchangée.

[Construction source d98c73d7](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48983748718/job/150662359624) : double reconstruction reproductible, 5977 contrôles groupés PASS (4150 Copper, 656 AGAPIC, 122 Batch, 68 palette, 14 Batch capacité, 967 Bob/Sprite). [Préflight exact cafb7d07](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48986588820/job/150671370648) : 21 routes sources supplémentaires byte-exact, AP20/ABI/PC16, préflight ASC exact, format de journal, garde CPU et signatures PASS. 118 noms/119 signatures/257 AP20, maximum d'unité 64042 octets, déplacement PC16 maximum 6390. Les tests CPU ont des services AMOS/Exec/graphics modélisés. Qualification source/CPU de la candidate de test PASS ; l'intégralité des suites historiques 20 jobs n'a pas été rejouée. B Runtime V1 FAIL (ERR260) ; V2 non exécuté. C vrai Compiler, D physique, interpréteur strict 0 et visuel NON TESTÉS.

Aucune coexistence publique Copper/Sprite RGB4, aucun RGB24 Copper, aucun Sprite exclusif. Les deux familles Copper et Sprite sont testées séparément. La limite des 64 Bobs persistants est conservée. L'analyse de la 257e banque AGBO reste ouverte et n'est pas couverte par ce banc.

## Exécution unique B puis C

WinUAE AGA, MC68020 minimum ; privilégier 68030/JIT ON pour ces essais fonctionnels, noter la configuration réelle (CPU, JIT, Chip/Fast, ROM, graphics.library). Installer c2p.library v1.9 dans LIBS:. Installer la Lib alpha.19 exacte dans APSystem et redémarrer AMOS. Mettre l'ASC et l'ABK dans le même dossier. Programme vierge, banques 11 à 17, 20, 24 et 29 libres. Aucun fichier RAM:G6_ALPHA19_FIXTURE.IFF préexistant.

1. Project → Merge ASCII : importer G6_TRANSVERSAL.asc. Set Buffer 200 est intégré.
2. Runtime, Prg State 1. Conserver RAM:G6_TEST_RUNTIME.TXT.
3. Compiler un nouvel exécutable avec la même Lib ; l'exécuter, Prg State -1. Conserver RAM:G6_TEST_COMPILED.TXT.

Le banc crée son petit ILBM RAW 17×3×1, contrôle ses 51 pixels et la sentinelle. Il ouvre successivement 320×200/16 couleurs, 640×256/2 couleurs et 320×200/256 couleurs. Fast Icons (1 slot), CBlock, AGAPIC v2, palette, 513 Batch, C2P dynamique, Bob ID64, Sprite classique et liste Copper >62 instructions sont contrôlés. Les retours et oracles FICON vérifient le rendu planarisé ; observer également le Sprite et le dégradé Copper. Les modes réellement ouverts et le SDK réel sont à confirmer.

Attendus : MODES 3, IFF_OK 1, ICON_OK 3, CBLOCK_OK 3, PIC_OK 3, C2P_OK 3, BATCH_OK 3, BOB_OK 3, SPR_OK 1, COP_OK 1, OPENED 3, CLOSED 3, CLOSE_RETURNED 3, RESULT 1, ERR 0, CLEAN_ERR 0, VERDICT FUNCTIONAL_PASS_VISUAL_CONFIRMATION_REQUIRED. Conserver le premier STAGE fautif en cas d'échec, le journal et une capture ou observation du rendu. Les compteurs mémoire sont diagnostiques, pas une preuve d'absence de fuite universelle.

Le [banc historique alpha.14](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/1a538c20f85e303776ebdd98a896f054a404ea9c/tests/current/SPRITE_PUBLIC.asc) reste dans Git, sans nouvelle campagne ni duplication dans l'arborescence. [Preuves B/C historiques](../../docs/M19_S3A2_NATIVE_BC_2026-12-02.md). Aucune promotion LAST_GOOD ni release.
