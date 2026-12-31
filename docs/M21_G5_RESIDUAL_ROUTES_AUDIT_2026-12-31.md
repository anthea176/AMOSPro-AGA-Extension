# M21 G5 — routes résiduelles sur alpha.54G5B2 (31/12/2026)

Audit et proposition uniquement, autorisés par l'auteur ; main, aucun nouveau code natif ni bascule. Base `c9fd8986c0680aae5773761cc8d7161183655a7e`. MC68020/68EC020 minimum. Lib active 266480 octets, SHA256 `8d360bd430d751e0f7c53232c95fd2b2be5d0763185687af633cf0d1984c46f2`, blob `7bfe8506be81fcf2fa38cd15247caea3f5008315`; 126 commandes /127 signatures /283 AP20. LAST_GOOD alpha.28, banc G5B2, Mixed Depth et archives protégés.

## Source et inventaire vérifiés

[Builder](../tools/build_m21_g5b2_in_memory.py) (blob `2f411415c1bf9a8d08ff7f559c1ff1f3b4987890`), [routeur généré](../tools/build_hwarf_dpf1_in_memory.py) (blob `bad6ce71950093595608b69cd5bd29e612a0074b`), [gate group](../src/native/m21/M21_ALPHA36_GROUP_GATE_MC68020.s), [make_routes](../tools/build_m21_alpha36_public_in_memory.py), [G5B1](../src/native/m21/M21_G5B1_OBJECTS_MC68020.s), [G5B2](../src/native/m21/M21_G5B2_RENDER_MC68020.s) : octets locaux vérifiés contre main. Table 123 clés groupe 280, base 1398, entrée 8 octets (clé et cible relative signée). Inventaire contrôlé sur l'image de SHA exact, confirmé par les refus source du builder. En mono-PF sans owner DPF, chemin historique inchangé. En DPF les fonctions ci-dessous aboutissent au refus générique D2/D3=0, les instructions consomment les arguments sans opération ; ce n'est pas une collision négative valide ni la vraie sentinelle -32769 des getters hérités.

| API (token réel) | Signature AP20 | Stub | Clé groupe/offset | Cible groupe 280 (décimal) |
|---|---|---:|---|---:|
| aga hotspot hit | `00,0,0,0,0,0` | 59 | `0092315A` | 1302 |
| aga rect overlap | `00,0,0,0,0,0,0,0` | 61 | `009231C2` | 1322 |
| aga bob priority | `00` | 225 | `00FA82FE` | 1276 |
| aga limit bob | `00,0,0,0,0` | 227 | `00FA850C` | 1292 |
| aga del bob | `00,0,0` | 232 | `00FA868E` | 1362 |
| aga ins bob | `00,0,0,0,0` | 234 | `00FA86BC` | 1292 |
| aga bob col | `00,0,0` | 236 | `00FAA4C6` | 1362 |
| aga bob flip | `00,0` | 238 | `00FAA624` | 1352 |
| aga bob planes | `00,0` | 240 | `00FABC52` | 1352 |
| aga bob auto update | `00` | 242 | `00FABD1A` | 1276 |
| aga sprite bank | `I0` | 168 | `00CB0000` | 1372 |
| get aga sprite | `I0,0,0,0,0,0` | 170 | `00CB0008` | 1386 |
| aga sprite | `00,0,0,0` | 172 | `00CB18E0` | 1282 |
| aga sprite | `00,0,0,0,0` | 178 | `00CB18EC` | 1292 |
| aga sprite off | `00` | 174 | `00CB18E4` | 1276 |
| aga sprite bank free | `00` | 176 | `00CB18E8` | 1276 |
| aga sprite playfield | `00` | 257 | `01020000` | 1276 |
| aga x sprite | `00` | 180 | `00CB18F0` | 1276 |
| aga y sprite | `00` | 182 | `00CB18F4` | 1276 |
| aga i sprite | `00` | 184 | `00CB18F8` | 1276 |
| aga sprite layer | `00` | 186 | `00CB18FC` | 1276 |
| aga sprite hotspot | `00,0,0` | 188 | `00CB1900` | 1362 |
| aga del sprite | `00,0` | 190 | `00CB7038` | 1352 |
| aga ins sprite | `00,0,0,0` | 192 | `00CB703C` | 1282 |
| aga sprite palette | `00,0` | 194 | `00CB7040` | 1352 |
| aga sprite flip | `00,0` | 196 | `00CB78C8` | 1352 |
| aga limit sprite | `00,0,0,0,0` | 198 | `00CB78CC` | 1292 |
| aga sprite col | `00,0,0` | 200 | `00CB78D0` | 1362 |
| aga sprite bob col | `00,0,0` | 202 | `00CB7F90` | 1362 |

**Bobs : 8 routes restantes** (priorité, limite, Del, Ins, Col, Flip, Planes, Auto Update). 15 signatures Bob/Get/Mask/Batch déjà routées (G3D, HWARF et G5A/B) : Batch, Bank, Get, Make Mask, No Mask, Blit, Bob, Off, Draw, Clear, Update, Bank Free, X/Y/I. Le scénario G5B2 valide Draw/Clear/Update PF1, mais ne valide pas les huit routes restantes. **Sprites : 19 signatures / 18 noms**, incluant deux surcharges Show, entièrement refusées. **Deux utilitaires géométriques** Hotspot Hit / Rect Overlap également refusés, à auditer à part comme calculs purs (pas de collision objet).

## Découpage proposé (pas d'autorisation de coder)

### G5B3a — priorité et limites des Bobs (premier sous-lot)

- Préserver les modes 0..3 du mono-PF : ordre ID croissant/décroissant ou Y logique puis ID, back-to-front. Mode 0 par défaut ; réglage sans dessin. Limites globales et par ID, demi-ouvertes, quatre zéros pour effacer. 64 objets, PF1 DB uniquement, pas de changement PF2 ; métadonnées valides indépendantes de la page, prise en compte lors du prochain Draw/Update, aucun changement de snapshot READY ni de Swap. Proposition : exiger owner live, PF1 sélectionné pour configuration, valider rectangle et ID avant mutation ; décider explicitement si la configuration d'un ID inactif est permise après revue du contrat historique.
- Conserver les deux snapshots par page G5B2 et sa machine CLEAN/READY/poison. Recalculer union à partir des rectangles réellement clippés ; conserver séparation mise à jour logique / peinture. Trier des indices temporaires (pas des slots), stable/déterministe, pas de tri à chaque pixel.
- Budget préliminaire non mesuré : +1040 o CPU pour 65 rectangles de quatre LONG, +4 o mode, +64 o indices temporaires maximum si tableau octets distinct ; +0,8–2,0 Kio code, 0 Chip fixe supplémentaire. Réserve groupe 280 actuelle 16948 o ; vérifier PC16 et taille réelle à la build. Coût CPU : 64 clips et tri borné (tri insertion pire cas 2016 comparaisons) par composition non mesuré. Le snapshot Chip peut diminuer si clip réduit l'union.
- Tests A : quatre modes ordre exact, Y égaux, coordonnées extrêmes, limites globales/per-ID/effacement, tout hors écran, 64 slots, masques, différents couples de profondeurs, refus sans mutation, anciens snapshots après modification de limite, deux pages, poison, absence de nouveau token, ABI/AP20 et mono-PF exact. B/C : quatre scènes chevauchantes, changements de priorité/limites, aucun résidu et deltas mémoire ; C sans Include Error Messages. D/timing séparés.

### G5B3b — Planes et Flip
Masque de destination par slot, valeur par défaut 255 ; 0 conserve tout, collision indépendante ; vérifier le painter privé et le clipping avant de choisir l'implémentation. Flip H/V/HV exige un cache variante Chip avec identité/epoch, orientation du hotspot si supportée par le format ; ne pas toucher aux AGBO d'origine. Estimation owner +128 à 256 o selon layout, code +1–3 Kio, Chip variable selon dimensions et variantes : budget à mesurer et définir avant implémentation. Tests plans préservés, opacité pen 0, variantes non aliasées, ABA, clipping non-aligné, allocation échouée, nettoyage, 64 objets, deux pages.

### G5B3c — collision et auto-update
Collision rect/mask exact sur les géométries orientées/clippées du lot précédent, -1 invalide, 0 distinct de refus, 1 hit. Auto-update : uniquement composition de la page CLEAN avant Swap réel ; ne jamais repeindre READY ; conserver le refus sur poison et retry sans double présentation, mode 0 par défaut. Budget indicatif +1–3 Kio, CPU de composition ajouté sur Swap, pas de Chip fixe hors snapshot/variantes ; valider sur exact source. Tests bornes, même ID/invalidité, transparence, croisement, swap non sûr, retry et fermeture.

### G5B3d — édition AGBO Del/Ins
Transaction de banque, stable ID, rollback d'allocation et notification epoch ; ne pas importer le State mono-PF. READY garde son snapshot même si la source est modifiée, mais l'édition doit respecter le contrat refus READY/dirty ; inspection des notifications et cache par propriétaire. Coût et architecture à établir séparément sur les émetteurs source AGBO, avant toute écriture.

### G5C — sprites matériels (étude séparée)
1. Banque AGSP (Select/Get/Del/Ins/Palette/Hotspot) : distinguer opérations purement banque, sélection et capture PF ; conserver les contraintes AGSP et les sentinelles. 2. Show/Off/Free/getters/Layer/Flip/Limit sur propriétaire DPF, coopération graphics.library V39+, aucun canal 0 ni vol de canal système, allocations Chip, modes largeur 16/32/64, sécurité migration, cleanup. 3. Sprite Col et Sprite Bob Col, sur géométrie effectivement publiée ; Sprite Playfield et priorités PF1/PF2 coordonnés avec G6 (le contrat mono-PF refuse actuellement DPF). Vérifier Autodocs, BPLCON2/3/4, palette RGB24 et ownership Copper ; pas de correction matérielle avant étude et accord. Aucune estimation mémoire fiable à ce stade : budgets AGSP/Chip et coûts CPU à établir par sous-lot. Tests A oracles CPU/OS mock, B/C visuel deux PF, sprite simple/attaché, clipping, couleur, priorité, fermeture, D Amiga réel nécessaire pour qualification matérielle.

## Conclusion
G5B2 fonctionnellement clos, G5 global **non clos**. Prochaine décision : approuver G5B3a uniquement ; avant écriture native, relire contrats mono-PF/DPF et confirmer le delta détaillé. Aucun nouveau token, version, Lib, ASC, archive ou changement LAST_GOOD par cet audit.
