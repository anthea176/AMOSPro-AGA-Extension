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

## Incident Gate B alpha.63 — 02/01/2027
Auteur confirme lib correcte et deux redémarrages : Guru $80000004 (capture WinUAE). Premier journal, identité chargée non prouvée : RESULT 0 ERR 124 STAGE 10, OWNER_ODD_STATE 0 OLD_ODD 131062. Ne pas confondre les deux essais.
Cause native confirmée par audit des deux assemblages : les stubs AP20 275/277/279 visent toujours les offsets $6994/$6998/$699C du groupe 280 alors que les trois BRA.W source sont décalés de +542 octets ($21E). Nouvelles cibles $6BB2/$6BB6/$6BBA. Les deux autres entrées directes 271/273 (0/4) restent exactes; façade groupe 203 recalée dans alpha63. L'ancienne Gate A omettait l'exécution des trois routes scroll sur le candidat. Alpha63 B FAIL, pas de G5C2b. R2 proposé alpha.64G5C2PR2 : seulement les trois stubs et le titre; groupes 203/280 intacts. Test CPU complet des trois routes, IRQ et restauration odd sur les quatre couples en Runtime/direct. B/C/D à retester. Aucun changement de Lib active avant CI.
[Journal Runtime du premier essai](evidence/M21_G5C2P_OWNER_RUNTIME_FAIL_2027-01-02.TXT), 508 o, SHA256 4479e1e4a5961b52013aec98abcf9812072eed40ac779214bd83a8e4ae2476d1. Les captures suivantes attestent le Guru, mais pas le PC fautif. Prévisualisation statique locale R2 (non installée) : 281780 o, SHA256 26d13e7acb567bb6dbb4319f47d569df08aaa190ec2c9e05beeb8f3857b292fb ; Gate A VASM/CPU CI à établir.

## Livraison TEST alpha.64G5C2PR2 — accord auteur 02/01/2027
[Gate A source 14/14 workflows PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53284279846), commit 5130b915c3cbbaf631625ed66c824744ecc6e028 : alpha63 reproduite exactement, deux builds alpha64 identiques ; 54 owner + 8 scrolling Runtime/direct + 8 capture + 4 metadata PASS. Taille 281780 o, SHA256 26d13e7acb567bb6dbb4319f47d569df08aaa190ec2c9e05beeb8f3857b292fb, blob 223fea3c72954b868b59ff43a42b08d0f4217230. Delta vs lib rejetée : titre et AP20 275/277/279 uniquement. Les groupes 203/280 et tous les autres identiques. 126 noms/127 signatures/283 AP20 ; pas de DMA G5C2b. Banc proto V2 : seul titre/identifiant actualisé, SHA256 20c4a6e1ac602e2fd300c92257b93d38f27c934ddc2dc1677e6203c428333d44, préflight strict PASS ; le banc actif, LAST_GOOD et archives restent inchangés. B/C/D ouverts pour R2. Runtime d'abord, Compiler sans Include Error Messages après PASS Runtime ; visuel pointeur et scrolling à vérifier. Alpha63 rejetée en B, aucune validation transférée.

## Qualification intégrée R2 — B/C PASS, 02/01/2027
Auteur « tou est bon ». [Runtime](evidence/M21_G5C2PR2_OWNER_RUNTIME_2027-01-02.TXT) SHA256 d48b101b489a4cc25bf0b83f7e3d7486e87203cad5384fa68671933d20de3104 ; [Compiler](evidence/M21_G5C2PR2_OWNER_COMPILED_2027-01-02.TXT) SHA256 dbd0c56b929ae2a70511c20ab544e605c74aae28590563fcd0cd91f59dc05523. Chaque log 50792 o CRLF, SOURCE_TAG M21_G5C2P_OWNER_V2, EXPECTED_LIB alpha.64G5C2PR2 (pas de SHA mesuré en RAM), PRG_STATE 1/-1. RESULT 1 ERR 0 STAGE 60 CASES/CLOSED/SCROLLS 4, SAMPLES 32, REFUSED/LISTBAD/UNSTABLE 0, VERDICT OWNER_ODD_BASE_STABLE ; 32/32 owner=2 oldOdd=16, pair 16/32, BPLCON4 $0012, 4 scroll position 39 / stop 1 / after -1 par mode. Chip delta 0, Fast -50960 mesuré avant fermeture log RAM: ; pas de preuve de fuite. Auteur confirme bon fonctionnement, plus de Guru. D et strict0 non testés. CI post-bascule 29/33 PASS ; échecs README longueur (2 workflows), vérification historique G5C1b comparant l'image à l'active, baseline OS probe antérieure à sa création. Correction uniquement CI/doc, aucun delta lib, ASC actif, LAST_GOOD ni archive. G5C2p A/B/C PASS ; G5C2b DMA reste à auditer et à contractualiser.
