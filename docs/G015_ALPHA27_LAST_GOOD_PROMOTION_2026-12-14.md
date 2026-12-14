# G015 alpha.27 — promotion LAST_GOOD interne

**14 décembre 2026 — décision auteur :** « je pense pas que ce soit tres important on peux toujours fermer manuellment l ecran aga », puis « ok si on a finis j aimerai mettre la liben last good avant d attaquer autre chose ». Promotion interne avec réserve explicite sur End Runtime ; pas de validation exhaustive ni publication 0.15.

## Identité et provenance

- Avant promotion : [16e5cedc9f786809f96699bf04224f456b9d703f](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/16e5cedc9f786809f96699bf04224f456b9d703f). Les deux Lib de dist/ utilisent le même blob Git `5260bb38bc85bfdb89969fc65dbfa73d83fdb934`, 201184 octets SHA256 `ffaa3172b4f3c4c4afa86f1de687ecb1a7c041f717d9f58342c7729b0573af82`, déjà actif et testé. Version alpha.27 MC68020+, 119 commandes/120 signatures/260 AP20, 64 Bobs, CORE 158 et BOBS 224 octets libres. [Builder source](../tools/m19_g015_alpha27_font_end_source.py) à d498796c41899f7a85c371850ba186839601d329 ; [reçu exact](../tools/verify_g015_alpha27_delivery.py). Aucune reconstruction ni modification native.
- [Ancienne LAST_GOOD P2d-L2b](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/dist/AMOSPro_AGA_LAST_GOOD.Lib) : 136708 octets SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, blob `2809b4b409eea9e234df1b96bf2b08bd393d8c85` récupérable à cette ref, sans nouvelle archive binaire. Les builders et preuves historiques L2b/alpha26 doivent utiliser leurs refs figées, non le slot mobile.
- [ASC testé](../tests/current/G015_ALPHA27_TRANSVERSAL.asc) : 47548 octets, SHA256 `1c0096e37dc8d2cf4c58dcdcbe31a05036b47bfde6037b314516ca18d683adce`, blob `ee5e7612dc6f3b3319fc9a6f28ce72fca4f3303a`. ASC unique et deux ABK inchangées.
- [A ciblée 8/8 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49403443493) et [préflight/identité PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49406451638), OS/AMOS modélisés. Le garde de livraison autorise exclusivement les quatre blobs exacts de cette transition et conserve les protections historiques. Le garde canonique alpha26 obsolète est adapté. CI post-promotion à vérifier séparément.

## Journaux et qualification réelle

| Mode | Journal original, octets CRLF | SHA256 |
| --- | --- | --- |
| B Runtime, Prg State 1 | [Original](evidence/G015_A27_RUNTIME_2026-12-14.TXT), 3992 octets, blob `f9dcf2b338ffcd4781df05fa89f4f5efb77baa0f` | `ef4c15a681e9870473e9c7bf32083c065cfc92c7638349ea3b69c4a97c881d01` |
| C Compiler, Prg State -1 | [Original](evidence/G015_A27_COMPILED_2026-12-14.TXT), 3989 octets, blob `76eaa45ddcd469fd6502c0b500721e1b4a544e8c` | `9d0c64a78c4002400f107b499fcadc2ab6d07df366e40eac23fabf7a8a181796` |

127 lignes CRLF chacun ; les octets correspondent exactement aux fichiers transmis. SOURCE_TAG G015_ALPHA27_TRANSVERSAL_V1, SHA Lib attendu (non mesuré indépendamment sur la copie installée). Les deux modes réussissent IFF, modes 1/4/8 plans, FICON/FICHIP, CBlock, AGAPIC, Batch513, C2P, AGBO pixels, ID64, Sprite, Copper RGB4 puis RGB24, mixte 64 Bobs, trois Update/Swap, deux Bank Swap avec rebind, refus Copper Off et stale Draw RC0. Cinq fermetures explicites, EXPLICIT_PASS1, puis BankFont privée et END_READY1, RESULT0 ERR0 CLEAN_ERR0, READY_FOR_END.

**Le journal se termine avant End.** L'auteur confirme « rendu ok mais on reste sur lecran ouvert, en interpreté » ; à « En compilé, le dernier écran se ferme-t-il normalement ? », répond « oui ». Rendu confirmé, B fonctionnelle hors fermeture automatique, End B FAIL, C fonctionnelle et End PASS observé. Cause exacte non déterminée ; strict Prg State0 et Amiga physique D non testés.

| Mémoire (journal ouvert, cinq Close, avant End) | Runtime | Compiler |
| --- | ---: | ---: |
| Chip libre initial/final | 1793424 / 1793424 | 1639376 / 1639376 |
| Fast libre initial/final | 137845592 / 137828568 | 137224984 / 137224984 |
| Delta Chip | 0 | 0 |
| Delta Fast | -17024 | 0 |

Pas de mesure après End ni preuve de fuite ; delta Runtime d'origine non établie. [Contrôle des journaux](../tools/test_g015_alpha27_bc_evidence.py) purement statique.

## Réserves et suite

End Runtime : Aga Screen Close, Amos To Front, puis End dans les applications ; ne pas masquer le défaut dans le banc ni désactiver les gardes. Fast Runtime -17024 à surveiller. [Matrice alpha.26 historique](G015_ALPHA26_API_MATRIX_2026-12-14.md) 118/120 signatures A/S, deux diagnostics, pas de couverture exhaustive ; AGPC cache 16×16×8 et Playfield PAL 320×256×8, D, strict0, endurance restent à disposer. Jalon fonctionnel G0–G6 clôturé pour la base interne avec ces réserves. M21 avant M20 selon roadmap ; présenter périmètre et coûts avant tout nouveau chantier. Pas de nouveau test WinUAE de répétition, alpha.28 imposée, tag ou release. La 0.14.1 historique reste liée à L2b figée.
