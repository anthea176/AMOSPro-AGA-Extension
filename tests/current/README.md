# G5/G6 0.15.0-alpha.26 — campagne WinUAE Runtime B / AMOS Compiler C

**Lib de test active après bascule explicitement autorisée le 14/12/2026, jamais LAST_GOOD.**
- [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) — **201184 octets**, SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be`, 119 commandes, 120 signatures, 260 unités AP20, **64 Bobs** ; BOBS = 65310/65534 (224 octets de marge).
- [G5_G6_ALPHA26.asc](G5_G6_ALPHA26.asc) : `G5G6_ALPHA26_BC_V1`, **11562 octets ASCII LF**, Git blob `04bc675c15ffbebb130bc625d65e0dba9918971f`. Un seul ASC courant. [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) **inchangée**, 8308 octets, SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`.
- **Gate A CPU ciblée : 610 contrôles/scénarios PASS** ([CI source/AP20, Sprites et 64 Bobs](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49237120894)). **Gate A intégrale : non établie ; Gates B/C/D alpha.26 : NON TESTÉES**. Les PASS WinUAE de l'alpha.25 sont historiques et ne se transfèrent pas.

## Préparation

1. Copier la seule bibliothèque `dist/AMOSPro_AGA.Lib` dans le même emplacement/slot `APSystem` de la configuration AMOS Professional. Sauvegarder d'abord l'ancienne Lib installée et la configuration de l'interpréteur. Vérifier **le SHA256 de la copie installée**, pas seulement celui du dépôt. Quitter et relancer complètement AMOS/WinUAE après remplacement ; ne pas réutiliser de save state ni un ancien programme tokenisé.
2. Configurer WinUAE : **AGA PAL, 68030, cycle exact, JIT désactivé** ; consigner Chip/Fast RAM, version AMOS/Compiler et éventuels écarts. Banques **24 et 29 libres** au début ; `AGSP_HOTSPOT_TEST.ABK` doit être dans le même répertoire AmigaDOS que le programme ASC et le futur exécutable.
3. Sur l'Amiga, partir d'un programme vide : **Project → Merge ASCII → `G5_G6_ALPHA26.asc`**. Vérifier que `SYS:` est un volume **persistant accessible en écriture**. Si `SYS:` est en lecture seule ou sur RAM:, adapter `_LOGROOT$` avant import/compilation et utiliser ce même chemin pour les deux modes.
4. **Gate B Runtime réelle** : lancer le programme, photographier les deux résolutions et conserver `SYS:G5G6_A26_RUNTIME.TXT` (`PRG_STATE=1`). En cas de retour non PASS, Guru ou freeze, arrêter, relever dernière étape/RC et garder la trace.
5. **Uniquement après Gate B fonctionnelle : Gate C**. Compiler **un nouvel exécutable** avec le vrai AMOS Compiler à partir de ce même ASC importé pour l'alpha.26, l'exécuter sous WinUAE, relever `SYS:G5G6_A26_COMPILED.TXT` (`PRG_STATE=-1`) et conserver des captures distinctes. Aucun Runtime ne prouve le Compiler. Le mode strict `PRG_STATE=0` écrit `G5G6_A26_INTERPRETED.TXT` mais n'est pas exigé.

## Contenu et résultats attendus

Enchaînement automatique des deux modes **320×256×256 couleurs** et **352×288×256 couleurs**, ouverture privée AGA + Double Buffer, capture d'un Bob blanc 16×16 dans AGBO 24, chargement de la banque Sprite 29, Copper RGB24 avec bandes locales 20, 80, 140, 200, 230, 255 et (seulement en 352×288) 256, puis Sprites classiques 17 et 18, refus attendu de `Aga Copper Off` (RC 0) tant qu'ils sont actifs, **64 Bobs persistants**, trois frames avec déplacements, `Aga Bob Update`, `Aga Swap`, arrêt et libérations, `Aga Screen Close`, retour à AMOS. Les vues des deux pages physiques doivent être examinées : couleurs correctes, pas de traînées, clignotements, pertes du pointeur ni corruptions du Copper à la traversée 255→256. Aucun Swap après un Update refusé.

**Pour une seule exécution complète de l'ASC** : `MODE_OK 2`, `OPENED 2`, `CLOSED 2`, `CLOSE_RETURNED 2`, `SWAPS 6`, `OFF_REFUSED 2`, `BOBS_CREATED 128` (64 × deux ouvertures), `BOB_MOVES 384` (64 × 3 × deux modes), `UPDATES 6`, `RESULT 1`, `ERR 0`, `CLEAN_ERR 0`, `VERDICT PASS`. Ce sont **des valeurs attendues**, pas des résultats WinUAE déjà obtenus. Captures/contrôles visuels séparés obligatoires pour la Gate B/C.

`MEM TOTAL_DELTA` et `MEM AGA_WINDOW_DELTA` sont mesurés après fermeture/avant réouverture du journal. Leur interprétation dépend des allocations AMOS/OS ; une différence n'est pas à elle seule une preuve de fuite. Le texte `EXPECTED LIB SHA256` est une constante dans l'ASC, **pas** une mesure de la bibliothèque réellement chargée.

**Limites** : Le banc actuel ne teste pas volontairement l'ABA destructif des banques en Runtime, ni une 65e instruction Bob avec oracle de retour fiable ; ces deux cas restent ciblés en Gate A CPU seulement. La vraie fusion Copper par AmigaOS, le DMA/Blitter et le fonctionnement Compiler doivent être observés dans WinUAE. Le matériel physique reste Gate D non testée. Aucun ancien test `OS_COPPER_REBUILD` n'est demandé.

**En cas de FAIL**, conserver le journal même partiel, dernière étape, capture, Guru/ERR, version et SHA de la Lib installée, configuration WinUAE ; **aucun rollback automatique**, aucun déplacement vers `tests/passed/`. [Plan de qualification](../../docs/G5_G6_ALPHA26_GATE_BC_PREPARATION_2026-12-13.md) · [Builder source/P2e](../../tools/m19_g5_aba_p2e_source_link.py) · [Vérificateur alpha.26](../../tools/verify_g5_g6_alpha26_delivery.py).
