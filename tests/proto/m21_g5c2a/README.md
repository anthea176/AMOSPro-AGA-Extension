# G5C2a — observation WinUAE indépendante de la Lib
Cible exacte : alpha.62G5C1B, MC68020+ AGA, 281236 octets,
SHA256 a4b4595653733379c96df222d1d4d170488f75031e7cbedfb6d7b0c8cd54c39c.
**Ne pas installer une autre bibliothèque.** Banc temporaire séparé du
banc G5C1B actif ; aucune intégration du helper privé 203+42086.

## Exécution
1. Garder la Lib alpha.62 et WinUAE AGA/68020+ déjà utilisés. Programme AMOS
   vierge, banques 26 et 27 libres, aucun autre programme agissant sur
   View/Copper ; ne pas changer d'écran/souris pendant les mesures.
2. Project -> Merge ASCII : `M21_G5C2A_OS.asc`.
3. Exécuter en Runtime (Prg State 1), puis compiler le même ASC **sans
   Include Error Messages**, exécuter (Prg State -1).
4. Retourner les deux journaux complets :
   - RAM:M21_G5C2A_OS_RUNTIME.TXT
   - RAM:M21_G5C2A_OS_COMPILED.TXT
   Indiquer tout Guru, blocage ou défaut visuel et la configuration WinUAE.

Le banc ouvre 320x256/$440, quatre couples PF1/PF2 2/2,4/2,2/4,4/4.
Il fait deux prélèvements avant premier Swap, après Swap et après scroll
arrêté (40 VBL). Le scroll utilise un AGBO temporaire opaque créé avec
Get Aga Bob, patron validé M21_G5A2_BOB_BANK_FREE.asc et M21_G4A_TEXT.asc.
Les opérations de dessin/PF1/PF2 et Swap sont les commandes publiques
normales sur cet écran de test ; la **sonde** ne fait aucun SET, aucune
écriture directe sur l'OS/Copper ou les registres, aucun appel sprite DMA.
Le seul Loke écrit les GET et sentinelles dans la banque privée 27.
Close avant Erase des banques possédées ; ne touche aucune autre banque.

## Lecture des résultats
Chaque SAMPLE comporte owner, State, génération, DB/front/PF2FRONT,
index de page, scroll et source, pointeur de cellule AGSI (pas de
déréférencement du registre), Screen/VP/CM/Gfx, ModeID, 7 TagItems GET
retournés, largeur/fetch, réservations, slots 0..7 (pointeurs seulement),
View et chaîne bornée à 16, CprList LOF/SHF, count et adresses actives.
Les MOVE BPLCON2=260, BPLCON4=268, FMODE=508 sont imprimés avec leur
index et valeur brute décimale. Aucun SET, aucune déduction d'ownership.
Limite : 8192 instructions/listes ; au plus 256 MOVE pertinents mémorisés ;
Chip vérifié aux extrémités, terminateur FFFFFFFE, refus SKIP/jumps.
SHF résiduel non suivi lorsque progressif et SHFCprList nul.
Les valeurs nulles/non attendues ne sont pas remplacées par une hypothèse.
TypeOfMem ne garantit pas une allocation complète, et les vérifications
avant/après ne sont pas un verrou de durée de vie. Utiliser uniquement
l'écran de test privé au repos, jamais comme guard de publication.
Le scan n'est pas une trace du Copper matériel exécuté.

Attendu pour observation complète : RESULT 1, ERR 0, STAGE 60, CASES 4,
CLOSED 4, SAMPLES 24, SCROLLS 4, LISTBAD 0, UNSTABLE 0.
INCOMPLETE est un résultat diagnostique utile : joindre le journal même
si le scroll est refusé, une liste absente ou GET inattendu. Aucun PASS
de DMA ou de G5C2b n'est déduit des compteurs.
Le helper CPU G5C2a refuse owner+192 non nul ; le scroll actif exige au
contraire PF2FRONT non nul (HWARF_DPF_SCROLL_OWNER_MC68020.s).
La sonde relève donc cette valeur réelle avant/après les opérations,
sans réutiliser cette garde et sans modifier le helper. Le prochain
contrat devra expliciter l'état PF2 compatible avant toute publication.
Préflight strict PASS seulement ; Runtime/Compiler/physique NON TESTÉS.
