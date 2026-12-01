# Alpha.10 — M19 S3a.1 — campagne de TEST active

Candidate activée sur main le 01/12/2026 avec accord de l'auteur. [Gate A intégrale + reçu PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46525044058) : 20/20 jobs, double reconstruction, 5328 contrôles CPU et sept suites de liaison/régression. [Runtime B, vrai Compiler C et visuel PASS](../../docs/M19_S3A1_NATIVE_BC_2026-12-01.md), D physique et PRG_STATE 0 non testés. Alpha.9 B/C/visuel PASS reste historique ([rapport](../../docs/M19_S2K_NATIVE_BC_2026-11-30.md)).

- [Lib active](../../dist/AMOSPro_AGA.Lib) : 178228 octets, SHA256 `53307d958554be08d8cb399291d02aeade542d45873bf028234701b9a9253ecf`, blob `33bc89a2b8a6a44cf2e8f0ab323fd57e730cc324`.
- [SPRITE_PUBLIC.asc](SPRITE_PUBLIC.asc) : unique ASC actif, 20326 octets, SHA256 `1192f2d873b772579f94c4d9226d4f4583f894565f0b38288b0a8673f21945f1`, blob `418585af17cc5d6e7c0715d70850ab12d4ad9347`.
- [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) : 6836 octets, SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a`, blob `fcc7f978aa73ae755d8028905f8e4a84c001214e`, inchangée.

MC68020+, AGA PAL 320x256x256, graphics.library V39/40. Installer la Lib, relancer AMOS, **Merge ASCII** de ce nouvel ASC (indices AP20 remappés), ABK à côté de l'ASC au lancement. Banques 24 et 29 libres et une banque scratch 100..255. Bob AGBO créé en RAM. Lancer Runtime (PRG_STATE 1), puis compiler de nouveau et lancer le programme compilé (PRG_STATE -1). L'interpréteur (0) reste distinct.

Attendus : CHANNEL_OK 216, SS_OK 64, SB_OK 28, REFUSE_OK 19, BYTE_OK 6816, VIS_OK 32, RESULT 1 ERR 0 CLEAN_ERR 0 CLOSE_RETURNED 1. Vérifier six simples, mélange et trois attachés pour 16/32/64, animation/réemploi, rang et palette partagée, collisions et rendu hérités, retour AMOS et nettoyage. Ne pas déduire une Gate B/C du modèle CPU.

Journaux RAM:M19_S3A1_RUNTIME.TXT et RAM:M19_S3A1_COMPILED.TXT à conserver après chaque essai. [Contrat](../../docs/M19_S3A1_CHANNELS.md). LAST_GOOD P2d-L2b protégée ; aucune promotion automatique. CI rapide post-activation 3/3 PASS. S3a.2 source-only ; aucun nouvel ASC à lancer.
