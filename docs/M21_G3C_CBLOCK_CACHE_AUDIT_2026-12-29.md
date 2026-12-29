# M21-G3C — Audit natif CBlocks, Fast Icons et caches (29/12/2026)

**Contrat proposé, à valider avant implémentation.** Branche main exclusivement. Aucun code, binaire, ASC, IFF, archive ou LAST_GOOD modifié. Pas de nouvelle validation A/B/C/D ni promotion.

## 1. Référence authentifiée

- HEAD audité : `e3af7867f55e655c90b496f3d55f0b0855c9c347` (clôture G3B1+B2 : B/C et visuel, CI documentaire 4/4).
- Règles intégrales `EXTENSION_SOURCE_RULES.md` : blob `f0f1d8c4f3244d8a0245c8e506cf865d0e17d1b7` ; prompt de reprise du 28/12 et skills AMOS AGA / Amiga natif appliqués.
- Base active alpha.44G3B2, 254148 octets, SHA256 `ffa8df245e167b007cb03d1b7bd9e461122c284d5d96d890280d2d6213ffd3b3`, blob `88fe0469bf7ebcf767c0d4487557c153f8be42c9`. 126 noms / 127 signatures / 283 AP20. Builder source `tools/build_m21_g3b2_in_memory.py` (pin ci-dessous).
- LAST_GOOD blob `99d6dd029f828e66bc14088e746a89d5f2405015` ; ASC actif G3B blob `dfb9d27aa7d25d6040f0f52160a0e14c4a458373` ; Mixed Depth blob `889d895df8ae4c1da392f6e9d3ec702e123cc1d9`. Tous à préserver.

## 2. Matrice réelle AP20

Clés groupe:offset hexadécimal (groupe décimal, offset hex). Stub et cible unit280 en décimal. Toutes les signatures ci-dessous retournent un entier (0/1) et prennent N entiers ; aucun changement ABI. La table unit280 débute à +1398, 123 paires. Le corps mono commence au décalage de clé +34 (préfixe dispatcher). Les onze corps ont été reproduits en RAM à partir des sources authentifiées (comparaison binaire exacte, y compris corrections G5). La cible unit280 désigne actuellement un refus avec dépilage A3 de 4*(N-1) ; quatre routes le contournent déjà par la gate M21_G3A_BANKONLY avant la table.

| Commande Aga | N | Stub | Clé | Cible 280 | Octets du corps | Route DPF effective |
|---|---:|---:|---|---:|---:|---|
| C Block Capture | 6 | 128 | 146:a454 | 1302 | 2752 | Refus → G3C1 |
| C Block Draw | 4 | 130 | 146:af18 | 1282 | 2496 | Refus → G3C1 |
| C Block Restore | 2 | 132 | 146:b8dc | 1352 | 2500 | Refus → G3C1 |
| F Icon | 5 | 111 | 112:0000 | 1292 | 2128 | Refus → G3C2 |
| F Blit | 5 | 114 | 115:0000 | 1292 | 2002 | Refus → G3C2 |
| F Icon Capture | 4 | 125 | 126:0000 | 1282 | 1328 | Refus → G3C2 |
| Cache Blit | 4 | 263 | 264:0000 | 1282 | 1966 | Refus → G3C2 |
| F Icon Bank Create | 2 | 117 | 146:9406 | 1352 | 312 | Bypass G3A, conserver |
| F Icon Bank Put | 4 | 119 | 146:9542 | 1282 | 968 | Bypass G3A, conserver |
| F Chip Bank Create | 2 | 121 | 146:990e | 1352 | 362 | Bypass G3A, conserver |
| F Chip Stage | 3 | 123 | 146:9a7c | 1362 | 1224 | Bypass G3A, conserver |
| Bob Batch | 2 | 207 | 249:0000 | 1352 | — | Refus ; G3D séparé |

Preuve SHA256 des corps (pas les stubs) :

| Clé | SHA256 |
|---|---|
| 146:a454 | `80fe27ae26b871b30f617bd59b932dd8fbd6de053fc59efee11071c0bbbbe3ed` |
| 146:af18 | `d0722e0291b6944296012223237807484806d431c9f1c36cd415a5436ff1ad2b` |
| 146:b8dc | `1ef1743d20fb7b4e8d42f7e46e49eb40d63c231f94a88ee691b98a5733ea3be7` |
| 112:0000 | `23d14512af67db76b03dffc0be6337b1da4015706b339a94a4e054459b8651cb` |
| 115:0000 | `6bea6c654b643bcd3732ab02be2c2703a5315e4a726f5b97baa2799ab1e6bf02` |
| 126:0000 | `811b4e3a83bf81e1ddb1195948b19c6aa0d2fe61890ee7de432d9add72e2e479` |
| 264:0000 | `e844073d4e21f480890505f8ee7cfc57622651e34a0e8521d925b52572d13277` |
| 146:9406 | `ba4438998feb0b9bcee35f61314248a8417d99615cc22a8d1dda74fde7d070a4` |
| 146:9542 | `988638b7abf27dcba18209e52af8e9f7dd729c68e10ef6bfaede3f17b084bf68` |
| 146:990e | `21ec6c68a4a0a5e40c925202d04478354985e93e4751d56a249c868b7e5388f6` |
| 146:9a7c | `1fe8019ce917c39e669648bdfa6b8ac57d0892a405c1b729aff9efee62b56281` |

## 3. Contrat commun

- Nouvelle route DPF uniquement, mono conservé byte à byte. Reprendre le résolveur G3B1 : propriétaire public type 3, DBSTATE, génération commune non nulle, sélection 1/2, Safe, PF2 sans publication pendante, deux descripteurs cohérents/disjoints, bitmap réel et mode exact du ViewPort, profondeur logique D=1..4, palette locale représentable, TypeOfMem Chip aux deux extrémités de chaque plan physique, pas d'alias. Recontrôler le propriétaire après toute opération d'allocation pouvant déplacer les banques.
- N'accéder qu'aux D premiers plans du bitmap propriétaire sélectionné, jamais aux plans de remplissage ni à l'autre PF. Pour CPU utiliser les pointeurs et le stride validés ; pour graphics.library construire un BitMap privé (40 octets, D plans, plans hauts à zéro, stride et Rows réels), avec RastPort local non lié à l'écran. Vérifier explicitement l'organisation planaire séparée/non interleaved avant Flags=0. Pas de retouche du bitmap réel, de Copper, de ScreenBuffer, de palette ou de pointeur affiché.
- Prévalidation complète de tous les arguments, bornes, débordements, banque native (nom/numéro/flags/longueur/type mémoire aux extrémités requises), alias banque/planes, méthode, slot et profondeur AVANT écriture. Safe non bloquant ; WaitBlit avant lecture/écriture CPU et après DMA ; aucun WaitVbl, Swap ou publication automatique. Pas de DMA direct, pas de fallback silencieux CPU pour méthode DMA. Un échec ne change aucune donnée utile, dirty/état de publication, ni banque existante ; une réservation nouvelle est effacée sur échec. Pas d'appel rejetant après premier octet utile modifié.
- Draw réussi : mark rectangle existant G3B (zone destination réellement couverte), PF2 dirty seulement lorsque des pixels sont effectivement visés ; capture ne marque jamais l'écran ; PF1/PF2 indépendants. Pas de copie globale à chaque appel.
- Pas de nouveaux tokens, signatures, dépendances publiques, formats ABK ou allocations permanentes. Conserver les routes G3A, G3B, G2, Scroll50R2, les guards CPU et ABI interprété/compilé.

## 4. G3C1 — AGACBLK, trois routes

Format AGACBLK1 et nom banque AGACBLK espace inchangés. Entête 40 octets : profondeur +12, réservé +14 zéro, position de capture +16/+20, largeur +24, hauteur +28, stride +32, octets par plan +36. Banque AMOS Chip, exactement 40 + D * 2*ceil(W/16)*H <= 1048576 octets. Géométrie signée <=32767, dimensions positives ; rectangle strictement intérieur, aucun clipping. Méthode 0 CPU octets, X/W multiples de 8 ; 1 CPU mots, X/W multiples de 16 ; 2 BltBitMapRastPort minterm C0, X/W multiples de 8, décalage horizontal permis. Préserver le padding de destination (y compris recapture W=8 mod 16), mot de bord, guards ; aucun accès hors allocation. Utiliser un bitmap temporaire pour la banque ET pour le PF, mêmes profondeurs D ; RastPort temporaire et DMA terminé au retour. Vérification du chemin Blitter réel nécessaire (mocks ne prouvent pas les masques de bord physiques). Si l'OS ne permet pas de garantir les bords, arrêter et soumettre le point avant activation.

- Capture : prend les coordonnées locales du PF sélectionné, réserve uniquement si banque absente, ne remplace pas une banque existante incompatible. Recapture autorisée sur même W/H/D, position publiée uniquement après copie réussie ; contrôle post-réservation et rollback nouvelle banque, jamais d'effacement de l'ancienne. Aucun dirty écran.
- Draw : destination locale choisie, profondeur banque exactement D, retourne 0 sans écrire si incompatible.
- Restore : destination = coordonnées mémorisées dans la banque, PF actif sélectionné. Le format historique ne transporte pas d'identité PF ni palette : une banque capturée en PF1 est un tableau d'indices locaux, utilisable explicitement en PF2 **uniquement à profondeur identique**, et réciproquement. Pas de remapping de couleurs, pas de restauration implicite du PF source. Une exigence d'identité PF nécessiterait un autre format et n'est pas proposée.

Coûts : mémoire Chip utilisateur 64x32x4 = 1064 o ; 320x256x4 = 41000 o ; 640x400x4 = 128040 o. Méthodes CPU : lectures et écritures D*H*W/8 octets chacune, méthode 1 deux octets par itération. DMA : transferts planaires proportionnels à D*H*ceil(W/16), plus mots de bord selon décalage ; pas de valeur de cycles annoncée sans mesure. Stack transitoire, pas de second cache permanent.

## 5. G3C2 — FICON8, FICHIP8 et AGPC

- F Icon : FICON8 (12+288*N), banques Fast ou Chip admissibles selon contrat historique ; 1..4096 slots. 16x16, 16 lignes de 18 octets (masque de préservation + 8 mots de plan). Modes 0 opaque (y compris pen 0) et 1 transparent index zéro selon sémantique actuelle ; vérification de tous les plans hauts dans le slot même hors clipping ou masqués ; aucun tronquage d'indice. Clipping signé sur quatre côtés ; entièrement hors écran = succès sans dirty (après gardes DPF).
- F Icon Capture : rectangle 16x16 strictement intérieur, X non aligné accepté ; écrire D plans et zéro tous les plans hauts ; masque = NOT(OR des mots actifs), pas de dirty écran. Ne pas muter une banque FICHIP déjà stagée : stage explicite via commande existante. Contrôle du slot et source avant écriture.
- F Blit : FICHIP8, 12+289*N avec mask de visibilité 32 o, 8 plans de 32 o, octet ready par slot. Source Chip réelle, slot ready, modes 0/1, profondeur représentable, clipping, bitmap logique privé et DMA fini. Les quatre commandes Bank Create/Put/Stage sont déjà routées correctement et restent inchangées.
- Cache Blit : AGPC nom AGPCACHE, entête 72 o + 288 o = 360 o, masque indépendant (mode 1), mode 0 opaque. Version de snapshot 1, flags 3, géométrie 16x16x8, stride 2, offsets 72/104, longueur exacte, code non nul à +32, réservé +36 zéro ; ModeID -1 neutre (AGAPIC v1), sinon strictement égal au mode réel de l'owner DPF (métadonnées v2), sans réécriture ni remapping de ModeID mono. SHA256 +40..71 fourni par modèle host, pas recalculé au runtime comme aujourd'hui. Source Chip, aucun accès dans les plans hauts du PF, refus si un indice source est non représentable. Pas de nouvelle commande de fabrication AGPC.
- Proposition conservatrice : conserver en G3C2 la limite écran historique 4096 des trois routes FICON (contrairement à Cache Blit, 32767). Un élargissement ultérieur nécessitera preuve séparée des calculs de mots/décalages/offsets. Aucun changement de la route mono.
- Coûts : 288 o par icône FICON, 289 o par slot FICHIP + 12 o par banque ; AGPC 360 o. F Icon/Capture O(16*D) mots, vérification plans hauts O(16*(8-D)); DMA 16x16xD plus bords ; pas de nouvelle allocation par draw.

## 6. Delta de construction et budget

G3C1 puis G3C2, validations séparées. Table unit280 : trois puis quatre remplacements ciblés de valeurs de refus vers routines dédiées, pas de déplacement de corps mono/slot AP20 ni extension du groupe146 (65504 o actuellement). Unit280 = 36254 o, marge théorique 29280 o avant 65534 (contraintes de branches à contrôler en plus). Estimation non mesurée : G3C1 +3..5 KiB, G3C2 +3..5 KiB (unit280 autour de 42..46 KiB au total), stack temporaire environ 256..768 o selon routine et appels imbriqués ; vérifier carte réelle et profondeur pile. Réutiliser gardes/helpers éprouvés plutôt que dupliquer toutes les grosses routines. Builder source en mémoire sur SHA exact, deux reconstructions identiques, métadonnées/relocations/AP20, CPU guard et limites de groupes. Aucune activation automatique après Gate A.

## 7. Gates proposées

A — modèles et exécution CPU native réelle, ABI D2/D3/A3, registres, octets mono/dispatchers et G3A bypass inchangés, deux builds SHA identiques. Simuler appels OS avec assertions du vrai bitmap logique D, listes plans, stride, coordonnées, masque, dirty, ordre Safe/WaitBlit et rollback ; test de chaque route, tous azimuts et corruptions. Échantillon de tests CBlock : 1+1, 1+4, 4+1, 2+3, 4+4 ; PF1/PF2 ; méthodes 0/1/2 ; X/W 8/16/24, décalages DMA dans les deux sens, bords droite/bas, padding et plans hauts sentinelles, recapture, restore inter-PF de même profondeur ; rejet profondeur/méthode/alignement/taille/banque/alias/owner/Safe/PF2 pending/mode, débordement et allocation KO. G3C2 : depths 1..4, X/Y non alignés, 4 bords, offscreen, opaque/transparence distincte, pen0, slot non prêt, banque corrompue/Fast AGPC, plans hauts visibles ET masqués, cache v1/v2 exact ou incompatible, re-stage explicite, nibble palette inchangé.

B/C — après autorisation de bascule TEST explicite, ASC unique ciblé, mêmes opérations et résultats en interprété Prg State=1 et compilé -1, **sans Include Error Messages**, logs TXT et confirmation visuelle ; contrôle pixels des deux PF avant/après, padding mesurable côté Gate A et si accessible au banc, Show/Swap/Scroll, palettes et transparence, dirty, Close, Chip/Fast nets nuls après Erase Bank + Close. Aucune promotion LAST_GOOD. Conserver le banc Mixed Depth archivé et le banc/fixtures G3B exacts.

D — configuration WinUAE documentée (cycle exact, CPU/vitesse, PAL/NTSC, mémoire), éventuellement Amiga AGA réel. Mesurer coût par lot, CPU et DMA séparés, absence de scintillement et corruption à X=W-8, rotation d'écrans, stress 1000 appels sans fuite. Aucun chiffre anticipé de gain ou cycles. Tests B/C sur matériel/émulateur indispensables notamment pour le vrai DMA et les bords ; Gate A seule ne suffit pas.

## 8. Sources vérifiées (blob Git exact à HEAD)

- `tools/m18_cblock_bank_emit.py`: `7f0c510303b176045c12cbbb335a24d88ae37b2b`
- `tools/m18_cblock_copy_emit.py`: `9029ce57b272efcf69eae1838dbc817a11e7cc1c`
- `tools/m19_g5_cblock_geometry_source.py`: `332d719522911adf04a688398049a33531e18595`
- `tools/m19_g5_ficon_min_source.py`: `36c56deec458b295298102dd439baaa81fa96b2c`
- `tools/m19_g2_ficon_multiplane_ap20_emit.py`: `a34337b135530e8f6f271150966b0109db6b08dc`
- `tools/m19_g2_ficon_multiplane_cpu_emit.py`: `ac61c7f7928dcb4824888c164a6920f2426f5963`
- `tools/m19_g2_ficon_chip_ap20_emit.py`: `402d4e221e8f54fd08d046851a1cfb9fd42bd3c7`
- `tools/m19_g2_ficon_chip_blit_emit.py`: `935c46e5c2fff45a4f81e481dfc57e0d1b8b43cc`
- `tools/m19_g2_ficon_capture_emit.py`: `d75015f12be1db7f7a38bf66b5081b8bdb1b387a`
- `tools/m19_g015_agpc_multiplane_emit.py`: `007b26af3bc1387f5bdbca3755fea5974b10f693`
- `tools/m19_g015_agpc_chip_core_emit.py`: `da0c8b9e605097159075c0cd89f5ca63688123d5`
- `src/native/m21/M21_ALPHA36_GROUP_GATE_MC68020.s`: `6c70c769d2712068b444f67199365267bdae73c4`
- `src/native/m21/M21_G3B1_RECT_MC68020.s`: `afd4ca754869c337e57f27e0b85d3c288ee4df46`
- `tools/build_m21_g3b2_in_memory.py`: `c2587bc5af5df71d67856adde1e0a325e8ab29e0`
- `tools/m18_ficon_bank_create_emit.py`: `eeb628e7e6ad3a39c40e0318fdb75033ce053bb4`
- `tools/m18_ficon_bank_put_emit.py`: `2468f8b9255b961fe89115cc280d37d10bb5bfa1`
- `tools/m18_fichip_dynamic_emit.py`: `aef5769e4f2695546ef80b1f40a1841ecedf9d2e`

**Décision demandée :** valider G3C1 uniquement (en particulier méthode 2 sans fallback, restore sur PF sélectionné à profondeur identique), puis implémentation source/candidat sans bascule active ni LAST_GOOD. G3C2 à réexaminer après clôture G3C1. 
