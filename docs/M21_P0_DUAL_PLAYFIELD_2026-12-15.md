# M21-P0 — Dual Playfield : cadrage et premier audit source

15/12/2026 — Ouverture du chantier après clôture fonctionnelle 0.15 sur accord auteur « ok allons y ». **P0 PREPARE / étude**, ni API publique, ni code natif M21, ni nouvelle Lib, ni preuve de rendu DPF. Base immuable : alpha.28, 203680 octets, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`, blob `99d6dd029f828e66bc14088e746a89d5f2405015`. [Promotion et limites](G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md). Source native MC68020/68EC020 minimum, VASM et conventions AP20 actuelles, graphics/intuition V39 minimum sans plafond arbitraire, main uniquement. [Audit historique](AUDIT_APRES_SPRITES_M21_M20_2026-12-07.md).

## 1. Audit de départ (source alpha.28)

- [Open historique source](../src/native/m19_p2d/M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s), blob `8ad7223e1a99fdabc53faad372d3b3d0deb39451` : garde D7 & $0400, largeur/hauteur validées 1..32767, couleurs puissance de deux 2..256. Un seul pointeur écran dans état A5+$1C8, profondeur +28 et géométrie +12/+16. Préserver ce chemin ; retirer $0400 ne suffit pas à construire un DPF. Vérifier les overlays actifs du builder avant toute modification.
- [Cache Blit généralisé](../tools/m19_g015_agpc_multiplane_emit.py), blob `007b26af3bc1387f5bdbca3755fea5974b10f693` : état +0/+8/+32, dimensions +12/+16, profondeur +28, sélection back ScreenBuffer suivant index front, Safe et résidence Chip. Aucune hypothèse d'un second RasInfo n'est valide pour ce code.
- [Playfield sprite actif](../src/native/m19_s2/M19_G015_PLAYFIELD_MC68020.s), blob `73849aa3ec9f3be60febb2372e40074438ffb860` : contrôle modes VP avec $2dc2, chemin single-PF. Ne pas confondre priorité sprite et activation DPF.
- [Builder exact alpha.28](../tools/build_m19_g015_remaining_in_memory.py), blob `d190071ab81ac6c899c4ec4bef820cd78db040c3` : îlot AGPC 260–262, entrée 255 groupe 256 Playfield, 263 AP20, CORE libre 158 o, BOBS libre 224 o, max |PC16| 6390 dans la preuve. Préférer un module séparé avec liaison/état explicitement vérifiés plutôt qu'une insertion dans CORE.
- [Close/Safe historiques](../src/native/m19_p2d/M19_UNIT142_R83_CLOSE_SAFEWAIT_MC68020.s) et [Close bridge](../src/native/m19_s3/M19_S3A1_CLOSE_BRIDGE_MC68020.s) : reconstruire la chaîne active via builders avant intégration ; pas de libération DPF fondée sur un délai seul.

## 2. Contrat de conception à prouver

Une fenêtre d'affichage, deux surfaces indexées distinctes. Pas de contrainte arbitraire 320×256. AGA au maximum quatre plans par PF, huit au total ; 4+4 initial seulement pour essai. Combinaisons inégales, profondeur effective et modes à vérifier par DisplayInfo et NDK/OS ; aucune promesse de support universel. Chaque surface décrit bitmap, profondeur, stride, dimensions réelles, clip, origine scroll et propriétaire. Les palettes sont distinctes et la transparence de composition index 0 doit être constatée. Le code historique single-PF doit conserver ses signatures et son comportement.

Les premières questions sont documentaires et expérimentales, pas des signatures AMOS à figer :
1. Création via Intuition d'un écran privé au ModeID DPF supporté, deux RasInfo/BitMap, rattachement et retrait coopératifs. Vérifier le contrat des tags et allocations V39/V40/V47 ; ne pas supposer que le vieux mode mot haut nul couvre les ModeID explicites.
2. VideoControl pour bases PF1/PF2 et priorité PF : vérifier tags, effets et contraintes de reconstruction avant palette. Pointeur et sprites hors P1.
3. ScrollVPort : offsets, padding et limites de fetch réels, recomposition et focus. Pas de patch de Copper actif.
4. ChangeVPBitMap cible un bitmap RasInfo ; aucun contrat d'atomicité PF1+PF2 démontré. Isoler un PF fixe + un PF animé avant d'envisager deux DB. État de Safe/Disp par propriétaire/page/génération ; retrait de DMA avant libération.

Sources primaires à relire et consigner précisément (références historiques de l'audit, pas nouvel examen ni garantie) : [Classic Intuition Screens](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens), [graphics/view.h](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node05ED.html), [VideoControl](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node0338.html), [ScrollVPort](https://developer.amigaos3.net/autodocs/graphics.library/ScrollVPort.html), [ChangeVPBitMap](https://developer.amigaos3.net/autodocs/graphics.library/ChangeVPBitMap.html), [AllocDBufInfo](https://developer.amigaos3.net/autodocs/graphics.library/AllocDBufInfo.html), [ChangeScreenBuffer](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node039A.html). Aucune désactivation des gardes existantes, prise de contrôle du système ou S3a.3/S3c.

## 3. Prochain livrable discriminant

| Lot | Périmètre | Gate de sortie |
| --- | --- | --- |
| P0 | Matrice complète des routes de dessin/lecture, contrat OS, cycle de vie, modèle d'état et provenance AP20 | offsets et LVO sourcés ; rollback et propriété définis ; décision de faisabilité |
| P1 | Ouverture/fermeture privée 4+4 avec deux mires/palettes, sans DB/sprite/Bob/Copper | CPU/ABI et échecs allocation ; une scène B/C avec ordre/masque visibles ; retour AMOS |
| P2 | Cibles explicites PF1/PF2, dessin, palettes, captures/clipping ; restrictions non compatibles refusées | oracle indépendant et compatibilité single-PF |
| P3 | Scroll X/Y séparé, bitmap plus grand que clip, pas de copie CPU par défaut | bords, offsets, PAL/NTSC, LowRes/HiRes et modes réellement supportés |
| P4 | PF fixe + PF DB ; ensuite double DB si transaction sûre démontrée | Safe/Disp, refus de Swap, focus, retrait avant free |
| P5/P6 | Intégration progressive Sprite/Bob/IFF/C2P/Copper selon contrats ; mesures et docs | A/B/C et visuel, D distinct, régression ciblée |

Ne pas créer une nouvelle commande ou un ASC au stade P0 avant vérification NDK et des contrats de l'OS. Regrouper les essais réels en un banc P1 discriminant plutôt que multiplier les tests. P0 ne déclenche ni nouvelle build ni remplacement alpha.28. Le scrolling single-PF peut être étudié séparément, sans imposer DPF à AGTM 256 couleurs ; M20 après M21.

## 4. Budget indicatif sans padding ni métadonnées

Pour 320×256, stride minimal 40 octets, 4 plans = 40960 o. 4+4 statique = 81920 o (80 Kio) ; un PF doublé = 122880 o ; deux PF doublés = 163840 o (160 Kio). Pour 640×256 ces valeurs doublent. Pour une surface de taille quelconque, prendre le stride réellement retourné par l'OS, hauteur allouée et profondeur effective, avec marge de fetch. Aucun résultat de performance revendiqué.
