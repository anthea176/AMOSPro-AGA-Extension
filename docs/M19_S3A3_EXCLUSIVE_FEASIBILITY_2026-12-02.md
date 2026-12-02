# M19 S3a.3 — P1, faisabilité du mode exclusif, 02/12/2026

**Statut : audit source achevé ; intégration non engagée, transfert du canal 0 par API OS non démontré.** Auteur « go » après la clôture A/B/C et visuelle de S3a.2 alpha.14. [Qualification native](M19_S3A2_NATIVE_BC_2026-12-02.md). Conserver le fonctionnement OS-compatible déjà validé. Ce n'est ni un abandon décidé par l'auteur ni une validation de 8 sprites.

## Périmètre approuvé

[Roadmap S0–S3](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md), section S3a.3 : mode exclusif optionnel et explicite, non activé par défaut ; objectif 8 simples ou 4 attachés, largeur commune 16/32/64, restitution sûre du pointeur à Intuition. La perte de focus, Close, End, Ctrl+C, erreurs et retour Workbench doivent rester corrects. Le mode exclusif ne bloque pas la stabilisation classique si le transfert ne peut pas être prouvé.

Parent actif exact `dist/AMOSPro_AGA.Lib`, 180636o SHA256 `e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7`, blob `ceb5dab85ae1c69c1c8aa0ac2fe38fd0d221b3ff`, source Gate A `e337e398fa4c5c8e21a00628468072fe7a24c66f`, MC68020. Aucun nouveau binaire, ASC, token, branche ou promotion.

## 1. Ce que fait réellement l'OS

Sources Commodore V40 archivées, branche 3.1 de l'archive externe (lecture seule, pas de modification de dépôt externe). Les références de blob permettent de distinguer le code audité de la ROM installée.

| Source | Constat |
| --- | --- |
| [intuition/init.c, lignes 145–152](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/intuition/init.c#L145-L152), blob `d5aade60e7c76119020428ad81cb0a4f478349cf` | L'initialisation crée un ExtSprite neutre, stocke ses références dans Intuition, réserve explicitement le canal 0 avec GSTAG_SOFTSPRITE. La propriété appartient au système, non à la fenêtre AGA. |
| [graphics/a/simplesprites.asm, lignes 215–325](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/simplesprites.asm#L215-L325), blob `9795ab23dfb810f04511002fc05d20df48203027` | GetExtSpriteA vérifie le bit SpriteReserved et retourne -1 s'il est déjà posé, y compris pour un soft sprite. GSTAG_SOFTSPRITE marque une réservation ; il ne rend pas les réservations étrangères préemptibles. |
| [graphics/a/simplesprites.asm, lignes 889–952](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/simplesprites.asm#L889-L952), même blob | FreeSprite ne doit être appelé que par le propriétaire. Efface réservation/ExtSprites/SoftSprites, référence table et CopInit ; ne suspend pas Intuition et ne lui transfère pas un nouveau descripteur. |
| [intuition/pointer.c, lignes 548–625 et 1468–1534](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/intuition/pointer.c#L1468-L1534), blob `2227369e629aeca2029d6615731b5befae07a418` | ClearPointer restaure la définition par défaut. SetPointer/SetWindowPointerA changent le pointeur de fenêtre, pas le propriétaire de Sprite0. |
| [intuition/pointer.c, lignes 968–1084](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/intuition/pointer.c#L968-L1084), même blob | updateMousePointer appelle ChangeExtSprite et MoveSprite sur le pointeur système, et force num=0 lors du déplacement. Le source signale explicitement le cas d'une application ayant appelé FreeSprite(0) comme problématique. |
| [intuition/ibase.h, lignes 317–334](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/intuition/ibase.h#L317-L334), blob `7ce264ad33f0b6a9043f9fe53ceea60007c9d514` | SpecialSpriteKill est un champ privé destiné à CDGS. Lorsqu'il est non nul, certaines mises à jour du pointeur sont suspendues. Ce champ ne libère pas la réservation et n'est pas une API publique ni un protocole complet de restitution. |
| [intuition/intuition_lib.sfd](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/intuition/intuition_lib.sfd), blob `5cd6e29bfcddb9491303127b093fc7063d91680f` | Aucune fonction publique de transfert/restauration du canal 0 identifiée dans cette interface. |

Documentation publique : [Intuition Pointer](https://wiki.amigaos.net/wiki/Intuition_Pointer), [Hardware Sprites](https://wiki.amigaos.net/wiki/Hardware_Sprites), [graphics autodocs](https://www.theflatnet.de/pub/cbm/amiga/AmigaDevDocs/graphics.html). L'audit établit un blocage du contrat courant dans le contexte V40, pas une interdiction générale sur toutes les versions ou un plafond de compatibilité OS. Les versions V39 et ultérieures n'ont pas été exhaustivement auditées pour cette nouvelle opération.

## 2. Contrat de l'extension et conséquences

Le curseur transparent de `Aga Mouse Cursor(0)` est une image de 72 octets via SetPointer, gérée par fenêtre ; la restauration utilise ClearPointer. [Contrat M15bis](M15BIS_MOUSE_CURSOR_R44_DESIGN.md), [audit](AUDIT_AGA_INPUT_MOUSE_CURSOR_P2D_2026-11-24.md), [émetteur historique](../tools/m15bis_cursor_r44_emit.py) blob `86ee13e5dc853b93cfa10b0e66dfe2af8b4131d6`. Le masquer ne transfère aucun droit sur le canal 0.

Le diagnostic alpha.13 réel [journal](evidence/M19_S3A2_ALPHA13_RUNTIME_DIAG.TXT) a donné Reserved=$FD, Soft=1, Disabled=0 : canal0 réservé par le protocole soft, canal1 vacant, autres canaux réservés. Alpha.14 valide l'emploi du canal1 sous ce contrat. Ne pas déduire qu'un autre contexte peut s'approprier 0. Le registre v12 et le planificateur actuel considèrent seulement (2,3,4,5,6,7,1). Le garde du canal1 est précisément conçu pour préserver le descripteur, le stream et le canal du pointeur. Le remplacer par une preuve synthétique de mode exclusif ne serait pas une preuve OS.

## 3. Voies étudiées et décision technique P1

- SetPointer/masque transparent, ClearPointer, écran plein écran ou fermeture Workbench : aucune preuve de restitution du canal 0 par ces actions.
- GetExtSpriteA avec GSTAG_SPRITE_NUM=0 : l'appel refuse la réservation Intuition normale. Une demande sur un canal libre ne démontre pas à elle seule qu'Intuition ne le réutilisera plus.
- FreeSprite(0) forcé, modification de GfxBase ou de SpecialSpriteKill, patch de vecteurs, arrêt DMA/direct Copper : pas de mise en œuvre dans le moteur OS-compatible actuel. Un canal rendu artificiellement libre n'est pas une propriété acquise et la restitution est un problème distinct. Le champ CDGS privé ne suffit pas à justifier un accès en écriture ni une compatibilité V39+.
- Mode de prise de contrôle matériel complet : autre architecture que l'écran Intuition actuel ; suspendre la gestion du système et restaurer tous les éléments du contexte ne peut pas être assimilé à un nouvel argument de la commande Sprite. À étudier séparément seulement avec accord auteur et contrat explicite de reprise OS. Aucun changement de règles de compatibilité accepté ici.

**P1 est bloqué pour l'intégration : aucun mécanisme de transfert et restitution sûr par API publique identifié.** Ne pas créer de planner v13 de 8 slots, de garde natif permissif, de token fictif, ni de banc de qualification reposant sur une hypothèse OS fausse. La capacité classique vérifiée reste 7 simples / 3 attachés + 1 simple selon contexte ; 8 et 4 attachés restent des objectifs matériels non qualifiés.

## 4. Conditions de reprise

Une future solution doit démontrer un transfert réel du canal0, arrêt garanti des écritures Intuition sur ses descripteurs/streams, provenance/ownership, protection des pairs et des listes Copper, palette/FMODE/priorités, rollback après refus et restitution à Intuition lors de chaque sortie (y compris perte de focus, Close/End/Ctrl+C, échec partiel). Puis Gate A MC68020+ avec injection de fautes, modèles OS vérifiés, régressions alpha.14 exactes ; Gates B/C et visuel, D séparée. Ne pas imposer de plafond OS arbitraire.

La roadmap approuvée permet de poursuivre S3c (benchmarks classiques Bob/Sprite, mémoire mesurée indépendamment du journal, animation et qualification finale) sans attendre le mode exclusif facultatif ; proposition de suite, non nouvelle décision auteur de suppression du jalon. S3b multiplexage reste ultérieur. Lib/ASC/ABK/LAST_GOOD inchangés. Aucun test WinUAE supplémentaire nécessaire pour cet audit, aucune exécution native nouvelle revendiquée.
