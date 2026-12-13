# G5 — Cartographie réelle des gardes AGBO dans l'alpha.25 (13/12/2026)

## Conclusion

**L'alpha.25 active contient déjà les corrections G5-P1 et G4 de géométrie Bob.**
La [CI source/ABI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49138258552) est **PASS** (ainsi que la [politique CPU/livraison](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49138258503)).

Le banc [test_m19_g5_alpha25_axis_source_map.py](../tools/test_m19_g5_alpha25_axis_source_map.py) lit la Lib réelle de 199216 octets (SHA256 \`20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12\`) et compare, sans désassembler, les **octets réémis par les sources MC68020 authentifiées** :

- **13 composants source G5-P1**, **37 fenêtres de modification** (36 comparaisons plus une fenêtre painter) : **37/37 déjà généralisées**, **0/37 historiques**. Ces fenêtres correspondent à **117 octets** qui avaient différé entre P11 et G5-P1. Ce sont des **octets déjà présents** dans l'alpha.25, *pas un nouveau patch à appliquer*.
- **Get AGA Bob / G4** : **8 comparaisons de coordonnées et géométrie** à **32767**, aucune des 8 anciennes valeurs **4096**. Vérification source historique P0a → émetteur G4 \`emit_g4_p0a_get_bob\`, dans le même groupe natif **Bob248**.
- **Seul écart directement confirmé par cette enquête** : [modèle de format hôte](../tools/m19_p0a_multi_bob_abk.py), **\`MAX_SIDE=4096\`** dans \`_geometry()\`, utilisé par le validateur et le constructeur de payloads Python. Ce n'est **pas** une preuve qu'un garde natif analogue reste actif. Ainsi \`4097×1×1\` (4097 pixels, 514 octets de données planaires) est **refusé par le modèle hôte** alors qu'il est sous les plafonds de format/capacité retenus.

**Portée** : preuve statique et d'identité des **45 fenêtres ciblées du Bob248** dans la SHA alpha.25, pas un balayage exhaustif de toutes les instructions de la Lib ni une nouvelle Gate B/C. Les anciennes sources génératrices, encore visibles avec des comparaisons \`4096\`, sont des **fournisseurs historiques** : ne pas les assimiler automatiquement à ce qui est installé.

## Matrice des chemins étudiés

| Famille / chemin public desservi | Fournisseurs MC68020 authentifiés | État des fenêtres examinées dans alpha.25 |
| --- | --- | --- |
| **Get AGA Bob**, capture depuis écran AGA | [\`m19_g4_p0a_get_bob_emit.py\`](../tools/m19_g4_p0a_get_bob_emit.py), ancienne source [P0a](../tools/m19_p0a_get_bob_emit.py) | **8/8 G4** (axes/coordonnées 32767). Le **4096** conservé pour l'ID d'image ne doit pas être remplacé. |
| **Make AGA Bob Mask / No AGA Bob Mask** | [\`m19_p0b_masks_emit.py\`](../tools/m19_p0b_masks_emit.py), [\`m19_p0b_mask020_emit.py\`](../tools/m19_p0b_mask020_emit.py) | **4/4 G5** (2 + 2). La profondeur reste 1..8, les IDs 1..4096. |
| **AGBO staging Chip**, nécessaire au dessin | [\`m19_p0c_checked_bank_stage_emit.py\`](../tools/m19_p0c_checked_bank_stage_emit.py) | **2/2 G5**. Les images du répertoire sont validées, y compris les images non utilisées pour le dessin courant. |
| **Résolution d'image et précontrôle de frame** | [\`m19_p0d_bank_image_resolve_emit.py\`](../tools/m19_p0d_bank_image_resolve_emit.py), [\`m19_p0j_frame_image_preflight_emit.py\`](../tools/m19_p0j_frame_image_preflight_emit.py) | **6/6 G5** (3 + 3). La limite d'**ID 4096** reste indépendante des axes. |
| **Dessin sélectionné / banque explicite, painter** | [\`m19_p0d_safe_bank_blit_emit.py\`](../tools/m19_p0d_safe_bank_blit_emit.py), [\`m19_p0j_explicit_safe_draw_emit.py\`](../tools/m19_p0j_explicit_safe_draw_emit.py), [\`m19_p0d_private_blit_emit.py\`](../tools/m19_p0d_private_blit_emit.py) | **9/9 G5** (2 + 2 + 5). Stride physique pair ≤28670, \`BitMap.Rows\` UWORD et marges OS/Blitter préservés. |
| **Hotspot/Flip/Collisions de Bobs** | [\`m19_p1b_hotspot_origin_emit.py\`](../tools/m19_p1b_hotspot_origin_emit.py), [\`m19_p2b_planar_orientation020_emit.py\`](../tools/m19_p2b_planar_orientation020_emit.py), [\`m19_p2a_pair_geometry020_emit.py\`](../tools/m19_p2a_pair_geometry020_emit.py), [\`m19_p2a_collision020_emit.py\`](../tools/m19_p2a_collision020_emit.py) | **14/14 G5** (2 + 2 + 6 + 4). Inclut les sous-routines privées traversées par \`Aga Bob Flip\` / \`Aga Bob Col\`. |
| **Aga Ins Bob**, réécriture du répertoire | [\`m19_p1e_bank_repack_emit.py\`](../tools/m19_p1e_bank_repack_emit.py) | **2/2 G5**, tandis que le nombre d'images reste limité à 4096 et la banque à 16 Mio. |
| **Outil Python d'auteur / validateur ABK** | [\`m19_p0a_multi_bob_abk.py\`](../tools/m19_p0a_multi_bob_abk.py) | **4096 pixels par axe : encore actif côté hôte.** Ce n'est pas une fonction AMOS et il ne reflète pas toute la géométrie déjà installée. |

Le compte des 37 fenêtres G5 est **4 + 2 + 6 + 9 + 14 + 2 = 37**. Les huit de \`Get AGA Bob\` proviennent de G4. La cartographie d'un fournisseur privé à une commande publique est une description de sa famille d'appel, non une nouvelle preuve de chaque entrée API traversée en Runtime.

## Protections qui ne doivent PAS être « corrigées »

- **4096 images/IDs par banque**, **256 banques préparées dans le registre Chip**, **64 Bobs persistants**, Batch indépendant.
- **16777216 octets par banque AGBO**, **4194304 pixels par image**, **2097152 octets de sauvegarde CPU par page B8**.
- **Stride AGBO compact ≤4096 octets**, car \`2 × ceil(32767/16) = 4096\`.
- **Stride destination pair ≤28670** : borne OS/Blitter distincte de la longueur d'un scanline AGBO. \`Rows\` physique UWORD.
- Profondeur indexée 1..8 et dimensions d'écran/surfaces validées selon le chemin ; **32767 pixels par axe n'est pas une garantie de fonctionnement pour toutes les combinaisons vidéo ou toutes les cartes mémoire**.

## Correction éventuelle : modèle hôte uniquement (non autorisée/non codée)

L'exigence fonctionnelle est que les producteurs et validateurs Python puissent accepter le **même domaine d'axes sûrs 1..32767** que les sources G4/G5, lorsque les budgets d'aire, stride, profondeur et payload restent satisfaits.

**Attention à une fausse correction facile :** ne pas remplacer globalement la constante importée \`MAX_SIDE=4096\` dans le module hôte. Des émetteurs MC68020 historiques, notamment [\`m19_p1e_bank_repack_emit.py\`](../tools/m19_p1e_bank_repack_emit.py) et [\`m19_p2b_planar_orientation020_emit.py\`](../tools/m19_p2b_planar_orientation020_emit.py), l'importent. Changer leur sortie native casserait les SHA figés et la reproductibilité des builders historiques.

**Solution envisagée, à autoriser séparément :** introduire une borne **strictement hôte** pour \`_geometry()\` et les vérifications de payloads, **sans changer l'ancienne constante exportée \`MAX_SIDE\`** utilisée par les émetteurs historiques. Vérifier également tous les autres imports directs avant mise en œuvre. Aucune modification du binaire ni des contrats AP20 attendue, si la séparation reste hôte.

| Coût/risque | Évaluation avant code |
| --- | --- |
| Taille de \`.Lib\`, AP20, PC16 | **0 octet attendu** dans l'alpha.25 ; il faut le vérifier, pas le supposer. |
| RAM permanente Amiga | **0 octet supplémentaire attendu** ; le modèle Python construit de nouveaux payloads, soumis aux mêmes limites d'aire et de 16 Mio. |
| Mémoire/temps du producteur Python | Peut augmenter fortement pour les grandes images, indépendamment de la forme très allongée ; mesure requise pour \`pack_pixels\` et les masques. |
| Risques | Un ancien émetteur pourrait importer la nouvelle règle par inadvertance ; régression de constructeurs SHA-pinnés, fausse acceptation d'un payload hors budget ou dégradation de performances. |
| Tests | \`4096/4097/32767/32768\` en X et Y, image **4097×1**, **1×32767**, profondeur 1/4/8, masque et padding, MAX_PIXELS, 16 Mio, 4096 images/IDs, AVANT/APRÈS des sources natives et leurs digests, CI de livraison/protection. |
| Gates | Gate A modèle hôte et vérification des octets source ; B/C/D non requises pour une modification vraiment purement hôte. Si un source natif est touché, recalibrer l'autorisation et la qualification. |

Le contrat du dépôt [\`EXTENSION_SOURCE_RULES.md\`](../EXTENSION_SOURCE_RULES.md) exige **un accord distinct avant tout changement de capacité ou de structure**, y compris un prototype. La demande actuelle couvrait la cartographie préalable ; cette nouvelle constante hôte n'est **pas encore implémentée**.

**Résumé de livraison :** uniquement [outil d'inventaire](../tools/test_m19_g5_alpha25_axis_source_map.py), [CI](../.github/workflows/m19-g5-alpha25-axis-source-map.yml) et documentation. **Aucune modification de \`dist/\`, \`LAST_GOOD\`, des ASC/ABK ou des sources historiques.**
