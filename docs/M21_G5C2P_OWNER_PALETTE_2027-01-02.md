# M21 G5C2p — intégration owner de la banque sprite impaire
02/01/2027. Autorisation auteur : continuer et livrer sur main,
sans toucher LAST_GOOD. Cible MC68020+ AGA, alpha.62G5C1B
SHA256 a4b4595653733379c96df222d1d4d170488f75031e7cbedfb6d7b0c8cd54c39c.
Source autoritative builder G5C1b f4a655d38d84bb65ac8fbde30b2330ae33977d68,
règles f0f1d8c4f3244d8a0245c8e506cf865d0e17d1b7, les deux skills.

## Gate B/C sonde isolée (alpha62)
Auteur : RAS Runtime et Compiler, aucun problème de pointeur.
[Runtime](evidence/M21_G5C2P_OS_RUNTIME_2027-01-02.TXT) 37699 o SHA256
4bdd46288938592d16fbcfd5fc88005fae61783397c3d97df6fac54244ef2b90.
[Compiler](evidence/M21_G5C2P_OS_COMPILED_2027-01-02.TXT) 37699 o SHA256
27f0bbbe0a3ce25e5385e9e701d08d992420d060699262de93d04222d3475f38.
Prg State 1/-1 ; RESULT 1 ERR 0 STAGE 40 ; CASES/CLOSED/RESTORED 4,
SAMPLES 24 ; CHANGED/LISTBAD/UNSTABLE 0 ; CANDIDATE 18 ($12).
16 observations 16/16, 8 observations 16/32 par mode ; low BPLCON4
$11/$12/$11, RAW_RGB48 inchangé, pas de DB ni DMA Sprite.
Chip delta 0, Fast -37440 avant fermeture du log ; pas une preuve de fuite.
D non testée ; SHA de la lib effectivement installée non relevé.

## Delta alpha.63G5C2P proposé
G5C2p est la seule étape de ce binaire. Les routes DMA G5C2b restent
refusées, aucun nouveau token. Sur DPF 320x256/$440, quatre couples
logiques 2/4, owner demande 16/32 seulement si GET confirme 16/16.
Avant ATTACH, obligation de restauration mémorisée (8 o owner ajoutés).
GET post-ATTACH ; rollback si divergence. Si SET ignoré/échoue,
restauration prouvée avant repli sur comportement historique.
Close/End : DB d'abord, puis restauration odd avant restauration PF
et DETACH. Si restauration non prouvée, garder owner et libs, retry.
Pas de modification de la banque paire ni RGB. Aucun appel supplémentaire
sur Swap, G2, palette ou scroll (vérification odd future au Show).
Aucun changement des commandes de sprites mono-PF.
Les logs isolés ne qualifient pas l'intégration avant ATTACH ou DB/Swap ;
un nouveau test B/C sera nécessaire pour cette candidate.
Gate A source, reproductions et tests CPU à établir avant bascule.

## Banc de validation de la candidate
[M21_G5C2P_OWNER.asc](../tests/proto/m21_g5c2p/M21_G5C2P_OWNER.asc)
est une dérivation du banc G5C2a déjà exécuté, préflight strict PASS.
Il n'effectue aucun SET de base : observation du propriétaire natif
avant DB, DB initial, après Swap et après scroll arrêté, huit
observations par couple. Requiert owner flag 2 / old odd 16,
GET 16/32, BPLCON4 low $12 partout, quatre closes avec anchor nul ;
RESULT 1 ERR 0 STAGE 60 CASES/CLOSED/SCROLLS 4 SAMPLES 32,
LISTBAD/UNSTABLE 0, VERDICT OWNER_ODD_BASE_STABLE.
Runtime 1, Compiler -1 sans Include Error Messages, pointeur/RAS.
B/C/D de la candidate non testés.

G5C2a3 privé : autoriser la seule paire inégale authentifiée
16/32 et témoin Copper $12, rejeter l'inversion $21. La matrice
simple du helper prévoit recouvrement 0x54 pour PF2 4 plans, 0
pour PF2 2 plans ; odd 3/5/7 disjoints dans les 4 cas. Attachés
restent non qualifiés. Source/CPU à confirmer ; aucun appel public.

## Livraison TEST — Gate A PASS
Source corrigée : `03092947da849b2f07b42e1e43722a2c1ee75062`. [CI source](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53232216217) : deux builds identiques, 281776 octets, SHA256 `77a36d35e95db18b2248aa8d1c0f638a28d4e370181734dcbb7974c50192ce28`, blob Git `d51b098f66d3446776498d16b18b0d0ac7064b22`. 54 cas CPU owner, 8 G5C1b, 4 G5C1a PASS ; [helper privé](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53232153191) 264 PASS, [préflight](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53232153190) PASS. Correction du déplacement de branche après premier échec assembleur. 126 noms/127 signatures/283 entrées AP20, groupes 203/280 seuls modifiés. Bascule autorisée **alpha.63G5C2P TEST**, `dist/AMOSPro_AGA.Lib`, sans toucher LAST_GOOD (blob `99d6dd029f828e66bc14088e746a89d5f2405015`), archives ni banc actif. B/C/D de cette lib restent ouverts ; aucun DMA G5C2b livré. Les B/C isolées alpha62 ne sont pas une validation intégrée alpha63.
