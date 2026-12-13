# G5 — Cartographie réelle des gardes AGBO dans l'alpha.25 (13/12/2026)

## Conclusion

**L'alpha.25 active contient déjà les corrections G5-P1 et G4 de géométrie Bob.**
La [CI source/ABI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49138258552) est **PASS** (ainsi que la [politique CPU/livraison](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49138258503)).

Le banc [test_m19_g5_alpha25_axis_source_map.py](../tools/test_m19_g5_alpha25_axis_source_map.py) lit la Lib réelle de 199216 octets (SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`) et compare, sans désassembler, les **octets réémis par les sources MC68020 authentifiées** :

- **13 composants source G5-P1**, **37 fenêtres de modification** (36 comparaisons plus une fenêtre painter) : **37/37 déjà généralisées**, **0/37 historiques**. Ces fenêtres correspondent à **117 octets** qui avaient différé entre P11 et G5-P1. Ce sont des **octets déjà présents** dans l'alpha.25, *pas un nouveau patch à appliquer*.
- **Get AGA Bob / G4** : **8 comparaisons de coordonnées et géométrie** à **32767**, aucune des 8 anciennes valeurs **4096**. Vérification source historique P0a → émetteur G4 `emit_g4_p0a_get_bob`, dans le même groupe natif **Bob248**.
- **Écart de modèle hôte corrigé après cet audit** : [m19_p0a_multi_bob_abk.py](../tools/m19_p0a_multi_bob_abk.py) utilise désormais **`HOST_MAX_SIDE=32767`** pour `_geometry()` et pour les producteurs/validateurs qui l'appellent. `MAX_SIDE=4096` reste **inchangé** pour les anciens émetteurs importateurs. Une image `4097×1×1` (4097 pixels, 514 octets planaires) est maintenant acceptée sous les mêmes budgets. Ce correctif Python n'apporte aucune preuve supplémentaire de fonctionnement matériel.

**Portée** : preuve statique et d'identité des **45 fenêtres ciblées du Bob248** dans la SHA alpha.25, pas un balayage exhaustif de toutes les instructions de la Lib ni une nouvelle Gate B/C. Les anciennes sources génératrices, encore visibles avec des comparaisons `4096`, sont des **fournisseurs historiques** : ne pas les assimiler automatiquement à ce qui est installé.

## Matrice des chemins étudiés

| Famille / chemin public desservi | Fournisseurs MC68020 authentifiés | État des fenêtres examinées dans alpha.25 |
| --- | --- | --- |
| **Get AGA Bob**, capture depuis écran AGA | [`m19_g4_p0a_get_bob_emit.py`](../tools/m19_g4_p0a_get_bob_emit.py), ancienne source [P0a](../tools/m19_p0a_get_bob_emit.py) | **8/8 G4** (axes/coordonnées 32767). Le **4096** conservé pour l'ID d'image ne doit pas être remplacé. |
| **Make AGA Bob Mask / No AGA Bob Mask** | [`m19_p0b_masks_emit.py`](../tools/m19_p0b_masks_emit.py), [`m19_p0b_mask020_emit.py`](../tools/m19_p0b_mask020_emit.py) | **4/4 G5** (2 + 2). La profondeur reste 1..8, les IDs 1..4096. |
| **AGBO staging Chip**, nécessaire au dessin | [`m19_p0c_checked_bank_stage_emit.py`](../tools/m19_p0c_checked_bank_stage_emit.py) | **2/2 G5**. Les images du répertoire sont validées, y compris les images non utilisées pour le dessin courant. |
| **Résolution d'image et précontrôle de frame** | [`m19_p0d_bank_image_resolve_emit.py`](../tools/m19_p0d_bank_image_resolve_emit.py), [`m19_p0j_frame_image_preflight_emit.py`](../tools/m19_p0j_frame_image_preflight_emit.py) | **6/6 G5** (3 + 3). La limite d'**ID 4096** reste indépendante des axes. |
| **Dessin sélectionné / banque explicite, painter** | [`m19_p0d_safe_bank_blit_emit.py`](../tools/m19_p0d_safe_bank_blit_emit.py), [`m19_p0j_explicit_safe_draw_emit.py`](../tools/m19_p0j_explicit_safe_draw_emit.py), [`m19_p0d_private_blit_emit.py`](../tools/m19_p0d_private_blit_emit.py) | **9/9 G5** (2 + 2 + 5). Stride physique pair ≤28670, `BitMap.Rows` UWORD et marges OS/Blitter préservés. |
| **Hotspot/Flip/Collisions de Bobs** | [`m19_p1b_hotspot_origin_emit.py`](../tools/m19_p1b_hotspot_origin_emit.py), [`m19_p2b_planar_orientation020_emit.py`](../tools/m19_p2b_planar_orientation020_emit.py), [`m19_p2a_pair_geometry020_emit.py`](../tools/m19_p2a_pair_geometry020_emit.py), [`m19_p2a_collision020_emit.py`](../tools/m19_p2a_collision020_emit.py) | **14/14 G5** (2 + 2 + 6 + 4). Inclut les sous-routines privées traversées par `Aga Bob Flip` / `Aga Bob Col`. |
| **Aga Ins Bob**, réécriture du répertoire | [`m19_p1e_bank_repack_emit.py`](../tools/m19_p1e_bank_repack_emit.py) | **2/2 G5**, tandis que le nombre d'images reste limité à 4096 et la banque à 16 Mio. |
| **Outil Python d'auteur / validateur ABK** | [`m19_p0a_multi_bob_abk.py`](../tools/m19_p0a_multi_bob_abk.py) | **`HOST_MAX_SIDE=32767` activé** dans `_geometry()`, `MAX_SIDE=4096` historique préservé. Production, parser, masques et ABK via cette fonction. Ce n'est pas une fonction AMOS. |

Le compte des 37 fenêtres G5 est **4 + 2 + 6 + 9 + 14 + 2 = 37**. Les huit de `Get AGA Bob` proviennent de G4. La cartographie d'un fournisseur privé à une commande publique est une description de sa famille d'appel, non une nouvelle preuve de chaque entrée API traversée en Runtime.

## Protections qui ne doivent PAS être « corrigées »

- **4096 images/IDs par banque**, **256 banques préparées dans le registre Chip**, **64 Bobs persistants**, Batch indépendant.
- **16777216 octets par banque AGBO**, **4194304 pixels par image**, **2097152 octets de sauvegarde CPU par page B8**.
- **Stride AGBO compact ≤4096 octets**, car `2 × ceil(32767/16) = 4096`.
- **Stride destination pair ≤28670** : borne OS/Blitter distincte de la longueur d'un scanline AGBO. `Rows` physique UWORD.
- Profondeur indexée 1..8 et dimensions d'écran/surfaces validées selon le chemin ; **32767 pixels par axe n'est pas une garantie de fonctionnement pour toutes les combinaisons vidéo ou toutes les cartes mémoire**.

## Correction limitée au modèle hôte — autorisée et appliquée

Les producteurs et validateurs Python acceptent désormais le **domaine d'axes 1..32767** comme les sources G4/G5, uniquement lorsque les budgets d'aire, de stride, de profondeur et de payload sont satisfaits.

**Attention à une fausse correction facile :** ne pas remplacer globalement la constante importée `MAX_SIDE=4096` dans le module hôte. Des émetteurs MC68020 historiques, notamment [`m19_p1e_bank_repack_emit.py`](../tools/m19_p1e_bank_repack_emit.py) et [`m19_p2b_planar_orientation020_emit.py`](../tools/m19_p2b_planar_orientation020_emit.py), l'importent. Changer leur sortie native casserait les SHA figés et la reproductibilité des builders historiques.

**Solution appliquée après accord** : ajout de `HOST_MAX_SIDE = 32767` et remplacement de deux références à `MAX_SIDE` dans `_geometry()` uniquement. La constante `MAX_SIDE = 4096` exportée reste intacte, et continue d'alimenter les émetteurs historiques MC68020. Aucun source natif, ABI, token AP20 ou binaire ne change.

| Coût/risque | Résultat et limites |
| --- | --- |
| Taille de `.Lib`, AP20, PC16 | **0 octet de changement** : `dist/AMOSPro_AGA.Lib` alpha.25 inchangé ; les **45 fenêtres** G4/G5 de Bob248 correspondent à leurs sources authentifiées (CI dédiée PASS). |
| RAM permanente Amiga | **Aucune modification de code Amiga** ; les nouveaux payloads hôtes sont soumis aux mêmes limites de 4 Mi-pixels et 16 Mio. La consommation réelle de Chip n'est pas testée par ce changement. |
| Mémoire/temps du producteur Python | Peut augmenter fortement pour les grandes images, indépendamment de la forme très allongée ; mesure requise pour `pack_pixels` et les masques. |
| Risques | `MAX_SIDE=4096` historique conservé : anciens imports natifs inchangés. La complexité CPU du `pack_pixels()` Python pour de grandes images n'a pas été mesurée ; la validation refuse toujours les dépassements de budgets. |
| Tests | [Nouveau banc hôte](../tools/test_m19_g5_agbo_host_extended_axes.py) : X/Y 4096/4097/32767/32768, profondeurs 1/4/8, masque et padding, ABK, rejet 4 Mi-pixels/16 Mio/ID. Régressions du [modèle d'origine](../tools/test_m19_p0a_multi_bob_abk.py), [bornes de banque](../tools/test_m19_g5_agbo_payload_limits_host.py) et [identité source G4/G5](../tools/test_m19_g5_alpha25_axis_source_map.py) PASS. |
| Gates | Gate A **hôte et identité source** PASS ; tests CPU historiques exécutés par la campagne budgets en CI. Aucune nouvelle Gate B/C/D : aucun source natif modifié. |

Le changement limité au modèle Python a reçu l'**accord explicite de l'auteur le 13 décembre 2026**. L'autorisation ne couvre aucun élargissement de capacité native, changement de branche ou remplacement de Lib.

**Résumé de livraison :** [modèle AGBO hôte](../tools/m19_p0a_multi_bob_abk.py) et [banc d'axes 32767](../tools/test_m19_g5_agbo_host_extended_axes.py) modifiés/ajoutés, [CI budgets](../.github/workflows/m19-g5-agbo-payload-budgets.yml) et [CI d'identité native](../.github/workflows/m19-g5-alpha25-axis-source-map.yml) actualisées. **Aucune modification de `dist/`, `LAST_GOOD`, ASC/ABK ni des sources natives historiques.**
