# Line et Quad · WinUAE alpha.29

Bascule de test autorisée le 17/12/2026. Runtime B et Compiler C validés le 18/12/2026. [Banc de performance](../proto/hwarf_cracktro/LQ29.md). M21 suspendu.

1. Sauvegarder la Lib installée. Copier [AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) dans APSystem, même slot. Vérifier 205 500 octets et SHA256 `3f3cc184aa99ae7024d8db885a2fd79359738780e37c55b62b96e371bef1a6a4`. Le journal indique seulement la valeur attendue.
2. Redémarrer WinUAE sans état sauvegardé, AGA PAL 68030 JIT actif pour la qualification fonctionnelle. Conserver les anciens journaux avant de relancer. SYS doit être accessible en écriture.
3. Dans un programme vierge, Project → Merge ASCII de [LQ_ALPHA29.asc](LQ_ALPHA29.asc). Banque 12 libre, aucun ABK externe. Lancer en Runtime puis compiler à neuf avec AMOS Compiler et lancer l’exécutable.
4. Recueillir `SYS:LQ_A29_RUNTIME.TXT` (Prg State 1) et `SYS:LQ_A29_COMPILED.TXT` (−1). Le mode interprété (0) produit un fichier séparé. Signaler toute erreur de fermeture ou de retour à AMOS.

## Résultat attendu

Sur fond noir, un quadrilatère bleu traversé par une diagonale blanche et un petit motif en haut à gauche. La dernière page reste visible 100 VBL. Le banc rejette un appel avant double tampon, un quadrilatère croisé et deux couleurs hors plage. Il teste aussi un segment coupé à gauche. Sur chaque page, la capture 16 × 16 à (32,32) vérifie un carré de 12 × 12 et la diagonale, masque et huit plans. Le grand motif et le segment coupé nécessitent un contrôle visuel.

Chaque journal doit contenir `CLOSE_RETURNED 1`, `WORDS 288 SWAPS 2`, `RESULT 1 ERR 0` et `VERDICT PASS`. En cas d’échec, conserver le journal complet et la dernière étape. Ce banc ne mesure pas les performances.

Pour revenir à alpha.28, restaurer [LAST_GOOD](../../dist/AMOSPro_AGA_LAST_GOOD.Lib) sous le nom AMOSPro_AGA.Lib et redémarrer. [Ancien banc et protocole alpha.28](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/24e141eb2ae56a3a8b17a9052e6c0fbbd29730ca/tests/current).
