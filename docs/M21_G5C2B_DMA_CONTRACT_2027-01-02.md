# M21 G5C2b — première vie DMA simple DPF, contrat proposé
02/01/2027. Audit source-first, main 7796a0d602f02f10f7de6d02b19e012b152953f0, MC68020/68EC020 minimum.
Règles f0f1d8c4f3244d8a0245c8e506cf865d0e17d1b7, prompt de reprise et skills
AMOS/Amiga natif appliqués. Base active alpha.64G5C2PR2, 281780 o,
SHA256 26d13e7acb567bb6dbb4319f47d569df08aaa190ec2c9e05beeb8f3857b292fb,
blob 223fea3c72954b868b59ff43a42b08d0f4217230, 126 noms / 127 signatures /
283 AP20, [builder exact](../tools/build_m21_g5c2p_in_memory.py) --r2,
blob 931257774dd81e73c05bf391d25f82f4cb1770e7, source Gate A
5130b915c3cbbaf631625ed66c824744ecc6e028. LAST_GOOD alpha28 blob
99d6dd029f828e66bc14088e746a89d5f2405015. ASC courant G5C1b et Mixed Depth
inchangés. [Preuves G5C2p](M21_G5C2P_OWNER_PALETTE_2027-01-02.md).
Les 64 observations OS B/C établissent la stabilité 16/32 et $12 en
DPF sans publication sprite ; pas de transfert de validation DMA.

## Décision de nomenclature auteur
Pour les prochaines bibliothèques, utiliser des versions courtes : 0.15.0,
0.15.1, 0.15.2, etc. Les noms G5C2b et suivants restent des noms de chantier
dans les commits, documents et bancs, non des suffixes de version.
Le statut TEST / Gates A/B/C/D reste explicite, indépendamment de la version.
Aucune rétro-renumérotation ni modification de l'alpha64 active, des preuves
historiques ou de LAST_GOOD ; aucune publication de release implicite.
La prochaine candidate autorisée pourra être 0.15.0.

## Routes exactes sur alpha64
Relues sur l'image exacte (octets utilisés comme preuve, pas comme source).
Dispatcher V2 : 34 o + offset. Même routes mono que
[audit G5C2 initial](M21_G5C2_SPRITE_DMA_AUDIT_2027-01-02.md).
| Commande | Stub AP20 | Groupe:offset | BRA.W départ -> cible décimale | DPF actuel / contrat futur |
|---|---:|---|---|---|
| Aga Sprite N,X,Y,I | 172 | CB:18E0 | 6402 -> 6438 | refuse_f_12 -> Show4 |
| Aga Sprite N,X,Y,I,Layer | 178 | CB:18EC | 6414 -> 13924 | refuse_f_16 -> Show5 |
| Aga Sprite Off(N) | 174 | CB:18E4 | 6406 -> 11424 | refuse_f_0 -> retrait |
| Aga X Sprite(N) | 180 | CB:18F0 | 6418 -> 14004 | refuse_f_0 -> getter |
| Aga Y Sprite(N) | 182 | CB:18F4 | 6422 -> 14012 | idem |
| Aga I Sprite(N) | 184 | CB:18F8 | 6426 -> 14020 | idem |
| Aga Sprite Layer(N) | 186 | CB:18FC | 6430 -> 14028 | idem |
| Aga Sprite Bank Free(N) | 176 | CB:18E8 | 6410 -> 11536 | g5c_free, sans DMA -> drain |
| Aga Screen Close | 229 | FA:7908 | 31018 | m21_public_close -> drain préalable |
| End callback | A5+460/+464 | owner | m21_public_end | même drain, ancien callback seulement si propre |

A3 +12/+16 Show, 0 reste ; D2=0 / D3 résultat fonctions ; préserver
les autres registres et tokens. Absence qualifiée des getters -32769 comme
mono, Off absent 1 si absence prouvée. DPF refus inchangés hors lot :
Flip 196 CB:78C8, Limit 198 CB:78CC, Col 200 CB:78D0, Bob Col 202 CB:7F90,
Sprite Playfield 257 102:0000. G5C1a/b banques/capture non modifiées
sauf préconditions indispensables et Free. Aucun nouveau token.

## Domaine matériel et couleurs
DPF 320x256/$440, quatre couples PF1/PF2 2/2, 2/4, 4/2, 4/4, DB live.
Owner 8340 o, owner odd flag 2 old 16, pens physiques PF1 base 0 / PF2 base 16 (bases logiques),
VideoControl GET 16/32 pour sprites, BPLCON4 low $12.
| Canal | Palette RGB24 | PF2 2 plans | PF2 4 plans | Lot b |
|---|---|---|---|---|
| 0/1 | système / paire 0 | interdit | interdit | non |
| 2 | 21..23 | disjoint | conflit | non |
| 3 | 37..39 | disjoint | disjoint | oui |
| 4 | 25..27 | disjoint | conflit | non |
| 5 | 41..43 | disjoint | disjoint | oui |
| 6 | 29..31 | disjoint | conflit | non |
| 7 | 45..47 | disjoint | disjoint | oui |
Masque conflit simple 0x54 si PF2 4 plans, 0 si 2 ; masque politique b
0xA8 dans tous les cas, intersecté avec les réservations réelles et
les slots. Vacance observée != acquisition. Attachés exclus.
Un seul sprite simple 16px, deux plans, H1..256, ID 1..64, rang 0 AUTO
ou 1..3 correspondant à la paire (canal impair 3/5/7), pas de migration
ni changement I/largeur/rang actif ; même I permet déplacement. Préserver
hotspot signé ; refuser géométrie hors domaine intégralement visible
pour ce premier cycle, pas promettre clipping complet. PF choisi sans
effet sur l'affichage, ViewPort commun. GetRGB32 des trois pens doit
correspondre exactement aux couleurs AGSP non transparentes ; aucune
écriture RGB, BPLCON2/3/4, FMODE, DMA ou base par Show. Le futur banc
doit fabriquer une mire AGSP compatible avec les valeurs OS réellement
lues (ou choisir une mire déjà compatible) et garantir du contraste.
Si les couleurs ne permettent pas un test graphique discriminant,
soumettre une politique de palette dédiée avant toute écriture.
G2 ne contrôle pas les pens hors PF via les setters logiques ; ne pas
présumer une couleur arbitraire AGSP disponible.

## Contrat de construction
**b1 proposé : source privée / CPU uniquement**, pas de branche, pas de
binaire candidat installé, aucun dispatcher public connecté. Adapter la
filiation S3a.1/S3a.2 et G4, non les corps historiques S2d nus. Les overlays
[display](../tools/m19_s3a1_display_source.py) et
[lifecycle](../tools/m19_s3a1_lifecycle_source.py) autorisent déjà un
canal simple indépendant y compris impair (un reçu relatif bit0).
Les sources S2d originales réclament une paire 2/4/6, donc les copier
telles quelles irait à l'encontre de la séparation palette. Le
[G4](../tools/m19_g4_sprite_public_source.py) rejette explicitement
Modes & $0cc0 (DPF inclus), ne pas simuler un State mono ni contourner
ses gardes. [Helper G5C2a3](../src/native/m21/M21_G5C2A_SPRITE_CONTEXT_MC68020.s)
qualifié CPU seulement : double observation 184 o, owner/DB/VP/CMap,
liste Copper bornée, largeur 1 mot, base 16/32, registry idle. Il faut
une garde distincte pour un reçu actif/pending : le g5c_registry C1a
exige racine vide et AGSP_S2B_SCAN=127. Maintenir même registre v12,
pas un second propriétaire global concurrent. L'emprunt verrouillé
doit couvrir chaque opération, sans Forbid prolongé autour d'appels OS.
Ne pas invoquer le helper idle récursivement en détenant déjà le verrou.

Références : [S2d NDK/Autodocs et V40 snapshot](M19_S2D_WIDE_SPRITES_0_15_0.md#p2-a),
AllocSpriteDataA -1020 A2/A1, GetExtSpriteA -930 A2/A1 avec
GSTAG_SPRITE_NUM $82000020 (canal exact), ChangeExtSpriteA -1026
A0/A1/A2/A3, MoveSprite, FreeSprite -414, FreeSpriteData -1032 A2.
V39/V40 layout de lecture privé seulement si version/taille déjà
qualifiés ; pas d'extension de compatibilité OS supposée.
Préparer image + blank détachés, établir provenance, enregistrer sticky
AVANT Get, vérifier retour canal, ss_num public, réservé et contexte ;
initialiser blank caché, Move/Change contrôlés et références exactes.
Commit actif seulement après validation publication ; un résultat
ambigu reste pending et retirable, pas de retry aveugle.
Retrait : masquer/détacher selon overlay qualifié, libérer uniquement
canal exact acquis (consommer le reçu avant FreeSprite), vérifier
SimpleSprites et toutes références Copper/CopInit, deux WaitTOF stables
selon protocole existant ; FreeSpriteData seulement après preuve.
Si incertain, quarantaine, ressources et propriétaire épinglés,
aucune réutilisation ni libération spéculative. CPU/OS mock ne prouve
pas l'absence de référence DMA physique.

**b2 proposé : intégration publique atomique**, après preuve b1 et
accord séparé. Show/Off/getters/Bank Free + hook commun Close/End avant
DB_CLOSE/odd restore/DETACH. Close arrête scroll, draine sprite avant
destruction ; sur échec conserver owner et anciennes callbacks, rendre
retry possible. Bank Free de la banque active draine puis désélectionne
sans Erase DATA ; étrangers non touchés. Mutations/capture/Bank Select
doivent respecter garde active/pending ; pas de modification des
formats AGSP. Tester compatibilité swaps avec sprite live et garanties
du Copper actif, et scroll (y compris start/stop, IRQ et reconstruction).
Si nécessité de refuser Swap/Scroll/édition palette pendant vie active
non prouvée compatible, soumettre ce changement au propriétaire avant
activation ; aucune régression silencieuse. Pas de nouvelle limite mono.
Premier lot garde layer et image constants ; multi, attaché, 32/64 et
exchange élargis en G5C2c après B/C.

## Budget indicatif et preuves à exiger
Image alpha64 exacte : groupe 203 42086/65534 (23448 o bruts),
280 56464/65534 (9070 o bruts), 146 65504 (30 libres),
250 65398 (136 libres), 258 2310. Owner 8340 o.
Préférence append 203 et hook minimal 280 ; aucune extension 146/250.
Prévision b1 2–5 Kio natifs, b2 +1–3 Kio, total 3–8 Kio, à assembler
avant tout engagement ; Fast scratch temporaire 0,5–1,5 Kio estimés,
registre existant v12 ~1,7 Kio hors cache ; éventuel pointeur owner
+4..16 o à justifier. Span utile Chip image 4*(H+2), maximum 1032 o,
blank 12 o, hors descripteurs/alignement/overhead OS ; ne pas employer
ce chiffre comme taille exacte AllocSpriteDataA. Pas de coût PF par
pixel, latence OS/non mesurée. Refaire calcul PC16 après assemblage.
R2 a montré le danger de déplacement de branches : vérifier stubs
275/277/279, cibles 280:$6BB2/$6BB6/$6BBA actuelles, toutes routes
directes 271/273 et façade Capture 203/280 si déplacement, 283 AP20,
deux Lib_Empty, modes Compiler statiques Yes/No, cible MC68020.
Deux reconstructions identiques, native_cpu_policy --self-test.

A b1 : 4 couples x Runtime/direct x 3 canaux; auto/rang, refus réserve
étrangère, 0/1/2/4/6, largeur/attachés, palette incompatible, clip/hotspot,
échec chaque allocation/Get/Move/Change, mutation View/DB/registre,
retire/rollback à chaque phase et reprise idempotente, absence
d'autre canal touché, droits exacts OS, pile/registres et mémoire.
Mono S3a2/G4 régressions et G5C1a/b, G5C2p, Scroll R2.
A b2 : toutes routes AP20 exactes, 4 couples × runtime/direct,
Close/End/Bank Free et appels répétés, Swap et scroll, palette/fonds,
refus mutation, invariants propriétaire et callbacks.
B/C : un banc temporaire à approuver, Runtime 1 puis véritable Compiler -1
sans Include Error Messages, quatre couples ; Show/moves/getters/Off,
Free/Close/reopen, mouvement souris, PF1/PF2 intacts, swaps/scrolls
qualifiés, contrôle de couleur et absence de sprite fantôme, répétitions,
Chip/Fast avant et après fermeture du journal. D physique à établir ;
absence de fuite non démontrée par un seul delta.
Aucune implémentation de b proposée n'est effectuée par cet audit.

## CI clôture alpha64
Deux échecs résiduels du commit 7796a0d : alpha26 evidence ne connaît
pas alpha64 et tombe dans ancien vérificateur alpha27 (unknown protected
slot) ; Mixed Depth source compare encore alpha34 à alpha64.
Correction cible : ajouter SHA alpha64 au contrôle canonique fail-closed,
et vérifier alpha64 via reçu spécifique puis repasser à alpha62 historique
dans la chaîne Mixed Depth. Toutes preuves et contrôles historiques
restent actifs. CI relancée, résultat à constater.
