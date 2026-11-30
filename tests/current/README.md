# Alpha.9 — M19 S2k — campagne de TEST active

Candidate autorisée sur main le 29/11/2026. [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46308002437) ; [préflight strict et reçu PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46316929618). B Runtime, C Compiler réel et visuel PASS le 30/11/2026. [Rapport et journaux](../../docs/M19_S2K_NATIVE_BC_2026-11-30.md). D physique et PRG_STATE 0 non testés. Fast -2304o par mode, journal RAM ouvert, cause résiduelle non isolée.

- [Lib active](../../dist/AMOSPro_AGA.Lib) : 175200 octets, SHA256 `4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b`, blob `3cad03fe397d4ee3be7cdd6c386d847a03dee18c`.
- [SPRITE_PUBLIC.asc](SPRITE_PUBLIC.asc) : unique ASC actif, 15562 octets, SHA256 `1ac15a0104891f0ab94ad03ff15c37a2f7204cc10a1b9091782c2ba6cd9ebb48`, blob `a1274c552b404fbd3e6b5fa3f881d8cd159a4afc`.
- [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) : 6836 octets, blob `fcc7f978aa73ae755d8028905f8e4a84c001214e`, inchangé.

MC68020+, AGA PAL 320×256×256, graphics.library V39/40. Installer la Lib, relancer AMOS, Merge ASCII de ce nouvel ASC (tokens remappés), ABK à côté de l'ASC au lancement. Banques 24 et 29 libres et une banque scratch 100..255. Bob AGBO créé en RAM ; ne pas charger d'autre ASC. Lancer Runtime (PRG_STATE 1), puis compiler de nouveau et lancer le programme compilé (PRG_STATE -1). L'interpréteur (0) reste distinct.

Attendus : SS_OK 64, SB_OK 28, REFUSE_OK 19, BYTE_OK 6816, VIS_OK 23, RESULT 1 ERR 0 CLEAN_ERR 0 CLOSE_RETURNED 1. 50 VBL par étape visuelle. Vérifier les recouvrements et les contacts de bord, le motif Bob jaune, les retournements, les limites différées puis publiées, le cache Sprite après Erase. Le Bob sans masque pen 0 est opaque pour la collision, même s'il se confond visuellement avec le fond noir. Retour AMOS et nettoyage attendus.

Journaux RAM:M19_S2K_RUNTIME.TXT et RAM:M19_S2K_COMPILED.TXT ; les deux journaux et la confirmation visuelle ont été reçus et archivés dans le rapport. LAST_GOOD P2d-L2b protégée ; aucune promotion automatique. [Contrat](../../docs/M19_S2K_COLLISIONS_0_15_0.md).
