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
