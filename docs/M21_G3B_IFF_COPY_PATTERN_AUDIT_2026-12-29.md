# M21-G3B — IFF, copie intra-PF, remplissage et mire

**PREPARE — contrat détaillé proposé, aucune implémentation.** 29/12/2026, main uniquement. Base vérifiée : commit d'activation `9edceaba14b25fe85b3e7f75f2b1dca499590c53`, alpha.42G3A2 251192 o, SHA256 `81d6900ace34ac66261d143269897d03ee03a6f015ff88036caff41a1c175612`, 126 noms / 127 signatures / 283 AP20 ; builder [G3A2](../tools/build_m21_g3a2_in_memory.py) exact et [G3A clôturé](M21_G3A2_AGAPIC_2026-12-28.md). MC68020/68EC020 minimum, AmigaOS V39+ selon owner existant. Pas de nouvelle Lib, ASC, token, modification native ou promotion. G3C/D et G4–G7 hors périmètre.

## 1. Matrice réelle alpha.42G3A2

Extraction AP20 et table source de l'unité 280 sur binaire exact. Table à 1398 (123 paires clé/offset relatif), valeurs ci-dessous = offsets décimaux dans l'unité ; clés issues des stubs RBSR FE31. Aucune hypothèse que le mono passe en DPF.

| Commande | Signature AP20 | Stub | Clé groupe:offset | Cible 280 | Etat et delta |
|---|---|---:|---|---:|---|
| Aga Iff Load | 02 |24|146:0d1a|1276|refus D3=0 ; route IFF adaptée |
| Aga Blit Copy | 00,0,0,0,0,0 |31|146:217a|1302|refus D3=0 ; intra-PF |
| Aga Back Fill | I0 |22|146:0c7c|1372|refus instruction ; wrapper fill |
| Aga Screen Pattern | I |14|146:0742|1372|refus instruction ; mire + palette locale |
| Aga Blit Fill | 00,0,0,0,0 |33|146:233e|1028|déjà raccordée, conserver |
| Aga Blit Clear | 00,0,0,0 |35|146:2562|1070|déjà raccordée, conserver |
| Aga Palette Set/Get | 00,0,0,0 / 00 |67/69|146:3a02/3b30|1196/1238|local, conserver |
| Aga Bank Image Draw / Image Region | 00,0,0,0 / 00,0,0,0,0,0,0,0 |105/109|145:1408/09c4|15216/15224|conserver |
| Aga Image Draw / Image Capture / Bank Image Capture | voir G3A |101/103/255|145:0000 /146:6fe8 /251:0448|30858/30554/30562|conserver |

G3A1 Pic Info et banques indépendantes sont autorisées directement dans les **gates de groupe 146/251**, pas via un changement de la cible 280 : ne pas confondre table de refus et route effective.

## 2. Contrat commun

Résoudre owner attaché (état 3), DB actif (1), sélection PF 1/2, génération non nulle et identique pour les deux descripteurs, Safe du descripteur sélectionné, disjonction physique (y compris padding), mode et géométrie réels. Reprendre [M21_G3A2_AGAPIC](../src/native/m21/M21_G3A2_AGAPIC_MC68020.s) et [M21_P2A_DRAW_TARGET](../src/native/m21/M21_P2A_DRAW_TARGET_MC68020.s), pas le SafePort mono. PF1 back logique, PF2 avant première publication seulement (192(owner) témoin de publication). 1..4 plans logiques ; aucun accès aux plans physiques hauts autres que gardes, couleur locale 0..2^D-1, pen 0 écrit normalement en opaque. Aucune modification PF opposé, état BPLCON4, pointeur, sprites, scroll, aucune publication implicite. WaitBlit avant lecture/écriture CPU ou DMA ; après DMA attendre avant retour. Dirty PF1 via m21f_mark_size/full et état E, PF2 188(owner) uniquement après écriture effective ; ne pas effacer de dirty existant. Refus avant écriture sans mutation de pixels/palette. ABI existante : fonction D3 dernier arg et retour 1/0, D2=0, A3 avance de 20 o pour Copy, 0 pour IFF ; instructions sans retour, A3 inchangé (dernier arg D3 pour Back Fill). Préserver registres et pile selon gates ; aucun nouveau slot A5.

## 3. Delta proposé en deux étapes

### G3B1 — Copy, Back Fill, Screen Pattern

- **Copy** : la [source mono R27](../tools/m12_blit_safe_r27_emit.py) valide les deux rectangles complets, signe et dimensions 1..32767 avant BltBitMap même bitmap, overlap autorisé, minterm $C0, TempA NULL, WaitBlit. Ne pas ajouter clipping ni copie inter-PF. Proposition sûre initiale : copie planaire CPU par ligne, uniquement D plans logiques, scratch compact 2*ceil(w/16) octets par plan (réutilisé ; max 4096 o), préalloué avant écriture ; ordre lignes du bas vers le haut si dy>sy et chevauchement vertical, sinon haut vers bas. Toute la ligne source du plan est lue avant écriture, masques bords préservant voisins ; pas de scratch image complet. Identité source/destination = succès sans mutation après gardes. Pas de passage mono. Variante accélérée BltBitMap logique-mask seulement après preuve de bords, overlap et retour partiel OS (le chemin historique n'offre pas de rollback DMA) ; ne pas promettre un gain FPS.
- **Back Fill** : reproduire le remplissage intégral, instruction sans rc. Adapter le pen D3 et réutiliser le noyau [draw/fill](../src/native/m21/M21_ALPHA36_DRAW_MC68020.s) avec x=y=0, W/H owner. Valider avant mark ; aucune attente VBL additionnelle en DPF, Safe absent = aucun effet. Le mono conserve ses trois retries WaitTOF L2. Aucun appel vers le RastPort mono.
- **Screen Pattern** : [L2b](../src/native/m19_p2d_l2b/M19_L2B_PATTERN_TAIL_MC68020.s) calcule pen=floor(y*N/H), rouge=floor(pen*255/(N-1)), vert=255-rouge, bleu=$30 ; lignes entières, palette globale historique, Safe + 128 o RastPort temporaire. Adapter à N=2^D, rectangle bandes de mêmes indices, palette G2 locale avec témoin de ColorMap et base 0/16. Proposer allocation/prévalidation unique des ressources avant mutation, calcul palette préparé (au plus 200 o table LoadRGB32), ne pas écrire via Screen.RastPort. Préparer les bandes via noyau fill borné, sans nouvelle allocation/échec après commit, palette locale uniquement, WaitBlit, no Swap. PF2 pen0 transparent à l'affichage mais reste index 0 stocké. Les couleurs non utilisées (H<N) : proposer palette complète N sur PF local, explicitement plutôt que les seuls pens rencontrés par mire (mono inchangé). Si invariant de commit sans échec ne peut pas être démontré, conserver refus de la mire jusqu'à étude spécifique.

### G3B2 — IFF Load

- Sources à authentifier byte-exact : [build_m5_generic.py](../tools/build_m5_generic.py) read_file/inspect/validate_screen/decode_body/prepare_palette/cleanup, [Generic R2](../tools/build_m5_generic_r2.py), [overlay L2b](../src/native/m19_p2d_l2b/M19_L2B_UNIT142_IFF_LOAD_BODY_MC68020.s). Reprendre parseur/ByteRun1 vérifiés, pas le corps désassemblé. R2 valide FORM ILBM déclaré, BMHD 20 o, unique CMAP/BODY/CAMG, padding chunk, longueur DOS signée, taille et palette multiple de 3, masque 0/1/2, compression 0/1, BODY complet (NOP ByteRun1 128 autorisé en queue), mask plane consommé mais ignoré pour l'opération opaque. Le mono requiert W/H/depth exactes, CAMG normalisé ou ID complet, LoadRGB32 puis WaitTOF.
- En DPF : importer un ILBM **mono-playfield indexé** W/H exactes du PF, profondeur exacte logique, CAMG sans DPF/HAM/EHB. Comparer les bits de mode mono normalisés et le moniteur à l'owner réel **en retirant seulement le bit DPF du mode écran**, via même règle que mono ($8EFD legacy ; moniteur complet si fourni). Refuser CAMG DPF et incompatibilité réelle, ne pas forcer un ModeID. CAMG absent suit la sémantique mono (mode legacy 0). CMAP 1..2^D : couleurs manquantes préservées, aucune écriture du PF opposé ; palette RGB32 répliquée depuis RGB8, vérification du witness G2 et base matérielle locale. Aucun remap automatique, aucun IFF save ni fenêtre/crop. Mask 1 consommé, mask 2 transparent index ignoré pour import opaque comme mono (à confirmer par test comparatif).
- Transaction proposée : lire FORM immuable (octets déclarés, pas de réouverture), parser et prévalider BODY entier, préparer table palette locale et stage planaire compact Fast `D*2*ceil(W/16)*H` avec multiplication/addition détectant overflow. Tout échec DOS, mémoire, format ou descriptor avant première écriture => 0, aucune modification pixel/palette. Revalider owner/sélection/safe/génération et witness après DOS, WaitBlit ; copier uniquement largeur logique, préserver bits hors largeur et plans hauts, dirty destination intégrale ; appliquer palette via table locale, historique WaitTOF unique après succès pour IFF seulement. Nettoyer FORM, stage, table, filename, FH, DOSBase sur tous les chemins, sans modifier State mono ou Bnk.Change. Pas d'appel ASL, c2p.library ou nouveau buffer persistant. Le stage est la proposition conservatrice contre tout échec du second decode ; une optimisation à deux passes sur FORM immutable sans stage devra prouver la même atomicité des refus avant adoption.

## 4. Liaison, coûts et risques

Unité 280 = 33300 o ; plafond AP20 65534 o, marge théorique 32234 o, mais PC16 signé ±32768 et nombreuses branches internes : **ne pas assimiler marge à portée**. Groupe 146 65504 o (30 o libres), 251 3716 o ; éviter d'ajouter du code à 146. Réutiliser la table 123 paires en remplaçant seulement les quatre cibles/refus. Préférer append helpers d'abord si assembleur et contrôle PC16/reloc le permettent ; sinon soumettre delta de découpage (nouvelle unité avant les deux Lib_Empty, appels inter-unités RBSR autoritatifs, aucune modification silencieuse), ne pas écraser une unité. Conserver indices 0..280, API et mono byte-exact hors liaisons contrôlées. Vérifier AP20 sélection Compiler Yes/No statique, deux unités vides finales, parité, couverture table et ABI. Rebuild exact parent et candidate deux fois.

| Etape | Taille additionnelle indicative | RAM temporaire (hors allocations historiques) | Commentaire |
|---|---:|---|---|
| Copy | 0,6–1,5 Kio | ≤4096 o scratch réutilisé + frame | CPU overlap, mesurer |
| Fill + mire | 0,4–1,2 Kio | palette ≤200 o + frame / petits args | noyaux existants |
| IFF | 2–4 Kio | F (FORM) + 2*ceil(W/16)*H*D + ≤200 o + nom + frame | 320×256×4 = 40960 o stage ; 641×400×4 = 131200 o |
| Total | ~3–7 Kio | 0 persistant nouveau | estimation, pas un build |

F = taille FORM déclarée + en-tête selon parser (borne longueur DOS signée et allocation effective). Temps CPU et DMA non mesurés ; copie scratch ne garantit pas débit Blitter, IFF coût O(F+image). Ne pas introduire de plafond 320×256. Vérifier mode, stride, Chip réel des bitplanes, mémoire et registres OS. Le delta Fast de G3A n'est pas attribué à G3B.

## 5. Matrice de qualification avant bascule

| Cas | Gate A modèle CPU et liaison | B/C WinUAE, banc unique après accord distinct de bascule |
|---|---|---|
| Copy | toutes 16 paires profondeur, PF1/2, layout runtime/direct ; 4 directions overlap, identité, rectangles non alignés, 1 pixel, stride odd/word padded, bounds/overflow, scratch fail, préservation couleurs et canaris, dirty + Swap | visuels et captures comparées : 16/4 et 4/16, alternance 2 swaps PF1, PF2 avant publication et refus après |
| Fill | couleur 0, max, max+1/-1 ; dimensions 1 et grandes, sélection, Safe refus, padding, A3/registre | pleine surface PF seul, pen0/PF2 transparence |
| Pattern | N=2..16, H<N/H non multiple de N, oracle floor, palette et indices locaux, refus owner/Safe/allocation ; hors PF exact | bandes et RGB24 par capture et palette Get, pointeur/visuel |
| IFF | raw/ByteRun1 littéral/répétition/NOP, masque 0/1/2, chunks inconnus/padding, missing/duplicate/troncature/overflow, CAMG incompatible, CMAP excessive/partielle, DOS et chaque alloc injectés, refus après publication, garde post-DOS ; oracle planaire indépendant | fichiers ILBM générés ou fixtures exactes après autorisation ; pixels+RGB24, 16/4 et 4/16, invalides sans mutation, Save/Load témoin, fermeture |
| Régression | G3A (384 + 248 cibles), G2B profils/refus, Scroll50, Mixed Depth/Line/Quad et mono IFF R2/L2, verify_fast/policy, deux Lib_Empty/AP20 | Runtime Prg State=1, vrai Compiler -1 sans Include Error Messages ; logs séparés, Chip/Fast, visuel, Close, pas de Swap après échec |

Pas de D physique ni strict0 présumés. Gates B/C cumulées après G3B2 si G3B1 source/ABI vert et pas de nouveau risque de relocation, sinon essai ciblé à décider. Aucun benchmark annoncé avant mesure réelle. Next : **validation auteur du contrat G3B1 puis G3B2** (notamment Copy CPU scratch vs DMA, Pattern palette complète, IFF stage et mode exact). Aucune implémentation dans cet audit.
