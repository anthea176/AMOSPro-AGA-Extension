# Signal AGA — prompts graphiques

**A demo by ChatGPT**

**Directed by HWARF**

Direction artistique **Amiga demoscene 1994**, chrome bleuté, cyan électrique, fond bleu pétrole presque noir et accents ambre pour les impacts. Visuels originaux. Utiliser le logo maître et la planche de palette comme références lors des générations suivantes. Les images générées servent de sources pour la préparation des assets AGA.

## 1. Logo maître HWARF

> Create a single original 1994 Amiga AGA demoscene wordmark, exactly five clearly legible letters spelling **HWARF**. Wide, heavy, angular custom lettering, front-on orthographic view. Each letter is a distinct solid chrome block, with navy shadow, cyan rim lighting and a narrow white specular edge. One tiny warm amber reflection per letter at most. Keep all five letters on the same baseline, evenly spaced, with gaps wide enough to cut them into separate sprites. Use a simple crisp silhouette and a pure flat black background or transparent alpha. No extra words, no backdrop, no bloom or shadow outside the silhouette, no overlapping letters, no perspective. Make the shape legible when the full word is reduced to roughly 180 × 48 pixels.

**Intégration** — cinq Bobs H/W/A/R/F, même ligne de base. Découpe et points d'ancrage manuels. Palette commune et masque de transparence explicite pour que les noirs internes puissent rester opaques. Export intermédiaire PNG puis capture ou conversion AGBO.

## 2. Fond d'intro Copper

> Design a background for an original 1994 Amiga demo opener. Horizontal navy and cobalt raster bands on a near-black screen, one sharp two-pixel cyan scanline crossing the centre, subtle symmetric amber glow confined to the centre. The bands should feel like an achievable hardware raster effect: broad, clean, flat horizontal colour bands with clear edges. Keep the middle open for a large chrome logo. No typography, particles, gradients between bands, or embedded logo. Compose in a 5:4 frame for a 320 × 256 reconstruction.

**Intégration** — utiliser comme référence de composition. Reproduire les aplats par bandes Copper RGB4, garder le filet central et le logo dans le rendu bitmap.

## 3. Rivière de lumière

> Create a single-frame original Amiga AGA pixel-art scene, 5:4 framing, designed for final 320 × 256. A dark industrial canal runs beneath a giant stone-and-chrome arch in a futuristic city at night. A blue electrical current snakes across the water in horizontal stepped bands. Little groups of amber indicator lights reflect on the canal. The large foreground arch has distinct clean edges so it can be isolated as a separate foreground element. Keep motion areas to the running water and small illuminated signs. Crisp pixel clusters, restrained dither, clear silhouettes, no text, no blur, no logos or UI.

**Intégration** — exporter un décor ILBM 320 × 256 indexé. Réserver des plages contiguës distinctes pour l'eau et les enseignes, par exemple 16–23 et 32–35, puis reprendre les pixels concernés à la main si nécessaire. L'arche doit conserver sa lisibilité si un Sprite passe derrière.

## 4. Portail pour le zoom C2P

> Design one original motionless front-facing portal texture for the centre of an Amiga AGA demoscene zoom. A small black opening at the exact centre surrounded by strong concentric stepped chrome rims, deep indigo, saturated cyan, and a tiny amber highlight on the outer rim. The rings must remain readable at several zoom scales. Crisp pixel-art geometry with clean edges and a sparse ring design. Full 5:4 composition, no frame, no text, no haze, no photographic blur. Central symmetry with several machinings on the ring.

**Intégration** — ILBM 320 × 256, palette indexée et mode PAL compatibles avec le chemin C2P. Prévoir une marge autour du portail pour cadrer le départ du zoom. Tester filtre nearest-neighbour et cadence avant de figer la scène.

## 5. Lettres de greetings

> Design a reference sheet for an original chunky Amiga demoscene scroller font. Use clean angular uppercase lettering with hard pixels and chamfered corners, ice white with a cyan lower half and a dark navy one-pixel outline. A–Z, 0–9, full stop, hyphen, plus and exclamation mark only. Exactly one glyph per equal square cell. Flat frontal view and uniform baseline. Plain transparent or flat black background. No bevel extending beyond a cell. The aim is a readable 16 × 16 base bitmap per character after manual cleanup, designed to move across a dark screen.

**Intégration** — reconstruire la grille 16 × 16 au pixel, vérifier chaque caractère et le pas du scroll, réserver pen 0 au fond transparent. Le bandeau peut utiliser une ligne de texte Topaz pendant la mise au point.

## 6. Carton final et crédits

> Create an original 1994 Amiga AGA demoscene end card with a horizontal cyan scanline going dark and small chrome shards framing the centre. Use the HWARF wordmark reference for material and lighting. Near-black navy, a short white glow in the centre, dark chrome on the sides, one ember amber detail. Leave the centre dark enough for three separately rendered text lines. No embedded lettering, no UI, no signatures, no additional logos. Frame for 320 × 256, strong readability on a CRT.

**Texte ajouté dans AMOS**

- SIGNAL AGA
- A demo by ChatGPT
- Directed by HWARF

## Préparer les fichiers pour AMOS

Conserver les sources PNG, puis contrôler la résolution, la palette et les bords après réduction. Réserver les index avant la conversion pour que le cycle de palette et les Bobs partagent le même plan de couleurs. Mesurer la consommation Chip et afficher chaque asset sous WinUAE après conversion ILBM ou AGBO, avec la bibliothèque retenue pour la scène. Le texte des crédits est posé par le programme pour garantir son orthographe et sa lisibilité.
