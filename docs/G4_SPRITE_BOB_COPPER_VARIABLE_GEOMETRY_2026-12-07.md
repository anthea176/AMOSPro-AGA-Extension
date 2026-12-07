# G4 — Sprites et Bobs : dimensions écran réelles, Copper à sécuriser

**État au 7 décembre 2026 · branche `main` · sources uniquement, pas de publication de Lib.**

## Socle et périmètre autorisé

- Base protégée : `dist/AMOSPro_AGA.Lib` **0.15.0-alpha.14**, 180636 octets, blob Git `ceb5dab85ae1c69c1c8aa0ac2fe38fd0d221b3ff`. `LAST_GOOD`, `tests/current/SPRITE_PUBLIC.asc`, son ABK, archives et preuves historiques sont inchangés.
- Cible native **MC68020/68EC020 minimum**, AGA coopératif avec AmigaOS/Intuition. Aucun changement de branche et aucune API publique ajoutée.
- **S3c annulé**, pas de retour au mode Sprite Exclusive S3a.3, aucun test manuel Copper `OS_COPPER_REBUILD` à reproposer.
- Le builder source-candidat **G238** contient toujours huit corrections Fast Icons/C2P/IFF ; G4 est séparé jusqu'au raccordement simultané des chemins de placement, affichage, limites, collisions et des Bobs. Ne pas confondre deux modules de noyau avec une neuvième/dixième routine déjà intégrée.

## G4-P1 : placement et clipping des sprites sur écran variable

**Source dérivée**, émetteur précédent `src/native/m19_s2/M19_S2J_GEOMETRY_MC68020.s`, blob Git `e6509f85faa2e50db3ab5f129b718587e564eebb`. **Nouvelle source** [M19_G4_SPRITE_GEOMETRY_DYNAMIC_MC68020.s](../src/native/m19_g4/M19_G4_SPRITE_GEOMETRY_DYNAMIC_MC68020.s). L'historique est inchangé.

- Le paramètre privé `A0` passe dans ce **nouveau noyau non raccordé** de 11 LONGs (44 octets) à 13 LONGs (52 octets) : deux LONGs supplémentaires `ScreenW` et `ScreenH`, issus de l'état AGA validé par le futur appelant public. `A1` reste l'espace de résultat de 8 LONGs.
- Les limites physiques 320 et 256 utilisées pour le bornage et le clipping disparaissent **du noyau**. Vérifications d'entrée de ScreenW/ScreenH, dimensions utiles et intersection à l'écran réel ; aucun write en cas de refus. Les dimensions écran de ce modèle suivent les champs signés 16 bits utilisés par l'API privée (W 16..32767, H 1..32767). Ne pas assimiler ces valeurs à une garantie matérielle de mode vidéo.
- **Reste en place :** largeurs de Sprite 16, 32, 64 ; hauteur de frame 1..256, à justifier séparément avant toute éventuelle extension ; mode flip 0..3, hotspot signé 16, 8 LONGs de résultat, gardes CPU/ABI. La largeur et la hauteur matérielles d'un sprite ne sont pas la résolution du playfield et ne se généralisent pas aux 8 plans d'un écran.
- Le noyau ne fait **aucun appel OS et aucune manipulation Copper/DMA**. Le chemin public S2j construit encore des bornes 320×256 dans `M19_S2J_PUBLIC_MC68020.s` et le descripteur collision S2k reconstruit les positions avec 320×256. Ces deux consommateurs doivent être adaptés **ensemble** à l'état écran, sans toucher à la propriété Intuition de ses sprites et du pointeur souris.

**CI Gate A** : [47849818098 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47849818098). Assembleur VASM épinglé, cible 68020, octets natifs exécutés sous Unicorn/MC68020, oracle original 320×256 + cas de nouveaux écrans 64×64 à 1280×720, clipping et sorties canari, géométries invalides et registres préservés. [Banc source](../tools/test_m19_g4_sprite_geometry_dynamic.py). Aucune validation B/C/D.

## G4-P2 : `Get AGA Bob` au-delà de 4 095

**Source d'origine** `tools/m19_bobs_capture_emit.py` blob Git `ff1b26bbab7416b8059509d9859d877c32abf1ae`. **Nouveau candidat** [m19_g4_bobs_capture_emit.py](../tools/m19_g4_bobs_capture_emit.py), provenance R89, ancien emitter et builder intacts.

- Le refus inconditionnel des coordonnées X/Y à partir de **4096**, y compris lorsque le BitMap réel est plus grand, est supprimé. Les coordonnées restent bornées aux champs signés de l'état privé (`0..32767`), la capture reste limitée au rectangle **réellement inclus dans le bitmap**, sans autoriser un descripteur W/H supérieur à 32767.
- La profondeur 1..8, les vrais `BytesPerRow` / `Rows` et le contrôle des pointeurs de bitplanes en **Chip RAM**, le contrat Safe/WaitBlit et l'absence de swap sont conservés.
- Le container binaire **AGABOB01** demeure **131072 octets, 128 IDs et 24 octets par entrée**, sa taille est une contrainte du **format existant**, non une limite de résolution écran. Il faudrait une évolution versionnée du format pour une banque plus grande ; ne pas supprimer simplement le contrôle de taille.
- Les émissions sont source et isolées. Pour le banc CPU, la Lib **R84 originale** est lue temporairement à partir du commit officiel `56733658de27533533e4ce86cd3ea4f4dfd2b13a`, son SHA256 est vérifié puis elle est supprimée avec le répertoire temporaire. **La LAST_GOOD actuellement protégée n'est jamais remplacée.**

**CI Gate A** : [47850629238 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47850629238). **6 équivalences byte à byte** des banques historiques 1/4/8 plans sous deux dispositions AP20 + **10 captures de coordonnées X/Y supérieures à 4095**, pixels vérifiés, refus atomiques et contrôle mémoire. [Banc source](../tools/test_m19_g4_bobs_capture.py). La relocation vraie du Compiler et la coexistence G238 restent à qualifier.

## G5 — Copper : limites examinées, **pas encore corrigées en natif**

Les sources M7 historiques [contrat R16](../tools/m7_copper_contract.py) et [émetteur R18](../tools/build_m7_copper_raster_r18.py) confirment :

| Champ | Ancienne restriction | Traitement sûr |
| --- | --- | --- |
| Nombre d'instructions | `MAX_USER_INSTRUCTIONS=64` et `CInit(64)` | Capacité à rendre configurable/mesurée **avec allocation et rollback** ; ne pas relever le compteur sans agrandir la `UCopList` ni préserver le `CEND` permanent |
| Position de `CWait` | `V<=255`, `H<=222` | L'encodage WAIT Copper et les changements de trame/lignes >255 nécessitent une stratégie explicite. Une hausse simple du maximum risque d'écrire au mauvais moment |
| Couleurs | `COLOR00..31`, RGB4 `0..$FFF` | Pour un véritable raster **AGA 256 couleurs**, prendre en charge les banques de palettes et `BPLCON3` de manière coopérative, avec restauration d'état ; non réalisé en R18 |
| Propriété de la liste | `Screen.UserData`, `ViewPort.UCopIns`, `CEND` | Garder les validations de propriété, les remises en état et l'interdiction d'écraser les entrées Intuition |

**Conclusion G5 :** ces trois plafonds ne se lèvent pas avec une simple suppression de `cmp` : la source R18 est un ancien builder épinglé et sa chaîne de parents/dépendances a évolué. Aucun changement Copper natif ni résultat WinUAE n'est revendiqué à ce stade. La prochaine correction exige la source publique actuelle et un plan de conservation des listes Intuition. **Ne pas réouvrir le test manuel refusé**.

## Prochaine qualification, toujours groupée

1. Adapter **ensemble** `s2j_public_geometry`, `s2j_normalize`, `s2j_intersect`, limites `Aga Limit Sprite`, S2k collision et l'entrée du nouveau noyau 52-octets ; vérifier source State, mode, registres, format des limites packées et allocation mémoire sous MC68020.
2. Relier la capture Bob G4 dans son unité AP20 **avec** sa sélection de banque par PC relatif, sans modifier directement le bloc historique épinglé ; conserver source-qualifiés les formats AGABOB01/AGAPIC et comparer les sorties.
3. Étudier Copper sous un seul source candidat cohérent après audit du builder actuel et de l'ownership Intuition. Ne pas attribuer automatiquement huit sprites indépendants au système ; le contrat classique sept canaux conditionnels reste valable.
4. Reconstruire **une unique** future image AP20 in-memory incluant les nouvelles familles, puis lancer automatisation CPU/ABI/retours/allocations et enfin les seules Gates B Runtime / C vrai Compiler sur le banc transversal, avec autorisation. **Aucune campagne de tests manuels par micro-correctif.**

Aucun de ces modules G4 n'est intégré au binaire `dist/`, aucun fichier `tests/current/` n'est touché, et aucune Gates B/C/D nouvelle n'est déclarée.
