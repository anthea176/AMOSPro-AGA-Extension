# Banc unique M21-G3B — WinUAE

Lib active de TEST **0.15.0-alpha.44G3B2**, 254148 octets, SHA256 `ffa8df245e167b007cb03d1b7bd9e461122c284d5d96d890280d2d6213ffd3b3`. Gate A 12/12 CI de bascule PASS (`8fff8ae`) ; B Runtime et C Compiler fonctionnelles et visuel PASS auteur le 29/12/2026. D non testée.

1. Installer [dist/AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) dans APSystem et redémarrer AMOS Pro.
2. Copier les trois IFF dans `RAM:` : [G3B_4C.IFF](G3B_4C.IFF) (2 plans brut), [G3B_16C.IFF](G3B_16C.IFF) (4 plans ByteRun1), [G3B_BAD.IFF](G3B_BAD.IFF) (volontairement tronqué). Garder les noms exacts. Banque 23 libre ; aucune autre extension requise. Fast RAM nécessaire.
3. Programme neuf, Project -> Merge ASCII : [M21_G3B_RECT_IFF.asc](M21_G3B_RECT_IFF.asc), tag `M21_G3B2_V1`.
4. Runtime, puis vrai AMOS Compiler **sans Include Error Messages**. A1200 PAL AGA 68020 cycle-exact sans JIT recommandé ; relever la config effective.

Deux écrans DPF 16/4 et 4/16, quatre cibles ; Back Fill, Pattern et palette locale, Copy overlap horizontal/vertical/identité, IFF brut et ByteRun1, invalides sans mutation, couleur témoin PF2 conservée, deux swaps PF1 par écran, PF2 avant publication et refus après. Captures AGAPIC v1 de pixels, palette RGB24, retour AMOS. PF2 moitié gauche effacée avant publication pour laisser voir PF1. Observer deux présentations de 100 VBL par écran, absence de scintillement/corruption et retour AMOS.

Attendu : RESULT 1, ERR 0, STAGE 60, PIXELS 80, PALETTE 86, REFUSALS 16, SWAPS 4, CASES 4, CLOSE_RETURNED 2, VERDICT PASS. Journaux `RAM:M21_G3B_RUNTIME.TXT` et `RAM:M21_G3B_COMPILED.TXT` ; mode strict éventuel `RAM:M21_G3B_INTERPRETED.TXT`. Relever deltas Chip/Fast sans présumer leur cause. Résultats réels conformes dans les deux modes, Chip/Fast delta 0, aucun problème graphique selon l'auteur. [Preuves](../../docs/M21_G3B2_IFF_2026-12-29.md#clôture-fonctionnelle--29122026).

[G3A2 historique](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/674824256636b45145333d8de3df52cb516bbe19/tests/current/M21_G3A_AGAPIC.asc) conservé octet pour octet dans Git, preuves existantes inchangées ; aucune archive ajoutée. [G2](../passed/M21_G2_PALETTE.asc) et [Mixed Depth](../passed/MIXED_DEPTH_ALPHA34.asc) intacts. LAST_GOOD alpha.28 protégée. [Rapport G3B2](../../docs/M21_G3B2_IFF_2026-12-29.md).
