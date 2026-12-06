# M19 — essai OS Copper (sans remplacer la Lib AMOS)

**Prototype indépendant 68020 / AmigaOS V39+** destiné à répondre au défaut Runtime `-206` de la première publication exclusive alpha.17. **Ce n'est pas encore une nouvelle version AGA de l'extension.**

**Programme C effectivement compilé avec VBCC et NDK 3.9 : [CI PASS 47657476502](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47657476502).** Exécutable Amiga HUNK **5 736 octets**, SHA256 `464eb996626381f75ef9651fd69d1969aa33385f6375886ef76cbab849b80b21`. Image du compilateur isolé épinglée à `sha256:16b72fcdecd8f7f4da9d9e66695f3f0b5b3eb1a00f05ea46e7f06727188020b9`. Aucun changement de toolchain pour la Lib AGA.

## Essai à exécuter dans WinUAE

Ce test utilise **un écran privé 320×200 et une USER Copper List**. Il change uniquement `COLOR00` : il ne modifie **aucun pointeur de Sprite0/Sprite1** et ne vole aucun canal à Intuition.

**Pour exécuter sans recompiler :**

1. Télécharger l'[artefact compilé OS_COPPER_REBUILD](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47657476502/artifacts/15990797190) depuis GitHub Actions (archive de transport contenant le fichier exécutable sans extension). Le SHA256 ci-dessus s'applique **au fichier HUNK extrait**, pas à l'archive. L'artefact reste conservé 30 jours, jusqu'au 05/01/2027.
2. Copier `OS_COPPER_REBUILD` dans un dossier WinUAE partagé avec l'AmigaOS 3.x et exécuter `OS_COPPER_REBUILD` dans le Shell de l'Amiga ; aucun remplacement d'`AMOSPro_AGA.Lib`.
3. Observer les couleurs et les trois lignes de résultat. En cas de retour `-211`, de Guru ou d'écran bloqué, arrêter la campagne, conserver le journal et ne pas relancer dans le même état.

**Pour reconstruire depuis le source** avec VBCC + NDK39+ (AmigaOS 3.x, option `-cpu=68020`) :

```text
vc +aos68k -cpu=68020 -c99 -I<NDK_INC> -L<NDK_LIB> -o=OS_COPPER_REBUILD OS_COPPER_REBUILD.c -lamiga -lauto
OS_COPPER_REBUILD
```

Le source C utilise les véritables `CINIT/CWAIT/CMOVE/CEND`, `OpenScreenTagList`, `MakeScreen`, `RethinkDisplay` et `WaitTOF`. **Il compile et se lie réellement sous VBCC/NDK39 en CI.** La syntaxe et la production HUNK sont vérifiées ; **aucune exécution dans WinUAE/AmigaOS n'a été effectuée dans cette campagne.**

**Résultat attendu**, si WinUAE accepte ce protocole : écran avec deux bandes de couleurs (noir/rouge), puis noir/bleu ; affichage pendant environ 65 VBL à chaque étape ; retour au Shell avec trois `RC 1` et `OSCP PROBE PASS`. Le `VBeamPos` avant la seconde reconstruction est imprimé, sans imposer une ligne maximale. Un résultat visible différent ou un `RC -211` signifie **non qualifié**.

La fonction C de référence et la fonction native de l'extension ne sont **pas appelées l'une par l'autre**. Le [relais assembleur](../../../src/native/m19_s3/M19_S3A3_OS_COPPER_REBUILD_PROBE_MC68020.s) reproduit l'ordre OS et les conditions, pour une future liaison source au moteur sur **un Screen qu'il possède effectivement**. Son [banc CPU](../../../tools/test_m19_s3a3_os_copper_rebuild_cpu.py) teste les vrais opcodes 68020 sous mocks des quatre LVO ; **pas** le réel graphics.library ni le scheduler d'Intuition.

## Exigences avant essai

- Sauvegarder la configuration WinUAE / utiliser un environnement de test. L'ASC `tests/current/SPRITE_PUBLIC.asc` et la bibliothèque AGA active sont inchangés.
- Si une phase renvoie autre chose que `1`, **ne pas relancer** dans la même session avant d'avoir examiné le problème. Le prototype retient volontairement les deux listes et l'écran en cas d'état incertain `-211`, plutôt que les libérer.
- Le retour `MakeScreen/RethinkDisplay = 0` prouve au maximum que l'OS accepte sa reconstruction. **Il ne certifie pas** la frame affichée, la sécurité du DMA Sprite, la réutilisation d'anciens streams, ni les huit sprites.
- Si ce test visuel est bon : instrumenter ensuite un écran privé avec Sprite1 **acquis via graphics.library**, les vraies images, la génération n+1 et une preuve de retraite DMA. **Ne pas** modifier une LOF active, abaisser une garde, ou appeler `P5_RETIRE` pour faire passer l'essai.

## Périmètre de la livraison

[CI native](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47656686272) : **30 cas CPU PASS**, double VASM épinglé MC68020, checks de fichiers protégés. **La compilation du C est désormais PASS** (CI distincte ci-dessus). Le rendu WinUAE, les Gates B/C/D et la qualification mémoire/DMA restent **non exécutés**.

Aucun nouvel ASC actif, aucune Lib installable, aucun changement de `LAST_GOOD`, aucun artefact de release.
