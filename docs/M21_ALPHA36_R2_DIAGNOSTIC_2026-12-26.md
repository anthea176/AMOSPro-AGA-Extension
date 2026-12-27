# M21 alpha.36 R2 — diagnostic Double Buffer

Autorisation auteur : « ok go pour l'alpha.36 R2 sur main uniquement, sans remplacer la lib active ».
[Journal B original](evidence/M21_ALPHA36_RUNTIME_FAIL_2026-12-26.TXT), SHA256
`9987a3cf0203b20d99b0ce0fb792fc5c44f44b5a4b2cb09e9f36a1c95c78ea42` :
PRG_STATE 1, CASE 1 320×200 PF1 2 PF2 2, RESULT 0 ERR 20 STAGE 20,
OPENED 1 CLOSE RETURNED 0 SWAPS 0. Le compteur Close ne prouve pas une
rétention : le chemin d'échec de V1 ne l'incrémentait pas. B FAIL ; C/D non
exécutées. Cause native non déterminée par V1.

## Méthode et identité

Le [source DB](../src/native/m21/M21_ALPHA36_DB_MC68020.s) développe chaque
garde en branche d'origine en build normal ; sous `M21_DB_DIAG` la branche
prise en échec écrit le numéro dans les champs réservés +564/+568 du contexte,
puis rejoint exactement le même chemin de refus, rollback ou rétention.
Les protections, allocations, droits, ordre de publication, signature et
chemin mono-PF ne changent pas. Le [bridge](../src/native/m21/M21_ALPHA36_PUBLIC_MC68020.s)
retourne le diagnostic négatif **uniquement dans la Lib R2 de test** pour
`Aga Double Buffer` DPF. Aucun changement de l'API normale 1/0, aucun nouveau
token ni remplacement du binaire actif. R2 est un diagnostic, pas un correctif
ni une qualification WinUAE ; les branchements modifiés peuvent changer le timing.

- Base alpha.35 216308 o SHA256 `b509a8e53f55f59dd9b7260f961d7efc4fc4faeecf36f80fcf9f07925b1f0208`.
- alpha.36 normale 229508 o SHA256 `13891ac32b4fdefa01bf7b3ec21ccf73956200448a0511579a411d6970585774` reconstruite exactement.
- alpha.36 R2 diagnostic 230628 o SHA256 `56d9d0f97cf5de59b5828c1b103e84c175acbe4a8f18d1826563c7ae9d1cc204`.
- LAST_GOOD alpha.28, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`, intacte.
- [Builder](../tools/build_m21_alpha36_public_in_memory.py), option `--diagnostic` : double liaison en mémoire, SHA épinglé, AP20/2 Lib_Empty vérifiés.
- [Gate A ciblée](../tools/test_m21_alpha36_r2_cpu.py) : 52 scénarios en CPU MC68020, 32 cycles (16 couples × 2 placements BSR/JSR modélisés, 320×200), 20 refus injectés, dont rétention alias et rollback allocation ; codes publics et ABI vérifiés. Tokens et toutes unités hors groupe public identiques à alpha.36 normale. OS simulé, pas WinUAE. Préflight ASC PASS.

## Décodage DB_RC (R2 uniquement)

1 = succès ; 0 = retour non instrumenté (par exemple mauvais fichier Lib ou
chemin mono-PF) ; -1/-2 = contexte absent/état non attaché dans le bridge.
Pour les autres valeurs négatives, prendre la valeur absolue. Si >=1000000,
retirer 1000000 : rétention native -211, ne pas forcer une libération/reset de
l'ownership. Diviser par 1000 : quotient = garde extérieure, reste = détail
(0 si absent). Exemple `-112244` = initial Copper, ViewPort non premier.

| Garde(s) | Signification |
|---|---|
| 101/102/103/104/105/106 | DB déjà ouvert / PF2 retenu / état non attaché / owner non prêt / droit PF1 / droit PF2 |
| 107/108 | NegSize Intuition/Exec insuffisante |
| 109/110 | bitmap PF1/PF2 initial différent du descripteur |
| 111/112 | contrôle live (chaîne/palette) / témoin Copper initial |
| 113/114/115 | port Safe absent / port Disp absent / ports identiques |
| 116/117/118 | AllocScreenBuffer a échoué / bitmap NULL / DBufInfo NULL |
| 119/120 | ReplyPort Safe/Disp déjà non nul |
| 121/122/123/124 | bitmap emprunté différent / SB identiques / PF1 alt=original / PF1 alt=PF2 |
| 125/126/127 | descripteur PF1 alt / stride / rows discordants |
| 128/129 | PF1 alt alias PF1 original / PF2 original |
| 130/131/132/133 | AllocBitMap PF2 alt / alias PF1 original / PF2 original / PF1 alt |
| 134/135/136 | descripteur PF2 alt / stride / rows discordants |
| 137/138/139 | PF2 alt alias PF1 original / PF1 alt / PF2 original |
| 140/141/142 | live final / témoin Copper final / ports non vides |
| 151/152 | rollback devenu incertain : live / ports non vides (remplace le code initial) |

Détails :

| Code | Signification |
|---|---|
| 201/202/203 | pointeur bitmap bas / impair / attributs flags |
| 204/205/206/207/208/219 | profondeur OS / profondeur BitMap / largeur / hauteur / Rows / métadonnées P2a |
| 221/222/223/224/225/226/227/228 | état / RasInfo / DPF bits / link PF2 / Next PF2 / offsets PF2 / bitmap PF2 / bitmap PF1 |
| 230 | palette : contrôle readback invalide |
| 241/242/243/244/245/246 | chaîne invalide dans témoin / ActiView bas / impair / premier ViewPort / LACE View/GfxBase discordant / LACE changé |
| 261/262/263/264/265/266/267 | cprlist pointeur bas / impair / Next / identité liste raw / raw bas / impair / MaxCount nul |
| 268/269/270/271 | depth PF1 / PF2 hors plage / terminateur prématuré / MaxCount épuisé |
| 281/282/283/284/285 | offset de fetch trop négatif / trop positif / impair / offset changé / modulos changés |

## Banc unique

[M21_ALPHA36_R2_DIAG.asc](../tests/proto/m21_alpha36/M21_ALPHA36_R2_DIAG.asc),
SHA256 `3bf5065ffa88934588f73fdb84669218a185efd71bc657ca0446646605886ca6`.
Dans un snapshot jetable d'AMOS, installer la R2 de test (pas la Lib de main),
Project > Merge ASCII. A1200 PAL MC68020 cycle-exact noJIT, Runtime d'abord.
Même campagne que V1 ; nouveau DB_RC par case, journal RAM:M21A36R2_RUNTIME.TXT.
Lors d'un refus DB le journal est fermé **avant** la tentative de Close ;
inutile de poursuivre en Compiler. Si rétention, récupérer le log et réinitialiser
le snapshot. Si les DB passent, la campagne entière peut se terminer avec
RESULT 1 ERR 0 OPENED 19 CLOSE RETURNED 19 SWAPS 704, à considérer uniquement
comme preuve de cette R2. Pas de remplacement de Lib active avant validation.

## Retour Runtime avec Amos To Back

[Journal original](evidence/M21_ALPHA36_R2_RUNTIME_BACK_FAIL_2026-12-26.TXT).
Case 1 2+2 PASS : 12 swaps, delta Chip/Fast 0/0. Case 2 2+4
DB_RC -112270 : terminateur Copper avant les pointeurs attendus, RESULT 0
ERR20. R2 non qualifiée. Suite autorisée : [R3](M21_ALPHA36_R3_2026-12-27.md).
