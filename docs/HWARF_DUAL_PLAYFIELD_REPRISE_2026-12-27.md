# HWARF — reprise de la démo en Dual Playfield 16/16

Décision auteur du 27/12/2026 : R3 validée, active sur main ; LAST_GOOD
alpha.28 protégé. Reprendre la démo, préserver la version mono-PF V6
et les ressources privées. Profil A1200 PAL 68020 cycle-exact noJIT,
mesures en vrai Compiler. Cible 50 fps texte et 25 fps cube au minimum
(comparaison Sylvain), ambition 50 fps global. Aucun résultat supposé.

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

Étape HWARF-DPF1 : raccorder **les signatures existantes** Bank Image Draw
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
