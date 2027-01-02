Warning: truncated output (original token count: 262123)
Total output lines: 3444

# Reprise actuelle — AMOSPro AGA Extension

**02/01/2027 — alpha.62G5C1B A/B/C PASS, RAS auteur.** 4 cas, 12 captures, 20 refus, 4 closes, Chip/Fast 0 ; CI post-bascule 30/30. [Preuves et SHA](M21_G5C1B_AGSP_CAPTURE_2027-01-01.md). D non testée. Lib, ASC, LAST_GOOD et archives conservés. NEXT : [G5C2a2 source/CPU PASS 248](M21_G5C2A_QUALIFICATION_2027-01-02.md), OS B/C 48/48 RAS ; G5C2a2 CI PASS ; G5C2p banc de qualification proposé (base impaire 32, paire 16 inchangée, pas de DB ni DMA) avant G5C2b. Ne pas livrer de binaire non qualifié.

**01/01/2027 — G5C1a A/B/C PASS, visuel RAS auteur.** Runtime 1 et Compiler -1 : RESULT 1 ERR 0 STAGE 50, CASES 4, EDITS 20, REFUSALS 20, CLOSE_RETURNED 4, CHIP/FAST delta 0. [Preuves brutes et limites](M21_G5C1A_AGSP_METADATA_2027-01-01.md). CI post-bascule 14/29 PASS, 15 appels au vérificateur historique G5B4 corrigés ; CI corrigée 17/17 PASS. D non testée. NEXT : [G5C1b source autorisée alpha.62](M21_G5C1B_AGSP_CAPTURE_2027-01-01.md), Gate A à établir ; aucun binaire candidat installé. Lib active alpha.61G5C1A, LAST_GOOD, ASC, Mixed Depth et archives intacts.

**01/01/2027 — alpha.61G5C1A TEST active (accord auteur).** [Gate A 13/13 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53188442756), [reçu exact PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53191716483), 277044 o SHA256 `1dd83f629b5ff580071df691f68d60fe3edcbb22c8a6e08041bcf25c192b94da`, blob `67f70eaeb10a5ea41eb4861108d62774d03d4be9`, 126 noms / 127 signatures / 283 AP20. G5B4 validé archivé byte-exact. LAST_GOOD, Mixed Depth et archives existantes intacts. ASC unique `M21_G5C1A_AGSP_BANK.asc`, Runtime et Compiler sans Include Error Messages ; B/C/visuel/D à établir. [Preuves G5C1a](M21_G5C1A_AGSP_METADATA_2027-01-01.md).

**01/01/2027 — Audit G5C1 AGSP terminé, contrat à valider.** CI de correction G5B4 verte (documentation et politiques CPU). [Matrice native, coûts et contrat](M21_G5C1_AGSP_BANK_AUDIT_2027-01-01.md). Proposition G5C1a : 6 opérations de banque sans DMA ; G5C1b : capture PF1/PF2 séparée. Palette AGSP = lecture RGB24 locale, pas ColorMap. Groupes 203/280 : 34668/55490 o. NEXT : accord explicite G5C1a avant code, puis Gate A ; Lib alpha.60G5B4, LAST_GOOD, ASC, Mixed Depth et archives intacts. D non testée.

**01/01/2027 — G5B4 A/B/C PASS, visuel RAS auteur.** Runtime 1 et Compiler -1 : RESULT 1 ERR 0 STAGE 50, CASES 4, EDITS 12, REFUSALS 36, PIXELS 12, SWAPS 4, CLOSE_RETURNED 4, CHIP/FAST delta 0. [Preuves brutes et limites](M21_G5B4_BANK_EDIT_2027-01-01.md). CI post-bascule 27/28 PASS, seul contrôle roadmap (9008 caractères) corrigé, nouvelle CI à relever. D non testée. NEXT : audit et contrat G5C sprites matériels avant code. Lib active, LAST_GOOD, ASC courant, Mixed Depth et archives existantes intacts.

**01/01/2027 — alpha.60G5B4 TEST active (accord auteur).** Gate A [23/23 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53156442568), [reçu exact PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53158954174), 273384 o SHA256 `01e59d6344dbdf820ec3297feda0ef1664d0d65b66110b93e034f724b157eaef`, blob `59cf17b4d85850df9ad40aee58565c9b4183d250`, 126 noms / 127 signatures / 283 AP20. G5B3c2 validé archivé byte-exact. LAST_GOOD, Mixed Depth et archives existantes intacts. ASC unique `M21_G5B4_BANK_EDIT.asc`, Runtime et Compiler sans Include Error Messages ; B/C/visuel/D à établir. [Preuves G5B4](M21_G5B4_BANK_EDIT_2027-01-01.md).

**01/01/2027 — G5B3c2 A/B/C PASS, visuel RAS auteur.** CI post-bascule 27/27 PASS ;
Runtime 1 et Compiler -1 : RESULT 1, ERR 0, STAGE 50, PASS 5, CASES 4,
SLOTS 4, REFUSALS 24, AUTO 32, PIXELS 8, SWAPS 64, CLOSE_RETURNED 4,
CHIP/FAST delta 0. [Preuves brutes et limites](M21_G5B3C2_BOB_AUTO_UPDATE_2027-01-01.md).
D non testée. [Audit résiduel G5](M21_G5_REMAINING_ROUTES_AUDIT_2027-01-01.md) :
20/22 Bob raccordées, Del/Ins Bob et les 18 noms Sprite (19 signatures)
restent refusés en DPF. NEXT : contrat G5B4 édition AGBO à approuver,
puis G5C par étapes ; aucun code ni bascule autorisés. Alpha.59,
LAST_GOOD, ASC actif, Mixed Depth et archives inchangés.

**01/01/2027 — alpha.59G5B3C2 TEST active (accord auteur).** Gate A source [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53126596808), reçu exact [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53127460998) ; 272340 o, SHA256 `fd0775cf134623001756c5fbd77d53d940d3c3e7d7b71323a6fb109b4f935481`, blob `c802c470c79d9ee226c0545357d4e8d641953388`, 126 noms / 127 signatures / 283 AP20. G5B3c1 validé archivé byte-exact. LAST_GOOD alpha.28, Mixed Depth et archives existantes intacts. ASC unique `M21_G5B3C2_AUTO_UPDATE.asc` ; Runtime et Compiler sans Include Error Messages, B/C/visuel/D à établir. CI post-bascule 27/27 PASS ([commit 68a0dfe8fb5826ba2fe463bcb4f4faa3959372ce](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/68a0dfe8fb5826ba2fe463bcb4f4faa3959372ce), [G5B3c2 CPU](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53127846219)). [Preuves](M21_G5B3C2_BOB_AUTO_UPDATE_2027-01-01.md).

**01/01/2027 — G5B3c2 Gate A ciblée PASS.** [CI 53126596808](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53126596808) sur source 8ddb8083d211f5e8bf44881389b73369ac9cccff ; double build exact alpha.59G5B3C2 272340 o (+392), SHA256 `fd0775cf134623001756c5fbd77d53d940d3c3e7d7b71323a6fb109b4f935481`, groupe 280 de 54442 o (+390), 126 noms / 127 signatures / 283 AP20. CPU 12 cas Auto Update et régressions collision, Flip, Planes, ordre/clip, rendu, objets, Bank Free, Mask, Scroll PASS. [Preuves](M21_G5B3C2_BOB_AUTO_UPDATE_2027-01-01.md). CI globale 22/23 PASS, seul échec documentaire corrigé par 53126838341 PASS. B/C/D non exécutées. Alpha.58 active, LAST_GOOD, ASC actif, Mixed Depth et archives protégés. NEXT : accord distinct pour bascule TEST et reçu exact.

**01/01/2027 — G5B3c2 candidate source autorisée.** [Contrat validé et source](M21_G5B3C2_BOB_AUTO_UPDATE_2027-01-01.md) : mode Auto Update PF1 DB Safe, fraîcheur indépendante des snapshots READY, +8 o owner, 5 routes, aucune nouvelle commande. Préflight ASC strict PASS, syntaxe Python et 9 self-tests CPU-policy PASS local. CI native/build à établir ; alpha.58 inchangée, LAST_GOOD, ASC actif, Mixed Depth et archives protégés. NEXT : CI Gate A et reçu exact, puis accord distinct pour bascule TEST ; B/C/D non exécutées.

**01/01/2027 — G5B3c1 A/B/C PASS, visuel RAS auteur.** CI post-bascule 26/26 PASS. Runtime et Compiler : RESULT 1, ERR 0, STAGE 40, 4 cas, 8 slots, 24 refus, 64 modes, 400 requêtes, 16 swaps, 4 Close, CHIP/FAST delta 0. [Preuves et journaux bruts](M21_G5B3C1_BOB_COL_2027-01-01.md). D non testée. NEXT : [audit G5B3c2 Auto Update](M21_G5B3C2_BOB_AUTO_UPDATE_AUDIT_2027-01-01.md) ; distinguer snapshots READY anciens/frais et contrat à valider avant implémentation. Lib alpha.58, LAST_GOOD, ASC actif, Mixed Depth et archives inchangés.

**01/01/2027 — alpha.58G5B3C1 TEST active (accord auteur).** Gate A source PASS, 271948 o, SHA256 `ba19b344ad0b7af4e2207c14d8380c6cb735cd13e978c2674d461f7f2495c319`, 126 noms / 127 signatures / 283 AP20 ; B/C/D à établir. G5B3b2 validé archivé byte-exact. LAST_GOOD alpha.28, Mixed Depth et archives existantes intacts. ASC unique `M21_G5B3C1_COLLISION.asc` ; Runtime et Compiler sans Include Error Messages. [Preuves G5B3c1](M21_G5B3C1_BOB_COL_2027-01-01.md).

**01/01/2027 — G5B3b2 A/B/C PASS, visuel RAS auteur.** CI post-bascule 25/25 PASS. Runtime et Compiler : RESULT 1, ERR 0, 4 cas, 256 slots, 24 refus, 16 modes, 40 swaps, 4 closes, CHIP/FAST delta 0. [Preuves](M21_G5B3B2_BOB_FLIP_2027-01-01.md). D non testée. NEXT : [audit G5B3c1](M21_G5B3C1_BOB_COL_AUDIT_2027-01-01.md) ; contrat à valider, aucun code. Alpha.57 active/LAST_GOOD/ASC/Mixed Depth/archives inchangés.

**01/01/2027 — alpha.57G5B3B2 TEST active, accord auteur.** [Contrat et preuve](M21_G5B3B2_BOB_FLIP_2027-01-01.md) ; [Gate A native](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53056216208) 20/20 PASS, 271268 o, SHA256 `355fac7362e4f639ff9435fdd3bbf5d155746631c4cc2dfaa5348e04f1dbd6bd`, 126 noms / 127 signatures / 283 AP20 ; B/C/D à établir. ASC unique `M21_G5B3B2_FLIP.asc`, Runtime et Compiler sans Include Error Messages. G5B3b1 validé archivé à l’identique ; LAST_GOOD, Mixed Depth et archives existantes intacts.

**01/01/2027 — G5B3b1 B/C PASS sur alpha.56G5B3B1 ; examen visuel sans anomalie observée.** CI post-bascule `d7d862a1b5a588770000d3ee4df21da44c2a4948` : 23/24 PASS, [G5B3b1 CPU](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53054049293) PASS ; seul [workflow documentation](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53054048919) en échec, omission G5B3B1_SHA dans le vérificateur de filiation alpha26 (corrigée, nouvelle CI à relever). Runtime Prg State 1 et Compiler -1 : SOURCE_TAG M21_G5B3B1_V1, VERSION 0.15.0-alpha.56G5B3B1, CPU_ATTNFLAGS 32823, RESULT 1, ERR 0, STAGE 40, PASS 5, CASES 4, SLOTS 256, REFUSALS 24, MODES 24, SWAPS 56, CLOSE_RETURNED 4, VERDICT PASS, CHIP_DELTA 0, FAST_DELTA 0. [RUNTIME](evidence/M21_G5B3B1_RUNTIME_2027-01-01.TXT) SHA256 `a7f8544518d513b516bbe8b6c53dfa82e617980dbad852a2737460ceeaa75839` ; [COMPILED](evidence/M21_G5B3B1_COMPILED_2027-01-01.TXT) SHA256 `e203535bce23503de50b5535ea3646220b6954e89150996cd801765045e1c76b`. Journaux CRLF originaux. Vidéo fournie 37,25 s : inspection de 12 images réparties, superpositions, effacement et retour Workbench sans corruption observée ; pas une preuve image par image. Configuration CPU/fréquence/JIT, option Compiler sans Include Error Messages non vérifiable par le log, SHA in-RAM, D, strict0, timing et endurance non établis. Lib active, LAST_GOOD, ASC actif, Mixed Depth et archives préexistantes inchangés. NEXT : contrat G5B3b2 Flip (hotspot/cache) à valider avant implémentation.

**01/01/2027 — Bascule TEST alpha.56G5B3B1 autorisée par l'auteur.** Gate A source CI 21/21 PASS (`e5b36badd9c88ce6af55423f9cc186aefceb2241`), [reçu exact](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53032045610) PASS ; 269924 o, SHA256 `ea63b6698a48799a608ce3f082a8e28f65379cc9b6b7a59bc45a21522195eb78`, blob `d1de3fb8f7fdbb7eb8d0729e6ce3a36a08a72f22`, 126 noms / 127 signatures / 283 AP20. G5B3a ASC byte-exact archivé ; [G5B3b1 seul banc actif](../tests/current/README.md). LAST_GOOD, Mixed Depth et archives préservés. B/C/visuel/D à établir, CI post-bascule à relever.

**31/12/2026 — G5B3b1 Gate A ciblée PASS.** Commit source `e5b36badd9c88ce6af55423f9cc186aefceb2241`, [CI 53031220978](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53031220978) : parent alpha.55 exact, deux reconstructions alpha.56G5B3B1 identiques, 269924 o (+136), SHA256 `ea63b6698a48799a608ce3f082a8e28f65379cc9b6b7a59bc45a21522195eb78`, groupe 280 de 52028 o (+134, réserve brute 13506 o). CPU 32 cas G5B3b1, 8 G5B3a, 8 G5B2, 8 G5B1 integration, 8 G5A2 integration, 32 G5A1, scroll 208 IRQ/32 Open-Close/8 AP20/400 fields 200 swaps PASS. Aucun binaire candidat versionné ; lib active, LAST_GOOD, banc courant et archives intacts. NEXT : vérifier CI globale, accord distinct de bascule TEST ; B/C/D non exécutées.

**31/12/2026 — G5B3b1 candidate source (accord auteur).** [Contrat et preuve](M21_G5B3B1_BOB_PLANES_2026-12-31.md), route Bob Planes PF1 DB seulement, owner +64 o, scratch +256 o, pile +4 o, pas de Chip ajouté, aucun token. Alpha.56G5B3B1 non installée, SHA/build/CPU CI à établir ; préflight ASC proto, génération peintres et politique CPU PASS localement. Alpha.55G5B3A reste active, LAST_GOOD, banc courant, Mixed Depth et archives protégés. NEXT : CI, preuve reconstruction et accord distinct pour bascule TEST. Flip/hotspot non modifié.

**31/12/2026 — G5B3a A/B/C et visuel PASS sur alpha.55G5B3A.** Auteur : « ras ». CI post-bascule `a13afb673e432a447fcc21c84f59ad8623a37e55` 23/23 PASS ([G5B3a CPU](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53028606516)). Runtime Prg State 1 et Compiler -1 (protocole sans Include Error Messages). Dans les deux journaux SOURCE_TAG M21_G5B3A_V1, VERSION 0.15.0-alpha.55G5B3A, CPU_ATTNFLAGS 32823, RESULT 1, ERR 0, STAGE 40, PASS 5, CASES 4, SLOTS 256, REFUSALS 12, MODES 16, SWAPS 40, CLOSE_RETURNED 4, VERDICT PASS, CHIP_DELTA 0, FAST_DELTA 0. [Runtime](evidence/M21_G5B3A_RUNTIME_2026-12-31.TXT) SHA256 `4478b21d5028e696e507a5c3861e7f188bcdecc6ec45ab24c58a8827e1497216` ; [Compiler](evidence/M21_G5B3A_COMPILED_2026-12-31.TXT) SHA256 `e6bde3c2e32dc0e7175dc683538f96562a4403500d7ac31fd679d37abb54e636`. Journaux CRLF originaux, reçus (3) ; config exacte CPU/fréquence/JIT et matériel non précisés, pas de SHA in-RAM, strict0, D, timing ni endurance établis. Lib active, LAST_GOOD, banc actif, Mixed Depth et archives inchangés. NEXT : [audit G5B3b et suite](M21_G5B3B_PLANES_FLIP_AUDIT_2026-12-31.md), proposition Planes seul à valider avant implémentation ; Flip requiert décision hotspot et cache.

**31/12/2026 — Bascule TEST alpha.55G5B3A autorisée par l'auteur.** Gate A source [18/18 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53027445986) sur `ef85b28ac3a5bf4d78b640d077e183a44e338e2f`, reconstruction double exacte, 269788 o SHA256 `dd42281c4325c442d2d16820fbc13ea575d12e194986be79e87a0031c3f1204d`, blob `3397ccfb4fecce149325d00b0b59d729726a304e`. Reçu de reconstruction CI [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53028116302). ASC unique M21_G5B3A_ORDER_CLIP.asc SHA256 `be42269fece63aba837426afc77fd6c5a2c7b2806c83641d270cc03086fda6b8`, proto identique ; G5B2 validé archivé byte-identique. LAST_GOOD, Mixed Depth et archives préexistantes inchangés. NEXT : B Runtime, C Compiler sans Include Error Messages et visuel ; D non exécutée. [Protocole](../tests/current/README.md).

**31/12/2026 — G5B3a source candidate (accord auteur).** [Contrat et preuve](M21_G5B3A_BOB_ORDER_CLIP_2026-12-31.md) : deux routes Bob Priority/Limit PF1 DB, ordre 0..3, limites global/ID et peintre clippé source MC68020, owner +1044 o, scratch +1024 o, pas de Chip fixe/token. Génération peintre, syntaxe Python, préflight ASC proto et politique CPU PASS localement ; candidate alpha.55G5B3A non installée, SHA/build/CPU CI à relever, B/C/D non exécutées. Alpha.54G5B2 reste active, LAST_GOOD, ASC courant, Mixed Depth et archives protégés. NEXT : attendre CI puis décision distincte de bascule TEST.

**31/12/2026 — G5B2 A/B/C et visuel PASS sur alpha.54G5B2.** Auteur : « ras ». Runtime `Prg State 1`, Compiler `-1` (protocole sans Include Error Messages). Dans les deux logs SOURCE_TAG M21_G5B2_V1, VERSION 0.15.0-alpha.54G5B2, CPU_ATTNFLAGS 32823, RESULT 1, ERR 0, STAGE 40, PASS 5, CASES 4, SLOTS 256, REFUSALS 24, SWAPS 256, CLOSE_RETURNED 4, VERDICT PASS, CHIP_DELTA 0, FAST_DELTA 0. [Runtime](evidence/M21_G5B2_RUNTIME_2026-12-31.TXT) SHA256 `629e71b44e995a9e01a61d2d5c07560fe2b1a5a9b91f12ad045f87e679f45156` ; [Compiler](evidence/M21_G5B2_COMPILED_2026-12-31.TXT) SHA256 `80806fab2b6e869ad43a1c8b36228105f91c6871bec669b5ba2eaa807ffd5e58`. Journaux CRLF originaux, config exacte (CPU/fréquence/JIT) non déclarée ; pas de preuve SHA in-RAM, strict0, D, timing ou endurance. CI bascule `c9fd8986c0680aae5773761cc8d7161183655a7e` 21/22 : [échec documentaire](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53016636795) (alpha.54 non reconnue par la liste historique), tous les contrôles natifs PASS. Correctif de la liste de deux vérificateurs alpha26, sans relâcher la vérification d’ascendance, CI du correctif à relever. Lib active, LAST_GOOD, ASC courant et archives intacts. NEXT : [audit des routes G5 restantes](M21_G5_RESIDUAL_ROUTES_AUDIT_2026-12-31.md), proposition G5B3 à valider avant implémentation.

**31/12/2026 — Bascule TEST alpha.54G5B2 autorisée par l'auteur.** Gate A source 18/18 PASS sur `02801b20f8b245146b33c5e5c62d551cffcc3d4c` ([CI G5B2](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53014666183)), double reconstruction exacte, 266480 o SHA256 `8d360bd430d751e0f7c53232c95fd2b2be5d0763185687af633cf0d1984c46f2`, blob `7bfe8506be81fcf2fa38cd15247caea3f5008315`. ASC unique M21_G5B2_RENDER.asc SHA256 `32c3730197dddd246c67805f80c780342f953376733abb980dff74ad36744107`, proto identique ; G5B1 validé archivé byte-identique, Lib antérieure dans Git. LAST_GOOD, Mixed Depth et archives préexistantes inchangés. NEXT : B Runtime, C Compiler sans Include Error Messages et visuel, D/strict0 et timing non testés. [Protocole](../tests/current/README.md).

**31/12/2026 — G5B2 candidat source alpha.54G5B2, accord auteur.** [Contrat et preuve source](M21_G5B2_BOB_RENDER_2026-12-31.md) : Draw/Clear/Update PF1, sauvegarde par page, 19 gardes d'écriture, 64 objets, 266480 o SHA256 `8d360bd430d751e0f7c53232c95fd2b2be5d0763185687af633cf0d1984c46f2`, tests CPU 8 cas et régressions locales PASS, banc proto séparé. NEXT : vérifier reconstruction double et CI, compléter preuves A si nécessaire, puis accord distinct pour bascule TEST Runtime/Compiler sans Include Error Messages. Lib active alpha.53G5B1, LAST_GOOD, banc actif, Mixed Depth et archives intacts. Pas de binaire versionné.

**31/12/2026 — Audit G5B2 et correction CI Mixed Depth.** Correctif `a18c8fda6f3292e1cdbb9deb2654b8d8c9bddc21`, reconstruction locale alpha.34 exacte PASS, CI historique [Line/Quad](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52966153624) PASS ; 5/5 CI du correctif et CI documentaire de l'audit PASS. [Contrat G5B2](M21_G5B2_BOB_RENDER_AUDIT_2026-12-31.md) : trois routes Draw/Clear/Update actuellement refusées ; proposition de deux sauvegardes par page PF1 détachée, gardes de phase, préflight, dirty rect et rollback/close. MC68020, budget prévisionnel +2–5 Kio natifs, pas de token. NEXT : accord auteur avant code. Lib active alpha.53G5B1, LAST_GOOD, ASC et archives intacts.

**31/12/2026 — G5B1 B/C et visuel auteur PASS (alpha.53G5B1).** Runtime Prg State 1 et Compiler -1 : 4 cas, 256 slots, 36 refus, 4 swaps/fermetures, ERR 0, Chip/Fast delta 0 dans les deux modes. D/strict0 et timing non testés. CI G5B1 PASS ; après bascule 19/21 initialement, doc réparée 2/2 PASS, contrôle historique Line/Quad/Mixed Depth à adapter à la nouvelle lignée (pas un FAIL natif G5B1). [Preuves](M21_G5B1_BOB_OBJECTS_2026-12-31.md). Lib active, LAST_GOOD, ASC et archives inchangés. NEXT : correction du vérificateur historique sur accord auteur, puis contrat G5B2 avant implémentation.

**31/12/2026 — Bascule TEST alpha.53G5B1 autorisée par l’auteur.** Gate A : les 15 workflows techniques de la source PASS, CI native et politique corrigées 2/2 PASS ([run](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52963239596)), doc PASS. 264280 o SHA256 `00bd6d09820cba97784adb3537dbc696ff02f37b70d0a133486c0d084676d57e`, blob `094d27addd6a1bd541ded633e6718328ca5338f8`. ASC unique M21_G5B1_OBJECTS.asc SHA256 `e5e92ad533cffdb3a9ec15d71d53efcf0738f56834972ee1c68db49ad2718d52` ; G5A2 archivé byte-identique, LAST_GOOD et archives préexistantes inchangés. NEXT : B Runtime, C Compiler sans Include Error Messages et visuel, D/strict0 non testés. [Protocole](../tests/current/README.md).

**31/12/2026 — G5B1 Gate A ciblée PASS.** Candidate alpha.53G5B1 non installée, SHA256 `00bd6d09820cba97784adb3537dbc696ff02f37b70d0a133486c0d084676d57e`. [CI native/intégration PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52963239596), [politique livraison PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52963239561) sur `083e7ff15bee42caf1855340a0eb992f071c3993`. Banc candidat byte-identique dans tests/proto/m21_g5b ; Lib active alpha.52G5A2, LAST_GOOD, banc actif et archives intacts. NEXT : autorisation distincte pour bascule TEST après revue des autres régressions CI. B/C/D non exécutées.

**31/12/2026 — G5B1 source candidate alpha.53G5B1, aucune bascule.** Contrat auteur approuvé. 264280 o SHA256 `00bd6d09820cba97784adb3537dbc696ff02f37b70d0a133486c0d084676d57e`, 8 cas CPU exacts et 32 cas G5A2 PASS, double build identique, préflight ASC PASS. [Contrat et preuves](M21_G5B1_BOB_OBJECTS_2026-12-31.md). Lib active alpha.52G5A2, ASC actif, LAST_GOOD et archives conservés. NEXT : CI source/intégration, puis autorisation distincte pour bascule TEST ; B/C/D non exécutées.

**31/12/2026 — G5A2 clos fonctionnellement (alpha.52G5A2, ASC V2).** Runtime (Prg State 1), Compiler (-1) et visuel auteur PASS (« ras ») : 6 cas, 10 frees, 12 no-ops, 15 pixels, 6 refus, 4 swaps, 3 fermetures, 1 scrolling, ERR 0, Chip/Fast delta 0 dans les deux modes. [CI V2 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52952720647), 13/13 workflows. [Preuves](M21_G5A2_BOB_BANK_FREE_2026-12-31.md). D/strict0 et timing non testés. Lib active, ASC, LAST_GOOD et archives inchangés. NEXT : audit et contrat détaillé G5B, autorisation distincte avant code.

**31/12/2026 — G5A2 Runtime V1 FAIL, banc V2 corrigé (Lib inchangée).** CI post-bascule 20/20 PASS. ERR29 STAGE26 avant toute libération ; PF2 non publié, garde Scroll Start exige M21DB_PF2FRONT. V2 place le scroll après premier Swap, ajoute Swap actif ; préflight et vérificateur PASS. ASC SHA256 `cf964cfa8324ef34b75831827d562b091b081e212a83fb451ab23e1d052c1566`, SOURCE_TAG M21_G5A2_V2, SWAPS=4 attendu. [Preuve et correction](M21_G5A2_BOB_BANK_FREE_2026-12-31.md). NEXT : Runtime/Compiler sans Include Error Messages, visuel et logs. LAST_GOOD et archives inchangés.

**31/12/2026 — Bascule TEST alpha.52G5A2 autorisée.** [Gate A native CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52947749796), 15/15 workflows techniques PASS ; doc corrigée PASS. Lib 262848 o SHA256 `e4212bd7b673cbce3e34914c4857275c820eb208f4514cafb6d3a5f7e6610100` ; ASC unique M21_G5A2_BOB_BANK_FREE.asc SHA256 `9fb3eb6f9f856af800f5a189e0676b2246774a067d61f46903aa68c00d3d0969`, préflight strict PASS. G5A1 archivé bit-identique, LAST_GOOD et archives préexistantes inchangés. NEXT : B Runtime, C Compiler sans Include Error Messages, visuel et logs ; D/strict0 et timing non testés. [Protocole](../tests/current/README.md).

**31/12/2026 — G5A2 source candidate alpha.52G5A2, aucune bascule.** Contrat auteur approuvé ; double reconstruction 262848 o SHA256 `e4212bd7b673cbce3e34914c4857275c820eb208f4514cafb6d3a5f7e6610100` (+132 o fichier, +130 o natifs), 32 cas CPU exacts PASS. [Contrat et preuves](M21_G5A2_BOB_BANK_FREE_2026-12-31.md). Lib active alpha.51G5A1, ASC G5A1, LAST_GOOD et archives conservés. NEXT : CI source (intégration et régressions), puis autorisation distincte pour bascule TEST ; Runtime/Compiler sans Include Error Messages et visuel, D/strict0 et timing non testés.

**31/12/2026 — G5A1 clos fonctionnellement (alpha.51G5A1).** Runtime (Prg State 1), Compiler (-1) et visuel auteur PASS (« tous est bon ») : 6 cas, 9 retraits, 30 no-ops, 18 contrôles pixels, 3 refus, 3 swaps, 3 fermetures, ERR 0, Chip/Fast delta 0 dans les deux modes. [CI post-bascule G5A1 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52910755397), 19/19 workflows PASS. D/strict0 et timing non testés. [Preuves](M21_G5A1_BOB_MASK_2026-12-31.md). Lib active, ASC, LAST_GOOD, archives inchangés. NEXT : audit et contrat détaillé G5A2 libération explicite du cache par banque ; validation avant code.

**31/12/2026 — Bascule TEST alpha.51G5A1 autorisée après CI.** [Gate A native PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52910177340), 15/15 workflows source PASS sur `06b5cd8fcbb20c5691b85f98e6e9c140c957b504`. Lib 262716 o SHA256 `7f26ac53097fa657e1190e6507b4c1c701311a868a34eeeb6c89c101f9393de2` ; ASC unique M21_G5A1_BOB_MASK.asc SHA256 `625a87f979800d0a04e18c62ec022576e6873303629526a6a9d65587ffa9219e`, préflight strict PASS. G4B2 archivé bit-identique, LAST_GOOD et archives préexistantes inchangés. NEXT : B Runtime, C Compiler sans Include Error Messages, visuel et logs ; D/strict0 et timing non testés. [Protocole](../tests/current/README.md).

**31/12/2026 — G5A1 source candidate alpha.51G5A1, aucune bascule.** Contrat autorisé ; double reconstruction 262716 o SHA256 `7f26ac53097fa657e1190e6507b4c1c701311a868a34eeeb6c89c101f9393de2` (+40 o), A locale 32 combinaisons CPU et régressions G2/G3/G4/scroll PASS. [Contrat et preuves](M21_G5A1_BOB_MASK_2026-12-31.md). Lib active alpha.50G4B2, ASC G4B2, LAST_GOOD et archives inchangés. NEXT : CI source puis autorisation distincte pour bascule TEST G5A1 ; Runtime/Compiler sans Include Error Messages et visuel non testés, D/strict0 et timing non testés.

**31/12/2026 — G4B2 clos fonctionnellement (alpha.50G4B2).** Runtime (Prg State 1), Compiler (-1) et visuel auteur PASS (« tout est bon, aucun probleme gfx en runtime et compilé ») : 15 sélections, 24 textes, 13 refus, 6 swaps, 9 masques, 3 fermetures, ERR 0, deltas Chip/Fast 0 dans les deux modes. [CI G4B2 post-bascule PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52907732676) ; 18/18 workflows de la bascule PASS. D/strict0 et timing non testés. Lib active, ASC, LAST_GOOD et archives inchangés. NEXT : audit et contrat détaillé G5 Bobs et sprites matériels à valider avant code. [Preuves](M21_G4B2_BANKFONT_2026-12-31.md#clôture-bc-et-visuelle--31122026).

**31/12/2026 — Bascule TEST alpha.50G4B2 autorisée après CI.** [Gate A native PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52907038442), 14/14 workflows du commit source `6b48d32be5877624be61393e2ea58203edc95ef6` PASS. Lib 262676 o SHA256 `7c2d8931d94b88237d8a87a2fafc3176d2c131f74f5a44b26d397cc950fc04b0` ; ASC unique M21_G4B2_BANKFONT.asc SHA256 `68856b123a727f139fd320a3cd9e70322f2b1172f0eb2b0812e237469be34609`, préflight strict PASS, Hwarf1252S.abk déjà présent (copier dans RAM:). G4B1 archivé bit-identique, LAST_GOOD alpha.28 et archives préexistantes inchangées. [Protocole](../tests/current/README.md). NEXT : B Runtime, C Compiler sans Include Error Messages, visuel et logs ; D/strict0 et timing non testés.

**31/12/2026 — G4B2 source candidate alpha.50G4B2.** Contrat autorisé, A locale PASS : double reconstruction 262676 o SHA256 `7c2d8931d94b88237d8a87a2fafc3176d2c131f74f5a44b26d397cc950fc04b0`, 576 sélections/1216 refus/96 dessins CPU/1000 switches, régressions PASS. [Contrat, routes et preuves](M21_G4B2_BANKFONT_2026-12-31.md). Lib active alpha.49G4B1, LAST_GOOD, ASC et archives inchangés. NEXT : relever CI source puis autorisation séparée pour bascule TEST G4B2 ; B/C/visuel/D non testés.

**31/12/2026 — G4B1 clos fonctionnellement (alpha.49G4B1).** Runtime (Prg State 1), Compiler (-1) et visuel auteur PASS (« tous est bon ») : 24 sélections, 24 textes, 25 refus, 6 swaps, 12 masques, 3 fermetures, SIZE_DIFFS 3, ERR 0 et deltas Chip/Fast 0 dans les deux modes. [CI native G4B1 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52867047154) ; 16/17 workflows de la bascule PASS, seul [contrôle de longueur roadmap](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52867047215) en échec, réduit dans ce commit. D/strict0 et timing non testés. [Preuves](M21_G4B1_FONT_2026-12-30.md#clôture-bc-et-visuelle--31122026). Lib active, ASC, LAST_GOOD et archives inchangés. NEXT : contrat détaillé G4B2 BankFont à valider avant code.

**31/12/2026 — Bascule TEST alpha.49G4B1 autorisée sur main.** Gate A locale complète PASS ; recours exceptionnel autorisé à la Gate A locale comme G4A, GitHub CI encore en attente. Lib 261576 o, SHA256 `35013fab64ecf37dabbaea549fa673a5fc40e326ecb3725d2ee0393e84d45e3d` ; ASC unique `M21_G4B1_FONT.asc`, SHA256 `f2040798f008c4c9324eaceb444b73a22a1c29a11a67bb5f98ff4d1c33cb1fb1`, préflight strict PASS. G4A archivé bit-identique, LAST_GOOD alpha.28 et archives préexistantes inchangées. Prochaine étape B Runtime / C Compiler sans Include Error Messages, visuel et logs ; D non testée, G4B2 non engagé. [Protocole](../tests/current/README.md).

**30/12/2026 — G4B1 source alpha.49G4B1, aucune bascule.** [Contrat et preuves](M21_G4B1_FONT_2026-12-30.md) : 261576 o SHA256 `35013fab64ecf37dabbaea549fa673a5fc40e326ecb3725d2ee0393e84d45e3d` (+708 o), 320 sélections/896 refus/128 dessins, routes et cycle de vie PASS locaux ; CI à relever. Lib active alpha.48G4A, LAST_GOOD alpha.28, ASC G4A et archives intacts. B/C/visuel/D G4B1 non testés ; attendre autorisation distincte de bascule. G4B2 BankFont non engagé.

**30/12/2026 — G4A clos fonctionnellement ; G4B audit/contrat proposé.** alpha.48G4A active inchangée, Runtime/Compiler PASS (Prg State 1/-1 ; TEXTS 22, REFUSALS 49, SWAPS 6, MASKS 21, CLOSE_RETURNED 3, ERR 0, Chip/Fast delta 0), visuel auteur « aucun probleme gfx ». A locale PASS ; CI toujours en attente, D/strict0 non testés. [Preuves G4A](M21_G4A_TEXT_2026-12-30.md) ; [contrat G4B](M21_G4B_FONT_2026-12-30.md) : police commune DPF, B1 diskfont puis B2 BankFont, validation avant code natif. Lib active, LAST_GOOD, ASC G4A et archives inchangés.

**30/12/2026 — alpha.48G4A TEST : bascule autorisée, main uniquement.** [Contrat, routes et preuves](M21_G4A_TEXT_2026-12-30.md) : 260868 o, SHA256 `a2ae3bcc1cd8954e125c6bf60ae5b03eaba764a752c8268bd4cfb22c74c9ac8e`, Gate A locale complète PASS, deux builds identiques, CI GitHub bloquée (recours à la Gate A locale autorisé). ASC M21_G4A_TEXT.asc ; G3D archivé bit-identique, LAST_GOOD alpha.28 et autres archives intacts. B/C/visuel/D non testés ; Runtime puis Compiler sans Include Error Messages. G4B sélecteurs de police à étudier après qualification.

**30/12/2026 — alpha.47G3D active, M21-G3 clos A/B/C + visuel.** CI native G3D PASS ; 13/15 post-bascule, deux chaînages historiques corrigés, CI à relever. Runtime et Compiler PASS : 54 pixels, 36 refus, 9 Batch, 6 swaps, ERR 0, Chip/Fast delta 0 ; auteur « pas de corruption ». [Preuves](M21_G3D_BATCH_2026-12-30.md). LAST_GOOD, Lib et ASC intacts ; D non testé. Suite : audit G4 Texte et polices.

**30/12/2026 — G3D source candidat alpha.47G3D, pas de bascule.** 260008 o, SHA256 `e71bd05c87c41de36219a2fa7dcb94cd478c33423d65bd6473cae9a010d5c73f`. A locale PASS : 260 succès/1858 refus, double build et régressions. [Contrat et preuves](M21_G3D_BATCH_2026-12-30.md). CI à relever ; attendre accord explicite de bascule TEST/ASC. Lib alpha.46, LAST_GOOD, ASC et archives intacts. B/C/D non testés.

**30/12/2026 — G3C2 clos A/B/C + visuel, D non testé.** Runtime/Compiler PASS, aucun problème graphique, delta Chip/Fast nul. [Preuves et limites](M21_G3C2_CACHE_2026-12-30.md). Lib/ASC actifs inchangés, LAST_GOOD intacte. Suite : audit G3D Batch Blit avant contrat et validation.

**30/12/2026 — Bascule TEST G3C2 autorisée.** Alpha.46G3C2 active (259348 o, SHA256 `ec4fca29a35a34a6a9b331dca0e9fecbb0e7a52801d0ca8a47d4477fdcfadef9`), CI source PASS ; ASC unique M21_G3C2_CACHE.asc, préflight PASS. G3C1 archivé byte-exact. LAST_GOOD et archives existantes intacts. [Protocole B/C](../tests/current/README.md) : Runtime puis vrai Compiler sans Include Error Messages, visuel et logs. CI post-bascule à relever. D non testé.

**30/12/2026 — M21-G3C2 source candidat alpha.46G3C2 (aucune bascule).** Builder source et quatre routes caches 16×16, 259348 octets, SHA256 `ec4fca29a35a34a6a9b331dca0e9fecbb0e7a52801d0ca8a47d4477fdcfadef9`, A locale: double rebuild identique, 3328 succès / 2144 refus, régressions ciblées PASS. [Contrat et preuves](M21_G3C2_CACHE_2026-12-30.md). CI main à vérifier ; attendre validation explicite de la bascule et du banc ASC G3C2. Lib active alpha.45, LAST_GOOD, ASC, archives préservés.

**29/12/2026 — G3C1 clôturé fonctionnellement, auteur « ras ».** Alpha.45G3C1 inchangée, A CI 13/13 du commit `c1fcf67ae361067b236a66bd9d49d33e2f88aef3`, B Runtime (1) / C Compiler (-1) PASS : 18/18 cas, 477 pixels, 48 palettes, 86 refus, 6 swaps, 39 captures/18 recaptures, 21 Draw/19 Restore, 192 padding, 1 cross-PF, 3 Close, ERR 0 et deltas Chip/Fast 0 par mode. [Preuves et limites](M21_G3C1_CBLOCK_2026-12-29.md#clôture-fonctionnelle--29122026). D, strict0, timing et configuration détaillée non attestés. LAST_GOOD, ASC, Mixed Depth et archives intacts. NEXT : contrat G3C2 caches à valider avant code ; Bob Batch séparé. Aucune promotion.

**29/12/2026 — Bascule TEST alpha.45G3C1 autorisée par l’auteur.** 256596 o, SHA256 `2271e8b57090111a8dbb29f937f5872f21337972d2c108fcc669d29b1a0de83f`, blob `889854420a51a8c26ed95d3ad56297479b5c3724`, Gate A source 9/9 CI PASS sur `24e0c6d474a580c2c38b9d7e63a61e6de2870b85`. ASC unique `tests/current/M21_G3C1_CBLOCK.asc`, préflight strict PASS ; [protocole](../tests/current/README.md), [rapport](M21_G3C1_CBLOCK_2026-12-29.md). Ancien banc G3B et trois IFF conservés dans le commit source, preuves archivées intactes. LAST_GOOD alpha.28, Mixed Depth et archives inchangés. NEXT : B Runtime, C Compiler sans Include Error Messages, contrôle visuel cycle-exact et journaux RAM ; D non testée, G3C2 non engagé, aucune promotion.

**29/12/2026 — G3C1 source uniquement, contrat validé auteur.** [Rapport](M21_G3C1_CBLOCK_2026-12-29.md) : candidate alpha.45G3C1 256596 o, SHA256 `2271e8b57090111a8dbb29f937f5872f21337972d2c108fcc669d29b1a0de83f`, +2448 o, trois routes CBlock ; A locale ciblée PASS (1588 succès/2842 refus, régressions G3B/A/G2B/Scroll50, double build). CI du nouveau commit à relever. Lib active alpha.44G3B2, LAST_GOOD, ASC, IFF et archives inchangés. B/C/D et DMA réel non établis. NEXT : décision bascule TEST et banc G3C1 dédié ; G3C2/Bob Batch non implémentés. Compiler sans Include Error Messages.

**29/12/2026 — M21-G3C audit natif terminé, contrat à valider.** [Audit et matrice](M21_G3C_CBLOCK_CACHE_AUDIT_2026-12-29.md) : sept routes réellement bloquées (3 CBlock, F Icon, F Blit, F Icon Capture, Cache Blit), quatre routes banques G3A déjà compatibles ; Bob Batch séparé. Proposition G3C1 CBlock puis G3C2 caches. Base alpha.44G3B2 inchangée. Aucun code/bascule/ASC/LAST_GOOD/archive modifié, aucune Gate A/B/C/D nouvelle. Attente validation du contrat G3C1.

**29/12/2026 — M21-G3B1+B2 clôturés fonctionnellement, accord auteur « aucun » problème graphique.** Alpha.44G3B2 inchangée, Gate A 12/12 CI de bascule `8fff8aeb90866a02ffeb209dea17317d8b273a90`, B Runtime (Prg State 1), C compilé (-1) PASS : 80 pixels, 86 palettes, 16 refus, 4 swaps, 4 cas, 2 Close par mode, ERR 0, Chip/Fast delta 0. [Preuves G3B](M21_G3B2_IFF_2026-12-29.md#clôture-fonctionnelle--29122026). Strict0, D, timing et configuration WinUAE détaillée non documentés. LAST_GOOD, ASC, IFF et archives intacts. NEXT : audit G3C CBlocks et caches, Batch Blit à confirmer dans les dispatchers ; contrat à valider avant implémentation. Aucune promotion.

**29/12/2026 — Bascule TEST alpha.44G3B2 autorisée par l'auteur.** 254148 o, SHA256 `ffa8df245e167b007cb03d1b7bd9e461122c284d5d96d890280d2d6213ffd3b3`, blob `88fe0469bf7ebcf767c0d4487557c153f8be42c9`, Gate A source 8/8 CI PASS à `674824256636b45145333d8de3df52cb516bbe19`. Banc unique `tests/current/M21_G3B_RECT_IFF.asc` et trois IFF ; [protocole](../tests/current/README.md), [rapport](M21_G3B2_IFF_2026-12-29.md). B/C/D et visuel à établir, Compiler sans Include Error Messages. LAST_GOOD, Mixed Depth et archives intacts ; ancien G3A exact conservé dans Git. Aucun changement natif ni promotion.

**29/12/2026 — G3B2 alpha.44G3B2 source uniquement, accord auteur.** [Rapport](M21_G3B2_IFF_2026-12-29.md) : 254148 o, SHA256 `ffa8df245e167b007cb03d1b7bd9e461122c284d5d96d890280d2d6213ffd3b3`, A ciblée locale PASS (398 imports/488 refus, six comparaisons R2, régressions G3B1/A, G2B et Scroll50). Lib active alpha.42G3A2, LAST_GOOD, ASC et archives intacts. B/C/D, GFX et timing non testés. Prochain accord distinct : bascule candidate et banc groupé G3B1/B2, Compiler sans Include Error Messages.

**29/12/2026 — G3B1 alpha.43G3B1 source uniquement, accord auteur.** [Rapport](M21_G3B1_RECT_2026-12-29.md) : 252580 o, SHA256 `43ce245fce97e2abeb17a32219c9091e88f0ff33306e10855629ad81a4c2b0cf`, A locale PASS (834 opérations, G3A1/A2, G2B et Scroll50). Lib active alpha.42G3A2, LAST_GOOD, ASC et archives intacts. B/C/D et visuel G3B1 non testés, aucune bascule. NEXT : validation distincte [G3B2 IFF](M21_G3B_IFF_COPY_PATTERN_AUDIT_2026-12-29.md), puis banc unique après accord.

**29/12/2026 — G3A clôturé fonctionnellement (accord auteur, aucun problème gfx).** Alpha.42G3A2 inchangée, 4/4 cas, ERR 0, 2/2 Close dans les deux modes, Chip 0, Fast -1320/0 o ; ABK v1/v2 2048 pixels exacts et RLE identiques. [Preuves et limites](M21_G3A2_AGAPIC_2026-12-28.md#clôture-fonctionnelle--29122026). Activation CI 10/11, défaut historique de filiation alpha34 corrigé (reconstruction PASS locale), nouvelle CI à constater. LAST_GOOD, ASC et archives intacts. NEXT : [contrat détaillé G3B1/B2](M21_G3B_IFF_COPY_PATTERN_AUDIT_2026-12-29.md) à valider avant implémentation ; aucune bascule.

**28/12/2026 — Activation TEST alpha.42G3A2 autorisée.** 251192 o, SHA256 `81d6900ace34ac66261d143269897d03ee03a6f015ff88036caff41a1c175612`. CI source 6/6 PASS, documentation PASS, double build exact. [Rapport](M21_G3A2_AGAPIC_2026-12-28.md) ; [ASC courant](../tests/current/M21_G3A_AGAPIC.asc), G2 archivé byte-exact. LAST_GOOD alpha.28 et Mixed Depth intacts. NEXT : Runtime puis Compiler sans Include Error Messages, journaux G3 et contrôle visuel. B/C/D non établis, G3B non engagé.

**28/12/2026 — G3A2 source réalisée sur autorisation auteur.** [Rapport](M21_G3A2_AGAPIC_2026-12-28.md), alpha.42G3A2 251192 o, SHA256 `81d6900ace34ac66261d143269897d03ee03a6f015ff88036caff41a1c175612`, 9/9 routes source G3A. 384 roundtrips CPU, 248 cibles G3A1 et Scroll50 PASS local ; CI distante et B/C/D à établir. Lib active alpha.40G2B, LAST_GOOD, ASC G2, Mixed Depth et archives inchangés. NEXT : vérifier CI, demander bascule avant banc G3A, G3B sur accord séparé.

**28/12/2026 — G3A autorisé, G3A1 source (6/9 routes) :** [preuves et builder](M21_G3A1_BANKS_2026-12-28.md). Candidate alpha.41G3A1 248448 o, SHA256 `3a7e3ffd1095038440dceb24d6a0f469252d20fde7bed20e56db0e6ec167072f`, reconstruction exacte, 248 cibles CPU PASS, HWARF Scroll50 PASS ; pas de Gate B/C/D ni qualification complète des opérations. G3A2 à réaliser ; Lib active alpha.40G2B, LAST_GOOD, ASC, Mixed Depth et archives inchangés.

**28/12/2026 — M21-G2 clôturé fonctionnellement, accord auteur.** Alpha.40G2B : Gate A 9/9 CI du commit `0d24552afb13b8359bcd7bc73faf2107f905dcde` PASS, B Runtime (`Prg State=1`) et C Compiler (`-1`, sans Include Error Messages) PASS. Les deux journaux donnent RESULT 1, ERR 0, STAGE 50, CLOSED 3 ; aucun problème graphique selon l'auteur. Chip delta 0 dans les deux modes, Fast -232 o Runtime / 0 compilé (cause non établie, pas une preuve de fuite). IFF palette PF1 16 RGB24 exactes. Strict0, D et configuration exacte non documentés. **Décision auteur : ne plus exiger le test manuel Compiler avec Include Error Messages.** Les contrôles statiques AP20 des deux configurations et les deux Lib_Empty restent impératifs. [Preuves G2](M21_G2_PALETTE_2026-12-28.md#clôture-bc-le-28122026). G3 : audit/contrat préalable, aucune implémentation ni bascule. Lib active, LAST_GOOD, ASC et archives inchangés.

**NEXT (historique G3A1) : G3A2 — désormais réalisé au niveau source, voir rapport ci-dessus.**

**28/12/2026 — Correction de l’organisation du banc actif, demandée par l’auteur.** `tests/current/M21_G2_PALETTE.asc` devient l’unique ASC courant (blob `b11eb…242123 tokens truncated…NON TESTÉES**, aucun gain de performance présumé. Nouvelle validation sous WinUAE 68020/14 MHz/JIT OFF via `RAM:M19_P24_RUNTIME.TXT` et `RAM:M19_P24_COMPILED.TXT`. Aucune branche/tag/release ou promotion.

[Contrat R87](M19_P25_R87_NO_PROBE_2026-11-15.md) · [Test actuel](../tests/current/M19_P24_BOBS_PIXELS_BENCH_01.asc).

---

## HISTORIQUE — M19 P2.4, banc pixels + benchmark non validé (15/11/2026)

**Nettoyage obligatoire avant toute version publiable après les essais P2.4 :** retirer du **binaire natif** la commande temporaire `Aga Bob Probe` (token public, stub AP20, routine `PROBE_CODE` et toutes références embarquées), sans supprimer le moteur `Aga Bob Batch`. Mettre à jour le générateur, les offsets et les références de groupe AP20, contrôler ABI/relocations/portée BSR.W et limite 65 534 octets, puis construire la **nouvelle candidate uniquement dans `dist/AMOSPro_AGA.Lib`**, sans toucher à R84 `LAST_GOOD`. Rejouer les tests statiques/MC68020 et obtenir de **nouveaux** résultats WinUAE Runtime et Compiled : les Gates R86 ne sont pas transférables automatiquement au binaire nettoyé. Les tests et rapports restent archivés dans `tests/passed/`, `tools/` et `docs/` pour la non-régression : seule la sonde de diagnostic embarquée doit disparaître. Aucun tag, release ou promotion sans validation explicite.

- **Branche main uniquement** ; aucun tag, aucune release, aucune promotion. Binaire **R86 v0.13.31** dans `dist/AMOSPro_AGA.Lib` : 73 232 octets, SHA256 `63ad295d49c807cda1ba7e2482855fe8c00d6f9e71987f3aa9bc3fdbedd5a93f`. **R84 LAST_GOOD** reste figée : 67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`.
- **Test actif unique** : `tests/current/M19_P24_BOBS_PIXELS_BENCH_01.asc`. **L'ancien ASC P2.3 archivé sans changement** : `tests/passed/M19_P23_BOBS_BATCH_01.asc`, blob Git `19ad2044252783454f4082c118e53b34a6b83478`. Le P2.3 dispose déjà de **Gates A/B/C PASS** ; son rapport demeure [M19_P23_R86_WINUAE_RUNTIME_COMPILED_2026-11-15.md](M19_P23_R86_WINUAE_RUNTIME_COMPILED_2026-11-15.md).
- **Nouveau P2.4** : 19 indices de couleur vérifiés par décodage d'une capture AGAPIC v1 1×1 (pas de faux flag `CLIP`/`MASK`/`ORDER`), front contrôlé après Swap explicite, parité d'images complètes BASIC/Batch 144×144 sur **4/8/16 Bobs**, comparaison de tous les octets RLE.
- **Mesure unique prévue** : draw-only, **64 itérations × 2 passages AB/BA** pour 4/8/16 Bobs ; **12 sous-runs et 3 584 dessins par méthode**. Aucun Swap, Wait VBL, fond, capture, tri Z ou allocation dans les plages chronométrées. `Timer` en ticks ; ne pas comparer directement les ms P2.1, périmètres différents. WinUAE cible 68020/14 MHz/PAL/JIT OFF.
- **Gates P2.4 WinUAE B Runtime/C Compiled : PENDING**, nouveaux journaux attendus `RAM:M19_P24_RUNTIME.TXT` et `RAM:M19_P24_COMPILED.TXT`. Ne pas annoncer de gain sans mesures réelles. **Gate statique P2.4 PASS** ([run 43701540717](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43701540717) : 19 points, 256 indices et 3 cas de parité modélisés). Cette validation est distincte des Gates WinUAE.
- **CI générale historique** : dernier diagnostic `build_aga_r84_agapic.py` refuse encore le SHA de la candidate R86 lors d'un test de reconstruction R84 ; chantier d'outillage séparé, aucune modification de la bibliothèque R84.

[Contrat de validation P2.4](M19_P24_PIXEL_ORACLE_BENCH_PLAN_2026-11-15.md).

---

## HISTORIQUE — M19 P2.3 R86 : Gates A/B/C PASS, pas de promotion (15/11/2026)

**Branche `main` uniquement**, aucun tag, release ou changement de branche. **Candidate active** `dist/AMOSPro_AGA.Lib` R86 v0.13.31 : **73 232 octets**, SHA256 `63ad295d49c807cda1ba7e2482855fe8c00d6f9e71987f3aa9bc3fdbedd5a93f`, **78 commandes / 88 entrées AP20**, blocs C2P 5 558 / IFF 2 508 / BOBS 5 226 / AGA 56 580. `Aga Bob Batch(DescriptorBank,Count)` fonctionne dans le scénario livré, `Aga Bob Probe` est conservée. **R84 `dist/AMOSPro_AGA_LAST_GOOD.Lib` toujours figée** (67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`).

**Gates :** A native MC68020 **8/8 PASS** ([CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43700178749)), **B WinUAE Runtime PASS** (`PRG_STATE 1`, `RESULT 1`, `ERR 0`), **C WinUAE Compiled PASS** (`PRG_STATE -1`, `RESULT 1`, `ERR 0`). Les deux journaux fournis établissent `VERDICT PASS`, `CAPTURE 2`, `DRAW 3`, `REJECT 3`, `CLOSE_RETURNED 1`, mémoire Chip/Fast revenue au point initial dans chaque exécution. **BASIC_TICKS 13 / BATCH_TICKS 13 dans les deux modes : aucun gain démontré** sur quatre itérations avec fond inclus.

**Périmètre réel :** les flags `ORDER`/`CLIP`/`MASK` de cet ASC sont mis à 1 après retour positif et ne vérifient pas indépendamment les pixels WinUAE ; les comparaisons de pixels sont celles de la Gate A native. Les logs affichent la chaîne de version ASC, **pas le SHA256 du binaire chargé**. Gate D Amiga physique non exécutée ; ne pas promouvoir `LAST_GOOD`.

**Seul test actif** : `tests/current/M19_P23_BOBS_BATCH_01.asc` ; blob Git `19ad2044252783454f4082c118e53b34a6b83478`, **ne pas modifier le test couvert par ces journaux**. Ancien témoin P2.2 déjà archivé octet pour octet dans `tests/passed/M19_P22_4UNIT_PROBE_01.asc`. Si un nouveau test est décidé, archiver d'abord le P2.3 sans le modifier puis ne garder qu'un ASC dans `tests/current/`.

**Suite recommandée** : nouveau banc ciblé avec oracles de pixels WinUAE pour transparence, chevauchement et clipping ; comparaison BASIC/Batch sur durée suffisante et sans confondre le coût du fond ou le cache Z. **Aucune campagne supplémentaire n'a encore été exécutée.** Le contrôle général `Artifact integrity` peut rester en échec pour des tests historiques/expérimentaux sans remettre en cause la CI ciblée ; vérifier sa cause exacte au besoin.

**État CI générale au 15/11/2026 : FAIL**, [run 43700905076](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43700905076). La vérification **R86 à quatre unités** dans `test_generate_current_native_source.py` passe désormais (`STRICT R86 FOUR-UNIT SOURCE PROVENANCE PASS`), mais l'étape suivante réexécute le constructeur historique `build_aga_r84_agapic.py` qui refuse encore le SHA de la R86 active (`AssertionError: Unknown active dist binary during historical R84 rebuild`). **C'est un garde-fou de compatibilité des outils historiques, pas un échec du moteur R86 ou des Gates A/B/C**. Adapter ce contrôle de façon ciblée lors d'un chantier CI dédié, sans altérer la R84 figée et sans contourner la validation d'origine.

**Rapport signé par les deux journaux** : [M19 P2.3 R86 Runtime / Compiled](M19_P23_R86_WINUAE_RUNTIME_COMPILED_2026-11-15.md) · [Contrat API](M19_P23_BOBS_BATCH_CONTRACT.md).

---

## HISTORIQUE — M19 P2.3 R86 avant les journaux WinUAE (15/11/2026)

Sur `main` exclusivement, deux nouvelles commandes actuelles : `Aga Bob Batch(DescriptorBank,Count)` et témoin `Aga Bob Probe`. R86 v0.13.31: 78 commandes publiques, 88 entrées AP20, quatre unités natives. Le constructeur `tools/build_m19_p23_bob_batch.py` produit **uniquement** `dist/AMOSPro_AGA.Lib` avec `--write-dist` ; `LAST_GOOD` R84 reste intouchable (67904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`). CI dédiée : `.github/workflows/m19-p23-bobs-batch-gate-a.yml`. Ne pas annoncer un PASS sans le résultat d'exécution de la nouvelle CI.

**Test actif unique** : `tests/current/M19_P23_BOBS_BATCH_01.asc`. Ancien témoin R85 à archiver dans `tests/passed/` avec les mêmes octets. Le Batch dessine en groupe sur le back buffer, ne fait pas Swap/Wait VBL, et peut laisser un frame partiel en cas d'erreur sur un Bob tardif : **si résultat 0, ne pas Swap**. Tests WinUAE Runtime et Compiled **en attente des vrais journaux** `RAM:M19_P23_RUNTIME.TXT` et `RAM:M19_P23_COMPILED.TXT` ; performance pas encore mesurée.

**Point CI préexistant** : `Artifact integrity` échoue déjà sur le jalon expérimental `Experimental Compiler V2 68000 bridge Gate A` (run 43698493395), indépendamment du test spécifique BOBS R85. [Contrat API](M19_P23_BOBS_BATCH_CONTRACT.md).

---


## ÉTAT ACTUEL — M19 P2.2 R85, témoin quatrième bloc PASS (15/11/2026)

**Correction de l'organisation : seul ASC actif = [`tests/current/M19_P22_4UNIT_PROBE_01.asc`](../tests/current/M19_P22_4UNIT_PROBE_01.asc)**, déplacé sans modification depuis `tests/design/`. **Ne plus chercher le nouveau test dans `tests/design/`.** Précédent P2.1 PASS archivé exactement dans [`tests/passed/M19_P21_ZCACHE_BENCH_01.asc`](../tests/passed/M19_P21_ZCACHE_BENCH_01.asc), blob Git `f75af1a84b4c658d5f1cb330d58d248413e72cc7`. Le source P2.2 correspond au blob Git `cd564aa660f8927b1c4d0b63456de58b5535fae0`.

**Journaux fournis** `M19_P22_4UNIT_RUNTIME.TXT` (`PRG_STATE 1`) et `M19_P22_4UNIT_COMPILED.TXT` (`PRG_STATE -1`) : **RESULT 1, VERDICT PASS, ERR 0, AGA_DETECT -1, BOB_PROBE 1, CLOSE_RETURNED 1** pour chacun. **Gate B Runtime du témoin PASS ; Gate C Compiled du témoin PASS.** [Rapport avec logs bruts](M19_P22_4UNIT_WINUAE_RUNTIME_COMPILED_2026-11-15.md). Ce résultat atteste le routage du quatrième groupe, pas `Aga Bob Batch`, pas un rendu d'images.

**Binaire de travail :** `dist/AMOSPro_AGA.Lib` R85 v0.13.30 (67 988 octets, SHA256 `4accb5768503735b38b465a41a7ea712b400dcf92b4becad563ff7a95abdd84f`). **R84 `LAST_GOOD`** protégée dans `dist/AMOSPro_AGA_LAST_GOOD.Lib` (67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`). Aucune promotion. `main` exclusivement, aucune autre branche.

**Suite technique :** implémenter un véritable rendu groupé dans le quatrième bloc BOBS, puis valider cette fonctionnalité séparément. Les anciens états et liens cités plus bas sont des **notes historiques** et ne changent pas le test actif.

---


## HISTORIQUE — M19 P2.2, avant essais Runtime et Compiled (15/11/2026)

**Consigne explicite :** le binaire de travail est directement **[`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib)**, **pas dans `build/` ni un sous-dossier**. Version expérimentale **R85 v0.13.30** : 67 988 octets, SHA256 `4accb5768503735b38b465a41a7ea712b400dcf92b4becad563ff7a95abdd84f`, 77 commandes, 87 entrées AP20, quatre blocs C2P 5 558 / IFF 2 508 / BOBS 40 / AGA 56 580. **[`dist/AMOSPro_AGA_LAST_GOOD.Lib`](../dist/AMOSPro_AGA_LAST_GOOD.Lib)** reste R84 v0.13.29, 67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`, conservée **octet pour octet**, jamais écrasée.

**État technique :** **Gate A native/MC68020 PASS** (CI [43696972204](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43696972204)). Routage des 4 groupes : entrée publique `Aga Bob Probe` (index 82), groupes C2P=83, IFF=84, BOBS=85, AGA=86. Le témoin renvoie 1, **aucun rendu de Bob/BATCH encore** ; **Gates B WinUAE et C Compiler R85 NON TESTÉES**. Le constructeur `tools/build_m19_p22_fourth_unit_probe.py --write-dist` ne modifie que la Lib active après contrôle SHA de LAST_GOOD ; `--emit-base64` sert à constituer exactement le blob Git.

**Suite :** importer [`tests/design/M19_P22_4UNIT_PROBE_01.asc`](../tests/design/M19_P22_4UNIT_PROBE_01.asc) avec le **candidat R85**, jamais avec R84. Contrôler Gate B Runtime 68020 puis Gate C Compiler avant l'API de dessin groupé `Aga Bob Batch`. Un seul test actif reste `tests/current/M19_P21_ZCACHE_BENCH_01.asc` (P2.1 PASS) ; le témoin est volontairement dans `tests/design`. `main` seulement, ni nouvelle branche ni promotion LAST_GOOD.

[Contrat et historique du quatrième bloc](M19_P22_FOURTH_BOBS_UNIT_2026-11-15.md).

---


## M19 P2.2 — QUATRIÈME GROUPE NATIF BOBS, témoignage AP20 isolé (15/11/2026)

**Accord de l'auteur : « on se lance »** pour le quatrième bloc natif. Le premier incrément est volontairement **une preuve d'infrastructure** : `tools/build_m19_p22_fourth_unit_probe.py` reconstruit en mémoire une **bibliothèque expérimentale à quatre groupes** à partir de R84 v0.13.29 `LAST_GOOD`, conserve les 76 commandes R84 et les trois corps C2P/IFF/AGA, ajoute seulement `Aga Bob Probe` (témoin qui renvoie 1, **aucun dessin de Bob**). Le véritable `Aga Bob Batch(Bank,Count)` n'est **pas** encore implémenté et ne doit pas être présenté comme disponible.

**Gate A :** `tools/test_m19_p22_fourth_unit_probe.py` utilise l'émulateur Unicorn MC68020 pour l'interpréteur, le dispatcher V2, l'exécution du témoin et les retours ABI. [Workflow dédié](../.github/workflows/m19-p22-fourth-unit-gate-a.yml) : en cas de succès, dépose un fichier **expérimental téléchargeable** `M19_P22_4UNIT_PROBE_GATE_A_ONLY`. **En attendant le résultat CI, les Gates A/B/C P2.2 sont non validées.** Témoin AMOS volontairement placé sous `tests/design/M19_P22_4UNIT_PROBE_01.asc` ; **ne pas l'utiliser avec R84 seule**.

**Protection :** `dist/AMOSPro_AGA.Lib` et `dist/AMOSPro_AGA_LAST_GOOD.Lib` restent strictement inchangés, tout comme l'unique ASC actif `tests/current/M19_P21_ZCACHE_BENCH_01.asc` (P2.1 PASS). `main` seulement, aucune branche/tag/release. [Contrat et statut](M19_P22_FOURTH_BOBS_UNIT_2026-11-15.md). Prochaine étape si Gate A PASS : Gate B WinUAE et Gate C Compiler avec binaire expérimental, puis étude de la boucle Batch AGAPIC/FICON8 et de ses appels inter-unités.

---


## M19 P2.1 — DERNIER BENCHMARK TERMINÉ : Gate B Runtime 68020 PASS (15/11/2026)

**Journal utilisateur :** `M19_P21_ZCACHE_RUNTIME.TXT`, `RUN_MODE RUNTIME`, `PRG_STATE 1`, `CPU 68020`, `CPU_ATTNFLAGS 3`, `RESULT 1`, `VERDICT PASS`, `ERR 0` ; profil 14 MHz/JIT OFF précisé par l'auteur (non enregistré par le programme). **240 frames, 9 088 dessins, cinq invalidations, douze séries complètes**, `SORT_CALLS_TOTAL 1225`, `CACHE_BUILDS_TOTAL 17`, `CACHE_HITS_TOTAL 1188`, erreurs Sort/Fill/Draw/Swap 0/0/0/0, `SAFE_RETRIES 0`, `SWAP_RETRIES 0`, deltas Chip/Fast 0, `CLOSE_RETURNED 1`.

**Résultats (moyenne P0/P1, Timer PAL nominal 20 ms/tick) :** temps de composition BASE → CACHE : **4 Bobs 60,17 → 56,67 ms/frame (−5,8 %)** ; **8 Bobs 96,33 → 81,33 (−15,6 %)** ; **16 Bobs 189,67 → 132,00 (−30,4 %)**. Présentation VBL/Swap compris : 4 Bobs 80 → 61 ms, 8 Bobs 101 → 100 ms, 16 Bobs 200,5 → 140 ms.

**Conclusion :** le cache de l'ordre `(Z, ID)` avec invalidation explicite est recommandé dans le gestionnaire BASIC ; aucun changement de production n'est autorisé par ce test. Le dessin et le fond demeurent coûteux à 16 Bobs. **Fin du dernier essai demandé ; ne pas proposer une nouvelle campagne de benchmark.** Aucune API native décidée, R84 v0.13.29 `LAST_GOOD` intacte, `main` uniquement. Gates Compiler M19 et matériel physique non testées.

**Rapport officiel :** [Résultats M19 P2.1 Z-cache 68020/noJIT](../benchmarks/RESULTATS_M19_P21_ZCACHE_68020_NOJIT_2026-11-15.md). Seul ASC actif inchangé : [M19_P21_ZCACHE_BENCH_01.asc](../tests/current/M19_P21_ZCACHE_BENCH_01.asc).

---


## M19 P2.1 — dernier essai Z BASE vs CACHE, profil 68020 sans JIT (15/11/2026)

**Décision auteur :** « dernier essai », directement sous profil **WinUAE MC68020 14 MHz, PAL, JIT OFF**. **Un seul ASC actif** : [tests/current/M19_P21_ZCACHE_BENCH_01.asc](../tests/current/M19_P21_ZCACHE_BENCH_01.asc). L'ancien banc [M19_P2_BENCH_BOBS_01.asc](../tests/passed/M19_P2_BENCH_BOBS_01.asc) est **archivé avec son blob Git identique** (`4345d8728af1d6dba29a5936463219ac49b3b109`), et son [rapport 68020 PASS](../benchmarks/RESULTATS_M19_P2_BOBS_68020_14MHZ_NOJIT_2026-11-15.md) reste la référence.

**P2.1 PRET, AUCUN LOG WinUAE ENCORE :** même source AGAPIC/FICON8 que P2 (4,8,16 objets) ; `BASE` trie à chaque frame, `CACHE` conserve l'ordre jusqu'à modification Z/visibilité/compte. Cinq contrôles d'invalidation avant mesure ; deux passages inversés BASE→CACHE puis CACHE→BASE. Chaque mode × N × passage : 120 demandes d'ordre, 60 compositions fond+Bobs (sans Swap) et 20 VBL+Swap. 120 Fill séparés ; résultat attendu `FRAME_OK 240`, `DRAW_OK 9088`, `SORT_CALLS_TOTAL 1225`, `CACHE_BUILDS_TOTAL 17`, `CACHE_HITS_TOTAL 1188`, `CACHE_INVALID_TESTS 5`, `BENCH_CASES 12`, `RESULT 1`, `ERR 0`. **Gate B de P2.1 à recevoir**, ne pas assimiler au précédent PASS.

**Journal attendu :** `RAM:M19_P21_ZCACHE_RUNTIME.TXT`, voir [instructions tests/current](../tests/current/README.md) et [protocole détaillé](../benchmarks/README_M19_P21_ZCACHE_68020_NOJIT.md). Échap signale `ERR 41`. `Timer` PAL nominal 20 ms/tick, aucune mesure de cycles CPU directe. Toute attente Safe en phase COMP invalide l'interprétation « temps CPU pur ». Pas d'AMOS Compiler ni de matériel physique testé pour P2.1.

**Aucun changement de bibliothèque :** R84 v0.13.29 `LAST_GOOD` protégée ; `main` uniquement, **aucune branche ni commande AP20 native nouvelle**. Le résultat du dernier A/B doit guider la décision sur le tri BASIC, pas déclencher automatiquement une nouvelle API.

---


## M19 P2 — benchmark MC68020/14 MHz/JIT OFF PASS ; analyse et prochaines optimisations (15/11/2026)

**Nouveau journal utilisateur :** `M19_P2_BENCH_BOBS_RUNTIME 68020 14Mhz noJIT.TXT`. `RUN_MODE RUNTIME`, `PRG_STATE 1`, `CPU 68020`, `CPU_ATTNFLAGS 3`, `RESULT 1`, `VERDICT PASS`, `ERR 0`, `FRAME_OK 240`, `DRAW_OK 9088`, erreurs Sort/Fill/Draw/Swap `0/0/0/0`, `SAFE_RETRIES 0`, `SWAP_RETRIES 0`, Chip/Fast delta 0, `CLOSE_RETURNED 1`. **14 MHz et JIT OFF déclarés par l'auteur, non auto-journalisés.** Bibliothèque R84 `LAST_GOOD` et source benchmark intactes.

**Deux passages, ticks bruts** (800 tris / 120 fonds / 120 compositions / 40 présentations par charge) :
- **4 Bobs :** tri 162/163 ; fond 188/188 ; comp 360/361 ; disp 160/160.
- **8 Bobs :** tri 604/604 ; fond 188/188 ; comp 578/577 ; disp 202/201.
- **16 Bobs :** tri 2347/2347 ; fond 188/188 ; comp 1137/1137 ; disp 401/401.

**PAL nominal 20 ms/tick :** composition ~**60,08 / 96,25 / 189,50 ms/frame** ; présentation ~**80,00 / 100,75 / 200,50 ms/frame** ; tri BASIC ~**4,06 / 15,10 / 58,68 ms/appel** (4/8/16). Fond constant ~31,33 ms/frame ; reste de dessin estimé ~6,2 ms par Bob, selon soustraction de séries indépendantes. À 16 objets, le tri représente ~31 % du temps de composition, avec des Z pourtant fixes.

**Comparaison :** 68030 avec JIT activé (test précédent PASS) composait ~23,25 / 23,42 / 23,83 ms/frame, non extrapolable au 68020 sans JIT. [Rapport 68020 et analyse détaillée](../benchmarks/RESULTATS_M19_P2_BOBS_68020_14MHZ_NOJIT_2026-11-15.md) · [Rapport 68030/JIT](../benchmarks/RESULTATS_M19_P2_BOBS_68030_JIT_2026-11-15.md). Les deux benchmarks sont qualifiés **Runtime WinUAE**, pas Compiler ou matériel.

**Suite recommandée, non engagée :** benchmark A/B **cache d'ordre Z en BASIC** (trier uniquement si Z, création, suppression, visibilité changent), puis mesure isolée des formats AGAPIC opaque/masqué et FICON8 et de la stratégie de fond. **Ne pas créer d'API native sans preuve d'un gain ciblé.** Le test actif reste `tests/current/M19_P2_BENCH_BOBS_01.asc`, seul ASC. P2.0 fonctionnel archivé, R84 `LAST_GOOD` inchangée, `main` uniquement.

---


## M19 P2 — benchmark complet 68030/JIT PASS, 68020 sans JIT attendu (15/11/2026)

**Second journal utilisateur `M19_P2_BENCH_BOBS_RUNTIME(1).TXT` :** WinUAE Runtime, `CPU 68030`, **JIT activé selon l'auteur (non enregistré dans le log)**, `RESULT 1`, `VERDICT PASS`, `ERR 0`, `FRAME_OK 240`, `DRAW_OK 9088`, `DRAW_FAIL 0`, `SWAP_FAIL 0`, `SAFE_RETRIES 1` global, `COMP_SAFE_RETRIES 0` sur les six séries, Chip/Fast delta 0, fermeture 1.

**Ticks P0/P1 (800 tris / 120 fonds / 120 compositions / 40 présentations) :** N4 tri 0/0, fond 139/140, comp 140/139, disp 80/80 ; N8 tri 1/1, fond 140/139, comp 140/141, disp 80/80 ; N16 tri 6/6, fond 139/139, comp 143/143, disp 80/80. `Timer` PAL 20 ms/tick nominal : composition ≈ 23,25 / 23,42 / 23,83 ms/frame. **Ne pas extrapoler cette exécution JIT au MC68020 physique.**

**Rapport de référence :** [68030 JIT PASS](../benchmarks/RESULTATS_M19_P2_BOBS_68030_JIT_2026-11-15.md) ; [premier run interrompu](../benchmarks/RESULTATS_M19_P2_BOBS_4_8_16_2026-11-15.md) conservé. Source `tests/current/M19_P2_BENCH_BOBS_01.asc` inchangée, seul ASC actif, bibliothèque R84 v0.13.29 `LAST_GOOD` inchangée.

**Suite annoncée :** nouvel essai du même ASC en **MC68020 à 14 MHz, JIT OFF, PAL** ; conserver le journal distinct. Aucune API native approuvée.

---


## M19 P2 — premier journal benchmark 4/8/16, arrêt Échap (15/11/2026)

**Source active inchangée :** [tests/current/M19_P2_BENCH_BOBS_01.asc](../tests/current/M19_P2_BENCH_BOBS_01.asc) (SHA blob `4345d8728af1d6dba29a5936463219ac49b3b109`). Bibliothèque R84 v0.13.29 `LAST_GOOD` inchangée. CI [`6138657` Artifact integrity PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43691301111).

**Journal utilisateur `M19_P2_BENCH_BOBS_RUNTIME.TXT` :** `RUN_MODE RUNTIME`, CPU annoncé `68030`, `RESULT 0`, `VERDICT FAIL`, **`ERR 20` = `Aga Key` a retourné 69 (Échap)**, `FRAME_OK 41/240`, `DRAW_OK 1736` (arithmétique des phases cohérente), `DRAW_FAIL 0`, `SWAP_FAIL 0`, `SAFE_RETRIES 0`, `SWAP_RETRIES 0`, `CHIP_DELTA 0`, `FAST_DELTA 0`, `CLOSE_RETURNED 1`.

**Mesures partielles P0 :** 4 Bobs : tri `0` tick/800, fond `139` ticks/120, composition `140` ticks/120, présentation `80` ticks/40 ; 8 Bobs : tri `1`, fond `140`, composition `140`, présentation **non terminée**. **16 Bobs et second passage totalement non mesurés**, les cases zéro sont des valeurs par défaut. Timer PAL nominal 20 ms/tick ; 4/8 composition ≈ 23,33 ms/frame, surtout liée au fond, mais la précision du timer et le mode Runtime interdisent d'en déduire une accélération ou une conclusion native. [Rapport détaillé](../benchmarks/RESULTATS_M19_P2_BOBS_4_8_16_2026-11-15.md).

**Prochaine action :** refaire l'ASC **inchangé** sans presser Échap, laisser 240 frames, conserver le fichier RAM: avant tout nouvel essai. Si `ERR 20` survient sans appui Échap, instrumenter le clavier au lieu de présumer une erreur d'utilisateur. Pour l'analyse cible, exécuter ensuite 68020/14MHz, PAL/JIT OFF, séparément du 68030. **Gate B benchmark non acquise ; aucune API native décidée.**

---


## M19 P2 — benchmark 4, 8 et 16 Bobs PRÊT, WinUAE à exécuter (15/11/2026)

**Accord utilisateur « ok » pour le benchmark proposé après le PASS P2.0.** Bibliothèque R84 v0.13.29 `LAST_GOOD` inchangée, `main` uniquement. Aucune nouvelle instruction native, API AP20, branche ou release.

**Seul ASC actif :** [tests/current/M19_P2_BENCH_BOBS_01.asc](../tests/current/M19_P2_BENCH_BOBS_01.asc). Le P2.0 validé Runtime est archivé **octet pour octet** dans [tests/passed/M19_P2_OBJECTS_01.asc](../tests/passed/M19_P2_OBJECTS_01.asc) ; son [rapport PASS](M19_P2_WINUAE_RUNTIME_2026-11-15.md) reste la preuve, **pas** le benchmark qui n'a pas encore été testé.

**Protocole :** [benchmarks/README_M19_P2_BOBS_4_8_16.md](../benchmarks/README_M19_P2_BOBS_4_8_16.md). 4/8/16 objets, sources partagées générées avant chrono (1/4 AGAPIC masqués, 1/4 AGAPIC opaques, 1/2 FICON8 masqués), deux passages `P0/P1`. `Timer` PAL : **800 tris BASIC**, **120 Fill seuls**, **120 compositions sans Swap**, **40 frames VBL+Swap** par charge et passage. `Safe` contrôlé avec retries bornés, `Aga Swap` explicite, zéro dessin en interruption. Le banc **n'inclut pas AMAL**, afin d'isoler tri + dessin.

**Attendu :** exécution AMOS Runtime sous WinUAE AGA PAL / 68020 14MHz / JIT OFF (68030 possible pour contrôle séparé), banques 11..23 libres, rapport `RAM:M19_P2_BENCH_BOBS_RUNTIME.TXT`. `RESULT 1`, `ERR 0`, 16 objets préparés, `FRAME_OK 240`, `DRAW_OK 9088`, aucun échec Draw/Swap. Les champs `N4/N8/N16_P0/P1_*_TICKS` contiennent les **mesures à recevoir**. Attention : `Timer` donne un temps écoulé, pas des cycles CPU ; retries Safe/Swap à conserver.

**Statut : source construite et contrôlée statiquement, mais Gate B benchmark / chiffres WinUAE NON VALIDÉS.** Compiler M19 et Amiga physique non testés. La décision d'implémenter un gestionnaire natif n'est pas prise.

---


## M19 P2.0 — Gate B Runtime WinUAE PASS (journal reçu le 15/11/2026)

**Source de référence :** `tests/current/M19_P2_OBJECTS_01.asc` (sous-routines à préfixe `_`), bibliothèque R84 v0.13.29 `LAST_GOOD` inchangée. L'auteur a transmis `M19_P2_OBJECTS_RUNTIME.TXT`. **Gate B du prototype P2.0 PASS dans ce scénario** (`RUN_MODE RUNTIME`, `PRG_STATE 1`, CPU déclaré 68030, `RESULT 1`, `VERDICT PASS`, `ERR 0`).

**Mesures :** 240 frames, sources AGAPIC/FICON8 `6/4`, cinq objets créés et un supprimé, ID périmé/frame invalide/banque absente refusés `1/1/1`, masquage et réapparition `1/1`, priorité Z `2`, égalité stable `1`, sonde de superposition `PROBE_OK 1`/`PIXEL_DIFF 1`, 4 cas de clipping, 2 objets intégralement hors écran, 217 frames avec quatre objets dessinés, mouvements AMAL `239/239`, changements de frames `15/10`, `DRAW_FAIL 0`, `SWAP_FAIL 0`, Chip/Fast delta `0/0`, `CLOSE_RETURNED 1`. [Rapport complet](M19_P2_WINUAE_RUNTIME_2026-11-15.md).

**Qualification limitée :** WinUAE Runtime 68030, 320×256, 256 couleurs/8 plans, banc P2.0 uniquement. **Ni AMOS Compiler M19 (Gate C), ni `PRG_STATE 0`, ni Amiga AGA physique (Gate D), ni cadence 50 FPS ne sont établis** par ce journal. La sonde RLE porte sur un seul pixel. Aucun développement d'API native approuvé.

**CI sur le commit préexistant `c65c820` :** [Artifact integrity PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43690337384) et [R84 Gate A ciblée PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43690337256). La validation Runtime ci-dessus est **indépendante** de cette CI. Le journal utilisateur ne comprend pas les valeurs affichées `LOG OPEN ERR` / `LOG CLOSE ERR`.

**Suite conseillée :** mesurer d'abord le coût CPU/Chip du gestionnaire BASIC avec des charges croissantes, puis décider si des commandes AP20 natives sont réellement justifiées. L'étude des sprites matériels AGA reste le volet P3 distinct. Conserver la bibliothèque et le banc P2.0 validé sans modification.

---


## M19 P2.0 — correction du nom des sous-routines et préflight (15/11/2026)

**Retour WinUAE de l'auteur :** capture AMOS Professional avec `Syntax error` à `Gosub Sort _OBJECTS`. Cause vérifiée : `SORT` est un mot-clé AMOS et le nom source `SORT_OBJECTS` était séparé en deux tokens. Le commit source déjà présent sur `main`, [`18b01a6`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/18b01a6976b9ac61a2c2bf676e69da558f8571b2), préfixe les 7 sous-routines et tous leurs `Gosub` par `_` (dont `_SORT_OBJECTS`), sans changer leurs traitements ni la bibliothèque R84.

**Régression CI identifiée :** le test historique `tools/test_current_ram_log.py` imposait `End` comme dernière instruction physique. Le P2.0 utilise **`End` puis les sous-routines `Gosub` terminées par `Return`**, syntaxe normale. Le contrôle est adapté pour accepter ce cas **sans autoriser un programme sans End ni boucle infinie terminale**. `tools/test_current_amos_blocks.py` signale désormais les noms commençant par une commande réservée (`SORT_`, `MOVE_`, etc.) et inclut un test de régression pour `Gosub SORT_OBJECTS`.

**Statut :** correction structurelle / source uniquement ; **un nouvel essai AMOS/WinUAE reste nécessaire** avant de prétendre P2.0 Gate B PASS. P1 archived unchanged, `LAST_GOOD` inchangée, aucun nouveau token/AP20. [Test actif](../tests/current/M19_P2_OBJECTS_01.asc) · [Consignes](../tests/current/README.md).

---


## M19 P2.0 — prototype BASIC, un seul ASC actif (15/11/2026)

**Accord auteur : « ok go » pour commencer le prototype P2.0**, pas d'autorisation d'ajouter un token/une API native. R84 v0.13.29 `LAST_GOOD` protegee, 68020 minimum. L'experience AP20 V3 parallele du commit `a36c8ed` est hors du perimetre M19 ; aucun de ses fichiers n'est modifie.

**Unique test actif :** [tests/current/M19_P2_OBJECTS_01.asc](../tests/current/M19_P2_OBJECTS_01.asc). Le banc P1 WinUAE-PASS a ete **archive octet pour octet** dans [tests/passed/M19_P1_AGAPIC_BOBS_01.asc](../tests/passed/M19_P1_AGAPIC_BOBS_01.asc). Ne pas annoncer P2.0 PASS sans journal WinUAE.

**Contenu :** gestionnaire AMOS BASIC par `Dim` et `Gosub/Return` : 4 objets initiaux (2 AGAPIC AMAL manuel + 1 FICON8 BASIC + 1 AGAPIC opaque BASIC), masquage/retour, changements de frames cadences, tri stable Z/ID, sondes 1x1 de priorite, quatre clips et culling, suppression ID4 puis nouveau ID5, refus d'ID mort et de frame/banque invalides. Fond complet sur back buffer Safe, `Aga Swap` explicite, journal `RAM:M19_P2_OBJECTS_RUNTIME.TXT`. Dimension 320x256x256, sources generees par le test, banques 11..23 libres.

**Qualification :** controles structurels de source et simulation de compteurs de 240 frames, **pas une compilation ni une execution AMOS**. Gate B P2.0 Runtime WinUAE EN ATTENTE ; C Compiler, D materiel et mode interprete strict non testes. Voir [instructions](../tests/current/README.md) et [contrat P2](M19_P2_OBJECT_MANAGER_CONTRACT.md). Reprendre directement avec le log WinUAE, puis decider si la gestion native est vraiment necessaire.

---


## M19 P2 — contrat d'objets proposé, pas d'API nouvelle (15/11/2026)

**Nouvelle référence de conception :** [M19_P2_OBJECT_MANAGER_CONTRACT.md](M19_P2_OBJECT_MANAGER_CONTRACT.md). L'auteur a autorisé l'étude P2. Proposition de **prototype d'abord en AMOS BASIC**, réutilisant AGAPIC v1/v2 et FICON8, avec objets logiques (ID, source/frame, X/Y et hotspot, Z stable, visibilité), mouvement BASIC ou AMAL manuel, composition uniquement sur back buffer Safe, zéro rendu en interruption et Swap explicite.

**Historique avant feu vert P2.0 :** proposition de contrat ; la version actuelle de reprise est en tête du fichier. Aucune signature AP20 native approuvée ; le P1 WinUAE PASS est maintenant archivé. R84 v0.13.29 `LAST_GOOD` et archives intactes.

**CI du commit P1-documentation :** les marqueurs de version EN/FR sont désormais validés dans le contrôle README ; un ancien préflight `tools/test_opt020_p1e_benchmark_static.py` rejette encore `M19_P1_AGAPIC_BOBS_01.asc` parce que sa liste de noms possibles s'arrête à R84. Le garde est limité au **benchmark historique hors tests/current** + **unique ASC actif** dans cette mise à jour. Pas de modification des formules du benchmark ni du binaire. **CI complète à revérifier**.

**Suite :** validation du contrat P2, puis un ASC P2.0 BASIC en remplaçant/archivant proprement le P1 courant ; Gate B Runtime sur le nouveau scénario, avant toute décision d'API native. Aucun sprite matériel : sujet P3.

---


## M19 P1 — Gate B Runtime WinUAE PASS (journal reçu le 15/11/2026)

**Source testée :** `tests/current/M19_P1_AGAPIC_BOBS_01.asc`, R84 v0.13.29 `LAST_GOOD` intacte. Journal auteur `M19_P1_AGAPIC_BOBS_RUNTIME.TXT` et capture WinUAE.

**Résultats :** `PRG_STATE 1`, `CPU 68030`, `RESULT 1`, `VERDICT PASS`, `ERR 0`, `CAP_OK 6`, `META_OK 6`, `PROBE_OK 1`, `PIXEL_DIFF 1`, `FRAME_OK 240`, déplacements 239/239, 15/10 changements d'image, 3 inversions de priorité, 46 frames avec chevauchement, 240 clips, 0 échecs de dessin/Swap, delta Chip/Fast 0, fermeture 1. **P1 Gate B PASS** sur le scénario Runtime 68030, 8 plans. [Rapport](M19_P1_WINUAE_RUNTIME_2026-11-15.md).

**Limites :** aucune validation M19 Compiler Gate C, interprété strict ni Amiga physique Gate D ; aucun nouvel objet matériel ni API.

**CI GitHub :** échec antérieur dans `tools/test_readme_api_coverage.py` en raison des marqueurs exacts de version absents des deux README, sans relation avec le rendu P1. Libellés ajustés dans ce commit documentaire, **nouvelle CI à vérifier**.

**Suite :** concevoir et faire valider le contrat d'objets P2 avant toute signature d'API ou implémentation native.

---


## M19 P1 EN COURS — multi-Bobs AGAPIC v1/v2 (14/11/2026)

**Unique ASC actif** : [tests/current/M19_P1_AGAPIC_BOBS_01.asc](../tests/current/M19_P1_AGAPIC_BOBS_01.asc). P0 archivé à [tests/passed/M19_P0_AMAL_BOBS_01.asc](../tests/passed/M19_P0_AMAL_BOBS_01.asc). Bibliothèque R84 v0.13.29 `LAST_GOOD` intacte ; `main` uniquement.

**Historique avant la validation Runtime P1 : prototype préparé** : six images AGAPIC 24×24, v1/v2, masquées et opaques, deux canaux AMAL en synchronisation manuelle, animation d'image contrôlée toutes les 16/24 frames, ordre de rendu alterné, comparaison de deux captures RLE 1×1 avec ordre de dessin inversé, quatre clips et redessin du fond dans le back buffer Safe avant Swap.

**Essai attendu :** AMOS Runtime, 320×256×256, banques 11..19 libres, puis journal `RAM:M19_P1_AGAPIC_BOBS_RUNTIME.TXT` et observation visuelle. `CAP_OK 6`, `META_OK 6`, `PIXEL_DIFF 1`, `FRAME_OK >= 180`, mouvements, frames, priorités, `DRAW_FAIL 0`, `SWAP_FAIL 0`, fermeture correcte. Gate B P1 maintenant attestée (voir première section) ; Gates C/D non testées. [Consignes](../tests/current/README.md) · [Plan M19](M19_SPRITES_BOBS_AMAL_PLAN.md).

---


## M19 P0 — résultat WinUAE et suppression du clignotement (14/11/2026)

**Validation reçue :** `M19_P0_AMAL_BOBS_RUNTIME.TXT` : `PRG_STATE 1` (Runtime), `CPU 68030`, `RESULT 1`, `ERR 0`, 211 frames, déplacements X/Y = 210/210, aucun refus Draw/Swap, mémoire Chip/Fast à delta 0, `CLOSE_RETURNED 1`. Le rendu des deux Bobs a été confirmé. **Gate B M19 P0 PASS dans ce scénario** ; aucune extrapolation au mode strictement interprété, Compiler ou matériel physique.

**Diagnostic visuel :** le clignotement était lié aux expressions AMAL `Let A=3-A` et `Let A=7-A` (alternance d'image à chaque frame), pas à une erreur observée de dessin/Swap. L'auteur confirme qu'il disparaît en retirant ces expressions. Source `tests/current/M19_P0_AMAL_BOBS_01.asc` mise à jour pour conserver les images fixes 1 et 3. **Nouveau journal de la version corrigée non reçu** ; le PASS chiffré correspond à la version initiale.

**Suite engagée :** P1 a désormais son banc actif ; voir la première section. Conserver R84 `LAST_GOOD` et ne pas ajouter d'API sans contrat approuvé. [Rapport](M19_P0_RUNTIME_DIAGNOSTIC_2026-11-14.md) · [Plan](M19_SPRITES_BOBS_AMAL_PLAN.md).

---


## Chantier M19 P0 ENGAGE — 14/11/2026 (apres R84 promue)

**Plan de référence approuvé :** [M19 sprites matériels, Bobs et AMAL](M19_SPRITES_BOBS_AMAL_PLAN.md). Première étape : AMAL manuel (`Synchro Off`, deux programmes `Amal ... To adresse`, `Synchro` dans la boucle BASIC), deux Bobs logiciels via `Aga F Icon` dans le back buffer AGA privé, sans dessin en interruption. **Aucune nouvelle commande native** ; R84 et `LAST_GOOD` restent identiques et protégées.

**Test AMOS courant unique :** `tests/current/M19_P0_AMAL_BOBS_01.asc` (remplace comme banc actif l'ancien R84 déjà figé dans `tests/passed/AGAPIC_R84_V1_V2_01.asc`). Ce P0 est un prototype source et doit être contrôlé sous AMOS/WinUAE ; **Gate B M19 P0 Runtime désormais attestée sur le scénario initial ; Gate C et mode strictement interprété non attestés**. Rapport attendu `RAM:M19_P0_AMAL_BOBS_<RUN_MODE>.TXT`. Suivre [tests/current/README.md](../tests/current/README.md). Un seul ASC courant et aucun binaire M19.

---


## R84 v0.13.29 — PROMUE `LAST_GOOD` le 14/11/2026 (autorisation explicite)

**Circuit unique sur `main` :** `dist/AMOSPro_AGA.Lib` = `dist/AMOSPro_AGA_LAST_GOOD.Lib`, **67 904 octets**, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`, **76 commandes / 85 entrées AP20**, trois modules C2P/IFF/AGA (5 558 / 2 508 / 56 580 octets). **R83 historique** : SHA256 `01cc389fc5d28f306e52c7e4ec29b653d56c92807289c51731e685b0d3469feb`, 64 188 octets, reconstruite par `tools/build_aga_r83_modular.py` et conservée dans Git.

**Validation :** Gate A CPU native/CI PASS (44 cas Info + 47 captures) ; **Gate C AMOS Compiler PASS** sur WinUAE 68030 avec une banque incluse lors de la compilation, 4/8 plans, `RESULT 1`, `ERR 0`, `CLOSE_RETURNED 2`, Chip 0 et Fast **−11 920 octets**. **Gate B Runtime corrigée : NON attestée séparément**, ce que l’auteur accepte en autorisant la promotion, sans nouvel essai. Quatre fichiers ABK restent dans `RAM:` au moment de la mesure Fast ; aucune fuite native n'est établie par ce delta. `PRG_STATE 0` strict et Amiga physique Gate D non testés.

**Test actif unique :** `tests/current/AGAPIC_R84_V1_V2_01.asc`, copie identique figée dans `tests/passed/`. Pas de branche ni binaire parallèle, aucun tag, release GitHub ou publication Aminet. [Rapport de promotion](AGAPIC_R84_LAST_GOOD_PROMOTION_2026-11-14.md) · [Journal compilé](AGAPIC_R84_COMPILER_GATE_C_2026-11-14.md).

Les états R84 candidate, R83 et antérieurs ci-dessous sont **historiques**.

---

## HISTORIQUE — R84 v0.13.29 avant promotion (14/11/2026)

- **Unique binaire de travail :** `dist/AMOSPro_AGA.Lib`, R84 **67 904 octets**, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`, 76 commandes / 85 entrées AP20 ; unités C2P 5 558, IFF 2 508, AGA/AGAPIC 56 580 (marge 8 954 octets).
- **`LAST_GOOD` R83 protégée :** `dist/AMOSPro_AGA_LAST_GOOD.Lib`, 64 188 octets, SHA256 `01cc389fc5d28f306e52c7e4ec29b653d56c92807289c51731e685b0d3469feb`, ses Gates A/B/C validées. **R84 candidate NON PROMUE.**
- Nouveaux points d’entrée : `Aga Bank Image Info(Bank,Champ)` (5 champs, v1 palette/ModeID absents=0, échec=-1) et `Aga Bank Image Capture(Bank,X,Y,Width,Height,TransparentIndex,Version)` (v1 ou v2). Ancienne `Aga Image Capture` préservée.
- **Gate A native CPU/CI R84 PASS** : 44 cas d'Info v1/v2, 47 captures v1/v2 sur vrai 68020 émulé, structure AP20/ABI, métadonnées/flux RLE, palette/ModeID, banque occupée, mémoire, dispatch.
- **Gates B Runtime WinUAE et C AMOS Compiler EN ATTENTE.** Test unique actif : `tests/current/AGAPIC_R84_V1_V2_01.asc`. Le test R83 est déjà dans `tests/passed`. Exécuter les 2 modes, collecter `RAM:AGAPIC_R84_RUNTIME.TXT` et `RAM:AGAPIC_R84_COMPILED.TXT`. Ne pas déduire une Gate D physique ni `PRG_STATE 0`.
- Pas de nouvelle branche, pas de tag/release/Aminet, pas de binaire parallèle. Ne promouvoir que sur nouvelle autorisation explicite.

[Roadmap](ROADMAP.md) · [Contrat](AGAPIC_R84_V1_V2_CONTRACT_2026-11-14.md) · [Rapport Gate A](AGAPIC_R84_GATE_A_2026-11-14.md).

Les sections R83 et antérieures ci-dessous sont **historiques**.

---

## ÉTAT COURANT — R83 v0.13.28 PROMUE LAST_GOOD (14/11/2026)


## 27-11-2026 — S2c P1a/P1b validés, P1c intégré en source

- P1a : 114 cas, Gate A complète [46071110206](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46071110206) PASS ; correctif hauteur 1.
- P1b : 75 scénarios de registre v5, [46071530949](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46071530949) PASS.
- P1c : [intégration publique et Close/End](M19_S2C_P1C_PUBLIC_MIXED_2026-11-27.md), Gate A en attente. S2r active et LAST_GOOD protégée.


### M19 S3a.3 public mutation integration — work in progress, NOT a release

Exact qualified query parent: `c4dc1f3b462bd81b1d00dbab069e7e91e356ee615d47e66f951cc06b54edca78` (CI 47501830828). New source dispatch connects existing Sprite/Off/Flip/Limit/Bank Free and typed collision lookup to the lower adapter; the source-linked gate executes actual public Off/Bank Free against native seeded receipts and replays prior suites. No native AMOS evidence yet. Upper mutation while overlay is live, pair rearm, focus/DB and full public acquisition/render/collision regression remain release blockers. `installable=False`; no modification of the active or LAST_GOOD binaries or campaign. Do not label or activate this image as alpha.15.
