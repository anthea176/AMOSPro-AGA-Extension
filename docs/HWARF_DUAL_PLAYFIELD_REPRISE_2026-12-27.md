# HWARF — reprise de la démo en Dual Playfield 16/16

Décision auteur du 27/12/2026 : R3 validée, active sur main ; LAST_GOOD
alpha.28 protégé. Reprendre la démo, préserver la version mono-PF V6
et les ressources privées. Profil A1200 PAL 68020 cycle-exact noJIT,
mesures en vrai Compiler. Cible 50 fps texte et 25 fps cube au minimum
(comparaison Sylvain), ambition 50 fps global. Aucun résultat supposé.

## HWARF-DPF1 — candidate alpha.37DPF1 préparée

Développement autorisé sur main uniquement. Lib active alpha.36R3 et
LAST_GOOD alpha.28 inchangées ; aucun nouveau binaire dans Git.
Candidate privée **236000 octets**, SHA256
`526cac0293767453189efba8c869bc6583e298217df53d720352bddc2e743019`
(+4992 octets), mêmes 123 noms / 124 signatures / 277 unités AP20 et
deux unités finales réservées. Source MC68020, VASM projet, reconstruction
double avec identité exacte ; toutes les unités autres que le noyau
public M21 sont identiques à R3.

- [Builder](../tools/build_hwarf_dpf1_in_memory.py) et
  [adaptateur](../src/native/m21/HWARF_DPF_IMAGE_MC68020.s).
- [Emitter](../tools/hwarf_dpf_image_emit.py) : source R82 authentifiée,
  painter mixte alpha.34, validation RLE intégrale avant écriture,
  mêmes bornes, masque indépendant et clipping ; source <= profondeur
  logique locale, zéros dans les plans physiques supplémentaires écrits.
  AGAPIC v2 accepte ModeID standard demandé ou DPF exact vérifié.
  Aucune allocation temporaire Chip, aucun accès DMA nouveau ; owner R3
  et Safe obligatoires. PF2 non modifiable après sa première publication.
  Les deux commandes gardent leurs signatures et le chemin mono-PF intact.
- [Banc CPU](../tools/test_hwarf_dpf1_cpu.py) : 1536 comparaisons image
  DPF sur les 16 couples de profondeurs 1..4, 81x69/320x200/641x400,
  v1/v2, modes opaque/masque, clipping et refus ; deux layouts AP20.
  32 appels mono-PF (1..8), oracle Musashi. Refus avant DB et après
  publication PF2, malformation RLE tardive, banque manquante, source
  trop profonde, mode v2 incompatible, crop invalide, Swap/Close testés.
  Test privé supplémentaire des banques HWARF exactes : logo et 6 offsets
  de l'atlas (0,1,15,16,319,1685), deux layouts, pixel oracle PASS.
  Les assets privés ne sont pas publiés. OS/DMA simulés, B/C/D non exécutées.
- [Banc ASC](../tests/proto/hwarf_dpf1/HWARF_DPF1_TEST.asc), SHA256
  `043d22952b1f0614feca97f89b954b9d7ecbf3d37f3932f456637c0370b5da8c` :
  palette diagnostique, logo fixe, scroll 200 frames puis quad+scroll
  200 frames. Placer les deux ABK privées existantes à côté du programme,
  banques 20/26 libres, dossier HDD courant (pas RAM:). Merge ASCII,
  Runtime puis vrai Compiler, Include Error Messages No. Journal écrit
  après Close, pas de clic souris. Attendu ERR 0, STAGE 60, CLOSE_RETURNED 1,
  SCROLL 200, QUAD_SCROLL 200, RESULT 1 + visuel sans corruption.
  PAL : FPS = 200*50/TICKS par phase, valeur de TICKS brute à transmettre.
  Le perf réel reste inconnu : le décodage de l'atlas entier à chaque frame
  peut être coûteux ; évaluer avant de décider d'un cache spécifique.
- CI dédiée read-only : [HWARF DPF1 Gate A](../.github/workflows/hwarf-dpf1-gate-a.yml).
  Préflight local ASC PASS ; CI distante à relever. La campagne historique
  M21 du run 52084615292 échouait seulement sur la comparaison P2a d’alpha.35
  avec le slot actif devenu R3 : comparaison avec référence alpha.35 figée
  rétablie, 1378 appels P2a repassés localement. Aucun test supprimé. La candidate n'est
  ni une release ni une nouvelle Lib active ; accord auteur nécessaire.

## Point de départ

Source de travail [HWARF_INTRO_A30_V6_CLEAN.asc](../tests/proto/hwarf_cracktro/HWARF_INTRO_A30_V6_CLEAN.asc),
ressources privées déjà produites (logo 224x71, 4 plans, atlas scroll
2005x8, 4 plans, palette 16 couleurs composite). Ne pas publier ni
modifier les assets originaux ou la musique. Pas de diagnostic ou
cache superflu dans la boucle d'animation.

## Séparation des couches

- PF2 avant : logo fixe, pen 0 transparent. Initialiser une seule fois
  avant le premier Aga Swap ; ne jamais réécrire PF2 après publication
  sur R3. Aucun Bob logo à chaque frame.
- PF1 arrière : cube et ligne de scroll, 16 couleurs, double buffer R5.
  Le cube peut monter derrière le logo. Effacer uniquement la zone
  dynamique et redessiner via Aga Blit Quad, gérer texte en bas.
  Le scroll exige une région d'atlas ou équivalent : aucun déplacement
  logiciel par pixel à base de Poke dans le programme final.
- Les palettes indépendantes se règlent via Aga Playfield Select puis
  Aga Palette Set (pen local). Le palette fade existant est refusé
  en contexte DPF : fondu par palette locale à prévoir et mesurer.
- Musique et texte modifiable : conserver les sources/ressources de
  la démo V6 ; aucune nouvelle musique ni ressource graphique publique.

## Audit de l'API R3 et prochain chantier

R3 expose Open/Select/Double Buffer/Swap, Wait Vbl, primitives Fill,
Clear, Line, Quad et Palette Set/Get. Tous les autres tokens sont
refusés dans le contexte DPF (voir ROUTED dans le builder public).
En particulier Aga Bank Image Draw, Aga Image Region, Bank Palette Apply,
Fade, AMAL/Bob routes ne sont pas raccordés. Changer simplement Screen
Open en Dual Playfield Open dans V6 ne peut donc pas fonctionner.

Étape HWARF-DPF1 (implémentée, B/C à effectuer) : raccorder **les signatures existantes** Bank Image Draw
et Image Region aux descripteurs du PF sélectionné, pour importer le logo
dans PF2 une fois et dérouler l'atlas dans le PF1 sûr ; vérifier limites,
profondeurs 1..4, palette locale, Chip/DMA, clipping et refus après
publication PF2 ; conserver l'ancien chemin mono-PF 1..8. Étudier une
palette d'initialisation par Set plutôt que créer de nouvelles commandes.
Pas de modification de la Lib active ; nouvelle candidate scindée,
Gate A/Runtime/Compiler avant autorisation d'activation.

Étape HWARF-DPF2 : adaptation sobre de V6, prototype logo fixe + cube puis
scroll ; comparer temps/frame Compiler sur 68020 noJIT. Ajouter fondus
et texte modifiable sans complexifier la boucle. Ne pas annoncer 50 fps
sans mesure. R3 reste la base de repli.

## Retour DPF1 — 27/12/2026 : fonctionnel, visuel FAIL

[Journaux Runtime](evidence/HWARF_DPF1_RUNTIME_2026-12-27.TXT) et
[Compiler](evidence/HWARF_DPF1_COMPILED_2026-12-27.TXT), octets originaux.
ERR 0, STAGE 60, CLOSE_RETURNED 1, RESULT 1 dans les deux modes.
200 frames par phase. PAL 50 Hz : Runtime 1010/1396 ticks
(9,90/7,16 FPS), Compiler 947/1203 ticks (10,56/8,31 FPS).
La vidéo auteur 50,633 s montre notamment la disparition momentanée
du quad/scroll et des stries à 35,330 s, retour normal à 35,363 s.
L'image après retour est correcte, logo PF2 devant le quad PF1.
Aucune preuve de restitution mémoire dans ces deux journaux. Gate B/C
fonctionnelles seulement, visuel non qualifié ; D non testée.
CI DPF1 [52085516415](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52085516415)
PASS, politique [52085516404](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52085516404)
PASS, M21 [52085516418](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52085516418) PASS.

## DPF2A — correction prospective isolée du swap

Accord auteur 27/12. Avant optimisation du texte, isoler la corruption
par un seul changement natif : ScrollVPort immédiatement après CSB
accepté, comme séquence P4a R2, sans inspection intermédiaire des listes
Copper. La vérification avant CSB, WaitBlit/WaitBOVP, les deux messages
exactement identifiés et la vérification finale du témoin R5 restent
obligatoires. Refus inchangé ; rétention sur défaut de message ou
témoin final. Pas de modification directe Copper, ni de prise de contrôle.
Hypothèse : fenêtre de publication transitoire avant ScrollVPort ; le
mécanisme de corruption réel reste à prouver sous WinUAE.
La condition de build HWARF_DPF2A laisse les anciens builders byte-exacts.

- [Builder](../tools/build_hwarf_dpf2a_in_memory.py) : candidate privée
  235988 octets, SHA256
  `b88a4ca10a17f060a7bffe8323e696fc6e978a2036f525fefe0a27b5cebb4a68`.
  Source MC68020, même VASM, mêmes tokens/AP20, mêmes groupes hors M21,
  deux unités finales réservées. Active alpha.36R3, LAST_GOOD alpha.28
  et banc historique Mixed Depth inchangés.
- [Banc CPU](../tools/test_hwarf_dpf2a_cpu.py) : 256 échanges,
  32 cycles, 2 refus propres et 10 rétentions sur défaut injecté,
  vérification ordre CSB/ScrollVPort. Matrice 1536 comparaisons DPF et
  32 appels mono-PF repassés PASS sur candidate exacte ; OS/Copper simulés.
- [ASC](../tests/proto/hwarf_dpf2a/HWARF_DPF2A_TEST.asc) : deux ABK
  privées DPF1 inchangées. Nouveau SOURCE_TAG HWARF_DPF2A_TEST_V1,
  300 swaps sur deux pages PF1 identiques (quad fixe, sans décodage),
  puis 200 scrolls et 200 quad+scroll identiques à DPF1.
  Journal écrit seulement après Close dans dossier HDD.
  Vérifier chaque phase visuellement ; STATIC_SWAP 300, SCROLL 200,
  QUAD_SCROLL 200, ERR 0, STAGE 60, CLOSE_RETURNED 1, RESULT 1.
  La phase statique peut révéler une corruption même sans aucun dessin.
  Runtime puis vrai Compiler, Include Error Messages No, profil
  A1200 PAL 68020 cycle-exact noJIT.
- [CI DPF2A](../.github/workflows/hwarf-dpf2a-gate-a.yml) : source/CPU
  read-only. B/C/D et visuel non exécutés pour cette candidate.

DPF2B (après ce test discriminant) : optimiser le scrolling via cache
planar Chip explicitement préparé, copie Blitter vers le Safe PF1 ;
ne pas coupler modification de cadence et changement de renderer tant
que le clignotement n'est pas isolé. Aucune promesse de FPS.

## DPF2A retour auteur — corruption au mouvement souris

[Journaux Runtime](evidence/HWARF_DPF2A_RUNTIME_2026-12-27.TXT) et
[Compiler](evidence/HWARF_DPF2A_COMPILED_2026-12-27.TXT) : ERR 0,
STAGE 60, CLOSE_RETURNED 1, RESULT 1. STATIC_SWAP 300, 600/602 ticks
(25,00/24,92 FPS). SCROLL 200, 1011/993 ticks (9,89/10,07 FPS).
QUAD_SCROLL 200, 1390/1204 ticks (7,19/8,31 FPS).
Vidéo auteur 66,95 s : corruption nette à 14,091 s pendant la phase
statique, sans dessin ni Image Region. L'auteur signale une corruption
lors du mouvement souris. Hypothèse Intuition/Copper concurrent avec
Swap, non démontrée. B/C fonctionnelles, visuel FAIL. D non testée.
CI DPF2A [52088287332](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52088287332)
PASS, politique 52088287223, DPF1 52088287569, M21 52088287262 PASS.

### Test discriminant souris — même alpha.37 DPF2A

[HWARF_DPF2A_MOUSE.asc](../tests/proto/hwarf_dpf2a_mouse/HWARF_DPF2A_MOUSE.asc).
Même initialisation DPF1/DPF2A, deux ABK précédentes, mêmes palettes,
logo PF2 fixe et quad PF1 fixe sur les deux pages. Un carré bleu en bas
en phase A, deux en phase B. Les marqueurs sont préparés sur les deux
pages AVANT chaque observation avec quatre VBL de stabilisation.
A : 600 Aga Wait Vbl, aucun swap ni dessin ni palette. B : 300 Aga Swap,
aucun dessin ni palette. Déplacer continuellement la souris sans cliquer
dans les deux phases et signaler précisément A/B. Ne pas masquer le
pointeur. Environ 12 s chacune sur PAL cycle exact noJIT.
Attendu : A_NO_SWAP 600, B_SWAP_ONLY 300, ERR 0, STAGE 60,
CLOSE_RETURNED 1, RESULT 1. Journal HDD après Close, source tag
HWARF_DPF2A_MOUSE_V1. Préflight statique PASS, exécution réelle non testée.
Si A corrompt : investigation Intuition/pointeur indépendamment du swap ;
si B seul corrompt : investiguer concurrence de publication DB/Copper.
Les deux résultats négatifs n'excluent pas une corruption intermittente.
Pas de modification native ni de binaire, candidate DPF2A inchangée,
active R3 et LAST_GOOD alpha.28 protégées. DPF2B cache/Blitter différé.

### Retour souris DPF2A — FAIL visuel en phase B seule

[Journal original](evidence/HWARF_DPF2A_MOUSE_RUNTIME_2026-12-27.TXT) :
ERR 0, STAGE 60, CLOSE_RETURNED 1, RESULT 1 ; A 600/600 ticks ;
B 300/602 ticks (24,92 swaps/s). Vidéo 32,95 s, SHA256
`bfb5ac8e53db3c4b1176e568a87d395b4a6fea0a9ec350c97f4caa6ff4266deb`.
A (environ 5,4–17,4 s) : aucune corruption perçue par l'auteur.
B commence vers 17,5 s : deuxième marqueur visible mais il disparaît
par intermittence ; corruptions à 17,5, 18,5, 20,3 et 27 s. Ne pas
classer les images B selon le seul marqueur (lui-même corrompu).
Preuve de dépendance au chemin Swap dans cet essai, pas preuve de la
cause interne ni exclusion de défaut rare en A. Compiler non rejoué.

## DPF2A R2 — alignement temporel de la publication PF1

Autorisation auteur 27/12, main uniquement, sans activation.
Parent distant `d0885fa89acd19511541bef14f3427ab7c7824a5`.
Source historique V40 [`changevpbitmap.asm`](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/changevpbitmap.asm)
blob `f638d05bd7cab2aa5cab88904e5772d8f0b95e70` : `pl_loop` applique des
deltas indexés par numéro physique de bitplane, sans branche DPF ;
`ScrollVPort`, [`scrollvport.asm`](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/scrollvport.asm)
blob `7b14610ec43ebcaabf304e3643a5bd5972904216`, branche `is_dual`,
reconstitue l'entrelacement PF1/PF2 et actualise les listes hardware et
intermédiaires. La CSB peut donc produire des pointeurs transitoires
incorrects ; les deux fonctions prennent séparément le sémaphore
Copper. C'est un mécanisme plausible, pas une preuve d'exécution de ce
Kickstart exact chez l'auteur. Ne pas verrouiller le sémaphore privé,
ni LockIBase autour des appels, ni désactiver souris/interruptions.

R2 ajoute uniquement `WaitTOF` après `WaitBOVP` et préparation DBI, juste
avant CSB puis ScrollVPort immédiat (A2 préserve le ScreenBuffer à travers
l'appel Gfx). Objectif : exécuter le couple de publication en début de
trame, plutôt qu'en fin de fenêtre BOVP ou à un instant arbitraire.
Aucun délai PAL codé en dur, aucune restriction résolutions/profondeurs,
aucun grant basé sur WaitTOF : Safe/Disp exacts, vérification finale,
refus et rétention R5 intacts. Pas de modification PF2, API, palette,
code HWARF ni souris. Cette correction temporelle ne rend PAS les deux
appels atomiques ; un changement de tâche ou une latence OS peut encore
faire rater la fenêtre. Si corruption persiste, réexaminer le mécanisme
CSB incompatible DPF plutôt qu'ajouter des attentes au hasard.

- [Builder R2](../tools/build_hwarf_dpf2a_r2_in_memory.py), même VASM
  MC68020, compile flag isolé ; R3/DPF1/DPF2A exacts reconstruits.
  Candidate privée `AMOSPro_AGA_alpha37DPF2AR2.Lib` 236000 octets, SHA256
  `28c1c67a7b17506792fa509c15ef6d13d2da6844232904d8c7d274bedd5df13a`.
  277 AP20, mêmes tokens et groupes hors DPF, deux unités vides finales.
- [Gate A CPU](../tools/test_hwarf_dpf2a_r2_cpu.py) PASS locale :
  256 swaps / 32 cycles, ordre BOVP/TOF/CSB/ScrollVPort contrôlé,
  2 refus sans refresh, 10 défauts avec rétention ; 1536 comparaisons
  image DPF, 32 appels mono-PF, deux routes AP20. OS/Copper simulés.
  Politiques CPU et livraison, verify_fast et preflight ASC PASS.
- [CI](../.github/workflows/hwarf-dpf2a-gate-a.yml) ajoute R2 au gate
  existant, sans publication binaire ni écriture de dist.
- Rejouer exactement [HWARF_DPF2A_MOUSE.asc](../tests/proto/hwarf_dpf2a_mouse/HWARF_DPF2A_MOUSE.asc)
  avec les mêmes banques privées, Runtime puis Compiler si visuel OK,
  A1200 PAL 68020 cycle-exact noJIT. Déplacer la souris pendant les deux
  phases. Renvoyer le journal HDD et signaler A/B, corruption et cadence.
  Si stable, rejouer HWARF_DPF2A_TEST avant DPF2B. Le coût de WaitTOF
  doit être mesuré, aucune cadence promise. B/C/D R2 non testées.

Lib active alpha.36R3, LAST_GOOD alpha.28 et banc courant inchangés.

### Retour DPF2A R2 — FAIL visuel, 27/12/2026

[Journal original](evidence/HWARF_DPF2A_R2_MOUSE_RUNTIME_2026-12-27.TXT) :
ERR 0, STAGE 60, CLOSE_RETURNED 1, RESULT 1 ; A 600/600 ticks ;
B 300/622 ticks (24,12 swaps/s contre 24,92 en R1). Vidéo 33,017 s,
SHA256 `4940e86b29105454fa14fa5534f6772ee4ee12872e5ef7906c835ae399fa68e9`.
Version alpha.37DPF2AR2 confirmée par la capture auteur SHA256
`5a247fd25906e2cd63d78454901985f2a4701cf53d1937a41b7794770ebbf092`.
A : pas de corruption observée ; B débute avant 17 s, corruptions
observées à 19,5, 24,5 et 27 s. Aucun Compiler sur ce banc R2.
CI R2 : [52103919640](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52103919640),
52103919711, 52103919709, 52103919647 : SUCCESS.
L'attente supplémentaire ne corrige donc pas le défaut.

## DPF2A R3 — publication Blitter vers PF1 fixe (candidate expérimentale)

Accord auteur 27/12, main uniquement, sans activation.
Parent distant `f9a30a57b5539c96f57e8e759b238c3fe4a0bc63`.
Étude : ScrollVPort documente le double buffering par changement de
RasInfo.BitMap, mais Intuition reste propriétaire du Screen et peut
réinstaller l'original lors de MakeScreen/RethinkDisplay (preuve du
mismatch R4 M21). Ni WaitTOF ni un témoin Copper ponctuel ne remplacent
un contrat de retrait des pages. Aucun appel OS public atomique
combinant mise à jour Intuition et échange DPF sûr n'a été établi.
R3 choisit donc le chemin coopératif conservateur : **aucun changement de
pointeurs PF1**, pas de prise de contrôle, pas de CSB ni ScrollVPort
pour publier PF1. Le PF2 garde le chemin R5 (one-shot).

- PF1 original reste toujours affiché, propriété Intuition. Deux
  BitMap `BMF_CLEAR|BMF_DISPLAYABLE` détachés et disjoints servent de
  pages logiques alternées. Le second reçoit les pixels de l'original
  à l'ouverture, le premier est initialement clair. Les deux ne sont
  jamais associés au RasInfo ; aucun Safe/Disp fictif ni port DBI.
  Un descripteur supplémentaire et une parité : contexte 624 au lieu
  de 584 octets. L'allocation PF2 et sa fermeture restent indépendantes.
- `Aga Swap` scelle les droits, vérifie chaîne/palette/Copper R5,
  WaitBlit puis WaitBOVP, `BltBitMap` de la page logique vers le front
  fixe, WaitBlit avant d'évaluer le nombre de plans retournés,
  WaitTOF pour cadence et nouveau témoin ; seulement ensuite alterne
  la page logique et redonne le droit d'écriture. En cas de retour
  partiel/chaîne incertaine, rétention sans grant ni Free. L'ancien
  bitmap affiché n'est jamais donné comme surface de dessin AMOS.
- Référence ABI [BltBitMap](https://d0.se/autodocs/graphics.library/BltBitMap)
  : A0/A1, D0-D7, A2 TempA (NULL ici), D0 nombre de plans impliqués.
  LVO graphics -30, minterm $C0, masque dérivé de la profondeur
  physique, dimensions de la surface sans plafond ajouté. Pas de
  changement des tokens, du chemin mono-PF ou des deux AP20 vides.
- Limite : la copie vers une surface affichée ne garantit pas une
  présentation atomique si elle dépasse la fenêtre hors affichage.
  Elle supprime la fenêtre de pointeurs incohérents entre CSB et
  ScrollVPort, mais peut causer du tearing et coûter du temps DMA.
  En 320×256×4, 40960 octets de pixels par copie et environ une page
  Chip supplémentaire par rapport à R2 (hors alignement/structures).
  Aucune promesse 50 FPS, aucune qualification matérielle. Ce choix
  est une candidate de stabilité, non une activation automatique.

[Builder](../tools/build_hwarf_dpf2a_r3_in_memory.py) conditionnel
MC68020 ; reconstruit alpha.36R3 / DPF1 / DPF2A R1 et R2 exacts.
Candidate privée `AMOSPro_AGA_alpha37DPF2AR3.Lib`, 235892 octets,
SHA256 `61459532858a8e4e93ca54b25108865996d87c97573e99d15befdc5628f28b3b`.
277 AP20, mêmes groupes hors DPF et réserves Compiler.
[Gate A CPU](../tools/test_hwarf_dpf2a_r3_cpu.py) : 32 cycles Open/Close
sur contexte 624 octets, 256 publications/32 cycles DB, 8 gardes
allocation, 4 rétentions sûres sur défaut simulé ; 1536 comparaisons
image DPF, 32 appels mono-PF. Front fixe, contenu des pages et pixels
hors largeur contrôlés, DMA/OS modélisés. Politique CPU/livraison,
verify_fast et preflight ASC locaux PASS. CI étendue read-only.

Test : reprendre exactement [HWARF_DPF2A_MOUSE.asc](../tests/proto/hwarf_dpf2a_mouse/HWARF_DPF2A_MOUSE.asc)
avec la R3 et les mêmes deux ABK, Runtime A1200 PAL 68020 cycle-exact
noJIT. Déplacer la souris durant A/B, aucune autre modification.
Attendu résultat fonctionnel 600 VBL et 300 publications, ERR 0,
CLOSE_RETURNED 1. Noter visuel et ticks B. Si stable, rejouer
HWARF_DPF2A_TEST.asc avec quad+scroll dynamique puis Compiler, vérifier
tearing et performance ; sinon ne pas promouvoir. B/C/D R3 non testées.
Lib active alpha.36R3, LAST_GOOD alpha.28, banc courant et démo inchangés.

## Retour DPF2A R3 — 27/12/2026 : B/C PASS ciblées, performance insuffisante

Candidate privée alpha.37DPF2AR3, source `10df2fd411433519d990bac32c12bc0c66680d6c`.
Profil de campagne A1200 PAL 68020 cycle-exact noJIT. Journaux auteur
originaux, CRLF conservés ; ils identifient le mode de programme et le
source tag, pas le SHA de la Lib installée. Attribution R3 selon la
campagne et le retour auteur.

- [Souris Runtime](evidence/HWARF_DPF2A_R3_MOUSE_RUNTIME_2026-12-27.TXT),
  SHA256 `6ee7b4a2e685fce4162bc92d18a64b02307ff0d6b6ad7c2fd56770bf1bfdc50e`.
  A 600/600 ticks, B 300/902 (16,63 swaps/s). Retour auteur : « nickel »,
  aucune corruption perçue. Vidéo privée du 27/12 à 15:22,
  SHA256 `a8a98fcb74df4ff837813cf0e26f37421d426da157dbdb68018f9cb2225b1ada`
  (conservée hors Git, ressources privées).
- [Dynamique Runtime](evidence/HWARF_DPF2A_R3_RUNTIME_2026-12-27.TXT),
  SHA256 `70053bab4e1d307ad7ee1c80caa374399f0d634261ea19d2921634757595f9ce`.
- [Dynamique Compiler](evidence/HWARF_DPF2A_R3_COMPILED_2026-12-27.TXT),
  SHA256 `959e215aecff62c0120ba99567fcf6033fda983f099e15b39270a22eab7f82cc`.
- Les trois journaux : ERR 0, STAGE 60, CLOSE_RETURNED 1, RESULT 1.
  Runtime PRG_STATE 1, Compiler -1. Retour auteur dynamique :
  « jai pas de corruption graphique, ca ma l air juste lent ».
  B/C fonctionnelles et visuel PASS sur ce banc selon l'auteur.
  Ne prouve ni l'absence de tearing en toute circonstance, ni la
  restitution mémoire, ni l'endurance, ni Gate D.

### Mesures et comparaison

FPS = nombre d'itérations * 50 / TICKS ; phase statique = publications/s,
phase dynamique = itérations complètes (dessin + publication)/s.
Une itération n'est pas nécessairement une trame vidéo distincte.
R1 = DPF2A initiale, visuel FAIL ; R3 = publication vers PF1 fixe.

| Phase | Itérations | R1 Runtime ticks / FPS | R3 Runtime ticks / FPS | R1 Compiler ticks / FPS | R3 Compiler ticks / FPS |
|---|---:|---:|---:|---:|---:|
| STATIC_SWAP | 300 | 600 / 25,00 | 901 / 16,65 | 602 / 24,92 | 902 / 16,63 |
| SCROLL | 200 | 1011 / 9,89 | 1202 / 8,32 | 993 / 10,07 | 1183 / 8,45 |
| QUAD_SCROLL | 200 | 1390 / 7,19 | 1592 / 6,28 | 1204 / 8,31 | 1404 / 7,12 |

Souris B : R1 602, R2 622, R3 902 ticks pour 300 swaps ;
débit 24,92 -> 24,12 -> 16,63 swaps/s. R3 Compiler dynamique :
-33,3 % en statique, -16,1 % en scroll, -14,2 % en quad+scroll
par rapport à R1. Le surcoût statique est proche d'un VBL par
publication. Les timings agrégés ne permettent pas d'attribuer ce
coût exclusivement à WaitTOF, au Blitter ou aux vérifications.
Le décodage/peinture CPU de l'atlas reste une piste distincte.

Gate A source : CI [DPF2A 52121692610](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52121692610),
[CPU policy 52121692686](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52121692686),
[DPF1 52121692650](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52121692650),
[M21 52121692565](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/52121692565) : SUCCESS.

### Suite recommandée (non implémentée)

Conserver R3 comme référence expérimentale stable ; aucun remplacement
de la Lib active alpha.36R3 ni de LAST_GOOD alpha.28. La cible HWARF
reste scroll 50 FPS et cube au moins 25 FPS, idéalement 50 FPS global.
D'abord isoler le coût de publication R3 (cadence WaitBOVP/WaitTOF,
copie complète PF1, témoins) ; proposer un changement unique et
mesurer le même banc souris + dynamique, sans revenir au CSB DPF
non atomique ni supprimer les gardes DMA. Puis DPF2B : cache planar
Chip / copie de région Blitter du texte ; mesurer séparément l'effet.
Étudier les zones modifiées seulement avec suivi cohérent des deux
pages logiques et du front, sans limitation artificielle de profondeur
ou résolution. Aucun gain annoncé avant mesure réelle.

## DPF2A R4 — optimisation isolée de la cadence Swap

Accord auteur 27/12/2026, main uniquement, sans activation. Parent
`3eab301c9ac1e7e56c4bf428979de4d15adfa218`, R3 reconstruite à
235892 octets SHA256 `61459532858a8e4e93ca54b25108865996d87c97573e99d15befdc5628f28b3b`
avant modification. Cible MC68020, même VASM du projet, aucune commande
nouvelle, géométrie/profondeurs et slots AP20 inchangés.

**Cause de surcoût à tester :** R3 attend le bas du viewport, effectue
la copie entière PF1, attend sa fin, puis attend systématiquement un
nouveau début de champ. Si la copie a déjà traversé la limite du champ,
cette dernière attente peut rajouter un VBL sans nécessité de cadence.

Références : [WaitBOVP](https://d0.se/autodocs/graphics.library/WaitBOVP),
[VBeamPos](https://d0.se/autodocs/graphics.library/VBeamPos),
[WaitTOF](https://d0.se/autodocs/graphics.library/WaitTOF). Le source V40
[waitbovp.asm](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/waitbovp.asm)
(blob `8314fc961b66007fd2f3f44ec9f954865e9ec230`, _WaitTOVP)
montre que l'attente retourne dès que la ligne courante atteint ou
dépasse le seuil : ce n'est pas forcément un nouvel événement de champ.
[waittof.asm](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/waittof.asm)
(blob `eda5c3cef4fefa854572e29552deb60278f5e1bd`) attend le prochain
signal VBL. L'Autodoc V39/V40 VBeamPos indique 0..511 et avertit de
l'effet du multitâche. LVO -384, D0 LONG. Aucun accès à un compteur
privé de GfxBase ni écriture de registre matériel ajoutés.

Delta R4 isolé : mesurer VBeamPos après WaitBOVP et après BltBitMap +
WaitBlit réussi. Si les deux échantillons sont valides et le second
est inférieur au premier d'au moins trois lignes, on interprète cela
comme un retour du faisceau au haut d'un autre champ : pas de WaitTOF
redondant. Sinon, conserver exactement WaitTOF R3 (y compris échantillon
égal, proche, hors plage ou absence de débordement constaté).
La marge est une précaution anti-jitter, pas une restriction de mode.
Si plusieurs champs se sont écoulés sans baisse observable, on peut
encore attendre inutilement : repli conservateur. Ne pas traiter la
mesure de faisceau comme preuve DMA, ni comme garantie qu'une copie
est entièrement invisible ou atomique. Un changement de contexte
d'affichage est contrôlé par les témoins existants ; le modèle ne
prouve pas l'absence de tearing sous WinUAE.

Invariants R3 conservés : PF1 physique fixe, deux pages logiques
détachées, PF2 one-shot, WaitBlit pré/post, retour tous plans obligatoire,
gardes chaîne/palette/Copper avant et après publication, aucune
réattribution de page en défaut, rétention sticky, Close inchangé.
Aucun cache texte, aucune copie partielle ni modification des ASC.
Contexte 624 octets inchangé, pas d'allocation Chip/Fast supplémentaire.

- [Builder R4](../tools/build_hwarf_dpf2a_r4_in_memory.py) :
  candidate privée `AMOSPro_AGA_alpha37DPF2AR4.Lib`, 235928 octets
  (+36), SHA256 `d871474f66b3da3b8630d4d19cd08b04fbc5e519012b7b78e36cea43ca1efc61`.
  Reconstructions déterministes, R3 et parents historiques byte-exacts,
  123 noms / 124 signatures / 277 unités AP20, mêmes groupes hors
  DPF, deux unités vides finales réservées, contrôle Compiler Yes/No.
- [Banc R4](../tools/test_hwarf_dpf2a_r4_cpu.py) : 52 couples de
  positions simulés (PAL/NTSC, marginal, négatif/hors plage, interlace,
  deux layouts AP20), 4 défauts de témoin après copie et 2 avant copie,
  contrôle ordre des appels et parité. Rejoue matrice R3 : 32 Open/Close,
  256 publications/32 cycles, 8 gardes allocation, 4 rétentions,
  1536 comparaisons image DPF et 32 appels mono-PF. OS, DMA et faisceau
  simulés. Préflight ASC et politiques locales PASS. CI dédiée
  [hwarf-dpf2a-gate-a.yml](../.github/workflows/hwarf-dpf2a-gate-a.yml)
  étendue, statut distant à relever.
- Rejouer [HWARF_DPF2A_MOUSE.asc](../tests/proto/hwarf_dpf2a_mouse/HWARF_DPF2A_MOUSE.asc)
  d'abord en Runtime avec déplacement continu de la souris A/B, puis
  [HWARF_DPF2A_TEST.asc](../tests/proto/hwarf_dpf2a/HWARF_DPF2A_TEST.asc)
  en Runtime et Compiler (Include Error Messages No, puis Yes pour
  la qualification Compiler complète). Même deux ABK privées, même
  A1200 PAL 68020 cycle-exact noJIT, journal HDD, pas de tests supplémentaires
  si échec visuel souris. Relever les mêmes ticks, ERR0, CLOSE_RETURNED1,
  RESULT1 attendus, corruption/tearing et fluidité. Objectif comparatif :
  gagner jusqu'à un VBL sur les publications qui franchissent un champ ;
  gain réel non mesuré, aucune cadence promise. La référence R3
  Compiler est 902/1183/1404 ticks pour 300/200/200 itérations.
  B/C/D R4 non exécutées. DPF2B reste différé.

Lib active alpha.36R3, LAST_GOOD alpha.28, banc courant et assets privés
intacts. Aucun binaire expérimental ajouté à Git ni promotion.

### Retour R4 — mesure Runtime auteur, 27/12/2026

[Journal original](evidence/HWARF_DPF2A_R4_RUNTIME_2026-12-27.TXT) :
ERR 0, STAGE 60, CLOSE_RETURNED 1, RESULT 1. 300 swaps statiques / 601
ticks ; 200 scrolls / 1199 ; 200 quad+scrolls / 1429. Le gain statique
ne résout pas le coût de rendu du texte ; l'auteur ne valide pas
l'optimisation globale. Ne pas conclure de gain Compiler R4 ni de
qualification matérielle. CI R4 : 52123544706, 52123544707, 52123544793,
52123544703 SUCCESS.

## DPF2B — Bob natif sur le DPF R4

Autorisation auteur 27/12/2026, main uniquement, sans activation.
Parent `bbc9447314a3c6e3313bba54a9b1f1d3bd430543` (R4 exacte).
Principe de la V8 auteur : texte préparé en pages 320x8 dans une banque
AGBO ; capture `Get Aga Bob` au démarrage puis `Aga Bob Blit` à
X négatif, deuxième page à 320-décalage. Pas de décodage AGAPIC dans la
boucle d'animation. Le test garde le même effacement quad et les
mêmes 300/200/200 itérations R4 pour isoler l'effet du Bob.

- `Aga Bob Bank`, `Get Aga Bob`, `Make Aga Bob Mask`, `Aga Bob Blit`
  raccordées au DPF sans nouveau token ni changement de signatures.
  Le moteur M19 réel est réutilisé : sélection/transaction AGBO,
  notification Bnk.Change, registre Chip, resolver d'image epoch-aware,
  peintre natif Blitter et repli CPU mixte. L'adaptateur G4 de capture
  utilise le descripteur détaché et la profondeur LOGIQUE du PF ; aucun
  faux SafePort ni écriture de l'ancien State mono-PF.
- Le gate AP20 du groupe 250 transmet son adresse de code relogée, pas
  une adresse absolue. La voie mono-PF reste le fallback initial.
  Le cache est préparé à la première demande, relu par le resolver
  epoch-aware sur les appels suivants, reconstruit uniquement si obsolète.
  Les mêmes limites M19 (IDs 1..4096, géométrie signée, taille AGBO)
  et les limites physiques AGA s'appliquent ; pas de plafond 320x256
  ni de profondeur 4 codé dans le noyau. PF1/PF2 1..4 plans logiques
  chacun, 1..8 plans en mono-PF inchangé.
- Contrôles de génération/grants/descripteurs disjoints, refus PF2 après
  sa publication, clipping, WaitBlit. PF1 physique fixe et pacing R4
  inchangés. Contexte 632 octets (+8 : base code et ownership cache).
  Close/End libèrent le cache et désarment l'epoch AVANT de fermer Gfx.
  Aucun Bob persistant, aucune extension AMAL ni suppression de gardes
  souris dans cette étape. Poke/Compact non notifiés restent hors contrat.
- [Builder](../tools/build_hwarf_dpf2b_in_memory.py) : candidate privée
  `AMOSPro_AGA_alpha37DPF2B.Lib`, 240980 octets, SHA256
  `937f19b65426b2a290489ed11357b7751266765356b1d2d3009c781319e7e041`.
  R4 reconstruite et vérifiée bit à bit ; seulement groupes 250 et 274
  changés, titres distincts, mêmes tokens et 277 unités AP20, 2 dernières
  vides. Aucune Lib candidate sur Git.
- [Gate A](../tools/test_hwarf_dpf2b_cpu.py) : 32 Open/Close publics,
  32 matrices (16 combinaisons profondeur, deux dispositions AP20,
  81x69/320x256/641x400), capture, masque, 3 positions clippées,
  comparaison pixel de tous plans, repli mixte, renouvellement cache
  après recapture, échec alloc Chip, refus PF2 publié, cache et contexte
  libérés. OS/DMA simulés. Pas de mesure de cadence réelle.
- [Banc AMOS](../tests/proto/hwarf_dpf2b/HWARF_DPF2B_TEST.asc) :
  même LOGO4 et SCROLL4 privés que DPF2A. Les trois pages 320x8 suffisent
  aux 400 offsets du banc fini ; ce n'est pas encore le scroll cyclique
  complet de l'intro. A1200 PAL 68020 cycle-exact noJIT, Runtime puis
  Compiler (Include Error Messages No puis Yes). Journal HDD
  HWARF_DPF2B_RUNTIME/COMPILED.TXT, comparer 601/1199/1429 ticks R4
  Runtime. ERR0/RESULT1, absence de corruption et sortie propre attendus,
  gain non promis. Les preuves B/C/D DPF2B restent à produire.

Lib active alpha.36R3, LAST_GOOD alpha.28 et banc courant inchangés.

### Retour DPF2B — Runtime et Compiler, 27/12/2026

Journaux auteur originaux (HDD) :
- [Runtime](evidence/HWARF_DPF2B_RUNTIME_2026-12-27.TXT), SHA256 `5d3f0b8c70db68f0b8255c8cb1e2af052cd104f4b1be2cd4354a5ee62413a793`, PRG_STATE 1.
- [Compiler](evidence/HWARF_DPF2B_COMPILED_2026-12-27.TXT), SHA256 `236952e51fe0cc52078792f54a5624105f1951fc21615a8ff7d9c5ad70ad1b86`, PRG_STATE -1.

Les deux : SOURCE_TAG HWARF_DPF2B_TEST_V1, ERR 0, STAGE 60,
CLOSE_RETURNED 1, RESULT 1.

| Phase | Itérations | R4 Runtime ticks | B Runtime ticks | B Compiler ticks | R4 Runtime FPS | B Runtime FPS | B Compiler FPS |
|---|---:|---:|---:|---:|---:|---:|---:|
| Static swap | 300 | 601 | 602 | 602 | 24.96 | 24.92 | 24.92 |
| Scroll | 200 | 1199 | 462 | 403 | 8.34 | 21.65 | 24.81 |
| Quad + scroll | 200 | 1429 | 800 | 801 | 7.00 | 12.50 | 12.48 |

Cadences d'itération calculées à 50 ticks/s (PAL), non cadence de
rafraîchissement du moniteur. Profil cible 68020 cycle-exact noJIT ;
configuration exacte non encodée par ces journaux. Gain Runtime
R4 -> B : x2.60 scroll, x1.79 quad+scroll ; statique inchangé.
Pas de mesure Compiler R4 fournie. Compiler B : scroll +14.6 %
de débit par rapport à B Runtime, quad+scroll quasi inchangé.

Vidéo auteur privée `2026-12-27 16-24-00.mp4`, 45.717 s,
SHA256 `5017339ac6fac41ee748bf2845486bdc7cf20f88d7254f23413dc729f549f63b`.
Échantillons visuels : logo au premier plan, quad derrière, texte
défilant, retour éditeur en fin de séquence. Aucune corruption manifeste
sur les images examinées ; ne prouve pas l'absence de défaut intermittent.
Palette de diagnostic, pas la palette finale HWARF. Vidéo non publiée.

Gate A CI du commit 81e919d7 : quatre workflows push terminés SUCCESS
(AGA native CPU and delivery path policies, M21 P1 isolated MC68020,
HWARF DPF1, HWARF DPF2A immediate refresh avec DPF2B).
B/C : PASS fonctionnel pour les deux exécutions fournies ; option
Include Error Messages non renseignée, qualification complète non
établie. D matériel réel non exécutée. Aucune validation de promotion.

La cible scroll 50 FPS / cube 25 FPS n'est pas atteinte. Prochain
levier proposé : chronométrer séparément effacement, Quad, Bob,
copie PF1 et attente Swap, puis limiter l'effacement à la zone
d'ancien dessin par page logique, sans modifier la synchronisation
R4 ni les gardes souris. Ne pas attribuer le coût à une instruction
sans mesure. Pas de modification de noyau à ce stade.

Lib active alpha.36R3 et LAST_GOOD alpha.28 conservées.

## DPF2C — Effacement partiel et profilage isolé (27/12/2026)

Accord auteur : poursuivre l'optimisation, main uniquement, sans activation.
[ASC unique DPF2C](../tests/proto/hwarf_dpf2c/HWARF_DPF2C_TEST.asc)
SHA256 `4eacf8078b32d9b1be9da6e72beab6e960bebe742034b68453daecb39a912335`.
Utiliser **la même** candidate privée DPF2B (240980 octets, SHA256
`937f19b65426b2a290489ed11357b7751266765356b1d2d3009c781319e7e041`),
reconstruite byte-exact via son builder. Pas de nouvelle Lib à installer
si DPF2B est déjà installée, pas de changement native, tokens, API, ABI,
cache, synchronisation ou gardes souris. Les deux ABK privées inchangées.

Audit du chemin : `src/native/m21/M21_ALPHA36_DB_MC68020.s`,
`m21db_exchange` / `m21db_r3_copy` : WaitBlit, WaitBOVP, BltBitMap sur
la totalité de PF1 physique (y compris les plans de padding), WaitBlit,
WaitTOF conditionnel R4 et témoin final, puis bascule de STAGEIDX.
La copie + attente restent groupées dans Aga Swap : le Timer AMOS ne
permet pas de les mesurer séparément. Ne pas supprimer les protections
ni prétendre que le retour d'une copie est une preuve d'atomicité.

Le nouveau banc conserve 300 swaps statiques et 200 scrolls, puis
4 passes visibles de 200 quad+scroll (A B B A) :
- A : clear intégral 320x200.
- B : clear 160x131, X aligné 16, Y=12, sur l'ancien quad de la page
  logique réutilisée (position de l'itération i-2). Premier dessin
  des deux pages après clear initial, pas d'ancien quad à effacer.
  Bornes inclusives du quad [X,X+130] et [12,142] ; X évolue 8..107,
  y compris rebouclage 107 -> 8. La zone 160x131 couvre intégralement
  ces bornes, reste dans PF1 et exclut le texte à Y=228. Surface
  effacée 20960 contre 64000 (-67,25 %), ce n'est pas un gain FPS mesuré.
- Même quad, même Bob natif, même décalage 200..399 et même Swap,
  2 pages remises à zéro dans la zone quad entre les passes, hors chrono.
  Aucun dirty tracking interne nouveau, aucune limite de mode/profondeur
  de la Lib. Le rectangle de test est spécifique à cette animation.
- Puis microbench non affiché, 200 itérations par lot sur page détachée :
  clear complet, clear partiel, quad et ensemble des Bob(s) du scrolling,
  sans Swap/VBL ajouté ; mesure Timer comprenant appels, calculs BASIC et
  éventuels WaitBlit internes. Ce sont des estimations isolées non
  additives, pas des cycles CPU. Ne pas soustraire la somme des lots du
  temps animation pour prétendre mesurer la copie ou la synchro.

Gate A locale : reconstruction exacte DPF2B, AMOS preflight 0 erreur /
0 avertissement, Oracle preflight strict PASS, politiques native et
delivery self-tests 9/9 et 19/19, [oracle géométrique](../tools/test_hwarf_dpf2c_bounds.py)
1600 frames modélisées, deux parités initiales ; vérifie les rectangles
conservateurs et les deux pages, pas le raster ni le DMA réel.
CI dédiée étendue. B/C/D DPF2C non exécutées.

Protocole : même A1200 PAL 68020 cycle-exact noJIT, même options Compiler,
même ABK privées `HWARF_LOGO4.ABK`, `HWARF_SCROLL4.ABK`, banques
20/26/28 libres, Merge ASCII dans un programme neuf, sauver sur HDD
dans le dossier des ABK. Déplacer la souris pendant les passes visibles,
sans clic. Aucune action pendant les microbench finaux (image fixe
normale). Tester Runtime puis Compiler après retour visuel correct.
Renvoyer `HWARF_DPF2C_RUNTIME.TXT` et `HWARF_DPF2C_COMPILED.TXT`
(ou INTERPRETED si Prg State=0). ERR0, STAGE60, CLOSE_RETURNED1, RESULT1,
300/200/200/200/200/200 et MICRO_ITERATIONS200 attendus.
Comparer A1/A2 et B1/B2, moyennes des deux temps (médiane de deux),
puis cadence 10000 / ticks par passe à 50 Hz. Noter toute trace ou
corruption au passage 107 -> 8 ou au mouvement souris. Si aucun gain
significatif, conserver le code simple B ; profilage natif copie/attente
à concevoir séparément et à tester sans compromettre R4.

Active alpha.36R3, LAST_GOOD alpha.28, banc courant et assets privés intacts.

### Retour DPF2C — Runtime et Compiler, 27/12/2026

Journaux auteur originaux :
- [Runtime](evidence/HWARF_DPF2C_RUNTIME_2026-12-27.TXT) SHA256
  `e3d442a0299ae685a858fd58b7f2d56f8340b10055cfe08fbe042052b1c462d1`.
- [Compiler](evidence/HWARF_DPF2C_COMPILED_2026-12-27.TXT) SHA256
  `48d00f9cf7f96b30486f0df8d965299b57aff944d8633cd107aad15808e1ee54`.

SOURCE_TAG HWARF_DPF2C_ABBA_V1, PRG_STATE 1/-1 ; ERR0, STAGE60,
CLOSE_RETURNED1, RESULT1 dans les deux modes. Tous compteurs attendus.
CI commit 302bd814 : 3/3 SUCCESS (52130772318, 52130772246, 52130772259).

| Phase | Itérations | Runtime ticks | Compiler ticks |
|---|---:|---:|---:|
| Swap statique | 300 | 602 | 602 |
| Scroll seul | 200 | 460 | 402 |
| Full A1 | 200 | 801 | 801 |
| Partial B1 | 200 | 636 | 605 |
| Partial B2 | 200 | 601 | 602 |
| Full A2 | 200 | 801 | 801 |
| Micro clear complet | 200 | 182 | 180 |
| Micro clear partiel | 200 | 71 | 64 |
| Micro quad | 200 | 118 | 110 |
| Micro Bob(s) scroll | 200 | 48 | 37 |

Cadences d'itérations PAL (50 ticks/s) : A 12,48 FPS dans les deux
modes ; B Runtime 16,17 FPS (618,5 ticks, +29,5 % en débit),
Compiler 16,57 FPS (603,5 ticks, +32,7 % en débit, -24,66 % en temps).
Compiler vs Runtime B +2,49 % en débit. Scroll 21,74/24,88 FPS,
Swap statique 24,92 FPS. Microbench Compiler par itération : clear
18,0 -> 6,4 ms (x2,81), quad 11,0 ms, Bob(s) 3,7 ms.
Microbench non additif, ne pas déduire par soustraction une durée
exacte du Swap. A/B fonctionnel sur le périmètre du banc, pas de
nouvelle preuve visuelle explicite, options Compiler et profil exact
non encodés dans les logs ; D non exécutée.

Recommandation : retenir le clear partiel au niveau de l'animation,
sans nouvelle Lib. DPF2D proposé : mesurer séparément copie PF1 et
attentes du Swap R4 puis envisager une publication de régions
modifiées générique, avec rectangles accumulés par page et comparaison
avec le front réel, repli copie intégrale, gardes témoins et WaitBlit
préservés. Pas de modification native ni promotion dans ce commit.
Objectif HWARF 50 FPS scroll / 25 FPS cube non atteint.
Active alpha.36R3 et LAST_GOOD alpha.28 protégées.

## DPF2D — Sonde raster privée du Swap R4 (27/12/2026)

Accord auteur : poursuivre sur main, ne pas activer la Lib. DPF2B exacte
(240980 o, SHA256 937f19b65426b2a290489ed11357b7751266765356b1d2d3009c781319e7e041)
reconstruite par son builder ; DPF2C B/C fonctionnelles, 16,57 FPS en
compilé. Cette étape **ne change pas le rendu** ni la cadence voulue :
diagnostic préalable à la copie partielle générique, pas une optimisation.

- Source MC68020 `M21_ALPHA36_DB_MC68020.s` et
  `M21_ALPHA36_PUBLIC_MC68020.s`, gardée par `HWARF_DPF2D`.
  Contexte 632 octets inchangé : 580..583, réservé entre M21_LOG2 et
  M21DB_STAGE2, sert uniquement au paquet de diagnostic. Aucun timer,
  nouvel IO, interruption, accès direct chipset ni allocation.
- Relevés VBeamPos (graphics.library LVO -384, déjà utilisé par R4)
  après WaitBlit préalable / avant WaitBOVP, après WaitBOVP / avant
  BltBitMap, après BltBitMap + WaitBlit + retour tous plans, après
  WaitTOF éventuel (ou branche sans WaitTOF). D0 brut préservé pour
  la décision R4 existante (baisse >=3). Deux appels VBeamPos de plus,
  plus instructions de stockage. Pas de changement de géométrie,
  témoins, ordonnancement, retour interne, politique PF2, grants
  ou Clear/Quad/Bob. VBeamPos non extrapolé en preuve DMA.
- **Uniquement candidate privée DPF2D** : Aga Swap DPF retourne 0
  en refus comme avant, 1 si succès et échantillon invalide, sinon
  paquet positif : bit30 marqueur, bit28 WaitTOF exécuté, bits 27..21 /
  20..14 / 13..7 / 6..0 = 4 positions raster successives divisées par
  4. Bornes brutes 0..511 conformes au test R4 ; invalidité sticky
  locale au Swap. Aucun nouveau token/signature ni changement du
  retour des builds existants (DPF2B reconstruite byte-exact).
  Ne jamais utiliser la Lib de diagnostic pour un programme normal.
- Décodeur [hwarf_dpf2d_decode.py](../tools/hwarf_dpf2d_decode.py) :
  écarts modulo 313 lignes sur profil PAL non entrelacé seulement,
  quantification 4 lignes, incertitude sur ligne du wrap 312/313 et
  latence de l'échantillonnage. Un écart long peut contenir un ou
  plusieurs champs supplémentaires, une petite baisse peut être
  ambiguë autour d'une limite quantifiée. Les données brutes/compteurs
  WaitTOF et Timer global permettent de détecter les incohérences,
  pas de promettre une mesure exacte de cycles ni de séparer la durée
  de tous les témoins pré/post. Les trois intervalles sont estimés
  indépendamment ; ne pas en déduire une garantie de sécurité.
  NDK/OS : graphics.library VBeamPos déjà qualifié par R4 ; contexte
  privé, aucune commande timer.device ajoutée.

[Builder](../tools/build_hwarf_dpf2d_in_memory.py), candidate privée
`AMOSPro_AGA_alpha37DPF2D.Lib` 241100 octets, SHA256
`927122d8158fe3973dd61dde97da60443ba868bb7e3d9af3259f7375390aeeca`,
277 unités AP20, seuls groupe DPF 274 + titre modifiés vs DPF2B,
table tokens intacte, 2 Lib_Empty terminales intactes, 250 Bob inchangé.
[Gate CPU ciblée](../tools/test_hwarf_dpf2d_cpu.py) : 42 publications
réussies (deux layouts, 4+4/1+3/2+1, 320x256/641x400/81x69), échantillons
normaux, invalides, wrap et branches WaitTOF ; six refus injectés
(avant copie, acceptation partielle, témoin final); vérifie parité,
ordre OS/DMA simulé, préservation registres/AP20, retenue sur faute.
Preflight AMOS + Oracle strict PASS ; politiques 9/9 et 19/19.
CI dédiée étendue, B/C/D non exécutées.

Banc [HWARF_DPF2D_TEST.asc](../tests/proto/hwarf_dpf2d/HWARF_DPF2D_TEST.asc)
SHA256 `5f2107997a30d2c954865fd894c67b974ffb863b1afbe68331bd7f3ce4628027`.
Même ABK privées, même profil A1200 PAL 68020 cycle-exact noJIT.
Utiliser la Lib DPF2D dans l'installation de test UNIQUEMENT,
redémarrer AMOS et Merge ASCII. 300 swaps statiques, 200 scrolls,
200 quad+scroll avec clear partiel DPF2C. Déplacer la souris sans clic.
700 paquets stockés en RAM durant le chrono, écrits uniquement
après Close sur HDD ; journal HWARF_DPF2D_RUNTIME/COMPILED.TXT.
ERR0 STAGE60 CLOSE_RETURNED1 RESULT1 INVALID_PACKETS0 attendus.
ERR61 indique un paquet invalide ou mauvaise Lib.
Premier essai Runtime puis Compiler si résultat propre ; le Timer
global inclut le léger coût du stockage des paquets et de la sonde,
ne pas le traiter comme un gain ou une perte du futur moteur.
Le prochain changement natif sera décidé à partir des mesures.
Active alpha.36R3, LAST_GOOD alpha.28, banc courant et assets privés intacts.

### Retour DPF2D — Runtime, 27/12/2026

[Journal original](evidence/HWARF_DPF2D_RUNTIME_2026-12-27.TXT),
SHA256 `e97527a550a848ca23a8e9d5b1125fe227f588f5660895559ac819a9e4a7a8e5`.
SOURCE_TAG HWARF_DPF2D_RASTER_V1, PRG_STATE 1, ERR0, STAGE60,
CLOSE_RETURNED1, INVALID_PACKETS0, RESULT1, 700 paquets dans l'ordre.
CI commit 7036cee : 4/4 SUCCESS (52132741206, 52132741169,
52132741171, 52132741236).

| Phase | Itérations | Ticks | FPS PAL | BOVP médiane lignes | Copie médiane lignes | Tail médiane lignes | WaitTOF |
|---|---:|---:|---:|---:|---:|---:|---:|
| Statique | 300 | 603 | 24,88 | 64 | 157 | 0 | 1 |
| Scroll | 200 | 512 | 19,53 | 252 | 161 | 0 | 0 |
| Quad+scroll | 200 | 614 | 16,29 | 16 | 157 | 0 | 1 |

Écarts modulo 313, quantifiés par 4 lignes : copie PF1 médiane
10,03 / 10,29 / 10,03 ms au **minimum** (modulo un champ, avec
incertitude de quantification), indépendante de la charge de dessin.
Retours de faisceau pendant copie : 299/300, 200/200, 199/200.
WaitTOF exécuté 2/700 : supprimer cette attente ne résoudrait pas
le problème et perdrait une protection existante.

Contrôle de cohérence : délai global Timer par itération
40,2 / 51,2 / 61,4 ms ; somme moyenne des trois écarts modulo
14,16 / 20,36 / 12,33 ms, écart modulo entre la fin d'un Swap et
le début du suivant 5,97 / 10,86 / 8,96 ms. Résidu global moyen
20,07 / 19,99 / 40,11 ms, soit environ 1/1/2 champs complets
non comptés par itération. **Ne pas attribuer ces champs à la seule
copie, à WaitBOVP ou aux témoins** : sonde raster insuffisante
pour cette attribution. Mesures de cadence incluent surcharge
de stockage et de sondage ; pas de comparaison de gain direct
avec DPF2C. B fonctionnelle PASS sur ce banc ; C/D non exécutées,
pas de nouveau retour visuel explicite.

Suite proposée DPF2E, sur base DPF2B non instrumentée avec ASC clear
partiel DPF2C : publication des régions modifiées PF1, générique.
Maintenir pour chacune des deux pages une enveloppe (ou plusieurs
bandes conservatrices) de différences possibles par rapport au
front physique, marquer tous les chemins d'écriture, élargir
l'enveloppe de l'autre page après publication réussie, vider celle
publiée uniquement après DMA et témoin validés. Cas non prouvés,
changement de contexte, chemins non traçables : repli full copy.
Ne jamais se limiter au rectangle du quad seul ni aux coordonnées
du HWARF. Conserver PF2, padding, WaitBlit, témoins R4 et parité.
Le coût fixe de la copie justifie cette optimisation avant une
nouvelle campagne de profilage exact. Aucune promesse de FPS.
Pas de modification Lib ni promotion dans cet archivage.


## DPF2E — publication partielle PF1, 27/12/2026

Autorisation auteur : développer sur main uniquement, sans activation.
Parent non instrumenté DPF2B (240980 o, SHA256
`937f19b65426b2a290489ed11357b7751266765356b1d2d3009c781319e7e041`).
Candidate privée alpha.37DPF2E : 241828 o, SHA256
`4bfdd0e59ab595ea2ddb2e267fea9831c5242ba08d79daceebdfdbe5c0f345ae`.
Builder reproductible `tools/build_hwarf_dpf2e_in_memory.py`, VASM MC68020.
AP20 identique (tokens, deux unités terminales vides, seule unité native
274 modifiée par rapport à DPF2B). Aucun changement de signature.

### Mécanisme

Un octet de métadonnées CPU MEMF_PUBLIC par ligne logique, allocation optionnelle
au DB Open après validation des trois surfaces, libération sur Close sûr.
Contexte 672 o (+40 o). Chaque ligne mémorise les écarts possibles de chacune
des deux pages avec le front physique et l'état zéro prouvé des trois surfaces.
La page 0 initiale est BMF_CLEAR, page 1 copie l'original. Les écritures
Line, Quad, Fill/Clear, Bob Blit et Image Region marquent conservativement les
lignes concernées avant dessin. Image Draw intégral marque toute la page
(ses dimensions ne sont pas connues par le wrapper). Capture Bob, palette et
PF2 ne modifient pas les lignes PF1 ; autres commandes de dessin refusées
par le routeur DPF existant. Un clear zéro réussi sur toute la largeur
permet d'établir l'égalité des lignes avec le front ou l'autre page connue zéro.
Les différences de contenus non nuls identiques ne sont pas détectées :
conservateur, aucune comparaison coûteuse de pixels.

Avant WaitBOVP, construire jusqu'à quatre bandes disjointes de lignes.
Plus de quatre ou métadonnées indisponibles : full-copy R3 sans plafond de
résolution ajouté. Chaque BltBitMap copie la largeur logique, tous les plans
physiques (padding compris), WaitBlit puis contrôle du nombre de plans.
Aucun DMA de copie si aucune différence possible ; la cadence et les deux
témoins R4 restent. Après témoin final valide seulement, propager les écarts
possibles à l'autre page, valider la page publiée et basculer la parité.
Sur incertitude, conserver l'état scellé R4 et les allocations.
PF2 one-shot et mono-PF inchangés. Pas de nouvelle limite 320x256/4+4.

### Gate A locale

[Preuve](evidence/HWARF_DPF2E_GATE_A_2026-12-27.TXT) : double build identique,
32 Open/Close, 32 cycles mixed-depth (16 couples 1..4 x 2 liaisons),
géométries 81x69, 320x256, 641x400, 2 cycles interlace/initial/edge.
Oracle pixel indépendant sur chaque Swap (front exact par rapport à la
page logique, y compris derniers bits de largeur impaire). Vérifie
Line DMA et CPU, Quad, Fill, Clear, Bob et AGAPIC, absence de copie,
bandes disjointes, repli fragmentation et allocation, canaries,
refus parcellaire DMA et témoin post copie. CI inclut ce gate et les
prédécesseurs. OS/DMA modélisés, pas de mesure de performance réelle.

### Banc unique de test

`tests/proto/hwarf_dpf2e/HWARF_DPF2E_TEST.asc` SHA256
`1d7fe551e37aa78e92327ac85711f0412aa692c68dd6878ebdd8444bac93c46e`.
Même ABK privées `HWARF_LOGO4.ABK` et `HWARF_SCROLL4.ABK` déjà utilisées,
même profil A1200 PAL 68020 cycle-exact noJIT. Installer uniquement dans
l'environnement de test, relancer AMOS et Merge ASCII.
300 statiques, 200 scrolls, 200 quad+scroll avec clear partiel (DPF2C).
Bouger la souris sans clic. Les journaux sont écrits après le chrono
et le Close sur le disque du programme ; ERR 0, STAGE 60, CLOSE_RETURNED 1,
RESULT 1 attendus, compteurs 300/200/200. Comparer les ticks au DPF2C.
Pas de sonde raster, pas de musique. B/C/D à établir.
Estimation du volume à copier au régime stabilisé (320x256) :
scroll 8/256 lignes, quad+scroll jusqu'à 139/256 lignes dans ce banc,
sous réserve des écarts accumulés. Ce ne sont pas des gains FPS mesurés.

Active alpha.36R3, LAST_GOOD alpha.28, banc courant et assets privés intacts.
Aucune promotion.


### Retour DPF2E — Runtime, 27/12/2026

[Journal original](evidence/HWARF_DPF2E_RUNTIME_2026-12-27.TXT),
SHA256 `d29666afe63ac3428d2f242b10b273fba6b2e8766bc053930ab870c6f9e4dd28`.
SOURCE_TAG HWARF_DPF2E_PARTIAL_V1, PRG_STATE 1, ERR0, STAGE60,
CLOSE_RETURNED1, RESULT1 ; 300/200/200 itérations attendues.
CI commit 1b608a4 : 4/4 SUCCESS (52161220808, 52161220794,
52161220805, 52161220814).

| Phase | Itérations | DPF2C Runtime ticks | DPF2E Runtime ticks | DPF2E FPS PAL | Gain débit |
|---|---:|---:|---:|---:|---:|
| Statique | 300 | 602 | 600 | 25,00 | +0,33 % |
| Scroll | 200 | 460 | 201 | 49,75 | +128,86 % |
| Quad+scroll clear partiel | 200 | 618,5 (moyenne B1/B2) | 599 | 16,69 | +3,26 % |

Résultat fonctionnel B sur le périmètre du journal. Pas de nouvelle
confirmation visuelle explicite, profil exact non encodé dans le log,
C/D non exécutées. Le scroll seul atteint pratiquement la cadence
PAL ; le combiné reste à ~60 ms/itération, gain limité. Ne pas
attribuer ce coût à un composant unique sans nouvelle mesure.
NEXT : même ASC et Lib candidate en Compiler, contrôle visuel souris
et retour journal ; comparer clear partiel DPF2C compilé. Aucun
changement de code ni activation. Active alpha.36R3 / LAST_GOOD
alpha.28 / ASC courant inchangés.


### Retour DPF2E — Compiler, 27/12/2026

[Journal original](evidence/HWARF_DPF2E_COMPILED_2026-12-27.TXT),
SHA256 `4946bae7ca7c38e572ee1e1dc3c1c8a6e3930da58181c2d7e810a37b5a1c6943`.
PRG_STATE -1, SOURCE_TAG HWARF_DPF2E_PARTIAL_V1, ERR0, STAGE60,
CLOSE_RETURNED1, RESULT1. Retour visuel explicite auteur : « non pas de
corruption », en réponse au contrôle souris. Profil demandé 68020
cycle-exact noJIT ; non encodé dans les journaux. Gate B/C fonctionnelles
sur ce banc, visuel confirmé auteur ; Gate D non exécutée.

| Phase | Itérations | DPF2C Compiler ticks | DPF2E Compiler ticks | DPF2E FPS PAL | Gain débit |
|---|---:|---:|---:|---:|---:|
| Statique | 300 | 602 | 601 | 24,96 | +0,17 % |
| Scroll | 200 | 402 | 201 | 49,75 | +100,00 % |
| Quad+scroll clear partiel | 200 | 603,5 (moyenne B1/B2) | 599 | 16,69 | +0,75 % |

Le Runtime et le Compiler DPF2E ont exactement les mêmes temps en scroll
et quad+scroll. Le palier 50/3 FPS du combiné suggère une contrainte de
cadence/charge totale, pas une preuve de cause unique. Le gain de
publication partielle est démontré pour le scroll ; l'objectif démo
scroll 50 et cube 25 simultanés reste à atteindre.

Proposition DPF2F (à autoriser séparément) : garder DPF2E comme référence
stable et réduire la largeur des bandes PF1 copiées par suivi conservateur
des bornes horizontales par ligne et page (ou rectangles équivalents),
avec fusion et repli intégral des cas non prouvés. Marquer chaque route
de dessin, conserver cohérence page/front, clipping, profondeurs,
WaitBlit et témoins R4. À comparer à la DPF2E exacte ; ne pas promettre
25 FPS sans mesure. Aucun code F ni promotion automatique.


### DPF2F — publication PF1 rectangulaire (27/12/2026)

Accord auteur : DPF2F sur DPF2E exacte, main uniquement, sans activation.
Chaque page détachée possède un intervalle X conservateur par groupe de
16 lignes, indépendant des flags Y exacts DPF2E. Alignement X extérieur
sur 16 pixels, clipping à la largeur logique, dimensions LONG.
Mémoire publique CPU facultative, 16 octets par groupe (256 octets pour
320x256), contexte privé 744 octets. Pas de nouvelle limite de résolution
ni de profondeur ; aucun token ajouté. Les deux Lib_Empty finaux sont
conservés, seule l'unité AP20 274 change. Les routes ligne, quad,
fill/clear, Bob (largeur en pixels, non stride) et image region/full
marquent avant écriture. PF2 non modifié. E conserve les preuves zéro.
Au plus quatre bandes Y avec union X du groupe ; fragmentation => copie
intégrale ; échec allocation X => E ; échec allocation Y => R3.
Les copies restent strictement synchrones, même BitMap front, même masque
de plans, WaitBlit par copie, mêmes témoins R4 et parité. Les intervalles
sont propagés et effacés seulement après succès et témoin final (une
borne inconnue peut être élargie préventivement avant copie).
Les bornes sont conservatrices : elles peuvent accumuler les écarts,
et le coût CPU supplémentaire peut annuler le gain DMA. Aucun gain FPS
affirmé avant mesure.

Gate A locale PASS : [preuve](evidence/HWARF_DPF2F_GATE_A_2026-12-27.TXT).
32 ouvertures/fermetures, 32 cycles combinés des profondeurs PF1/PF2 1..4,
81x69, 320x256, 641x400, deux dispositions AP20 ; 2 cycles interlace/initial/edge,
ligne/quad, Bob négatif clippé, image crop/full, bord droit impair,
intervalles disjoints et mouvements alternés, absence de copie,
fragmentation, échec des deux allocations et fautes DMA/témoin collantes.
Oracle indépendant des pixels du front et des bits de padding. Preflight
AMOS statique PASS, politiques 9/9 et 19/19. VASM projet, build reproductible
242768 octets SHA256 `405d532bd05dcb6f6046d364a53bc794224439a03cb25a1126f16c0494069ad7`.
Parent E exact vérifié. Lib privée, pas d'artefact binaire dans Git.
Active alpha.36R3, LAST_GOOD alpha.28 et ASC courant protégés.

Banc : [HWARF_DPF2F_TEST.asc](../tests/proto/hwarf_dpf2f/HWARF_DPF2F_TEST.asc),
mêmes assets privés et charge que E (seuls identifiants changés).
A1200 PAL 68020 cycle-exact noJIT, Runtime puis Compiler si stable,
bouger la souris sans clic. Comparer ticks 600/201/599 (E Runtime)
et 601/201/599 (E Compiler), cible 400 ticks max pour 200 quad+scroll
à 25 FPS, sans régression de scroll 50 FPS. Journaux HDD après Close.
CI étendue ; B/C/D et performance réelle restent à établir.


### Retour DPF2F — Runtime et Compiler (27/12/2026)

[Journaux Runtime](evidence/HWARF_DPF2F_RUNTIME_2026-12-27.TXT) et
[Compiler](evidence/HWARF_DPF2F_COMPILED_2026-12-27.TXT) originaux.
SHA256 respectifs `64164d919f23ef837a604bc713f6ae9831514a73fa5b63f1555b5eb57d4dd09b`
et `9e2e44fbe93917db5d6561fa5db89485d23f34ec24ae00307f6f0fa60830b8d0`.
SOURCE_TAG HWARF_DPF2F_PARTIAL_V1, PRG_STATE 1 / -1, ERR0, STAGE60,
CLOSE_RETURNED1, RESULT1, 700 itérations par mode. Auteur : « pas de
corruption graphique » en Compiler. Profil demandé A1200 PAL 68020
cycle-exact noJIT, non encodé dans les journaux. Gates B Runtime et C
fonctionnelles sur ce scénario, visuel Compiler confirmé ; D non testée.
CI 116b79f 4/4 SUCCESS (52163019913, 52163019907, 52163019916, 52163019909).

| Phase | Itérations | F Runtime ticks | F Runtime FPS | F Compiler ticks | F Compiler FPS | Gain Compiler vs E |
|---|---:|---:|---:|---:|---:|---:|
| Statique | 300 | 301 | 49,83 | 301 | 49,83 | +99,67 % |
| Scroll | 200 | 201 | 49,75 | 201 | 49,75 | 0 % |
| Quad+scroll | 200 | 556 | 17,99 | 515 | 19,42 | +16,31 % |

DPF2F est la référence privée stable. Accord auteur pour DPF2G sur F,
ciblant le coût du Quad et l'effacement, sans toucher au scroll ni
affaiblir la sécurité DMA. 400 ticks visés / 200 frames (25 FPS) ;
aucun engagement de performance avant essai. Active alpha.36R3 et
LAST_GOOD alpha.28 protégées ; aucune promotion.


### DPF2G — Quad opaque, écritures directes des spans intérieurs (27/12/2026)

Parent DPF2F qualifié exact, SHA256 405d532bd05dcb6f6046d364a53bc794224439a03cb25a1126f16c0494069ad7.
Audit : le moteur P2 utilise BFINS pour les quatre plans, même pour des
blocs pleins de 32 bits. Les accès lecture-modification-écriture sont
inutiles pour les pixels intérieurs opaques. DPF2G conserve le parcours
des arêtes, le clipping, les vérifications, la sémantique du pen et le
masquage des bords. Pour un span >=48 pixels sur BitMap physique 4 plans,
aligne au mot, préserve la tête via BFINS, écrit les blocs pleins par
MOVE.L/MOVE.W et masque la queue via BFINS. Aucun scratch, aucune nouvelle
limite de résolution/profondeur ; les autres profondeurs et spans courts
gardent F. Le seuil 48 est un choix conservateur à mesurer.
RectFill/SetRast restent inchangés : pas de suppression de WaitBlit
avant les écritures CPU ni après une opération Gfx ; aucune hypothèse de
fin DMA basée sur le VBL. Publication DPF2F et scroll inchangés.
Le coût réel du clear n'est pas isolé ici.

Profil CPU modélisé de 20 quads du banc 320x256 (oracle pixel, mêmes pens,
WinUAE non exécuté ici) :

| Compteur | F | G | Réduction |
|---|---:|---:|---:|
| Instructions natives | 357380 | 351893 | 1,54 % |
| Octets lus dans plans (hooks CPU) | 219796 | 33036 | 84,97 % |
| Octets écrits dans plans (hooks CPU) | 219796 | 132476 | 39,73 % |

Ces comptes de hooks Unicorn ne sont ni cycles 68020 réels ni trafic
bus Chip mesuré ; pas une prédiction FPS, ni un profil de frame entière.
Gate A locale PASS : [preuve](evidence/HWARF_DPF2G_GATE_A_2026-12-27.TXT).
1168 cas frontières/alignement/pens, 138 cas clipping, 160 appels
matrice profondeur 1..8, 1452 appels oracle dont 988 faces cube, 144
quads larges AP20 sur les deux PF et deux dispositions,
régression F entière (32 Open/Close, 32 mixed-depth, replis/fautes).
Deux builds reproductibles, 242952 octets,
SHA256 `619c841a0cd2151819ea3615577ff6c92141052082a39319ed4de59c6f937c48`.
Tokens et les deux Lib_Empty finaux exacts ; seule unité 274 modifiée.
Preflight ASC PASS, politiques 9/9 et 19/19.
Banc [HWARF_DPF2G_TEST.asc](../tests/proto/hwarf_dpf2g/HWARF_DPF2G_TEST.asc) :
même charge et assets privés que F, seuls identifiants changés. Tester
Runtime puis Compiler sous A1200 PAL 68020 cycle-exact noJIT, souris
mobile ; F 301/201/556 ticks Runtime, 301/201/515 Compiler. Cible 400
ticks combiné, non atteinte/mesurée par G à ce stade. B/C/D à établir,
CI étendue, Lib privée ; active alpha.36R3 / LAST_GOOD alpha.28 protégées.

## DPF2G — 2026-12-27 : validation et promotion autorisée

Binaire exact : 242952 octets, SHA256 `619c841a0cd2151819ea3615577ff6c92141052082a39319ed4de59c6f937c48`. A : CI 4/4 PASS sur b0f3c1001ec1daa95e706f6838617014b35474ed. B/C : retour auteur sans corruption graphique pour le banc partiel, ERR=0, STAGE=60, CLOSE_RETURNED=1, RESULT=1. D non testée.

| Phase | Runtime PAL | Compiler PAL |
|---|---:|---:|
| 300 swaps statiques | 301 ticks, 49.83/s | 301 ticks, 49.83/s |
| 200 scrolls | 201 ticks, 49.75/s | 201 ticks, 49.75/s |
| 200 quad + scroll | 535 ticks, 18.69/s | 409 ticks, 24.45/s |

Compiler DPF2F 515 ticks -> DPF2G 409 ticks (+25.9% débit). Journaux bruts : [B](evidence/HWARF_DPF2G_RUNTIME_2026-12-27.TXT), [C](evidence/HWARF_DPF2G_COMPILED_2026-12-27.TXT). Autorisation explicite de remplacer uniquement dist/AMOSPro_AGA.Lib par la DPF2G exacte. LAST_GOOD alpha.28 et ASC Mixed Depth inchangés. Ancienne R3 demeure dans l'historique Git.

## HWARF DPF V1 — historique, remplacé par V8-DPF (mauvaise base V6)

Source : [HWARF_INTRO_DPF_V1.asc](../tests/proto/hwarf_cracktro/HWARF_INTRO_DPF_V1.asc). PF2 16 couleurs logo fixe, PF1 16 couleurs cube et scroll. Deux pages PF1, effacement borné à l'ancienne boîte du cube, scroll avec atlas/Bob natif, horloge PAL (1 px/tick, pose cube toutes les deux ticks), fondus palette hors boucle. Les ressources privées existantes restent à côté du programme; MOD facultatif. Pas de Cls ni d'écran par défaut requis. Test 68020 cycle exact noJIT, Runtime puis Compiler frais (avec et sans Include Error Messages et Create Default Screen). Bouger la souris, vérifier le passage derrière le logo, le texte, les fondus et la sortie clic gauche. Vitesse réelle à mesurer, 50/25 objectif non acquis. Le scroll est encore un atlas préparé, non éditable directement dans l'ASC.

## HWARF V8-DPF — reprise sur la source exacte auteur (27/12/2026)

Source de départ fournie : `HWARF_INTRO_A30(1).asc`, SHA256 `8d2ace4c3fd7d17340214774567e0149aa33c116eeca225408acfcefa2ea85ab`. La source à tester est [HWARF_INTRO_DPF_V8.asc](../tests/proto/hwarf_cracktro/HWARF_INTRO_DPF_V8.asc), SHA256 `761dd978fcbf31aacb695ad902f8c02319aad6709471a4eb26e352dcf4a772d2`. Lib active DPF2G inchangée. Aucun ancien atlas imposé : texte et mapping original `_TXT$` / `_ALPHA$` identiques, police 5x8 et génération de pages cycliques V8 conservées, géométrie/cube et progression des effets identiques. Ressources V8 privées à conserver dans le dossier courant : `HWARF_LOGO4.ABK`, `HWARF_PALETTES_V8.ABK`, `HWARF_FONT4.ABK`, `aSenseOfChaos.mod` (AMCAF). PF2 reçoit le logo une seule fois avant le premier swap, PF1 double-buffer cube + scroll, sans Bob de logo. Effacement de la zone cube alignée 96,44,128,132. DPF2G refuse Palette Apply/Fade/Fade To Black en contexte DPF : lecture des 35 slots AGAPAL RGB24 d'origine, Palette Set par pen modifié sur les deux PF, fondus 0->1 (32 pas), 2->18->34 et retour V8, sortie vers 0 (10 pas). Vitesse de l'animation conservée par swap, pas de promesse 50 FPS. Sans Cls, erreur éventuelle journalisée sur disque après retour à AMOS. Préflight strict PASS et contrôle identité du texte / projection / données cube et bornes de pages 1..2048 PASS. B/C non testées pour V8-DPF. L'ancien V1 est obsolète pour le test de la démo complète.
