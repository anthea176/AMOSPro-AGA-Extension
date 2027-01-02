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
