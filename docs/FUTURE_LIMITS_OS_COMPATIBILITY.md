# Limites logicielles et compatibilité AmigaOS — inventaire historique et chantier engagé

**07/12/2026 — le chantier est désormais prioritaire et autorisé avant 0.15.** Voir le [contrat transversal actif](GENERALISATION_API_0_15.md). Les anciens ordres de priorité (S3a.3/S3c, report des limites) sont obsolètes. Fast Icons : 16×16 accepté, huit plans imposés à supprimer. Les constats ci-dessous restent utiles comme inventaire ; aucune nouvelle validation n'est revendiquée.

**01/12/2026 — demandé par l'auteur. À planifier, non engagé.** Ne change pas l'ordre des jalons existants.

## Règle de compatibilité OS

**graphics.library et intuition.library V39 minimum, sans plafond de version.** Accepter V39, V40 et toutes versions supérieures, notamment AmigaOS 3.2. Les listes fermées V39/V40 des chemins Sprite, Sprite Playfield et canal 1 ont déjà été supprimées ([177cd3a](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/177cd3a297b5f7f09261c52689385a12cebf6c76), correction intégrée dans alpha.14 et campagne S3a.2 A/B/C/visuel PASS ; refus -206 résolu par correction du contexte ViewPort/LOF/SHF). Ne pas refaire ce correctif ; poursuivre l'audit des autres chemins. Une version supérieure ou non testée ne doit pas constituer un motif de refus. Appliquer le même principe à toutes les bibliothèques et devices : uniquement le minimum réellement nécessaire. Si un accès interne pose problème, adapter l'implémentation plutôt que bloquer les OS récents. Conserver les protections mémoire/DMA et les validations de contexte, sans limitation arbitraire de version.

Sources actuelles : [garde canal 1](../src/native/m19_s3/M19_S3A2_POINTER_GUARD_MC68020.s), [ouverture historique](../src/native/m19_p2d/M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s), [contrat Sprite](M19_S3A2_POINTER_CHANNEL.md). Vérifier également tous les autres contrôles de version, LVO, tailles, structures internes et dépendances (exec, dos, diskfont, input.device, c2p.library...). Ne pas confondre compatibilité visée et validation effective.

## Inventaire initial à confirmer dans les sources actives

| Domaine | Limite actuelle relevée |
| --- | --- |
| Bobs | 64 persistants ; 256 par Batch |
| Copper | 62 instructions utiles documentées ; WAIT V 0..255/H 0..222 ; MOVE 32 registres couleur, RGB12. [RGB24 au raster à étudier en G6](GENERALISATION_API_0_15.md#copper-rgb24). |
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

## Complément d'audit natif — 03/12/2026

**Périmètre figé : [main 465043e](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/465043e925d05ce79ff18f8b5d8a91e671845f10), Lib 0.15.0-alpha.14, 180636 octets, SHA256 `e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7`, MC68020+, 118 noms/119 signatures/249 entrées AP20.** [Builder exact](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/tools/build_m19_s3a2_in_memory.py), [qualification A/B/C/visuel S3a.2](M19_S3A2_NATIVE_BC_2026-12-02.md). Gate D et PRG_STATE 0 non testés. S3a.3 P5a est une sonde autonome livrée, non intégrée à la Lib. Relecture statique ciblée, non exhaustive ; aucun nouveau défaut Runtime démontré. Actions à planifier, pas d'autorisation de correction native.

### Constats et actions

| ID | Priorité proposée | Constat / niveau de preuve | Action future |
| --- | --- | --- | --- |
| NAT-01 | P1 | GfxBase : offsets internes fixes (View 34, CopInit 38, LOF/SHF 50/54, réservations 166, table 208, largeur 444, FMODE 446, soft 448). Taille et LVO contrôlés, mais pas de garantie de sémantique identique sur toutes les ROM. | Centraliser les accès nécessaires, préférer les API publiques, vérifier NDK/Autodocs et ROM réelles 3.0/3.1/3.2 sans plafond de version. |
| NAT-02 | P1 | Forbid autour des gardes Sprite et parcours des listes Copper ; les interruptions/DMA ne sont pas bloqués. Risque de latence ou d'hypothèse de stabilité insuffisante, non reproduit. | Mesurer durée maximale sur 68020 sans JIT, vérifier absence d'attente et contrat de publication/retrait, réduire la section critique sans supprimer les preuves d'ownership. |
| NAT-03 | P1 | TypeOfMem aux extrémités : résidence RAM, pas preuve d'étendue ni de propriété d'une allocation. Limite reconnue dans le source du registre. | Renforcer provenance, taille réelle, ownership et durée de vie des blocs ; contrôler débordements, recouvrements, Erase/Load/reallocation et rollback. Conserver Chip/Fast, SafePort et barrières DMA. |
| NAT-04 | P1 | C2P : OpenLibrary version 1 ; vecteurs -48 à -90 utilisés ; pas de contrôle lib_NegSize retrouvé dans le chemin examiné. Risque ABI non reproduit. | Vérifier FD/SDK et versions minimales nécessaires, taille négative >=90 et disponibilité des vecteurs/paramètres, refus propre si ABI incompatible. Pas de plafond de version. |
| NAT-05 | P2 | Garde ViewPort.Next bornée à 16 ViewPorts supplémentaires. | Remplacer le plafond arbitraire si possible par détection de cycles et parcours sûr ; conserver validation de la tête privée et des listes fusionnées. Tester 15/16/17 et chaînes invalides. |
| NAT-06 | P2 | Garde Copper fusionné : 8192 instructions maximum par liste. | Exploiter longueur déclarée et étendue réellement vérifiable, terminaison et budget de parcours. Ne jamais lire une liste inconnue sans borne sûre. Tester longues listes LOF/SHF. |
| NAT-07 | P2 | Registre Sprite : 99 intervalles maximum et 792 octets de pile scratch ; plafond dérivé de sept records et de leurs ressources, pas indépendant. Comparaisons O(n²). | Vérifier marge de pile Runtime/Compiler, dimensionnement selon registre réel et ressources, mesurer coût des validations ; éviter répétitions inutiles sans perdre les contrôles de recouvrement. |
| NAT-08 | P2 | Garde canal 1 : absence SprIns/UCopIns, soft mask strictement 1, contexte de largeur/FMODE et palette imposé. | Étudier coexistence Copper/Sprites et autres contextes valides avec preuves OS/DMA ; ne pas assimiler curseur invisible à canal libre ni ouvrir un canal étranger. |
| NAT-09 | P2 | C2P Blit/Zoom : largeur/hauteur, stride, coordonnées et bornes fixes 320x256. | Généraliser dimensions, stride et clipping, calculs de taille sans overflow ; conserver séparation source/destination et contrat de palette. |
| NAT-10 | P2 | FICON/FICHIP : restaging manuel après modification de la banque source (contrat documenté). | Étudier invalidation automatique ou suivi de génération sans coût excessif ; ne pas dessiner un cache périmé. |
| NAT-11 | P2 | Budget Chip théorique 320x256x8 : deux bitmaps écran 160 Kio, deux fonds B8 160 Kio, intermédiaire C2P 80 Kio, soit 400 Kio (19,53 % de 2 Mio), hors caches/alignement/OS. Ce n'est pas une fuite. | Mesurer allocations réelles, fragmentation et cycles Open/Close/End hors coût journal. Étudier l'écran C2P prévu et l'élimination de la recopie intermédiaire sous réserve de sécurité d'affichage. |
| NAT-12 | P3 | Builders successifs, overlays de sources et AP20 hérités ; maintenance complexe. Le builder vérifie les parents, signatures, tailles, PC16 et reproductibilité. | Consolider progressivement les sources de production MC68020 par modules, sans réécriture brutale, sans changement de toolchain ni reconstruction à partir de désassemblage. |

Sources relues à la révision figée : [garde Sprite](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/src/native/m19_s3/M19_S3A2_POINTER_GUARD_MC68020.s#L158-L319) ([chaîne VP](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/src/native/m19_s3/M19_S3A2_POINTER_GUARD_MC68020.s#L320-L352), [masques](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/src/native/m19_s3/M19_S3A2_POINTER_GUARD_MC68020.s#L354-L395), [Copper](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/src/native/m19_s3/M19_S3A2_POINTER_GUARD_MC68020.s#L429-L534), [Get protégé](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/src/native/m19_s3/M19_S3A2_POINTER_GUARD_MC68020.s#L536-L591)), [registre](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/src/native/m19_s3/M19_S3A2_REGISTRY_CHECK_MC68020.s#L90-L224), [overlay affichage](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/tools/m19_s3a2_display_source.py), [C2P Open](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/src/native/m19_p2d/M19_UNIT153_POINTER_VALIDATE_MC68020.s#L51-L104), [Convert](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/src/native/m19_p2d/M19_UNIT153_SECOND_GET_MC68020.s#L235-L262), [Blit](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/tools/c2p_r78_blit_emit.py), [Zoom](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/tools/c2p_r79_zoom_emit.py), [audit caches](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/docs/AUDIT_AGA_DEPENDANCES_CACHE_C2P_2026-11-24.md), [audit Chip/Fast](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/465043e925d05ce79ff18f8b5d8a91e671845f10/docs/AUDIT_AGA_CHIP_FAST_ALLOCATIONS_2026-11-24.md). Références externes lues : [Exec Autodocs — TypeOfMem, Forbid, OpenLibrary](https://github.com/sacredbanana/AmigaSDK-gcc/blob/master/amigaos3/docs/Autodocs/exec.doc) (blob b9b505e2136f44e3e9c4295d630a654d3d49c9d6), [Graphics Autodocs — GetExtSpriteA, WaitBlit, WaitTOF](https://github.com/sacredbanana/AmigaSDK-gcc/blob/master/amigaos3/docs/Autodocs/graphics.doc) (blob c67b2348eb66ed9f6994b1c87abd367febd54e4f).

### Ordre proposé, sans changement de roadmap

P1 : terminer S3a.3 et qualifier le cycle de vie des huit sprites ; compatibilité OS réelle, ownership, DMA et ABI C2P. P2 : supprimer les plafonds injustifiés, optimiser C2P/Chip RAM et mesurer sur 68020 sans JIT. P3 : consolidation du source et des builders. Ne pas supprimer une protection sans alternative démontrée. Les priorités sont indicatives et ne remplacent pas les jalons M19/M21/M20 ni l'accord auteur avant réalisation.

## Qualification

Matrice commande/limite/justification/source/décision et bibliothèque/version/preuve ; tests aux bornes, mémoire insuffisante, régressions et benchmarks MC68020. Vérifier OS 3.0/3.1/3.2, autres configurations selon disponibilité, sans bloquer une version supérieure faute de test. Gates A/B/C/D distinctes. Aucun changement de Lib, de LAST_GOOD, des tests actifs ou de l'ordre M19/M21/M20 par ce document.
