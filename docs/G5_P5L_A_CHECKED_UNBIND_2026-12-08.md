# G5-P5l-a — Desenregistrement prive P5k avec adresses controlees

**08/12/2026 — MC68020/68EC020 minimum. Qualification CPU ciblee PASS ; public 128 toujours BLOQUE.**

## Recu et provenance

- Source nouvelle : [m19_g5_p5l_checked_unbind_emit.py](../tools/m19_g5_p5l_checked_unbind_emit.py), [test CPU](../tools/test_m19_g5_p5l_checked_unbind_cpu.py).
- Commit source : [d8b3ed3](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/d8b3ed35dc52d5e99031b940d646f207027f5924) sur **main**.
- P5k precedent **octet pour octet inchange** : emetteur parent blob Git `c29ea15a3f8ab811ae96c943252183a9b587d5e8`, code natif P5k d'origine 9442 octets. L'emetteur P5l refuse tout changement de cette provenance et ajoute son entree apres le prefixe exact.
- [CI P5l et regression P5k](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48129516269) **SUCCESS** sur `d8b3ed3` : **56 controles P5l MC68020 PASS**, deux placements Unicorn (Runtime/Compiler modelises) ; regression autonome P5k **92 PASS** ; rebuild complet AP20 P5k **63 PASS** dont 42 executent les vrais octets groupes 248/263 ; audit des dix dependances 64-only conforme `BLOCKED_PUBLIC_128`. [Politique CPU/chemins](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48129516298) **SUCCESS**.
- Candidat AP20 **inchange** : P5k en RAM **205104 octets**, SHA256 `a1e27deda4d852eb475de7c1a97be67a57948f3cc30a8ee9f524220fe1e7d61a`, 264 sections. **Le suffixe P5l n'est pas lie dans ce candidat.**

## Ce que valide exactement le code natif P5l

Nouvelle entree **privee** `p5l_checked_unbind_entry`, sans token ni commande AMOS :
1. Meme proprietaire AMOS **A5** que l'enregistrement P5k ; la table P5d et son etat miroir doivent etre deja liberes.
2. Controle de l'alignement et des deux extremites par Exec `TypeOfMem` **avant toute dereference** de la garde B5.
3. Callback B7 encore present, marqueur original `P5I!` et prologue MC68020 identiques, verifications des deux extremites memoire.
4. Etat B5 **IDLE** requis : DIRTY, READY, pointeur non conforme, proprietaire incorrect, liberation partielle, ou appel repete => refus sans mutation de l'enregistrement.
5. Seulement apres ces verifications, delegation au des-enregistrement original P5k ; ABI registres AMOS et resultat D2/D3 conserves.

Essais de faute : garde debut/fin non mappee, callback debut/fin non mappe, pointeur impair ou invalide, B5 DIRTY et READY, table non liberee, proprietaire etrange, repetitions ; verification du nombre de liberations P5d. Le banc simule Exec/AMOS/graphics/Blitter : **ce n'est ni AMOS ni un essai DMA materiel**.

## Limitations et suite

**Ce controle n'est PAS une preuve de quiescence.** `TypeOfMem` confirme l'appartenance memoire au moment de l'appel, pas la duree de vie continue ; la future integration doit serialiser son propre cycle de vie AMOS et verifier la fin effective des operations Blitter et des references DMA.

La prochaine tranche **G5-P5l-b** doit raccorder de facon source-pinned les **deux snapshots B8 physiques** et leur generation/ownership, les consumers **P1e/P2d**, les mecanismes Safe/WaitBlit et Close/End. En cas d'echec intermediaire, aucun callback/pointeur ne doit devenir accessible a un autre owner ni permettre Swap. Le des-enregistrement P5l ne doit etre expose qu'apres qualification du nettoyage **B8 + P5d + B7** sur la meme candidate AP20 en RAM.

`dist/AMOSPro_AGA.Lib` **0.15.0-alpha.14**, `LAST_GOOD`, `tests/current/SPRITE_PUBLIC.asc`, ABK, tests passes et archives : **inchanges**. Gate A integrale et Gates B Runtime/C vrai Compiler/D Amiga physique **NON EXECUTEES** pour G5-P5l.
