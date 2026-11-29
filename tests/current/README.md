# 0.15.0-alpha.6 — S2h : ergonomie Sprite

**29/11/2026 — S2h 0.15.0-alpha.6 : candidate de TEST active sur `main`, bascule autorisée « CI finis next ».** [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46244806974) : 11 suites + contrôle final, double reconstruction et identité commune. Source `739da59e73bd561398162e12a773b95ed16fcbf2`. Lib 164988o SHA256 `c7004a2f9b59b8c6ee4fab612ca900857447f564b0d33f9b1c4eba17e9a83c87`, blob `b4cb6dae279ba3fafa361484f8d4f5802eeaba4e` ; ASC 19800o SHA256 `719318ea100a028afdc6a2c689d61854e19a8e08dd05c9af2b49594d0c9dbcef`, blob `398573c75a9d4577e41d1d5998ace430640594d1` ; ABK 6836o SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a` inchangée. Les 126 blocs de reçu ont été recomposés et leurs trois SHA256 recalculés. MC68020+, 111 noms / 112 signatures / 234 AP20, UNIT142 65062o, UNIT225 20616o, PC16 max 3658 avec réserve 16384o, registre v9 696o/records 196o. 5 fonctions : X/Y/I Sprite, Sprite Layer, Sprite Hotspot. Alpha.5 A/B/C PASS historique, [audit historique PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46245257348). Nouvelle campagne unique : réimport ASCII, Runtime puis Compiler réel, confirmation visuelle. B/C/D alpha.6 NON TESTÉES ; CI post-activation à relever. LAST_GOOD L2b, archives et banques inchangées, aucune promotion ni release.

## Lancer le seul test actif

1. Installer [AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) et redémarrer AMOS.
2. Garder [SPRITE_PUBLIC.asc](SPRITE_PUBLIC.asc) et [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) **dans le même dossier**. Réimporter l'ASC par Merge ASCII ; ne pas réutiliser les tokens précédents.
3. Lancer Runtime, WinUAE AGA PAL, 68030 + JIT, banque 29 libre. Compiler réel séparément.
4. Vérifier les quatre priorités du décor, le mouvement, les getters, l'édition du hotspot à l'arrêt, le refus d'édition active, le changement d'image hors écran et le retour. Confirmer restitution du curseur et fermeture.
5. Transmettre `RAM:M19_S2H_RUNTIME.TXT` puis `RAM:M19_S2H_COMPILED.TXT`. SOURCE_TAG M19_S2H_ERGONOMICS_V1. Attendus : 624 Move hérités + 8 supplémentaires, GET_OK=48, HOT_OK=8, HOT_BAD=12, OFF_GET=12, RESULT=1, ERR=0, CLEAN_ERR=0, confirmation visuelle.

[Contrat S2h](../../docs/M19_S2H_ERGONOMICS_0_15_0.md) · [Ancienne campagne alpha.5 exacte](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/570b4570ee6dd6a98cabfea4c62945f6830fceab/tests/current). La banque AGSP originale est inchangée ; l'édition se fait en RAM. Pas d'autre campagne ni de promotion LAST_GOOD.
