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

## 2b. Première lecture des références OS (15/12, vérifiée)

Sources effectivement ouvertes : [graphics.doc](https://github.com/sacredbanana/AmigaSDK-gcc/blob/56f509097c7686819214bb5fa2991b2836b9d95f/amigaos3/docs/Autodocs/graphics.doc), blob `c67b2348eb66ed9f6994b1c87abd367febd54e4f`, [intuition.doc](https://github.com/sacredbanana/AmigaSDK-gcc/blob/56f509097c7686819214bb5fa2991b2836b9d95f/amigaos3/docs/Autodocs/intuition.doc), blob `d1cae1ed0b13976df39e17f3c090d79e0732d866`, snapshot SDK `56f509097c7686819214bb5fa2991b2836b9d95f`. [Classic Intuition Screens, révision 12522, exemple DPF](https://wiki.amigaos.net/w/index.php?title=Classic_Intuition_Screens&oldid=12522). Les Autodocs établissent les contrats publics, pas l'implémentation complète de chaque ROM.

| Entrée Autodoc | Contrat lu | Conséquence M21 |
| --- | --- | --- |
| OpenScreen / OpenScreenTagList (V36) | ModeID étendu via SA_DisplayID, bitmap fourni via SA_BitMap implique CUSTOMBITMAP, erreur via SA_ErrorCode. Le champ historique ViewModes indique DUALPF non pris en charge à l'ouverture. | Ne pas simplement passer un ModeID DPF au Open courant. Commencer par un écran standard privé, puis étudier la conversion. |
| Exemple DPF Intuition historique | Second RasInfo/bitmap attaché après Open, modes modifiés sous protection, MakeScreen/RethinkDisplay, démontage symétrique. Exemple 2+1 plans, mot haut ModeID nul obligatoire pour son changement direct de Modes. | Voie de faisabilité réelle, pas preuve 4+4 AGA ni ModeID PAL/NTSC étendu. Aucun contournement de ce garde tant que la voie compatible n'est pas vérifiée. |
| NextDisplayInfo / FindDisplayInfo / GetDisplayInfoData (V36) | Énumérer les clés 32 bits ; obtenir propriétés/disponibilité et dimensions ; vérifier taille réellement transférée. | Lire DisplayInfo et DimensionInfo réels, ne pas inventer la disponibilité d'un mode ; distinguer clé, géométrie, profondeur et attributs de capacité. |
| AllocBitMap / GetBitMapAttr / FreeBitMap (V39) | Dimensions et profondeur effectives peuvent différer ; BMF_STANDARD indique planaire Chip. BMF_DISPLAYABLE demande alignement adapté. FreeBitMap après fin Blitter. | Lire caractéristiques et stride effectifs, vérifier Chip et alignement ; pas de taille calculée uniquement sur la fenêtre. |
| MakeVPort (V39) | En DUALPF, RasInfo.Next obligatoire ; erreurs d'allocation/mode/alignement. | Deux surfaces présentes et validées AVANT reconstruction. Pour écran Intuition, utiliser MakeScreen. |
| MakeScreen / RethinkDisplay (V39) | Reconstruction coopérative, retour 0 succès, non-zéro échec. RethinkDisplay fusionne et installe ; coût de plusieurs ms documenté. | Vérifier les deux retours et prévoir rollback ; ne pas en faire un chemin de rendu par frame sans mesure. Pas de LoadView direct. |
| VideoControl (V36, tags V39) | Bases PF1/PF2 et sprites ; FULLPALETTE au besoin ; remaker viewport avant changer les couleurs après changement de bases ; retour 0 succès. | Lire/valider puis configurer bases distinctes, sauvegarder/restaurer. Pas de réutilisation aveugle de couleurs 17–31. Ne pas utiliser VTAG_VPMODEID privé. |
| ScrollVPort | Relit les offsets RasInfo et actualise les listes Copper ; amélioration V39, pas de garantie de timing/atomicité. | P3 séparé après P1/P2 ; pas de promesse de swap double-PF via changement de pointeurs. |
| ChangeVPBitMap / AllocDBufInfo / FreeDBufInfo (V39) | ChangeVPBitMap remplace le bitmap du premier RasInfo, layout identique ; Safe autorise réécriture, Disp autorise nouveau swap, vider messages avant réutilisation/libération. | Pas de swap atomique deux PF établi. Premier PF double-bufferisé avec second fixe à qualifier. DBufInfo alloué par API, pas taille codée en dur. |
| AllocScreenBuffer / ChangeScreenBuffer / FreeScreenBuffer (V39) | Swap Intuition peut refuser ; ScreenBuffer encapsule DBufInfo. Libération coopérative avant CloseScreen ; WaitBlit explicitement requis pour V39. | Tester un PF variable + un fixe en premier ; rôle des pages inchangé si refus ; respecter le protocole de libération, ne pas libérer un bitmap encore installé. |
| CloseScreen (V36+) | Peut refuser si fenêtres/locks subsistent. | En cas de retour faux conserver ownership et ressources, ne pas prétendre avoir fermé. |

**Décision P0 intermédiaire :** la conversion d'un écran privé standard est la piste principale pour P1. Ne pas programmer un raccourci direct DPF dans l'Open historique. Le prototype doit d'abord établir la conversion/restitution coopérative dans un mode réellement supporté, avec deux mires, puis qualifier explicitement les ModeID étendus et 4+4 AGA. Si aucune voie sûre n'est démontrée pour ces derniers, conserver l'arrêt plutôt que relâcher les gardes. Les structures et LVO exacts des includes NDK restent à trouver et vérifier ; l'arbre SDK examiné n'a pas fourni ces headers au chemin attendu. Aucune nouvelle commande ni code natif n'est livré à ce stade.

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
