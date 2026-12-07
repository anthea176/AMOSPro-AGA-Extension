# M19 S3c — banc Sprite classique annulé

**07/12/2026 — ANNULÉ sur décision de l'auteur.** Ne pas lancer le programme, ne pas demander de test ou de journal. Le source et l'ABK restent inchangés comme archive de préparation, sans exécution native. Priorité : [généralisation de toute l'API](../../../docs/GENERALISATION_API_0_15.md). Les objectifs et le protocole qui suivent sont historiques.

**Statut : PREPARE / source seulement.** Aucune nouvelle Gate B/C ni test matériel réalisés sur cette campagne. Source ASCII dans `SPRITE_S3C.asc` et banque AGSP **strictement identique** au fichier qualifié alpha.14 (`AGSP_HOTSPOT_TEST.ABK`, blob Git `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`). La Lib canonique n'est pas modifiée.

## Objectifs

- Mode AMOS interprété `PRG_STATE=0`, Runtime `1`, compilé `-1` : journal séparé.
- **Six cycles Open/Double Buffer/Close** dans un programme : 2 répétitions de chacune des 3 scènes classiques, 120 images par scène (720 images prévues).
- Scène 1 : six Sprites simples sur canaux 2..7, septième conditionnel sur canal 1 ; déplacement + changement d'image 1/2.
- Scène 2 : trois Sprites attachés 16 couleurs par paire 2/3, 4/5, 6/7 ; changement d'image 7/8.
- Scène 3 : trois Sprites attachés + éventuel septième simple + un Bob persistant AGBO, avec `Aga Bob Auto Update(1)` pendant `Aga Swap`.
- **Mesure en ticks AMOS Timer** du temps de mise à jour des objets (`UPDATE_TICKS`, sans Wait Vbl), du Swap mixte et du temps de scène complet (`WALL_TICKS`, attentes VBL incluses). Pas de prétention à des cycles CPU ou à des FPS déduits.
- Relevé Chip/Fast **avant chargement, après chargement, après chacun des six Close et après effacement des banques et fermeture**. Journal ouvert **après** ces mesures ; pas de biais de la RAM du journal.
- Toute erreur renvoie vers un chemin de nettoyage avant l'ouverture du journal, avec `ERR`, `STAGE`, `LAST_RC` et `CLEAN_ERR`. Refus du canal 1 signalé séparément `POINTER_CONTEXT_REFUSED`, non présenté comme un PASS à sept Sprites.

## Exécution prévue

Cible : AGA, MC68020/68EC020 minimum, `dist/AMOSPro_AGA.Lib` **0.15.0-alpha.14**, PAL 320x256x256, banque 29 AGSP et banque 24 AGBO libres. Les deux fichiers doivent rester **dans le même dossier Amiga**, avec `Dir$` pointant sur ce dossier. Import par **Project > Merge ASCII**. Sur un essai du mode interprété/Runtime/Compiler, conserver le journal RAM correspondant : `M19_S3C_INTERPRETED.TXT`, `M19_S3C_RUNTIME.TXT` ou `M19_S3C_COMPILED.TXT`.

Pour la mesure de référence, sélectionner WinUAE **68020 à 14 MHz, JIT OFF**, chipset AGA, PAL et noter graphics.library, Chip/Fast, modèle et options Compiler. Les données de performance ne sont comparables que sur les mêmes paramètres et avec les mêmes six cycles. Le scénario contient des VBL de présentation **hors de UPDATE_TICKS** ; `WALL_TICKS` est une durée synchronisée et non une vitesse de dessin brute.

**Attendu sous contexte acceptant le canal 1 :** `DONE 6`, `FRAMES 240` pour chaque mode, `S7_OK 4`, `S7_REFUSED 0`, `ERR 0`, `CLEAN_ERR 0`, `RESULT 1`. Les valeurs des ticks et des écarts mémoire restent à **mesurer**, pas à prédire. Un autre contexte OS peut refuser le septième simple proprement sans indiquer une défaillance des six autres.

**Périmètre strict :** pas de mode exclusif, pas de réutilisation canal 0, pas de modification des commandes publiques, pas de S3b, pas de promotion LAST_GOOD. Le test qualifié `tests/current/SPRITE_PUBLIC.asc` et son ABK sont conservés sans changement. La source S3c devient active seulement après préflight et décision distincte ; ne pas déplacer automatiquement le banc courant ni présenter une future CI statique comme une validation Runtime.
