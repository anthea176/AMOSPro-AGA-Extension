# M21-P0 — Matrice exhaustive des routes publiques alpha.28 (lecture seule)

15/12/2026 — audit documentaire du chantier M21. **Aucune modification de code et aucune compatibilité DPF validée**. Source : API effective `README.fr.md` sur `main` au HEAD préparatoire `3379dac50f47a22b184ea8d42f54441fc3c2948f`, recoupée avec les sources/builder cités dans [M21-P0](M21_P0_DUAL_PLAYFIELD_2026-12-15.md).

**Couverture : 119 noms de commandes uniques sur 119 ; 11 familles, zéro doublon, zéro manquant au contrôle de l'inventaire documentaire.** Les 120 signatures du binaire comprennent notamment les surcharges ; les 263 unités AP20 ne correspondent pas à 263 commandes. Cette matrice répertorie l'API publiée, **pas** une preuve que chaque implémentation a été inspectée ligne par ligne ni qu'elle est DPF-compatible.

## Convention des statuts

- `EXISTANT SINGLE-PF` : fonction déjà documentée sur l'écran privé AGA actuel ; **ne pas réinterpréter comme DPF PASS**.
- `P1/P2/P4/P5/P6` : palier où l'adaptateur ou la régression DPF pourra être étudié, pas fonctionnalité livrée.
- `CONSERVER` : aucune modification envisagée sans évidence de dépendance graphique.
- `REFUS DPF PROVISOIRE` : sécurité recommandée dans toute nouvelle entrée DPF tant que le chemin visé n'est pas audité et testé ; ne pas modifier la bibliothèque actuelle.

## Matrice des familles et surfaces

| Famille | Noms | Route alpha.28 / propriété | Décision M21 | Garde critique |
| --- | ---: | --- | --- | --- |
| Cycle écran | 8 | Écran privé, `State` unique, `ScreenBuffer` et Safe/Disp; ouverture/fermeture actuelles single-PF. | P1 ouverture/Close DPF; P4 DB/Swap. `Detect`, `Wait Vbl` et accès usuels conservés tant que contexte inchangé. | Ne pas modifier `Aga Screen Open/Close` ou `Swap` existants; la nouvelle ouverture exige une transaction/état DPF distincts. |
| Primitives / Blitter | 8 | Écriture directe vers back bitmap unique, géométrie écran et contrôle Safe. | P2 : destination PF explicite, depth/stride/clip par surface; garde Safe conservée. Pas de redirection globale avant audit code. | Tous refusés dans le contexte DPF expérimental tant qu'un adaptateur PF ciblé n'a pas passé la validation. |
| Images / blocs / capture | 14 | Mélange de lecture back, import IFF, copie Blitter/CPU, AGPC Chip et formats AGAPIC/AGACBLK. | P2 puis P5/P6 selon chaque format : indépendance du pitch source, profondeur destination et alpha; captures PF explicites. | `Aga Cache Blit` alpha.28 valide **un seul** inactive ScreenBuffer, pas RasInfo.Next; ne pas en déduire une compatibilité DPF. |
| Polices | 3 | Fontes sélectionnées ou BanqueFont; le rendu est effectué par `Aga Text`. | P2 `Aga Text` ciblé PF; sélection des fontes autonome si aucun pointeur framebuffer lié, à vérifier. | Les allocations et le Close de polices demeurent des dépendances de cycle de vie. |
| Palettes | 15 | ColorMap et fonctions RGB32 pilotées par écran, pas deux palettes PF abstraites. | P1 deux bases PF et mires; P2 API des palettes par PF après `VideoControl` et reconstruction vérifiés. | Palette distincte et transparence index0 ne sont pas prouvées sur ModeID étendus; conserver refus HAM/EHB/DPF historiques. |
| Copper | 7 | UCopIns/viewport et listes fusionnées possédées par l'OS. | P5/P6 après écran DPF stabilisé; double PF et priorités à cohabiter avec Copper utilisateur. | Aucun patch direct de Copper actif ni contrôle matériel exclusif. |
| Bobs | 22 | Objets/images AGBO, masque, fond et pages associés au back bitmap single-PF. | P5/P6 : choix PF, parité profondeur/masque, restauration de fond et Safe par page. | `Aga Bob Update` n'implique pas un swap automatique; ne pas partager le registre Bobs single-PF sans preuve. |
| Sprites | 18 | Canaux DMA matériel, registres/Intuition, capture AGSP depuis l'inactif single-PF. | P5/P6 : priorités DPF/sprites, couleurs, ownership, captures PF et fermeture. | `Aga Sprite Playfield` = priorité sprite sur PF unique; **ne crée pas** de deuxième PF. |
| C2P | 6 | Chunky 8 bits, bitmap SDK Chip puis back screen; banque et dimensions vérifiées. | P5/P6 : sortie vers surface PF choisie à profondeur effective; contrainte de représentation des indices. | Aucun C2P 8 plans promis sur chaque PF DPF. Bibliothèque c2p externe selon commande. |
| Banques / métadonnées | 6 | Création/lecture des banques et informations fichiers, généralement sans écriture sur écran. | Voies conservées tant que fonctions réellement indépendantes du contexte; vérification unitaire à P2/P5. | Ne pas associer par défaut banque n, cache ou palette à PF1/PF2. |
| Entrées / diagnostic / géométrie | 12 | Intuition fenêtre/souris/clavier, calculs de zones, diagnostics et cursor liés à l'écran courant. | Conserver le chemin de l'écran privé unique; régression de focus/cursor à P1 et P5/P6. | `Aga Probe` et `Aga Demo` ne constituent pas une API DPF qualifiée. |

## Inventaire complet des 119 commandes documentées

Chaque nom ci-dessous est prélevé de la table publique `README.fr.md` ; aucune nouvelle syntaxe AMOS n'est proposée.

### Cycle écran (8)

`Aga Detect` · `Aga Screen Open` · `Aga Screen Close` · `Aga Double Buffer` · `Aga Swap` · `Aga Wait Vbl` · `Aga Screen Pattern` · `Aga Back Fill`

### Primitives / Blitter (8)

`Aga Blit Copy` · `Aga Blit Fill` · `Aga Blit Clear` · `Aga Text` · `Aga Plot` · `Aga Draw` · `Aga Box` · `Aga Circle`

### Images / blocs / capture (14)

`Aga Iff Load` · `Aga Bank Image Draw` · `Aga Image Region` · `Aga F Icon` · `Aga F Blit` · `Aga Bank Image Capture` · `Aga Image Capture` · `Aga F Icon Capture` · `Aga C Block Capture` · `Aga C Block Draw` · `Aga C Block Restore` · `Aga Image Draw` · `Aga Bob Batch` · `Aga Cache Blit`

### Polices (3)

`Aga Font Select` · `Aga Bank Font Select` · `Aga Font Bank Select`

### Palettes (15)

`Aga Palette Load` · `Aga Palette Set` · `Aga Palette Get` · `Aga Palette Save` · `Aga Bank Palette Init` · `Aga Bank Palette Capture` · `Aga Bank Palette Apply` · `Aga Bank Palette Fade` · `Aga Fade To Black` · `Aga Fade To White` · `Aga Palette Cycle` · `Aga Palette Bank Init` · `Aga Palette Bank Capture` · `Aga Palette Bank Apply` · `Aga Fade To Bank`

### Copper (7)

`Aga Copper Clear` · `Aga Copper Wait` · `Aga Copper RGB` · `Aga Copper Move` · `Aga Copper End` · `Aga Copper On` · `Aga Copper Off`

### Bobs (22)

`Aga Bob Bank` · `Aga Bob Bank Free` · `Get AGA Bob` · `Make AGA Bob Mask` · `No AGA Bob Mask` · `Aga Bob Blit` · `Aga Bob` · `Aga Bob Off` · `Aga Bob Draw` · `Aga Bob Clear` · `Aga Bob Update` · `Aga Bob Priority` · `Aga Limit Bob` · `Aga Del Bob` · `Aga Ins Bob` · `Aga Bob Col` · `Aga Bob Flip` · `Aga Bob Planes` · `Aga Bob Auto Update` · `Aga X Bob` · `Aga Y Bob` · `Aga I Bob`

### Sprites (18)

`Aga Sprite Bank` · `Get AGA Sprite` · `Aga Sprite` · `Aga Sprite Playfield` · `Aga X Sprite` · `Aga Y Sprite` · `Aga I Sprite` · `Aga Sprite Layer` · `Aga Sprite Hotspot` · `Aga Del Sprite` · `Aga Ins Sprite` · `Aga Sprite Palette` · `Aga Sprite Flip` · `Aga Limit Sprite` · `Aga Sprite Col` · `Aga Sprite Bob Col` · `Aga Sprite Off` · `Aga Sprite Bank Free`

### C2P (6)

`Aga Iff To Chunky` · `Aga C2P Open` · `Aga C2P Blit` · `Aga C2P Zoom` · `Aga C2P Convert` · `Aga C2P Close`

### Banques / métadonnées (6)

`Aga Pic Info` · `Aga F Icon Bank Create` · `Aga F Icon Bank Put` · `Aga F Chip Bank Create` · `Aga F Chip Stage` · `Aga Bank Image Info`

### Entrées / diagnostic / géométrie (12)

`Aga Key` · `Aga Wait Key` · `Aga Mouse X` · `Aga Mouse Y` · `Aga Mouse Buttons` · `Aga Mouse Pressed` · `Aga Mouse Released` · `Aga Hotspot Hit` · `Aga Rect Overlap` · `Aga Mouse Cursor` · `Aga Probe` · `Aga Demo`

## Routes de lecture/écriture critiques à auditer dans la source active

| Invariant | Source effective ou preuve actuelle | Test nécessaire avant compatibilité DPF |
| --- | --- | --- |
| `State` et unique écran | `src/native/m19_p2d/M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s` : A5+$1C8, écran à +0, dimensions +12/+16, depth +28. | N'allouer aucune seconde racine implicite ; créer un état DPF privé sans modifier ce schéma historique. |
| Surface inactive / pixel | `tools/m19_g015_agpc_multiplane_emit.py` : `ScreenBuffer` unique, bitmap choisi par index, profondeur et stride réels, Safe. | Aucun pointeur de second `RasInfo` dans ce chemin ; carte de routage PF2 dédiée. |
| Priorité sprite | `src/native/m19_s2/M19_G015_PLAYFIELD_MC68020.s` : observe ViewPort et Copper sur **single-PF** ; modes 0..3. | Ne pas confondre priorité des Sprites et double playfield ; adapter plus tard. |
| Readback / captures | `Aga Image Capture`, `Get AGA Bob`, `Get AGA Sprite`, FICON/AGACBLK ; back actif dans l'API publique. | Source PF, clipping, stride et profondeur explicitement sélectionnés, puis pixels oracle. |
| CPU / Blitter / police | Primitives, C2P, AGPC, AGBO et `Aga Text` utilisent des ressources ou bitmaps privés distincts. | Refus DPF tant que propriété/retours/format et ordre des opérations non qualifiés. |
| Présentation | `Aga Swap`, `Aga Double Buffer` : ScreenBuffer et Safe/Disp single-PF. | `ChangeVPBitMap` vise le premier RasInfo ; un PF fixe + un PF alterné avant tout DB des deux. |
| Palettes | `VideoControl`, ColorMap, `LoadRGB32`, sprites et Copper ont des domaines de palette concurrents. | Déterminer bases, index0, couleurs 0..15/16..31 selon capacités, sans valeur magique. |
| Fermeture | Source R83 Close/Safe + overlays S3 et hooks End du builder exact. | Retirer DPF, restaurer ViewPort/écran, attendre DMA/Blitter, garder les allocations si retour incertain. |

## Règle de non-régression

À P1, le chemin 256 couleurs / single-PF reste totalement inchangé. Pas de nouvelle commande publique, d'ASC actif, de copie `Lib`, de déplacement de tests, de changement de branche ou de promotion `LAST_GOOD` à partir de cette matrice. Une future API PF demandera une approbation séparée, un token AP20 vérifié et des Gates A/B/C dédiées.

**Limite de preuve :** ce document couvre exhaustivement **les noms** du manuel, pas la fermeture transitive de toutes leurs dépendances natives. L'audit fonction par fonction devra être effectué à mesure de l'implémentation avant de déclarer une compatibilité DPF.
