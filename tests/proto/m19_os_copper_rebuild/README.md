# M19 — essai OS Copper (sans remplacer la Lib AMOS)

**Prototype indépendant 68020 / AmigaOS V39+** destiné à répondre au défaut Runtime `-206` de la première publication exclusive alpha.17. **Ce n'est pas encore une nouvelle version AGA de l'extension.**

## Essai à exécuter dans WinUAE

Ce test utilise **un écran privé 320×200 et une USER Copper List**. Il change uniquement `COLOR00` : il ne modifie **aucun pointeur de Sprite0/Sprite1** et ne vole aucun canal à Intuition.

Dans un environnement avec **VBCC + NDK39+ configuré** (cible AmigaOS 3.x, compilateur acceptant `-cpu=68020`) :

```text
vc +aos68k -cpu=68020 -c99 -o=OS_COPPER_REBUILD OS_COPPER_REBUILD.c
OS_COPPER_REBUILD
```

Le source C utilise les véritables `CINIT/CWAIT/CMOVE/CEND`, `OpenScreenTagList`, `MakeScreen`, `RethinkDisplay` et `WaitTOF`. Le test **n'a pas encore été compilé/exécuté par un compilateur Amiga** dans cette campagne ; les commandes ci-dessus constituent le protocole de validation sur ta machine.

**Résultat attendu**, si WinUAE accepte ce protocole : écran avec deux bandes de couleurs (noir/rouge), puis noir/bleu ; affichage pendant environ 65 VBL à chaque étape ; retour au Shell avec trois `RC 1` et `OSCP PROBE PASS`. Le `VBeamPos` avant la seconde reconstruction est imprimé, sans imposer une ligne maximale. Un résultat visible différent ou un `RC -211` signifie **non qualifié**.

La fonction C de référence et la fonction native de l'extension ne sont **pas appelées l'une par l'autre**. Le [relais assembleur](../../../src/native/m19_s3/M19_S3A3_OS_COPPER_REBUILD_PROBE_MC68020.s) reproduit l'ordre OS et les conditions, pour une future liaison source au moteur sur **un Screen qu'il possède effectivement**. Son [banc CPU](../../../tools/test_m19_s3a3_os_copper_rebuild_cpu.py) teste les vrais opcodes 68020 sous mocks des quatre LVO ; **pas** le réel graphics.library ni le scheduler d'Intuition.

## Exigences avant essai

- Sauvegarder la configuration WinUAE / utiliser un environnement de test. L'ASC `tests/current/SPRITE_PUBLIC.asc` et la bibliothèque AGA active sont inchangés.
- Si une phase renvoie autre chose que `1`, **ne pas relancer** dans la même session avant d'avoir examiné le problème. Le prototype retient volontairement les deux listes et l'écran en cas d'état incertain `-211`, plutôt que les libérer.
- Le retour `MakeScreen/RethinkDisplay = 0` prouve au maximum que l'OS accepte sa reconstruction. **Il ne certifie pas** la frame affichée, la sécurité du DMA Sprite, la réutilisation d'anciens streams, ni les huit sprites.
- Si ce test visuel est bon : instrumenter ensuite un écran privé avec Sprite1 **acquis via graphics.library**, les vraies images, la génération n+1 et une preuve de retraite DMA. **Ne pas** modifier une LOF active, abaisser une garde, ou appeler `P5_RETIRE` pour faire passer l'essai.

## Périmètre de la livraison

[CI native](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47656686272) : **30 cas CPU PASS**, double VASM épinglé MC68020, checks de fichiers protégés. La compilation du C, le rendu WinUAE, les Gates B/C/D et la qualification mémoire/DMA restent **non exécutés**.

Aucun nouvel ASC actif, aucune Lib installable, aucun changement de `LAST_GOOD`, aucun artefact de release.
