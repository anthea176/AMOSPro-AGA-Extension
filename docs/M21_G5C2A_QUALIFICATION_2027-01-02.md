# G5C2a — qualification contextuelle privée (source seule)
02/01/2027. Autorisée après [audit G5C2](M21_G5C2_SPRITE_DMA_AUDIT_2027-01-02.md).
Base main b01dd269c3943e24f5d7736c911259e8d49f03a1, alpha.62G5C1B
SHA256 a4b4595653733379c96df222d1d4d170488f75031e7cbedfb6d7b0c8cd54c39c.
Aucun changement de Lib active, LAST_GOOD, banc actif, Mixed Depth ou archives.
Aucun token, aucun lien dispatcher, aucun appel Sprite DMA, aucun SET.
Gate A source/CPU PASS (168 cas), B/C/D et preuve OS réelle non effectuées.

## Source et ABI
M21_G5C2A_SPRITE_CONTEXT_MC68020.s : entrée privée à 203+42086,
uniquement assemblée dans un probe en mémoire, non distribuable. A5 AMOS,
A0 tampon privé disjoint de 168 octets, propriétaire et objets OS épinglés
par l'appelant, contexte tâche non interruptible par un autre utilisateur
de ces objets. D0=1 observation structurelle stable, **pas** une permission
de publication ; D0=0 tampon intact. D1-D7/A0-A6 et pile préservés.
Deux lectures complètes et contrôles g5c_context/stable/registry.
Le protocole existant de borrow/release est réutilisé sans allocation ni
reclaim. Aucun Forbid prolongé autour de VideoControl. Pas de garantie
contre une mutation ABA, VBlank, patch OS ou DMA externe. TypeOfMem
aux extrémités, pas une preuve d'allocation complète.

Reçu BE longwords (offsets décimaux) :
0 owner, 4 State, 8 génération, 12 Screen, 16 VP, 20 CM, 24 Gfx,
28 ModeID, 32/36 profondeurs logiques, 40 DB, 44 front, 48 index stage,
52 scroll enabled, 56 scroll source, 60/64 bases PF raw, 68/72 bases
sprite even/odd, 76 résolution GET brute, 80 priorité PF1 GET brute,
84 largeur mots, 88 FMODE sprite, 92/96 réservés/désactivés,
100 soft, 104 MemType, 108 table SimpleSprites, 112 slots non nuls,
116 View, 120/124 CprList LOF/SHF, 128/132 listes actives,
136 masque conflit simple, 140 masque vacant observé, 144 conflit
attaché (ou inconnu), 148 fold chaîne VP (non cryptographique),
152/156 IDs de tags renvoyés even/odd ; 160 scroll offset, 164 DB dirty.
Les deux lectures de listes bornées exigent BPLCON4 et FMODE cohérents,
fin FFFFFFFE, pas de SKIP ni saute Copper, Chip aux extrémités.
Bases asymétriques refusées plutôt que deviner l'ordre des nibbles.
Progressif sans SHF : ne pas lire l'ancien pointeur résiduel.
Scroll asynchrone ou source présente, DB non live, PF2 publié autrement,
poison Bob, VP additionnelle non bornée, ou liste non prouvée : refus.
Aucune preuve de droit sur un canal via masque vacant.

## Coûts et validation
468 octets frame privée + 56 registres + pile des appels de garde et OS.
0 allocation Chip/Fast retenue. Taille assemblée 1996 o, durée matérielle non mesurée.
CI assemble alpha62 exacte puis probe 2 fois, conserve tous les groupes
sauf append 203, tokens et dispatcher intacts, contrôle PC16/Lib_Empty.
Banc CPU : quatre couples de profondeur × relatif/absolu, états init,
swap et scroll arrêté **modélisés**, bases 16/16 et 32/32 hypothétiques,
refus DB/scroll/registry/View/Copper, SHF, mutation entre snapshots et pendant le second GET, contrôle de sortie owner/DB/View, registre global-only et Chip négatif,
préservation registre/pile et écritures limitées à pile/tampon.
Résultats affichés G5C2A_MOCK_RECEIPT : aucune donnée OS physique.

Conflit attendu dans le modèle à bases 16/16 : PF2 4 plans -> masque
simple FC, PF2 2 plans -> masque 0 pour canaux 2..7, attaché toujours
en conflit. Cette prévision ne présume pas que l'OS fournit ces bases.
Observation WinUAE/Amiga distincte à autoriser : protocole temporaire
non actif, relever valeurs réelles avant/après Swap et scroll arrêté,
aucune publication Sprite, aucun SET. G5C2b reste bloqué jusque-là.

Premier Gate A : reconstruction exacte alpha62 et probe 1726 o reproductible, test de mutation pendant deuxième GET FAIL (job 164822144666). Correction : relecture finale des témoins owner, DB, scroll et View ; nouveau gate requis.


## Reçu Gate A corrigée — PASS
Commit source 698549ef8bfe91b82c68e9f86bb1459e7eceb278 ; [CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53224638517)
et [job](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53224638517/job/164823198383).
Alpha62 281236 o reproduite bit à bit ; probe privé 283232 o, SHA256
`3e9466787bcedec103380abfd93b38e79a0faf45936be58f47c79a0e160b7f47`
sur deux reconstructions. Groupe 203 : 42086 -> 44082 o (+1996) ;
toutes les autres unités, tokens, dispatcher et 2 Lib_Empty inchangés.
168 cas CPU PASS (24 reçus affichés aux 4 couples × 2 appels × 3 phases),
refus sûr de mutation pendant deuxième GET, de mémoire non-Chip et
de bases asymétriques, emprunt de registre global-only et restitution.
Aucun binaire créé dans dist, aucune modification du banc actif, de
LAST_GOOD ni des archives. Ce reçu de CI et les bases 16/16 ou 32/32
sont des modèles, pas des mesures WinUAE. Pas de publication autorisée.
NEXT : protocole d'observation OS temporaire séparé, accord auteur.

## Observation OS autorisée — ASC temporaire
[Protocole et ASC](../tests/proto/m21_g5c2a/README.md), indépendant du
helper privé : aucun binaire remplacé. Relevés réels à obtenir en Runtime
et Compiler sans Include Error Messages. Le champ owner+192 (PF2FRONT)
doit être enregistré sans filtre ; le guard CPU le refusait et le
scroll public exige qu'il soit non nul. Il faudra résoudre ce delta de
contrat après réception des journaux, sans modifier la Lib ni conclure
à une autorisation de publication. Préflight strict local PASS.

## 02/01/2027 — observation OS B/C COMPLETE, RAS auteur
Source ASC [a25af585](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/a25af5852ea9ebc3cf13900bcfeef53999e2b2c5),
blob 8af52f1d29922409ef54919160828962304963d9,
SHA256 2d09b594c6ee23cf8dc6ad3f8678c4a3dc4b4cb4cfa2dc49ad899eb8bd920280.
[CI ASC PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53225525144),
[policy PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53225525169).
Gate A source corrigée 5/5 PASS, observation native indépendante du helper.
Lib testée attribuée par contexte et titre du banc ; SHA réellement
installé et configuration WinUAE complète non relevés. Gfx V40 observée.
D/strict0 et DMA réel de sprites NON TESTÉS.

| Preuve brute CRLF | Octets | SHA256 |
| --- | ---: | --- |
| [Runtime 1](evidence/M21_G5C2A_OS_RUNTIME_2027-01-02.TXT) | 37482 | 5387c454d87e34dee26aad97c6d37ccae052a05703c05242f03afef516b7bc72 |
| [Compiler -1](evidence/M21_G5C2A_OS_COMPILED_2027-01-02.TXT) | 37482 | 231606e9d9026390ccf6090ef09629d622207fde21dd7dede82c27d97b831c88 |

Les deux journaux donnent RESULT 1, ERR 0, STAGE 60, CASES 4, CLOSED 4,
SAMPLES 24, SCROLLS 4, REFUSED/LISTBAD/UNSTABLE 0,
VERDICT OBSERVATION_COMPLETE. Auteur : « ras ». Chip delta 0,
Fast delta -37440 dans les deux modes : mesure avant fermeture du log
RAM de 37482 octets, allocation du journal plausible mais non prouvée.
Aucune conclusion de fuite ou d'absence de fuite sans mesure isolée
après fermeture/suppression du log et répétition.

### Concordances 48/48
- ModeID $440, VP.Modes $4440, View/Gfx.Modes $5000, CM 256,
  CM default 1, SPRINS/UCOPINS nuls, cellule registre 0, poison 0.
- VideoControl RC 0 : tags retournés $8000002A=16, $8000002B=0,
  $8000002C=16, $8000002D=16, $80000031=255, $80000033=4,
  $80000038=-1 (FullPalette). PF raw attendu 16/0.
- Largeur sprite 1 mot (16px), FMODE sprite 0, soft 1, MemType 3,
  reserved 1 (canal 0), disabled 0 ; slot0 non nul, slots1..7 nuls.
  Ce n'est pas une acquisition, ni une preuve de droit sur canal 1.
- Chaîne de 3 VP, tête propriétaire, LOF actif en Chip, count 563
  pour 2/2 et 571 pour les autres couples. BPLCON4 $0011 ; BPLCON2
  $0264 ; FMODE $0003 (bits sprites $000C = 0), une occurrence
  chacun, terminateur 1, jump/skip 0. SHFCprList nul progressif ;
  résidu SHF non lu. Pas une trace raster physique du Copper.
- Pour chaque couple, avant Swap : FRONT/PF2FRONT/STAGEIDX=0/0/0,
  dirty 1. Après Swap : 0/1/1, dirty 0. Après arrêt scroll : 0/1/1,
  offset 40, source/enabled 0, dirty 0. 4 scrolls par mode : position
  39 avant Stop, retour Stop=1, Position=-1 après Stop.
  Aucun prélèvement pendant IRQ scroll actif.

### Delta nécessaire avant G5C2b (proposition G5C2a2, à valider)
Le helper privé qualifié CPU (non installé) ne correspond pas encore
aux observations : cmpi.l #1,52(a1) refuse le FullPalette=-1 observé
dans les 48 prélèvements ; tst.l 192(a4) refuse PF2FRONT=1 dans les
32 prélèvements post-Swap/scroll. Le modèle précédent ne reproduisait
ni ces deux valeurs réelles ni la chaîne VP réelle.
Proposer source-only : accepter explicitement FullPalette vrai 1/-1
avec tag retourné $80000038 validé, conserver 0 et incohérents en
refus ; enregistrer PF2FRONT 0/1, vérifier état, identité et stabilité
du contexte publié avant/après GET, conserver refus scroll actif et
états invalides. Ajouter fixtures OS V40 des 4 couples × 2 layouts ×
3 phases, tests de changement de PF2FRONT pendant GET, absence de
mutation/SET/DMA, mêmes preuves build/ABI/AP20. Aucun assouplissement
du contrat de publication, aucune modification de Lib active.

Conflit de palette confirmé avec les bases réellement observées 16/16 :
PF2 2 plans (2/2,4/2) : les simples canaux 2..7 ne chevauchent pas
les pens PF2 16..19 ; PF2 4 plans (2/4,4/4) : ils chevauchent 16..31.
Attachés : conflit dans les quatre cas. Le canal 0 reste au pointeur ;
canal 1 hors premier incrément. Aucun test de base 32/32 réelle,
aucune écriture de palette effectuée.
G5C2b toutes profondeurs ne peut pas être autorisé tel quel.
Deux options à décider après correction : limiter premier cycle simple
aux PF2 2 plans, ou étude séparée d'une base disjointe via API OS
avec restauration, vérification Copper et politique de coexistence
G2. Ne pas modifier les bases sans accord spécifique. G5C2b reste bloqué.

### G5C2a2 — adaptation des preuves natives (autorisation de poursuivre)
Le helper privé passe à un reçu de 184 octets et une frame de 500 octets.
Les quatre longs supplémentaires sont PF2FRONT, FullPalette raw,
bitmap PF2 sélectionné et identité RasInfo PF1. La chaîne réelle
VP.RasInfo -> PF2 RasInfo inline est vérifiée ; le bitmap sélectionné
doit correspondre à la phase physique. Comparaison exacte sur deux
observations, et nouvelle vérification après le GET susceptible de céder
la main. FullPalette 1/-1 accepté, autre valeur ou autre tag refusés.
Les fixtures reproduisent les quatre couples, les trois phases et les deux
layouts avec Copper synthétique de taille observée (pas une copie
de la liste OS). Refus de changements de phase, de bitmap et de chaîne.
Gate CPU à confirmer par CI sur ce delta. Aucun appel de publication
ni token AP20 ajouté ; cette image privée n'est pas installable.

Gate A G5C2a2 **PASS 248 cas** (4 couples x 2 layouts x 31),
[CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53226302742),
commit ba2c9b20b8436d2094cb91bca6c0c524a911d826. Deux builds
identiques, image privée 283420 o, delta groupe 203 +2184 o,
SHA256 0ef551501f2715bd8dd8af0ed2b0e065f2722d0bb0b23b0932e73c9430170c45.
La correction est source/CPU seulement. Le helper n'est pas appelé par
la Lib active et ne constitue pas un test DMA. La lib active est alpha62.

### G5C2p — proposition de séparation sans déplacement du pointeur pair
Le premier cycle simple toutes profondeurs ne peut pas employer les six
canaux 2..7 sur la base historique 16. Hypothèse plus ciblée qu'une
relocation des deux bases : conserver even=16 (pointeur canal 0) et
tester odd=32 uniquement (3/5/7, pens 37..39, 41..43, 45..47).
Ne pas déduire le mapping de l'octet BPLCON4 quand les bases diffèrent.
La paire 16/32 permettrait en théorie de couvrir les quatre couples sans
collision avec les PF (0..15,16..31) ; reste à prouver sur V40.
Le banc proto [G5C2p](../tests/proto/m21_g5c2p/M21_G5C2P_OS.asc)
ne met en jeu qu'un Screen DPF de test nouvellement ouvert, avant DB,
sans allocation/claim/Move/FreeSprite, sans écrit RGB et sans accès
direct aux registres custom. SET odd via tag $8000002D identifié
par le GET V40, MakeScreen/RethinkDisplay + 2 VBL, deux observations
avant/après/restauration dans les 4 couples. Comparaison exacte des
48 entrées RGB brutes, LOF et SHF si actif, statut de réservation,
code BPLCON4 bas 0x11 puis 0x12 ou 0x21 puis 0x11, cohérence des
quatre couples. Toute incertitude sur restauration est un échec.
Ce banc ne doit pas être exécuté sur une session avec des sprites
actifs. Pas de changement de base dans la lib active. Exécution OS
et autorisation spécifique de cette politique restent requises.
Ce n'est pas une preuve de timing DMA ni de maintien après DB/Swap.
Si la piste est confirmée, intégrer seulement au setup owner avant
ATTACH, stocker/restaurer la base exacte via protocole Close et
rollback, qualifier la compatibilité G2/Swap/scroll, puis adapter
le cycle S2d complet. Aucune écriture de palette par Show, ni
promesse de couleur AGSP arbitraire avant politique explicite.
