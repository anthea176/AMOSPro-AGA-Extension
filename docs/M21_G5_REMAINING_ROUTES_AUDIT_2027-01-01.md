# M21-G5 — audit résiduel après alpha.59G5B3C2

01/01/2027 — audit en lecture seule du code ; aucune implémentation autorisée.
Base GitHub main `aeb51bdbeee7b71ca15f14be7f8d41d494657509`, règles
`f0f1d8c4f3244d8a0245c8e506cf865d0e17d1b7`, skills AMOS/Amiga natif et reprise.
Lib active 272340 octets SHA256
`fd0775cf134623001756c5fbd77d53d940d3c3e7d7b71323a6fb109b4f935481`,
blob `c802c470c79d9ee226c0545357d4e8d641953388`.
126 noms / 127 signatures / 283 AP20 ; MC68020/68EC020 minimum.
[Gate A post-bascule](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53127846219) et
[preuves B/C G5B3c2](M21_G5B3C2_BOB_AUTO_UPDATE_2027-01-01.md).
LAST_GOOD alpha.28, banc G5B3c2 et archives inchangés.

## 1. Méthode et résultat

Le [builder source actif](../tools/build_m21_g5b3c2_in_memory.py) (blob
`3fbe2750c73c1a253a267a7319afb7fe6bb9aceb`) reconstruit alpha.58 puis
remplace uniquement le groupe 280 et le titre. Ses routes proviennent de
[make_routes](../tools/build_m21_alpha36_public_in_memory.py) et
[build_hwarf_dpf1_in_memory](../tools/build_hwarf_dpf1_in_memory.py).
Le [gate](../src/native/m21/M21_ALPHA36_GROUP_GATE_MC68020.s) conserve
le fallback mono-PF sans ancre DPF ; avec propriétaire DPF, la clé
(groupe<<16 | offset natif) est résolue par
[m21_public_route](../src/native/m21/M21_ALPHA36_PUBLIC_MC68020.s).
La table de la Lib exacte a été lue uniquement pour recouper le source,
pas utilisée comme source de production : 122 clés à partir de 1398,
terminateur 2374. Les offsets ci-dessous sont décimaux, relatifs au
groupe AP20 complet (y compris dispatcher) ; clés hexadécimales.
Les refus génériques dépilent le nombre prévu de LONG A3, ne font
aucune écriture vidéo/banque, D2/D3=0 pour les fonctions (y compris les
getters/collisions Sprite dont le contrat mono-PF a un autre code d'erreur).
Ce dernier point interdit de traiter les zéros DPF comme une vraie réponse métier.

**G5 : 20/22 commandes Bob raccordées (dont 64 objets persistants) ;
2 refusées. 0/18 commandes Sprite matériels raccordées en DPF (19 signatures).
Au total 20 noms / 21 signatures de G5 restent à étudier**, plus aucun
résidu supplémentaire dans la liste G5 de la [matrice P0](M21_P0_ROUTE_MATRIX_2026-12-15.md).
Bob Batch est transversal G3D, déjà raccordé, pas compté dans les 22.
« Raccordé » n'implique pas que chaque chemin soit autorisé sur PF2 :
les Bobs persistants sont PF1 DB uniquement, PF2 reste statique après
première publication. Les preuves B/C sont celles de chaque campagne,
pas une requalification exhaustive de tous les modes sur alpha.59.

## 2. Matrice des routes exactes

| Commande | Signature AP20 | Stub | Clé | Table | Cible | DPF |
|---|---|---:|---|---:|---:|---|
| aga bob batch | `00,0` | 207 | `00F90000` | 2158 | 48624 | Raccordé |
| aga bob bank | `I0` | 211 | `00FA7C72` | 2214 | 20432 | Raccordé |
| get aga bob | `I0,0,0,0,0` | 213 | `00FA20AC` | 2166 | 20492 | Raccordé |
| make aga bob mask | `I0,0` | 215 | `00FA2D22` | 2174 | 20460 | Raccordé |
| no aga bob mask | `I0` | 217 | `00FA2D30` | 2182 | 44782 | Raccordé |
| aga bob blit | `00,0,0` | 219 | `00FA58A0` | 1398 | 48660 | Raccordé |
| aga bob | `I0,0,0,0` | 221 | `00FA7C40` | 2206 | 45006 | Raccordé |
| aga bob off | `I0` | 223 | `00FA5B64` | 2190 | 45360 | Raccordé |
| aga bob draw | `0` | 230 | `00FA7872` | 2198 | 54106 | Raccordé |
| aga bob clear | `0` | 243 | `00FAEE7A` | 2294 | 54116 | Raccordé |
| aga bob update | `0` | 244 | `00FAEE16` | 2286 | 54126 | Raccordé |
| aga bob bank free | `I0` | 245 | `00FAEFE2` | 2302 | 52366 | Raccordé |
| aga x bob | `00` | 246 | `00FAF4FE` | 2310 | 45386 | Raccordé |
| aga y bob | `00` | 247 | `00FAF52E` | 2318 | 45394 | Raccordé |
| aga i bob | `00` | 248 | `00FAF55E` | 2326 | 45402 | Raccordé |
| aga bob priority | `00` | 225 | `00FA82FE` | 2222 | 48714 | Raccordé |
| aga limit bob | `00,0,0,0,0` | 227 | `00FA850C` | 2230 | 48754 | Raccordé |
| aga del bob | `00,0,0` | 232 | `00FA868E` | 2238 | 1362 | Refus générique |
| aga ins bob | `00,0,0,0,0` | 234 | `00FA86BC` | 2246 | 1292 | Refus générique |
| aga bob col | `00,0,0` | 236 | `00FAA4C6` | 2254 | 53370 | Raccordé |
| aga bob flip | `00,0` | 238 | `00FAA624` | 2262 | 52066 | Raccordé |
| aga bob planes | `00,0` | 240 | `00FABC52` | 2270 | 51986 | Raccordé |
| aga bob auto update | `00` | 242 | `00FABD1A` | 2278 | 54052 | Raccordé |
| aga sprite bank | `I0` | 168 | `00CB0000` | 2014 | 1372 | Refus générique |
| get aga sprite | `I0,0,0,0,0,0` | 170 | `00CB0008` | 2022 | 1386 | Refus générique |
| aga sprite | `00,0,0,0` | 172 | `00CB18E0` | 2030 | 1282 | Refus générique |
| aga sprite | `00,0,0,0,0` | 178 | `00CB18EC` | 2054 | 1292 | Refus générique |
| aga sprite off | `00` | 174 | `00CB18E4` | 2038 | 1276 | Refus générique |
| aga sprite bank free | `00` | 176 | `00CB18E8` | 2046 | 1276 | Refus générique |
| aga sprite playfield | `00` | 257 | `01020000` | 2350 | 1276 | Refus générique |
| aga x sprite | `00` | 180 | `00CB18F0` | 2062 | 1276 | Refus générique |
| aga y sprite | `00` | 182 | `00CB18F4` | 2070 | 1276 | Refus générique |
| aga i sprite | `00` | 184 | `00CB18F8` | 2078 | 1276 | Refus générique |
| aga sprite layer | `00` | 186 | `00CB18FC` | 2086 | 1276 | Refus générique |
| aga sprite hotspot | `00,0,0` | 188 | `00CB1900` | 2094 | 1362 | Refus générique |
| aga del sprite | `00,0` | 190 | `00CB7038` | 2102 | 1352 | Refus générique |
| aga ins sprite | `00,0,0,0` | 192 | `00CB703C` | 2110 | 1282 | Refus générique |
| aga sprite palette | `00,0` | 194 | `00CB7040` | 2118 | 1352 | Refus générique |
| aga sprite flip | `00,0` | 196 | `00CB78C8` | 2126 | 1352 | Refus générique |
| aga limit sprite | `00,0,0,0,0` | 198 | `00CB78CC` | 2134 | 1292 | Refus générique |
| aga sprite col | `00,0,0` | 200 | `00CB78D0` | 2142 | 1362 | Refus générique |
| aga sprite bob col | `00,0,0` | 202 | `00CB7F90` | 2150 | 1362 | Refus générique |

## 3. Proposition G5B4 — finir l'édition AGBO (deux routes)

Le [core historique mono-PF](../tools/m19_p1e_bank_edit_emit.py), blob
`b9c0758cb06d6115afe7b59089ed81e3e8e63017`, comprend validation et
repack, allocation AMOS détachée, staging Chip, contrôle puis publication,
mise à jour des stamps 64 slots, Bnk.Change et destruction de l'ancien
nœud. Il dépend de p1c_context, State 456(A5), frame_guard, registry et
slots mono-PF. **Ne pas appeler directement ces entrées mono-PF en DPF** :
le [propriétaire DPF G5B1](../src/native/m21/M21_G5B1_OBJECTS_MC68020.s)
possède ses 64 slots de 32 octets et vérifie l'epoch de notification,
avec invalidation conservatrice des enregistrements à chaque Bnk.Change.

Contrat proposé, à valider avant implémentation :

- `Aga Del Bob(Bank,First,Last)` (D3=Last, dépile 8 octets A3) :
  Bank 5..65535, IDs 1..4096, plage inclusive ; refuser plage inversée
  ou sans image correspondante, conserver les IDs survivants, dernier
  effacement laisse en-tête AGBO vide valide.
- `Aga Ins Bob(Bank,Image,W,H,Depth)` (D3=Depth, dépile 16 octets A3) :
  ID libre 1..4096, W/H et limites du format et legacy à vérifier
  explicitement dans le repacker, 1..8 plans, image transparente.
  Pas d'écrasement d'ID ni création implicite d'une banque étrangère.
- Exiger propriétaire DPF live type 3, PF1 sélectionné, DB Safe,
  page logique éditable CLEAN, aucune mutation en contexte poison,
  aucune perte d'identité/list head/epoch. Proposition conservatrice :
  refuser l'édition si **l'une des deux pages** est READY/poison ou si
  des slots DPF valides sont actifs (même autre banque) ; libérer ou
  retirer les Bobs, Clear les deux pages avant édition. Cette restriction
  plus forte que mono-PF évite d'altérer un snapshot et doit être
  approuvée ; elle pourra être assouplie par contrat distinct. Ne pas
  modifier les fonds, parité, priorités, Auto Update ou PF2.
- Réutiliser les validateurs/repackers et transactions de source
  vérifiés, adapter les guards/cache/stamps à l'owner DPF. Préflight
  intégral, préparation détachée et validation de la nouvelle banque
  avant publication ; rollback complet sur échec. Aucun accès à un
  pointeur sauvé après notification. Une notification Bnk.Change après
  commit réussi conserve la règle actuelle : les enregistrements
  DPF précédents sont invalidés, les utilisateurs refont SET.
  Les caches et variantes périmés doivent être retraités par le chemin
  propriétaire existant, sans erase ni libération d'une banque étrangère.
  Publication 1, refus 0 ; D2=0, préserver ABI et fallback mono-PF.
- Données : pas de nouveau token, aucun agrandissement d'owner envisagé
  (8332 o), aucun travail par frame. Estimation **2–6 Kio de code**
  (ordre de grandeur, dépend du partage source), pile de quelques
  centaines d'octets (historique FRAME 256 + repack FRAME 96, hors
  appels/registre), RAM forte temporaire liée à la taille de banque.
  Au pic ancien + nouveau nœud AMOS, ancien + nouveau cache Chip si
  staging immédiat, 32 o de registre par nouveau cache ; dépend des
  payloads et du format, pas de mesure. Préférer staging paresseux seulement
  si compatible avec contrat existant et preuve de transaction/rollback.
- Groupe 280 : 54442 / 65534 o, réserve brute 11092 o ; 2 displacements
  de table à modifier (2238+4, 2246+4) et append source. Budget
  restant et portée PC16 à vérifier après assemblage, pas de garantie
  d'insertion si cela déborde. Aucune réutilisation Lib_Empty.
- Gate A : exact parent, changement limité aux deux routes/append,
  compilation statique modes Yes/No, CPU sur banques vides/pleines,
  format/génération/identité, overflow, refus PF2/READY/poison/slots,
  échec allocation/rollback, dernier ID, insert/relecture opaque/mask,
  relance cache et notification, close/end, régressions mono-PF et
  G5B3c2. Gate B/C : nouveau banc unique uniquement après accord de
  bascule ; 4 couples 4/16 couleurs, édition/relecture/rendu/Off,
  pixels de chaque page, refus, deltas Chip/Fast, visuel. Compiler
  sans Include Error Messages. D et timings séparés.

## 4. Proposition G5C — sprites matériels (18 noms, 19 signatures)

Ne pas assimiler un sprite matériel à un Bob : aucune écriture de bitmap
par Show mais DMA, couleurs et priorité interagissent avec le ViewPort.
Le [Get Sprite historique](../src/native/m19_s2/M19_S2D_GET_PUBLIC_MC68020.s)
lit le State single-PF 456(A5) et appelle SCREEN_PREPARE sur le ScreenBuffer
inactif, pas le descriptor DPF. [Édition AGSP](../src/native/m19_s2/M19_S2I_AGSP_EDIT_MC68020.s)
revalide sélection/context après allocation. [G4 builder Sprite](../tools/build_m19_g4_sprite_public_link.py)
reconstruit le registre et les chemins de publication/retire/hotspot/clip
et pont collision Bob. [Priorité alpha.28](../src/native/m19_s2/M19_G015_PLAYFIELD_MC68020.s)
observe State/Screen/ViewPort/ModeID et liste Copper mono-PF ; conserver
les autres bits BPLCON2 ne suffit pas à définir le partage des deux PF.
Ces sources correspondent aux blobs main respectivement
`bfee8801eb15481b48ff71d898bed83ee5f1d2b7`,
`b4822bac197cfa38fb5a279c172fe503b7a80996`,
`ae313da280ca625cf9b09cebec5135f4cf511265`,
`73849aa3ec9f3be60febb2372e40074438ffb860`.

Découpage conseillé (audits/contrats séparés avant code ; coûts d'ordre
de grandeur non assemblés, non cumulatifs garantis) :

| Lot | Routes / objectif | Dépendance et contrat à définir | Estimation code |
|---|---|---|---|
| G5C1 | Sprite Bank, Get AGA Sprite, Sprite Palette, Hotspot, Del/Ins Sprite, Sprite Bank Free (7) | AGSP DATA, owner/selection, capture PF choisi via grant Safe; RGB24 palette logique PF sélectionné, pen transparent explicite, largeur 16/32/64, hauteur 1..256 ; Free sans effacer DATA ni toucher canal étranger. Pas de DMA Sprite dans ce lot ; éditer seulement sans objet publié/pending. | 3–8 Kio |
| G5C2 | Sprite 4/5 args, Off, X/Y/I Sprite, Sprite Layer (6 noms, 7 signatures) | Preuve OS d'ownership, canaux et palette avant tout Show. Adapter registry/retire indépendant de PF, couche/rank réels, getters -32769 conformément au contrat, restaurer sur Close/End. Ne jamais emprunter canal 0, canal 1 seulement conditionnel, pas de Copper exclusif. | 4–12 Kio, DMA/registry selon données |
| G5C3 | Sprite Flip, Limit Sprite, Sprite Col, Sprite Bob Col (4) | Géométrie publiée, clip et hotspot, pixels AGSP/AGBO originaux et masque, Bob PF1 logique ; aucun DMA nouveau pour collision, pas de faux négatif sur état incertain. | 2–6 Kio |
| G5C4 | Sprite Playfield (1) | Priorité réelle Sprite vs PF1 **et** PF2 ; matrice pour deux PF et modes/ranks du contrat, lecture effective champs/listes. Interface 0..3 existante à conserver uniquement si sémantique univoque, sinon refus documenté et discussion API distincte. Étude coordonnée G6 priorité PF. | 1–4 Kio + audit matériel/OS |

La réserve brute groupe 280 (11092 o) ne suffit vraisemblablement pas
à l'ensemble Sprite : prévoir unités source séparées si nécessaire,
PC16/relocations/AP20 et deux Lib_Empty finaux à prouver, aucun token
nouveau sans accord. RAM : AGSP DATA et palette (32-bit RGB24 logique),
buffers DMA exclusivement Chip et cache/metadata selon taille/canaux
réels ; Get historique prévoit au maximum nouveau payload
ancien + 96 + W*H/2 et scratch fixe + (W*128) octets. Ne pas appliquer
ce budget de capture à Show ; budget DMA réel à établir à partir
des formats, attach, pitch et OS. Pas de mesure de cycle ni allocation
chiffrée G5C2 à ce stade.

Avant G5C2 : preuve séparée sur DPF live (modes PAL, HiRes/interlace
seulement si OS les expose), lecture des tags bases sprites/PF,
BPLCON2/BPLCON4 effectifs et listes Copper des deux champs, registre
ownership système, canal 0 et pointeur intact, canaux attachés,
rollback/retraite confirmée et ordre attente DMA/libération. Ne pas
écrire directement registres pour masquer une incompatibilité OS.
Tester success/refus, 4x4/4x16/16x4/16x16, couleurs et pen transparent,
PF2 figé avant/après publication, PF1 Swap et Scroll, mouvement,
off/close/end et mémoire, coexistence Bob, collisions, mono-PF
inchangé. Gates A/B/C distinctes et D physique particulièrement
importante pour DMA et timing. Pas de nouvelle promesse de multiplexage
ni réouverture S3a.3/S3c abandonnés.

## 5. Décision demandée

Priorité **G5B4** pour finir les 22 commandes Bob ; après validation
du contrat conservateur et Gate A, bascule séparée puis B/C et visuel.
G5C1 ensuite (audit natif détaillé AGSP), pas de Show avant preuve
d'ownership/couleurs/priorités. G6 et G7 restent séparés ; ne pas
déclarer G5 globalement clos. Cet audit ne crée aucun prototype,
modifie aucun source/builder, ni binaire, ASC, LAST_GOOD ou archive.
