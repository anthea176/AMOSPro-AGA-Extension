# S2i — édition transactionnelle des banques AGSP (cible alpha.7)

29/11/2026 — chantier engagé après S2h A/B/C PASS V40.24 et rendu confirmé. [Preuves S2h](M19_S2H_NATIVE_BC_2026-11-29.md). Parent exact alpha.6, Lib SHA256 c7004a2f9b59b8c6ee4fab612ca900857447f564b0d33f9b1c4eba17e9a83c87 ; [builder autoritatif](../tools/build_m19_s2h_in_memory.py), blob 68349a445cee8faff9f186cc47b41874b047ad5e, source MC68020 minimum. Alpha.6 reste installable ; LAST_GOOD et archives protégées.

## Contrat de travail (signatures candidates, non disponibles en AMOS)

Les opérations s'inspirent des Bobs (ID stables, insertion transparente, intervalle inclusif), mais s'appliquent à la banque AGSP sélectionnée par Aga Sprite Bank, comme Sprite Hotspot. Le format AGSP v1 est inchangé.

| Fonction proposée | Comportement |
| --- | --- |
| Aga Del Sprite(First,Last) | Supprime les ID présents dans l'intervalle inclusif 1..4096. Aucun décalage des survivants. Renvoie 1 si au moins une image supprimée, 0 si refus/aucune correspondance. Supprimer la dernière laisse l'en-tête vide valide. |
| Aga Ins Sprite(Image,W,H,Depth) | Insère une image transparente à un ID libre, W=16/32/64, H=1..256, Depth=2 ou 4. Hotspot 0, 0 opaques, palette locale nulle. 1/0 ; aucun écrasement. Une image 4 plans vide est un emplacement de banque : le Show alpha.6 refuse un 4 plans avec moins de 4 opaques, donc remplir avec une capture appropriée avant affichage. |
| Aga Sprite Palette(Image,Pen) | Lecture RGB24 locale, Pen=0..15, -1 sur absence, argument/contexte invalide. Pen 0 et entrées inutilisées = 0 ; le noir opaque est possible, ne pas confondre couleur et transparence. Aucun ColorMap ni Copper modifié. |

Décisions de conception : sélection implicite plutôt que numéro de banque explicite ; insertion vide à ID libre, pas de duplication/renumérotation ; mutations refusées dès qu'un registre Sprite v9 existe (même étranger/pending), sans arrêt implicite de DMA. Lecture palette possible sans mutation sur un snapshot valide, y compris en présence d'objets actifs ; l'accès doit être résolu et revalidé avant lecture. L'oracle n'émule pas la mémoire native et l'exception Python modélise un refus ; les retours AMOS candidats sont désormais implémentés dans le noyau source P1, à qualifier.

## P0 — oracle hôte

- [Modèle](../tools/m19_s2i_agsp_edit.py) : utilise le codec AGSP v1 exact, génération +1 une fois par édition, max 4096 images / 16 Mio, pas de mutation du payload original, refus génération saturée, reconstruction triée et validation complète.
- [Banc](../tools/test_m19_s2i_agsp_edit.py) : 12 tests (géométries, trous d'ID, refus, corruption, génération, RGB24, sauvegarde/relecture de l'enveloppe hôte).
- [CI dédiée](../.github/workflows/m19-s2i-agsp-edit-host.yml) : codec hérité + oracle. [Exécution PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46249116877) du commit 4501ec9.

## P1 — implémentation native source-only

1. Réutiliser les sources `M19_S1P1I_BANK_GUARDS_MC68020.s`, `M19_S1P1I_AGSP_BANK_COMMIT_MC68020.s`, `M19_S1P1C_AGSP_VALIDATE_MC68020.s` et la garde `s2h_no_registry`. Ne pas dériver du désassemblage. Le résolveur d'image Show alpha.6 rejette certaines images 4 plans vides ; la lecture palette et l'édition doivent utiliser le résolveur de banque, indépendant des contraintes d'affichage.
2. Repacker privé MC68020 : calcul préalable du nombre d'entrées et de la taille, validation bornée, stage distinct, reconstruction des offsets + copie exacte des pixels/palettes/hotspots survivants. Ne pas utiliser le repacker de capture inchangé pour les inserts 4 plans vides : il déduit la profondeur du nombre de couleurs.
3. Revalider propriétaire, sélection, snapshot (ptr/length/generation/flags), registre absent et nouveau payload avant publication. Utiliser la transaction AMOS Lst.Cree/Bnk.Change/Lst.Del déjà qualifiée. Refuser sans écriture en cas d'échec avant publication ; libérer le stage seul, ne jamais libérer un cache référencé. Tester allocation impossible, changement de snapshot et refus registre.
4. Intégrer l'API dans un nouvel overlay opt-in ou îlot, sans toucher à l'UNIT142 (65062 octets, 472 libres) ni au moteur qualifié si possible. Conserver les anciennes signatures, tester deux layouts et réserve PC16 16384 octets ; déterminer le nombre AP20 par le vrai builder, pas par anticipation.
5. Gate A complète de la candidate + une seule campagne future visuelle : insertion, capture et lecture RGB24, suppression trous et dernière image, refus actifs, Save/Load AMOS réel, réaffichage, fermeture. B/C et D distinctes ; aucune livraison avant les preuves exigées.

## Livraison source P1

**29/11/2026 — S2i P1 source-only engagé après accord auteur « ok go ».** Oracle hôte P0 [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46249116877). Noyau natif MC68020 append-only dans l'îlot Sprite v9, trois fonctions candidates Del Sprite, Ins Sprite, Sprite Palette ; builder alpha.7 et banc CPU ciblé en deux layouts. Parent alpha.6 exact (164988 octets, SHA256 `c7004a2f9b59b8c6ee4fab612ca900857447f564b0d33f9b1c4eba17e9a83c87`). Objectifs 114 noms / 115 signatures / 240 AP20 ; UNIT142 et code natif hérité byte-identiques exigés, registre v9 inchangé. Nouvelle CI ciblée à relever ; aucun binaire alpha.7 livré, Gates A complète/B/C/D non acquises. Alpha.6 active, ASC/ABK, LAST_GOOD et archives inchangés.

- [Noyau natif S2i](../src/native/m19_s2/M19_S2I_AGSP_EDIT_MC68020.s) : plan de reconstruction, buffer privé de taille exacte, ID triés, copies intégrales des données survivantes, lecture RGB24 sans acquisition DMA. Uniquement la banque AGSP sélectionnée ; contexte et sélection vérifiés. Taille totale au plus 16 Mio, génération saturée refusée.
- [Émetteur du commit gardé](../tools/m19_s2i_bank_edit_source.py) : variante isolée de la transaction P1i autoritative, contrôle supplémentaire du contexte/registre après Lst.Cree ; le publisher historique reste intact. L'édition est synchrone dans la tâche AMOS propriétaire, pas une garantie contre un Poke arbitraire ou un accès concurrent non contractuel.
- [Builder alpha.7](../tools/build_m19_s2i_in_memory.py) : extension du builder S2d par option bank_edit, uniquement après reconstruction et vérification de l'alpha.6 exacte. 3 entrées supplémentaires et assertion de préservation de toutes les unités héritées (hors remappage numérique AP20 nécessaire). Aucune écriture dans dist/ ; réserve PC16 de 16 Kio exigée.
- [Tests CPU](../tools/test_m19_s2i_native_gate_a.py) : oracles payload octet par octet, géométries et V39/V40 modélisées, palette en présence de Sprite, conservation des banques étrangères et du flag Chip, suppression totale, échecs d'allocation, modification tardive de génération/propriétaire/registre et réaffichage.
- [CI ciblée](../.github/workflows/m19-s2i-native-bank-edit-gate-a.yml) : link double reconstruction, runtime et compiled (modèles de placement AP20, pas AMOS natif). Les trois empreintes de build seront comparées au relevé. Les 11 suites héritées et la future campagne ASC réelle devront ensuite être qualifiées avant activation.

**P0 PASS. P1 écrit, compilation/CI native non encore démontrée.** Pas de test utilisateur intermédiaire. La campagne unique S2i comprendra Save/Load AMOS réel après validation de Gate A. Aucun changement de Lib, ASC actif, ABK ou LAST_GOOD.
