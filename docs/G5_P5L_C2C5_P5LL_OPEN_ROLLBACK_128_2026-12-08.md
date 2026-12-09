# G5-P5l-c2c5 — récupération privée après échec de la deuxième allocation B8

**08/12/2026 — MC68020 minimum. Candidate en RAM seulement ; aucune activation publique.**

## Chaîne source et panne visée

Le jalon [c2c4](G5_P5L_C2C4_P5LK_CLOSE_RETIRE_128_2026-12-08.md) est qualifié : [CI native+AP20 48171774831 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48171774831), **56 CPU P5lk PASS + 12 AP20 PASS**. Sa candidate privée 224172 octets, SHA256 `27e05ddf0d11d172cf90c1e2ba4e8d310dc2ab3e9e92d0e5f6ec0b9b00bf9094`, contient 279 sections, groupe263 28372 octets, PC16 maximum 28486, stub privé278 et 119 signatures AMOS identiques. Aucune Lib n'a été installée.

**Problème c2c5** : P5k peut initialiser l'unique propriétaire P5d 128 et enregistrer le callback B7, puis la deuxième allocation du snapshot B8 échoue. Le B8 d'origine annule la première allocation, laissant B8/P5lb vides **mais P5d/P5k toujours vivants**. Le chemin P5lk ne traite pas cette panne : sa fermeture normale requiert un B8 déjà lié et un epoch non nul.

## Correction privée et règles de libération

- [Émetteur natif P5ll](../tools/m19_g5_p5ll_unbound_open_rollback_emit.py), append-only au source P5lk exact, blob Git `bba9b8a453656eae67e7d4d9aee59ee21f7738ed`.
- [Test CPU MC68020](../tools/test_m19_g5_p5ll_unbound_open_rollback_cpu.py) : deux implantations simulées, seconde allocation B8 refusée, Screen encore ouvert, propriétaire étranger, B8 lié, puis fermeture B7 réelle avec services OS/DMA **modélisés**, cleanup unique et refus de répétition.
- [Builder RAM AP20](../tools/build_m19_g5_p5ll_ap20_128_private_in_memory.py) et [test HUNK/V2/PC16](../tools/test_m19_g5_p5ll_ap20_private_link.py). Le parent source P5lk est verrouillé au SHA ci-dessus, conservation des 119 signatures AMOS et des anciennes sections, groupe263 append-only, stub privé279.

**Le nouveau service `p5ll_abort_unbound_open_after_close_128_entry` N'APPELLE PAS Screen Close.** Le caller doit avoir **déjà exécuté avec succès l'original B7 guarded Close** sur la tâche propriétaire. Le service vérifie A5 enregistré, les six champs P5lb à zéro, l'absence de toute ressource B8 et des deux snapshots, la validité mémoire de la structure AGA et `Screen* == NULL`. À cette seule condition, il exige également **`p5k_owner_idle` (callback source authentifié et B5 IDLE) AVANT toute libération**, puis exécute les originaux `object_close_entry` (P5d) et `p5l_checked_unbind_entry` (P5k). Un B5 DIRTY/READY interdit donc toute libération partielle de P5d. Tout échec de précontrôle refuse sans libération.

**Ce n'est pas encore une transaction Open publique complète** : il reste à relier dans la même séquence sérialisée la fermeture B7 sur échec de P5k ou B8, le rollback P5ll et les autres consommateurs publics 64. Aucun endpoint public `Open/Close/End` n'est rebindé. B5 IDLE et TypeOfMem ne prouvent pas la quiescence physique DMA.

## Résultat de qualification c2c5 vérifié

[CI 48174712972 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48174712972) après correction du garde B5 : **70 tests CPU MC68020 P5ll PASS**, deux placements simulés, injection B8 seconde allocation, refus Screen vivant et B5 DIRTY, rollback unique ; **12 AP20/HUNK/PC16 PASS**. Candidate RAM **224520 octets**, SHA256 `7c0d769429b2573fe56e52d7504dd43eca4330c1fa398a9ad29af92e585babff`, **280 sections**, groupe263 **28724 octets**, déplacement PC16 maximal **28846**, stub privé279, **119 signatures AMOS byte-exact**. Gate A ciblée PASS. Gate A intégrale publication/B/C/D et preuve DMA réelle non exécutées.

## Qualification

[CI source MC68020 et liaison RAM AP20](../.github/workflows/m19-g5-p5lh-chip-retire.yml) : prendre les résultats exacts du workflow après exécution. Ne jamais confondre placement CPU nommé `compiled` avec un vrai exécutable AMOS Compiler.

**Statut initial : tests c2c5 en cours, Gate A ciblée encore à confirmer ; Gates B/C/D, DMA physique et Gate A intégrale de publication non exécutées.** L'audit des 10 consommateurs publics historiques 64 reste **BLOCKED_PUBLIC_128**.

**Protégés :** `dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/SPRITE_PUBLIC.asc`, `tests/current/AGSP_HOTSPOT_TEST.ABK`, `tests/passed/` et archives.
