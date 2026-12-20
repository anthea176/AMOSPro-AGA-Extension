# Line et Quad · WinUAE alpha.31

Bascule de test autorisée le 20/12/2026. Alpha.30 et alpha.31 B/C validées sur 68020 cycle-exact sans JIT. La [candidate P3B alpha.32](../../docs/P3B_QUAD_REUSE_ALPHA32.md) attend autorisation de bascule ; ce banc reste actif. [Preuves et candidate P3A](../../docs/P3A_QUAD_HYBRID_ALPHA31.md). [Banc de performance](../proto/hwarf_cracktro/LQ29.md). M21 suspendu.

1. Sauvegarder la Lib installée. Copier [AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) dans APSystem, même slot. Vérifier 206 376 octets et SHA256 `038162c55412a418cb6d27a9cd2ca47e7eb392b8546de91ed0b46407fc335ba4`. Le journal indique seulement la valeur attendue.
2. Redémarrer WinUAE sans état sauvegardé, AGA PAL 68020 cycle-exact sans JIT (profil de référence auteur). Conserver les anciens journaux avant de relancer. SYS doit être accessible en écriture.
3. Dans un programme vierge, Project → Merge ASCII de [LQ_ALPHA31.asc](LQ_ALPHA31.asc). Banque 12 libre, aucun ABK externe. Lancer en Runtime puis compiler à neuf avec AMOS Compiler et lancer l’exécutable.
4. Recueillir `SYS:LQ_A31_RUNTIME.TXT` (Prg State 1) et `SYS:LQ_A31_COMPILED.TXT` (−1). Le mode interprété (0) produit un fichier séparé. Signaler toute erreur de fermeture ou de retour à AMOS.

## Résultat attendu

Le banc ouvre successivement deux écrans 320 × 256, en 16 puis 256 couleurs. Sur fond noir, un quadrilatère bleu traversé par une diagonale blanche et un petit motif en haut à gauche. La dernière page reste visible 100 VBL. Le banc rejette un appel avant double tampon, un quadrilatère croisé et deux couleurs hors plage. Il teste aussi un segment coupé à gauche. Sur chaque page, la capture 16 × 16 à (32,32) vérifie un carré de 12 × 12 et la diagonale, masque et huit plans. Le grand motif et le segment coupé nécessitent un contrôle visuel.

Chaque journal doit contenir `CLOSE_RETURNED 2`, `WORDS 576 SWAPS 4`, `RESULT 1 ERR 0` et `VERDICT PASS`. En cas d’échec, conserver le journal complet et la dernière étape. Ce banc ne mesure pas les performances.

Pour revenir à alpha.28, restaurer [LAST_GOOD](../../dist/AMOSPro_AGA_LAST_GOOD.Lib) sous le nom AMOSPro_AGA.Lib et redémarrer. [Ancien banc et protocole alpha.28](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/24e141eb2ae56a3a8b17a9052e6c0fbbd29730ca/tests/current).

Après les contrôles fonctionnels, lancer [HWARF_P1_A31.asc](../proto/hwarf_cracktro/HWARF_P1_A31.asc) en Runtime sur A1200 PAL 68020 cycle-exact sans JIT, 8 + 128 Mo Fast. Transmettre `SYS:HWARF_P1_A31_R.TXT`.
