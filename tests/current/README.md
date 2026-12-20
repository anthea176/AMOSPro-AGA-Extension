# Line et Quad · WinUAE alpha.32

Bascule de test alpha.32 autorisée par l’auteur après Gate A source 3/3 PASS. Alpha.31 B/C fonctionnelles validées. [Rapport P3B](../../docs/P3B_QUAD_REUSE_ALPHA32.md). M21 suspendu.

1. Sauvegarder la Lib installée. Copier [AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) dans APSystem, même slot. Vérifier 206 448 octets et SHA256 `9748e1fad408aaee3e4916934485c21c63f33eb5dae08376e72c10b6a34c293c`. Le journal indique seulement la valeur attendue.
2. Redémarrer WinUAE sans état sauvegardé, AGA PAL 68020 cycle-exact sans JIT (profil de référence auteur). Conserver les anciens journaux avant de relancer. SYS doit être accessible en écriture.
3. Dans un programme vierge, Project → Merge ASCII de [LQ_ALPHA32.asc](LQ_ALPHA32.asc). Banque 12 libre, aucun ABK externe. Lancer en Runtime puis compiler à neuf avec AMOS Compiler et lancer l’exécutable.
4. Recueillir `SYS:LQ_A32_RUNTIME.TXT` (Prg State 1) et `SYS:LQ_A32_COMPILED.TXT` (−1). Le mode interprété (0) produit un fichier séparé. Signaler toute erreur de fermeture ou de retour à AMOS.

## Résultat attendu

Le banc ouvre successivement deux écrans 320 × 256, en 16 puis 256 couleurs. Sur fond noir, un quadrilatère bleu traversé par une diagonale blanche et un petit motif en haut à gauche. La dernière page reste visible 100 VBL. Le banc rejette un appel avant double tampon, un quadrilatère croisé et deux couleurs hors plage. Il teste aussi un segment coupé à gauche. Sur chaque page, la capture 16 × 16 à (32,32) vérifie un carré de 12 × 12 et la diagonale, masque et huit plans. Le grand motif et le segment coupé nécessitent un contrôle visuel.

Chaque journal doit contenir `CLOSE_RETURNED 2`, `WORDS 576 SWAPS 4`, `RESULT 1 ERR 0` et `VERDICT PASS`. En cas d’échec, conserver le journal complet et la dernière étape. Ce banc ne mesure pas les performances.

Pour revenir à alpha.28, restaurer [LAST_GOOD](../../dist/AMOSPro_AGA_LAST_GOOD.Lib) sous le nom AMOSPro_AGA.Lib et redémarrer. [Ancien banc et protocole alpha.28](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/24e141eb2ae56a3a8b17a9052e6c0fbbd29730ca/tests/current).

Après les contrôles fonctionnels, lancer [HWARF_P1_A32.asc](../proto/hwarf_cracktro/HWARF_P1_A32.asc) en Runtime sur A1200 PAL 68020 cycle-exact sans JIT, 8 + 128 Mo Fast. Transmettre `SYS:HWARF_P1_A32_R.TXT`.
