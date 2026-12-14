# M19 G5/G6 alpha.26 — qualification WinUAE Runtime B / AMOS Compiler C (14/12/2026)

## Conclusion et origine des preuves

**Gate B fonctionnelle PASS, Gate C fonctionnelle PASS, rendu visuel OK selon l'auteur.** Ce verdict ne concerne que le scénario `G5G6_ALPHA26_BC_V1` réellement exécuté sous WinUAE en deux modes vidéo, et **ne vaut ni Gate A intégrale, ni Gate D, ni promotion de la bibliothèque**.

- Dépôt `anthea176/AMOSPro-AGA-Extension`, branche **`main` uniquement**. Binaire de test actif `dist/AMOSPro_AGA.Lib`, **0.15.0-alpha.26**, **201184 octets**, SHA256 Git `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be`, 119 noms / 120 signatures / 260 unités AP20, 64 Bobs persistants, 224 octets de marge BOBS. [Bascule Git](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/bb0fa8f2117080ce72dd0013fcada5bc72fafb02).
- ASC unique `tests/current/G5_G6_ALPHA26.asc`, **11562 octets ASCII**, Git blob `04bc675c15ffbebb130bc625d65e0dba9918971f`, `SOURCE_TAG G5G6_ALPHA26_BC_V1`, [protocole](../tests/current/README.md). Banque `AGSP_HOTSPOT_TEST.ABK` de 8308 octets inchangée, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`.
- **Deux fichiers originaux transmis par l'auteur le 14/12/2026**, archivés **octet pour octet**, ASCII et **208 lignes CRLF** chacun, sans normalisation ni réécriture :
  - [G5G6_A26_RUNTIME_2026-12-14.TXT](evidence/G5G6_A26_RUNTIME_2026-12-14.TXT) — **5138 octets**, SHA256 `928076e01485b5555a788ceca3938057c1547852bfa80f69d0ecfd2c8335ebe5`, Git blob `daa83b8225a6b9ab3d57194bf00b7565acc54431`.
  - [G5G6_A26_COMPILED_2026-12-14.TXT](evidence/G5G6_A26_COMPILED_2026-12-14.TXT) — **5139 octets**, SHA256 `76004f069b4477bfefe61fa3b34cec8782e7365720c6cd7a4ce897255c0a930e`, Git blob `ffd3d58a76ab98e2f8f65aa00cbddee729f45c2d`.
- [Vérificateur statique](../tools/test_g5g6_alpha26_bc_evidence.py) : contrôle l'identité des deux **journaux archivés** et leurs témoins fonctionnels ; sa réussite ne relance **pas WinUAE** et ne fabrique pas un binaire Compiler.

## Relevés réels

| Observable, par exécution | Runtime B | Compiler C |
| --- | ---: | ---: |
| `PRG_STATE` / `RUN_MODE` | `1 / RUNTIME` | `-1 / COMPILED` |
| CPU observé | 68030 (`ATTNFLAGS 32823`) | 68030 (`ATTNFLAGS 32823`) |
| Résolutions indexées, 256 couleurs | 320×256 puis 352×288 : PASS | 320×256 puis 352×288 : PASS |
| Bobs créés / déplacements / mises à jour | 128 / 384 / 6 | 128 / 384 / 6 |
| Swaps réussis / refus attendus `Copper Off` avec Sprite | 6 / 2 | 6 / 2 |
| `OPENED / CLOSED / CLOSE_RETURNED` | 2 / 2 / 2 | 2 / 2 / 2 |
| `MODE_OK` | 2 | 2 |
| `RESULT / ERR / CLEAN_ERR` | **1 / 0 / 0** | **1 / 0 / 0** |
| `VERDICT` | **PASS** | **PASS** |
| Chip libre avant ouverture / après fermeture du journal | 1 793 424 / 1 793 424 | 1 758 976 / 1 758 976 |
| Fast libre avant ouverture / après fermeture du journal | 137 854 384 / 137 854 384 | 137 546 128 / 137 546 128 |
| `MEM TOTAL_DELTA CHIP / FAST` | **0 / 0** | **0 / 0** |
| `MEM AGA_WINDOW_DELTA CHIP / FAST` | **0 / 0** | **0 / 0** |

Le journal confirme dans les deux résolutions les codes de retour **1** de `Aga Copper On`, des Sprites 17/18, de `Aga Bob Update`, de chaque Swap, de `Aga Sprite Off`, du `Aga Copper Off` final et de `Aga Sprite Bank Free`. L'appel `Aga Copper Off` tant que les Sprites sont présents donne le **refus prévu 0**, deux fois par exécution.

Pour les bandes `COLOR00` 24 bits, tous les `Aga Copper Wait` et `Aga Copper RGB` répondent **1** (rouge `$E72539`, vert `$36D872`, bleu `$274BEB`, orange `$FF9A27`, violet `$9835D2`, blanc cassé `$FEFCEA`). Le mode **352×288** accepte en plus la ligne locale **256** et `$16CADE`. Les deux modes réussissent la fermeture et la réouverture de l'écran sans erreur remontée.

Les témoins mémoire **P0 = P3** et **P1 = P2** pour Chip et Fast, dans chaque exécution ; la fenêtre d'ouverture du journal représente 184 octets Fast transitoires avant sa fermeture. La stabilité sur **un lancement Runtime et un lancement Compiler** n'est pas une preuve d'absence de fuite en endurance.

## Attestations et limites de qualification

- L'auteur indique explicitement **« rendu ok »** pour cette campagne. **Aucune capture d'écran n'a été fournie à archiver** ; la confirmation visuelle est conservée comme déclaration de l'auteur, non comme contrôle pixel-exact indépendant ni capture des deux pages.
- Le texte `EXPECTED LIB SHA256` est une **constante de l'ASC** ; il n'établit pas à lui seul le SHA de la Lib réellement copiée dans `APSystem` ni celui chargé en mémoire. Le SHA du fichier Git est vérifié séparément.
- Les paramètres JIT, configuration complète WinUAE, versions AMOS/Compiler/OS et SHA de la Lib **sur l'installation WinUAE** ne figurent pas dans les journaux : ne pas les inventer. Les traces attestent bien **68030**.
- Aucune validation indépendante de `Bnk.Change` / invalidation **ABA réelle de banque**, ni du refus du **65e Bob** via l'API AMOS, ni de la profondeur 1–7 plans, de HiRes/NTSC/overscan, ni d'endurance multi-lancements. Les cas ABA/65e Bob possèdent **uniquement les contrôles Gate A CPU modélisés** du jalon P2h.
- **Gate A CPU ciblée : 610 contrôles/scénarios PASS** ([CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49251962451)), **Gate A intégrale non établie**. **Gate B PASS / Gate C PASS** sur les preuves ci-dessus. `PRG_STATE=0` strict et **Gate D sur Amiga physique : NON TESTÉS**.

## Suite proposée — pas de bascule ni de promotion

1. **G5-P4b (prochaine priorité de généralisation 0.15)** : auditer les **images AGBO, dimensions/profondeurs/stride, longueurs et budgets mémoire**, avec les plafonds décidés par l'auteur (notamment 64 Bobs persistants et registre 256 banques), puis cibler les limites arbitraires. Tests CPU/oracles pixelliques de tailles/profondeurs variées **avant** toute candidate.
2. **Contrat ABA natif** : tester les changements de banque `Bnk.Change`, l'invalidation du cache, le refus pré-Update/Swap, les scénarios 255/256/257 de registre et le refus propre du 65e Bob là où les retours API sont observables. Préparer l'argumentaire source/risque et **ne pas inventer d'appel AMOS**.
3. **Regrouper en un seul banc Runtime/Compiler** les corrections vérifiées en CI ; pas de répétition immédiate de l'essai alpha.26 qui vient de réussir. Endurance et Amiga physique sont des campagnes distinctes.

**Aucune modification de `dist/`, de `tests/current/*.asc`, de l'ABK ou des `tests/passed/` dans cet archivage ; `LAST_GOOD` P2d-L2b préservée. Aucun nouveau développement natif, changement de capacité, livraison alpha.27 ou promotion autorisés par la seule réception des résultats.**
