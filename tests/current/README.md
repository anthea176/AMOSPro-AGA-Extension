# Alpha.11 — M19 S3a.2 — campagne de TEST active

Candidate activée sur main le 01/12/2026 avec accord de l'auteur. [Gate A intégrale et reçu PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46713587344) : 20/20 jobs, double reconstruction, 5328 contrôles CPU hérités et 18 configurations publiques canal1 V39/V40. B Runtime, C vrai Compiler, visuel, D physique et PRG_STATE 0 NON TESTÉS. [Rapport de livraison](../../docs/M19_S3A2_GATE_A_DELIVERY_2026-12-01.md) ; alpha.10 [B/C et visuel PASS](../../docs/M19_S3A1_NATIVE_BC_2026-12-01.md) historique.

- [Lib active](../../dist/AMOSPro_AGA.Lib) : 180456 octets, SHA256 `956990070b25e18fa82e8e1ec9497743d9cacf1eb6ec3d53b7a722ea3275fd29`, blob `cd48e66ae9913ab8e2456af42db367ea4b109d35`.
- [SPRITE_PUBLIC.asc](SPRITE_PUBLIC.asc) : unique ASC actif, 23827 octets, SHA256 `39945dbbd6d3cb04fca693d6736f0ac6820fbee2e2345a836fb67b4b7cdb8c36`, blob `55f72702725e9aabbc2182021dfc2eb20f9c6883`.
- [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) : **nouvelle ABK obligatoire**, 8308 octets (charge 8288), SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`, blob `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`. 24 images historiques identiques + six frames simples (25..30) aux couleurs 17..19.

MC68020+, AGA PAL 320x256x256, graphics.library V39/40. Installer la nouvelle Lib, relancer AMOS, **Merge ASCII** de ce nouvel ASC et placer la nouvelle ABK à côté. Banques 24 et 29 libres et une banque scratch 100..255. Bob AGBO créé en RAM. Lancer Runtime (PRG_STATE 1), puis compiler de nouveau et lancer le programme compilé (PRG_STATE -1). L'interpréteur (0) reste distinct. Noter configuration et version graphics.library utilisées.

Attendus CHANNEL_OK 216, PTR_OK 3, PTR_SKIP 0, PTR_REF 9, PTR_MIX_OK 3, PTR_MIX_SKIP 0, SS_OK 64, SB_OK 28, REFUSE_OK 19, BYTE_OK 8288, VIS_OK 35, RESULT 1 ERR 0 CLEAN_ERR 0 CLOSE_RETURNED 1. Observer six puis sept simples, mélange et trois attachés, largeur 16/32/64, animation/réemploi et collisions ; déplacer le pointeur pendant les pages du septième sprite et vérifier son rendu et le retour AMOS. Le canal 1 est conditionnel : si POINTER_CONTEXT_REFUSED, conserver les RC SIMPLE/MIXED par largeur, le journal et l'observation ; aucun PASS du septième canal n'est déduit.

Journaux RAM:M19_S3A2_RUNTIME.TXT et RAM:M19_S3A2_COMPILED.TXT à conserver. [Contrat](../../docs/M19_S3A2_POINTER_CHANNEL.md). LAST_GOOD P2d-L2b protégée, aucune promotion automatique. CI rapide post-activation à relever.
