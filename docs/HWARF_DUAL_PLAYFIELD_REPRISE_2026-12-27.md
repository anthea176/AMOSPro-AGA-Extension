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
