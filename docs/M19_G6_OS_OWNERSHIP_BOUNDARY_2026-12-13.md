# G6 — UCopIns : propriété des ressources et frontières AmigaOS

**13 décembre 2026 | main | Étude de sources + modèle de transactions uniquement. Aucun nouvel assemblage ni Lib installable.**

## État de référence

Alpha.20 de test inchangée : **194888 octets**, SHA256 **24905aa5b62a9468d91ec6f46a674c3b11b8253f820599361595ceaadc68a33d**. Le composant privé de comparaison exacte UCopIns fait 326 octets et a passé [CI 49082906450](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49082906450), mais **la fenêtre de mutation après vérification reste ouverte**. Aucun passage Runtime/Compiler ou sur DMA physique pour cette coexistence.

### Invariants établis dans le producteur du dépôt

Le Copper historique vient de [build_m7_copper_raster_r18.py](../tools/build_m7_copper_raster_r18.py), ensuite adapté par [m19_g6_copper_capacity_source.py](../tools/m19_g6_copper_capacity_source.py) à **1024 entrées**. Ne pas confondre avec la limite historique R18 de 64 entrées. Le garde privé [m19_g6_alpha21_ucopins_native_source.py](../tools/m19_g6_alpha21_ucopins_native_source.py) ne lit plus le préfixe LOF fixe.

| Source | Contrat observé | Ce qui n'est pas démontré |
| --- | --- | --- |
| R18 emit_append / owned | REFUS si liste ACTIVE ou SEALED ; les **commandes publiques de l'extension** ne modifient plus CopIns après On. | Écritures directes, reconstructions et allocation OS. |
| R18 emit_on | ACTIVE posé **avant** MakeScreen/RethinkDisplay. | Sérialisation des événements Intuition extérieurs. |
| R18 emit_off | ViewPort.UCopIns détaché **avant** MakeScreen/RethinkDisplay ; WaitTOF **avant** FreeVPortCopLists et FreeMem. | Durée de vie pendant un appel Sprite déjà engagé ; DMA réel. |
| G6 relative CORE_TAIL | Off, Close, End annulent le reçu PIN avant leurs appels sous-jacents. | Révocation ne signifie pas attente des usages déjà en cours. |
| G6 capacity source | 1024 entrées ; Count du garde privé 2..1023 avec CEND. | Le maximum de copie exacte reste 6138 + 12 = 6150 octets, hors allocateur. |

Le témoin RGB4 **F00 vers F01 après On** du précédent banc modifiait directement la mémoire, **hors commandes publiques Copper**. Il prouve une faiblesse en présence d'une mutation extérieure ou d'une libération/reconstruction, mais pas qu'une application utilisant exclusivement les commandes AMOS puisse modifier une liste déjà active.

## Analyse des contrats AmigaOS publics

| Mécanisme / source | Garantie documentée | Décision G6 |
| --- | --- | --- |
| [LockIBase — Autodoc](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node03C0.html) | Protège certaines listes Intuition ; **interdit les appels Intuition, graphics, layers ou DOS pendant sa détention** et doit être libéré rapidement. | **Impossible de l'utiliser autour de MoveSprite.** |
| [LockPubScreen — Autodoc](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node03C1.html) | Empêche de fermer un écran public pendant examen. | N'est pas un verrou UCopIns/LOF. |
| [UserCopperExample.c — Commodore](https://amigadev.elowar.com/read/ADCD_2.1/Libraries_Manual_guide/node059E.html) | Forbid/Permit entoure brièvement **la seule publication du pointeur UCopIns** ; RethinkDisplay est appelé ensuite. | Pas de Forbid prolongé autour d'un mouvement Sprite. |
| [Exec SignalSemaphore](https://wiki.amigaos.net/wiki/Exec_Semaphores) | Sérialise uniquement les **participants au même verrou**. | Une sémaphore propre à l'extension ne verrouille pas Intuition par elle-même. |
| [LockLayer — Autodoc](https://developer.amigaos3.net/autodocs/layers.library/LockLayer.html) | Protège des opérations sur des layers, déconseille les appels Intuition pendant le verrouillage. | Aucune garantie de propriété de CopperList. |
| [RethinkDisplay V39+ — Autodoc](https://d0.se/autodocs/intuition.library/RethinkDisplay) | Peut reconstruire les listes en modifiant la géométrie, l'entrelacement ou le balayage ; **à partir de V39** retourne D0=0 succès, non-zéro échec. Avant V39, résultat non interprétable. | Ne pas supposer que les pointeurs OS ou leur durée de vie restent figés. Vérifier la version OS exigée par l'extension sans la changer silencieusement. |
| [User Copper Lists — RKRM](https://wiki.amigaos.net/wiki/Classic_Graphics_Primitives#User_Copper_Lists) | UCopList racine allouée par le programme, CWAIT/CMOVE créent des intermédiaires, MrgCop construit LOF/SHF ; restitution selon propriétaire. | Séparer ownership de la racine, des listes intermédiaires et de la liste DMA. |
| [Hardware Sprites — RKRM](https://wiki.amigaos.net/wiki/Hardware_Sprites) | GetSprite alloue un canal, MoveSprite déplace relativement à un ViewPort, FreeSprite restitue au système ; les couleurs dépendent du ViewPort. | Conserver les API graphics.library, jamais de détournement de canal ni d'écriture directe des pointeurs Sprite. |

**Limite de recherche :** aucun des mécanismes **consultés** n'apporte un verrou public dont le contrat couvre simultanément la durée de vie des CopIns intermédiaires, les reconstructions RethinkDisplay et un appel graphics.library MoveSprite. Cela ne démontre pas qu'AmigaOS n'a aucune synchronisation interne ; aucune garantie exploitable n'a été établie.

## Essai ciblé de sérialisation des ressources propres

Nouveau [banc Python de propriété et génération](../tools/test_m19_g6_ucopins_owner_epoch.py), workflow [m19-g6-ucopins-owner-epoch.yml](../.github/workflows/m19-g6-ucopins-owner-epoch.yml) ; [**CI 49084166309 SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49084166309), job **150985663610**, source testé au commit **0d083bf7e27155ae94e732f62e2b15f59b9cbff7**.

**12 tests Python PASS**, comprenant une vérification d'invariants réels du code R18/G6 et **11 scénarios du modèle**. Le modèle décrit un propriétaire avec états idle / active / retiring, génération renouvelée à On, ticket d'emprunt Sprite, révocation avant Off/Close, restitution différée jusqu'à la fin des emprunts et refus d'une ancienne génération (dont cas ABA). Les scénarios Close/Off pendant emprunt, double Close, mutation du buffer et réouverture passent **dans ce modèle seulement**. **Aucune** de ces fonctions nouvelles n'est branchée dans le binaire.

**Témoin négatif explicite :** G6_OS_EXTERNAL_RETHINK_UNPROTECTED_WITNESS : une reconstruction Intuition simulée en dehors du propriétaire ne modifie pas les tickets de l'extension. Le propriétaire croit toujours pouvoir autoriser Sprite malgré un état OS potentiellement nouveau. **CI SUCCESS signifie que cette lacune est identifiée, pas fermée.**

## Décision de ce lot

**Acquis :** on peut modéliser et tester la discipline de génération et de retrait des **ressources propres** à l'extension. Le producteur source interdit déjà les nouvelles commandes Copper après activation. Aucun verrou global non documenté n'a été ajouté.

**Bloquant :** l'owner privé n'a aucune preuve publique qu'Intuition ne reconstruit pas les listes entre validation et MoveSprite ; état BPLCON3/BPLCON4, channels, ViewPort, LOF/SHF et DMA restent à qualifier. Les tickets Python ne sont pas un verrou AmigaOS.

**Prochaine option à étudier, sans activation :** éviter de lire à chaque déplacement les structures Copper **possédées par l'OS** ; s'appuyer sur un état propriétaire de l'extension et déléguer le mouvement à graphics.library, avec preuves de durée de vie du ViewPort, de palette, d'identité du canal et de comportement réel après RethinkDisplay. Refuser lorsque les conditions ne sont pas démontrées. Pas de restriction arbitraire de résolution/profondeur.

**Statut : INVESTIGATION / NON INSTALLABLE.** Aucune modification de dist, LAST_GOOD, sources natives de production, ASC/ABK actifs, ni tests passés. Gates B/C/D de la coexistence non exécutées. Le test manuel Copper déjà refusé n'est pas relancé.
