# S2g-P2 / P1 — VideoControl V39/V40 (prototype OS, non distribué)

Autorisation de poursuivre P0 à P6 : auteur « OK Va y de p0 a p6 », puis « go go ». Ce diagnostic P1 ne constitue ni une nouvelle API ni une campagne active. Il est séparé afin de conserver octet pour octet le triplet alpha.4 qualifié. Aucun ancien diagnostic, ASC courant, ABK, Lib ou LAST_GOOD n'est modifié.

## Exécution

- **Ne rien réinstaller si alpha.4 est déjà installée** : `dist/AMOSPro_AGA.Lib`, 162432 octets, SHA256 `7c68fb4ba1f903fe11a0c079b37d4f8d54a5a8dcc8bce96b6de4c791b5be9e1d`. Vérifier le SHA de la copie installée. Snapshot WinUAE avant essai.
- AGA PAL, 68030/JIT ON, deux lancements indépendants sous graphics.library V39 (OS 3.0), puis V40 (OS 3.1). Redémarrage complet entre configurations, sans réutiliser de Save State d'une autre ROM.
- Programme vierge, Project > Merge ASCII, [PLAYFIELD_PROBE.asc](PLAYFIELD_PROBE.asc), Runtime (Prg State=1). Aucune banque ABK/IFF nécessaire ; une banque Work temporaire libre 100..255 de 128 octets. Ne pas lancer avec un autre écran/objet AGA actif. Ne pas changer d'écran pendant le diagnostic.
- L'écran privé est vide ; le diagnostic est automatique. Récupérer `RAM:M19_S2GPF_RUNTIME.TXT` après chaque OS avant de relancer (renommer les copies des journaux V39/V40 sur le PC). Si écran noir/freeze/Guru, conserver le dernier log et restaurer le snapshot ; ne pas relancer en boucle.
- Aucun accès en écriture aux registres matériels, listes Copper, descripteurs, ViewPort, palettes ou données DMA. Pas de MakeScreen/MakeVPort/MrgCop/RethinkDisplay ni de Swap. Seul VideoControl effectue les SET sur la ColorMap de l'écran privé, et les écritures directes concernent la banque Work. Le curseur reste à vérifier visuellement.

## Méthode discriminante

Mode PAL non-dual 320x256x256, gardes de contexte de S2d/S2f, A5+456 vérifié sur le code source actif. Vérifier capacité DIPF_IS_SPRITES_CHNG_PRI avec GetVPModeID/GetDisplayInfoData avant tout SET. Le test relève PF1/PF2 GET, SpritePriorities et le premier MOVE BPLCON2 du bloc LOF associé au DspIns du ViewPort actif (pointeurs et MaxCount bornés ; résultat non concluant si bloc ambigu/inaccessible). La lecture de la liste ne prouve pas à elle seule l'exécution matérielle ni le recouvrement des pixels.

Pour chacun des tags PF1 SET et PF2 SET, demander séparément 1,2,3,4. Initialiser le LONG IMMEDIATE à -1 à chaque appel, journaliser le retour et le flag, GET + Copper avant puis après 2 VBL. Après **chaque** essai, restaurer les deux valeurs initiales via VideoControl et comparer GET, SpritePriorities, BPLCON2. Aucun essai supplémentaire si observation/restauration impossible. Une restauration est tentée au cleanup si nécessaire, puis fermeture privée dans tous les cas. TypeOfMem valide une région, pas l'allocation : sonde de confiance uniquement sur alpha.4 WinUAE, pas une API générique.

`RESULT 1 / ERR 0 / TRIALS 8 / RESTORED 8 / CLOSE_RETURNED 1 / DIRTY 0 / OBSERVATION_COMPLETE` signifie uniquement que les mesures ont été acquises et l'état d'origine retrouvé, même si IMMEDIATE a échoué. Les compteurs PF1_IMMEDIATE/PF2_IMMEDIATE sur trois seuils non triviaux sont indicatifs ; examiner toutes les valeurs brutes (y compris les bits PF1P) avant d'inférer un mapping. Le flag MUST_REMAKE différent de zéro indique un besoin de reconstruction selon l'autodoc, même si GET change. Si le bloc Copper ne peut être attribué, ERR9/12/13, résultat incomplet : ne pas deviner les offsets.

ERR1 mode non Runtime ; 2 AGA absent ; 3/4 banque ; 5 Open ; 6/7 état/context ; 8 ModeID/capacité ; 9 baseline illisible ; 10 baseline inattendue ; 11 SET non envoyé ; 12 observation manquante ; 13 restauration non démontrée. Pas de validation sprite actif, DB, Swap, Compiler ni matérielle : suite seulement après preuve OS.

## Références

- [Autodoc VideoControl V39/V40](https://d0.se/autodocs/graphics.library/VideoControl), [tags](https://d0.se/include/graphics/videocontrol.h), [LVO graphics](https://d0.se/autodocs/graphics.library).
- [DisplayInfo](https://d0.se/include/graphics/displayinfo.h), [GetDisplayInfoData](https://d0.se/autodocs/graphics.library/GetDisplayInfoData), [GetVPModeID](https://d0.se/autodocs/graphics.library/GetVPModeID).
- [ViewPort/View](https://d0.se/include/graphics/view.h), [Copper structures](https://d0.se/include/graphics/copper.h), [Hardware Reference BPLCON2](https://amigadev.elowar.com/read/ADCD_2.1/Hardware_Manual_guide/node0159.html).
- Patrons validés en lecture seule : [palette](../sprite_s1_palette/SPRITE_PALETTE_PROBE.asc), [OS audit](../sprite_s1_os_audit/SPRITE_OS_PROBE.asc), [source native S2d](../../../src/native/m19_s2/M19_S2D_PUBLIC_MC68020.s). Le constructeur alpha.4 reste `tools/build_m19_s2g_public_in_memory.py`.

**Préflight statique PASS** : [run 46200159548](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200159548), 9316 octets, SHA256 `056a668d7a1e25a6de6cec6ea2febeeb304a4db8c8efc3d62895584d32307490`, blob `a37c14b30bc625f84367dada759e15c3a84e6611`. Un avertissement ZERO_COUNT_LOOP ligne 319, la garde `_LIMIT<1` avec Return précède effectivement `For _K=0 To _LIMIT-1`. Les quatre fichiers protégés ont leurs SHA256 exactes. [CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200159599). Résultat OS V39/V40, preuve visuelle et validation Compiler : **NON TESTÉS**. Ne pas activer alpha.5 avant la levée du verrou OS et sa Gate A.
