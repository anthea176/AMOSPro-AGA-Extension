# M21 G5B3c2 — Aga Bob Auto Update en Dual Playfield

**Audit du 01/01/2027, contrat approuvé ensuite par l’auteur.** Voir [candidate source](M21_G5B3C2_BOB_AUTO_UPDATE_2027-01-01.md) ; aucune activation autorisée.

## Base et périmètre

main 5c283c2033f29c14bd5f5fd9446cb1ad8176a2ce ; alpha.58G5B3C1, 271948 octets, SHA256 `ba19b344ad0b7af4e2207c14d8380c6cb735cd13e978c2674d461f7f2495c319`, blob 40951ec0c718401734cfd3ff47c7635dc49a0033. 126 noms / 127 signatures / 283 AP20 ; groupe 280 de 54052 octets, MAX_UNIT_BYTES 65534, réserve brute 11482 (PC16 à vérifier séparément). [Builder exact](../tools/build_m21_g5b3c1_in_memory.py). G5B3c1 A/B/C et visuel clôturés ; D non testée. Règles sources main blob f0f1d8c4f3244d8a0245c8e506cf865d0e17d1b7, prompt de reprise et skills AMOS/Amiga natif appliqués. MC68020 minimum. Mono-PF M19 [contrat P2d](M19_P2D_BOB_AUTO_UPDATE_MODEL.md) conservé, pas de transplantation de son état READY sans adaptation.

## Matrice exacte des routes DPF

Offsets décimaux relatifs au groupe AP20 280 ; base dispatch 1398. LONG de destination = entrée +4. Le gate historique hors DPF reste inchangé.

| Commande | Stub AP20 | Clé hex | Entrée | Cible actuelle | Delta proposé |
|---|---:|---|---:|---:|---|
| Aga Bob Auto Update(Mode) | 242 | 00FABD1A | 2278 | 1276 (refus numérique 0) | setter PF1 |
| Aga Swap | 228 | 00FABD94 | 1406 | 46466 (m21_g5b2_swap) | wrapper prépublication |
| Aga Bob Draw | 230 | 00FA7872 | 2198 | 46572 | wrapper suivi READY frais |
| Aga Bob Clear | 243 | 00FAEE7A | 2294 | 46580 | wrapper invalidation fraîcheur |
| Aga Bob Update | 244 | 00FAEE16 | 2286 | 46588 | wrapper suivi READY frais |
| Aga Bob Off | 223 | 00FA5B64 | 2190 | 45360 | aucun changement |
| Aga Dual Playfield Close (route Close) | 229 | 00FA7908 | 1462 | 790 | aucun changement |
| Aga Double Buffer | 18 | 00920A5E | 1454 | 616 | aucun changement |
| Aga Bob Col | — | 00FAA4C6 | 2254 | 53370 | aucun changement |

Setter signature 00 (fonction entière, un argument D3, aucun LONG à dépiler sur A3) ; stub 242 `fe3100fabd1a4e75`. Swap signature 0, stub 228 `fe3100fabd944e75`. D2=0, D3=1 succès/0 refus, A3 inchangé pour ces appels ; préserver autres registres comme routes existantes. Aucun token ni commande nouvelle ; pas de changement signature, AP20, modes Compiler, Lib_Empty finaux.

## Cause et architecture

[Render G5B2](../src/native/m21/M21_G5B2_RENDER_MC68020.s) : deux snapshots de 72 octets owner+2908/+2980 (bitmap non nul = READY), poison +3052, 64 slots +860 stride 32. [DB](../src/native/m21/M21_ALPHA36_DB_MC68020.s) : STAGEIDX +620, publication PF1 par copie vers l'original, puis XOR 1 après DMA terminée et vérification live/witness. Le snapshot de l'ancienne page demeure READY, ce qui ne signifie PAS qu'il est prêt pour son nouveau tour. Un simple test READY comme M19 ferait réapparaître un Bob ancien à chaque retour sur l'autre page.

Le Swap actuel vérifie state=1, target=1, owner=3, scelle les grants ; il peut publier le PF2 initial avant ou après PF1. SELECT (+104) est distinct de TARGET (+96) : sélectionner PF2 n'interdit pas par lui-même le Swap historique. [Public](../src/native/m21/M21_ALPHA36_PUBLIC_MC68020.s) conserve la gestion des refus, y compris arrêt du scroll sur échec de DB Swap. Ne pas remplacer cette routine ni appeler OS/DMA directement.

## Contrat à valider

- `Aga Bob Auto Update(0/1)` : mode 0 par défaut, 1 active la préparation avant un appel explicite à Swap. Aucun timer, IRQ, callback, dessin implicite au SET, ni Swap autonome. Accepter uniquement 0 ou 1 (LONG entier, rejeter négatifs/autres), owner DPF live, DB PF1 Safe, sélection PF1, parity valide, non poison (g5b3a_context), snapshot courant CLEAN ; même mode sur READY refusé. Retour 1 ou 0. Remise à zéro après fermeture effective Close/End par cycle de vie owner existant.
- Mode 0 : Swap/Draw/Clear/Update historiques gardent leurs résultats et comportements, y compris PF2 sélectionné ; pas de préparation automatique. Aucune modification du garde des 19 routes de dessin, des coordonnées, collisions, priorité, limites, plans, Flip, Bank Free/Off ou notifications.
- Mode 1 : exiger PF1 sélectionné et Safe, contexte non poison avant toute préparation, sans modifier SELECT automatiquement. Si PF2 sélectionné, Swap refuse sans peinture ni publication ; sélectionner PF1 avant Swap (le mécanisme historique continue à traiter un éventuel PF2 initial dirty au sein de ce Swap, sans le rendre dynamique). Mode 0 reste libre de choisir PF2 comme auparavant.
- Séparer la présence du snapshot de sa fraîcheur sur le tour courant. Proposer owner+8324 LONG mode et +8328 LONG masque de fraîcheur par page logique (bits 0/1 seulement). Owner initial MEMF_CLEAR ; aucun nouveau pointeur ni allocation spécifique. Après Draw/Update manuel réussi, marquer la page courante fraîche si snapshot non nul ; sinon effacer son bit (CLEAN). Après Clear réussi effacer son bit. Sur échec de Draw/Clear/Update dans un contexte PF1 valide, invalider seulement sa fraîcheur pour que le prochain Auto Swap ne réutilise pas une préparation potentiellement périmée ; les états et poison existants ne sont pas altérés. Ne pas toucher un owner invalide. Ces wrappers n'altèrent jamais les retours des opérations manuelles.
- Auto Swap sur READY frais : réutiliser la préparation explicite, même si les métadonnées ont changé depuis : le contrat est celui de l'image déjà préparée. Sur READY ancien : appeler le vrai Update (restaurer puis repeindre). Sur CLEAN avec au moins un slot actif (word banque non nul), appeler Update ; sur CLEAN sans actif, publier directement sans allouer ni appeler Update. Sur READY ancien avec tous Bobs Off, Update restaure le fond : le slot image mémorisé permet le chemin empty. Si aucun enregistrement historique n'est détecté malgré snapshot (état incohérent), conserver le refus natif, ne pas forcer une publication.
- Update automatique 0 : ne jamais appeler Swap ; remonter 0, ne pas publier la page, conserver les garanties existantes (préflight ou poison selon le point d'échec). Sur Update réussi, marquer READY frais si snapshot non nul, puis appeler le Swap historique exactement une fois. Capturer l'ancien STAGEIDX avant l'appel ; invalider le bit consommé si la parité a basculé, y compris si le retour final est 0 après PF1 publié mais PF2 échoué. Si la parité n'a pas changé et que le refus laisse la page Safe, conserver le bit frais pour permettre un retry sans second Update. Refus incertain/hold : aucune hypothèse de front inchangé ni tentative de récupération ; aucun contournement du poison/DB. La prochaine entrée doit revalider owner/grants.
- Pour modifier le décor : Clear sur READY logique, dessiner fond, puis Swap (qui prépare automatiquement les Bobs). Les snapshots des deux pages restent séparés ; Close/End réutilisent les chemins de libération existants.

## Delta minimal et coûts

Candidat proposé alpha.59G5B3C2, **non construit**. Append source MC68020 après G5B3c1, drapeau conditionnel dans le constructeur DPF et builder exact descendant de alpha.58 ; 5 LONG de destination aux offsets 1410,2202,2298,2290,2282. Seuls autres octets autorisés dans le préfixe 54052 : les deux immédiats d'allocation/libération owner (instructions offset 248 et 982, `203c00002084` -> `203c0000208c` ; modifier les LONG à +2). Owner 8324 -> 8332 octets. Vérifier indépendamment la symétrie des tailles, aucune collision/alias propriétaire, byte-exact du reste du préfixe, autres groupes, relocation et deux Lib_Empty. Les destinations nouvelles doivent rester dans l'append et PC16 réellement vérifié. Pas de nouveau binaire versionné.

Estimation (non mesurée) : +8 octets CPU par owner, 0 Chip fixe ; code ~0,5–1,0 Kio à confirmer par build ; scratch G5B2 existant 4096 octets et frame 412, supplément pile wrappers estimé <64 octets à vérifier par watermark. Pas de nouveau buffer, pas de nouveau DMA ; Update existant peut allouer Chip (snapshot/variantes) et CPU scratch selon activité, mêmes coûts que manuel. CLEAN sans actif : scan <=64 words, pas d'allocation. READY frais : garde/test puis Swap existant. READY ancien : coût d'une restauration et composition normale, pas de double composition inutile. L'effort : un lot ciblé code/build/oracle, puis ASC prototype et qualification B/C ; aucun gain FPS ni garantie 50 Hz affirmé sans mesure.

## Gates proposées

A : double reconstruction bit-identique, politique MC68020, budget PC16/MAX_UNIT_BYTES, compare préfixe exact sauf 7 LONG, stubs, tokens et sélection Compiler Yes/No statiques, toutes régressions. CPU Runtime et direct/relocations, 4 layouts/profondeurs logiques dont mixed-depth et padded. Vérifier les 2 pages/grants, traces des appels Update/Swap, allocations/libérations/WaitBlit et pixels front/snapshots/guards :
1. mode par défaut/manuelle intacte, invalides -1/2/large, sans DB, owner invalide, PF2, poison, READY pour setter ; mode0 réel et fermeture/réouverture reset.
2. CLEAN sans registre et tous Off, premier actif (allocation lazy), puis au moins 4 publications en mouvement avec positions différentes, ancien READY des deux pages effectivement rafraîchi ; Off sur les deux tours restitue les fonds. Plans, Flip, clipping, ordre/priorité et overlap, collision inchangés.
3. Draw/Update explicite puis Swap sans nouvelle composition malgré métadonnées modifiées ; Clear/décor/Swap ; échecs manuels et auto, injections cache/variante/alloc/restore/painter, refus avant publication, poison. Pas de double Update après refus de publication Safe ; simuler parité changée avant échec PF2, hold et grant perdu.
4. PF2 avant première publication (dirty), deuxième PF1, PF2 figé, refus sélection PF2 mode1 sans écriture ; mode0 PF2 compatible ; scroll et PF2 position DPF existante conservés. End/Close et mémoire neutre.
5. Tests hors DPF mono-PF M19 Auto Update, carte des 5 routes, ABI tous refus, G5B3c1/B3b2/B3b1/etc en régression.

B/C futur ASC distinct sous tests/proto, pas de remplacement banc actif : 4 cas, animation visible sur au moins 4 tours/page, deux fonds contrastés, confirmation pixel auto/manuelle, CLEAR/décor, plans/flip, collision, PF2 statique, Off et Close, compteurs de réussite/refus, swaps, mémoire et état du programme. Logs RAM en Runtime Prg State=1, Compiler -1 **sans Include Error Messages** ; test physique D et cycle-exact/timing séparés, non revendiqués. Aucune activation avant CI verte et accord auteur distinct.

**Décision demandée :** valider ce contrat G5B3c2, notamment PF1 sélectionné obligatoire en mode1 et réutilisation explicite READY frais, avant de démarrer la candidate source. LAST_GOOD, alpha.58, tests/current, Mixed Depth et archives protégés.
