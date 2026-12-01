# Chantier futur — limites logicielles et compatibilité AmigaOS

**01/12/2026 — demandé par l'auteur. À planifier, non engagé.** Ne change pas l'ordre des jalons existants.

## Règle de compatibilité OS

**graphics.library et intuition.library V39 minimum, sans plafond de version.** Accepter V39, V40 et toutes versions supérieures, notamment AmigaOS 3.2. Supprimer les listes fermées V39/V40 des chemins Sprite, Sprite Playfield et canal 1. Une version supérieure ou non testée ne doit pas constituer un motif de refus. Appliquer le même principe à toutes les bibliothèques et devices : uniquement le minimum réellement nécessaire. Si un accès interne pose problème, adapter l'implémentation plutôt que bloquer les OS récents. Conserver les protections mémoire/DMA et les validations de contexte, sans limitation arbitraire de version.

Sources actuelles : [garde canal 1](../src/native/m19_s3/M19_S3A2_POINTER_GUARD_MC68020.s), [ouverture historique](../src/native/m19_p2d/M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s), [contrat Sprite](M19_S3A2_POINTER_CHANNEL.md). Vérifier également tous les autres contrôles de version, LVO, tailles, structures internes et dépendances (exec, dos, diskfont, input.device, c2p.library...). Ne pas confondre compatibilité visée et validation effective.

## Inventaire initial à confirmer dans les sources actives

| Domaine | Limite actuelle relevée |
| --- | --- |
| Bobs | 64 persistants ; 256 par Batch |
| Copper | 62 instructions utiles documentées ; WAIT V 0..255/H 0..222 ; MOVE 32 registres couleur, RGB12 |
| Texte / police | 128 caractères ; nom 127 caractères, hauteur demandée 255 |
| Banques images | AGBO/AGSP IDs 1..4096 ; FICON/FICHIP 4..4096 ; icônes/cache spécialisés 16x16x8 |
| Palettes | 256 emplacements AGAPAL |
| Fades | 255 VBL |
| C2P / IFF chunky | 320x256 ; profondeur et formats limités |
| Input | FIFO clavier 16 ; événements souris fusionnés |
| Sprite | IDs logiques 1..64 ; hauteur 256 ; Playfield PAL 320x256x256 |
| Blitter / CBlock | Restrictions de clipping et d'alignement |
| Écrans | Mono-écran : choix volontaire à réexaminer uniquement sur accord auteur ; modes HAM/EHB/dual playfield selon API |

Références : [README](../README.fr.md), [Text](../tools/m11_text_r26_emit.py), [Bob Batch](../tools/m19_bob_batch_emit.py), [collecte Bobs](../src/native/m19_p2d/M19_P1C_ORDER_COLLECT_MC68020.s), [Copper](M7_COPPER_R18.md), [C2P](C2P_R74_OPEN_2026-11-14.md). Inventaire non exhaustif : auditer toutes les signatures actives et les constantes cachées, distinguer les contraintes matérielles/format/mémoire des plafonds logiciels. Préférer des capacités configurables ou dynamiques. Aucun nouveau plafond arbitraire sans accord auteur. Respecter les contraintes physiques (8 canaux DMA, largeurs sprites, Chip RAM, etc.).

## Qualification

Matrice commande/limite/justification/source/décision et bibliothèque/version/preuve ; tests aux bornes, mémoire insuffisante, régressions et benchmarks MC68020. Vérifier OS 3.0/3.1/3.2, autres configurations selon disponibilité, sans bloquer une version supérieure faute de test. Gates A/B/C/D distinctes. Aucun changement de Lib, de LAST_GOOD, des tests actifs ou de l'ordre M19/M21/M20 par ce document.
