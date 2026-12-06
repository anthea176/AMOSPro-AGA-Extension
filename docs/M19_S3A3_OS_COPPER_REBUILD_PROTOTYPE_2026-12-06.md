# M19 S3a.3 — prototype réel de publication User Copper sous Intuition

**06/12/2026 — source native MC68020 assemblée, séquence LVO testée CPU, NON installée.**

## Pourquoi ce prototype

L'alpha.17 échoue en Runtime B (`-206`) : la première tentative de publication arrive à `VBeamPos=18`, après la limite 6 requise et potentiellement après le `WAIT` Copper ligne14. [Audit exact](M19_S3A3_ALPHA17_INDEPENDENT_AUDIT_2026-12-06.md). Une nouvelle boucle de gardes ou un seuil repoussé ne corrigent pas la cause.

Le but du prototype est de **tester le chemin de reconstruction géré par Intuition** sans jamais écrire dans une LOF active, avant d'envisager de l'appliquer à la paire SPR0/1.

## Code réellement produit

- [Routine MC68020 OSCP_PUBLISH](../src/native/m19_s3/M19_S3A3_OS_COPPER_REBUILD_PROBE_MC68020.s) : prend l'écran `A0`, la nouvelle `UCopList` déjà construite `A1`, la précédente attendue `A2`, `IntuitionBase` `A6`, preuve de possession fournie par l'appelant `D2=1`. Rejette les pointeurs nuls/impairs, version de bibliothèque/Exec inférieure à 39 et liste déjà remplacée. Sous un **Forbid bref** : comparaison/swap de `Screen.ViewPort.UCopIns` (+64 confirmé NDK39). `Permit` avant tout appel pouvant attendre ; puis **vrais `MakeScreen` LVO -378 / `RethinkDisplay` LVO -390**, D0=1 en cas de deux retours nuls. En cas d'échec OS après la mutation, D0=-211 et **aucune libération ni restitution sauvage de l'ancien front**. D1–D7/A0–A6 et pile conservés.
- [Banc de test natif](../tools/test_m19_s3a3_os_copper_rebuild_cpu.py) : assemble deux fois le module avec VASM épinglé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, exécute ses **vraies instructions 68k** sous Unicorn `MC68020` en modélisant seulement les LVO Exec/Intuition. Deux relocations × 15 cas : succès, erreurs des deux services OS, course d'ancienne liste, mauvais droit/versions, pointeurs nuls ou impairs, doublons. Contrôles ordre des OS LVO, absence de `Forbid` lors de la reconstruction, préservation des registres, code et deux listes intactes, aucun appel de libération.
- [Programme C de référence](../tests/proto/m19_os_copper_rebuild/OS_COPPER_REBUILD.c) + [notice WinUAE](../tests/proto/m19_os_copper_rebuild/README.md) : ouvre son propre écran via NDK39, construit deux `UCopList` avec `CINIT/CWAIT/CMOVE/CEND`, appelle **réellement** `MakeScreen/RethinkDisplay` pour passer de deux bandes noir/rouge à noir/bleu puis détacher. N'utilise que `COLOR00`, **aucun registre SPR0/SPR1**, afin d'isoler le mécanisme OS sans prendre de canal à Intuition. `VBeamPos` est enregistré avant le deuxième appel.

La fonction C est une référence **indépendante** : elle n'appelle pas encore `OSCP_PUBLISH`. La routine assembleur n'est pas branchée sur `tools/m19_s3a3_dispatch_source.py` et n'est pas un token AP20 public. Les préconditions de propriétaire d'écran et d'une tâche unique ne sont pas prouvées par un pointeur ; elles restent à établir avant intégration au moteur.

## Preuves

- [CI assembleur/CPU 47656686272 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47656686272), source `76181a1fc107506b1aa8ab69338ca07f774d898b`, **30 cas MC68020 PASS**, VASM assemblage double identique, chemins et binaires protégés vérifiés.
- La première [CI 47656619588](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47656619588) était **FAIL à l'assemblage** : `moveq #-211,d0` hors intervalle -128..127. Corrigée en `move.l #-211,d0`, sans changer le protocole.
- [Compilation réelle du programme C sous VBCC + NDK39, CI 47657476502 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47657476502) : exécutable Amiga HUNK 5 736 octets, SHA256 `464eb996626381f75ef9651fd69d1969aa33385f6375886ef76cbab849b80b21`, vérifié via en-tête HUNK `$000003f3` et contenu attendu. [Artefact WinUAE à récupérer](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47657476502/artifacts/15990797190) (30 jours jusqu'au 05/01/2027) ; [instructions](../tests/proto/m19_os_copper_rebuild/README.md). L'image VBCC `m68k-amigaos-2.0.0` est épinglée à `sha256:16b72fcdecd8f7f4da9d9e66695f3f0b5b3eb1a00f05ea46e7f06727188020b9`, séparée de la toolchain VASM officielle de l'extension. Première CI : `custom` non défini sous NDK39 ; corrigé avec une expression d'adresse `COLOR00` qui ne fait aucune écriture CPU. Deuxième CI : bibliothèques d'import Amiga absentes ; ajout `-lamiga -lauto`. Ajout d'une garde OOM immédiatement après `CINIT` avant tout `CWAIT/CMOVE`. **Aucune exécution WinUAE de ce binaire** ; aucune vraie Gate A/B/C/D sur un binaire AMOS raccordé.

## Bloquants avant la première image Sprite corrigée

1. **Compiler et lancer la sonde C sous WinUAE** : observer deux bandes successives, codes de retour 1/1/1, absence de Guru. Si `MakeScreen/RethinkDisplay` ne fonctionne pas sur écran propre, abandonner cette voie.
2. **Tester le raccordement au moteur en build in-memory** depuis l'émetteur alpha.17 authentifié : seul le `Screen` possédé par AMOS doit être admis, aucune attente sous `Forbid`, contrôle de la propriété de UCopIns et des comptes rendus Intuition. Le coût de reconstruction globale impose d'abord une première publication, pas un appel par Sprite Move.
3. **Sous WinUAE réel**, assurer un Sprite1 légitimement réservé, visible à l'écran avec le nouveau chemin, les canaux classiques conservés ; vérifier les bords raster, le double buffering, le focus et la coexistence Intuition. **La sonde couleur ne démontre PAS les huit sprites.**
4. **Retraite DMA/stream** : l'OS ayant accepté une reconstruction ne démontre pas à lui seul l'absence de lecture du stream précédent. Les deux streams restent épinglés jusqu'à preuve indépendante ; `P2/P5_RETIRE=0`.
5. **Gates de la candidate exacte** : A complète, B Runtime+visuel, C Compiler réel, D physique distincte. Aucune promotion automatique.

## Contrats externes vérifiés

- NDK39 `Screen.ViewPort` +44, `ViewPort.UCopIns` +20, [écran](https://d0.se/include/intuition/screens.h) et [ViewPort](https://d0.se/include/graphics/view.h).
- [vecteurs Intuition](https://d0.se/autodocs/intuition.library) : `MakeScreen=-$17a`, `RethinkDisplay=-$186`, retours D0 uniquement valables OS39+.
- [AmigaOS Intuition Screens](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens) : `MakeScreen` prépare, `RethinkDisplay` fusionne/charge le display, coût global de plusieurs millisecondes.

**La Lib alpha.17 245660 octets, LAST_GOOD 136708 octets, ASC 19942 octets et ABK 8308 octets restent strictement inchangés.** `safe_to_free_any_stream=false`, `public_p5_integrated=false`, `installable=false`, Gate B alpha.17 `-206` toujours FAIL.
