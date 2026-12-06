# M19 S3a.3 — P1 : contrat de publication et de retrait Copper/DMA

**06/12/2026 — CONCEPTION SOURCE ONLY, non qualifiée.** Décision de travail : étudier en premier un **témoin fonctionnel d'activation par Intuition** (User Copper → MakeScreen → RethinkDisplay), avant toute optimisation vers une publication différée de frame. Ce document n'autorise ni nouvelle Lib, ni modification de LAST_GOOD. Cible MC68020/68EC020 minimum ; contexte étudié : AmigaOS/graphics.library V40.24, AGA PAL, Runtime 68030/JIT existant. Ne pas généraliser les offsets privés V40.

## 1. Fait causal et périmètre figé

[Audit alpha.17](M19_S3A3_ALPHA17_INDEPENDENT_AUDIT_2026-12-06.md) : première publication du canal 1 refusée dans `i3c16_i2h_irq_late`, D0=18 face à la limite6, trois passages tardifs, retour public -206, zéro écriture de publication et rollback propre. Les palettes, l'acquisition et la préparation avaient réussi dans cette exécution. Le [test fonctionnel intégré](../tools/test_m19_s3a3_dispatch_gate_a.py) exige désormais RC1 sur ce scénario et **échoue** volontairement pour l'alpha.17 et ses deux relocations. Ne pas le transformer en PASS attendu de refus.

Le [code courant](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_SWAP_MC68020.s) fait WaitTOF, rescans sous Forbid, puis Disable autour des huit WORD LOF/UCL, avec gardes <=6 et <10 pour le cas naturel. `WaitTOF` ne garantit pas la reprise avant ligne6. Modifier seulement la borne, ajouter des tentatives, maintenir Disable plus longtemps ou écrire dans une liste consommée n'est **pas** un correctif.

Le périmètre de P1 est le **premier handoff** du canal 1 et le cycle de vie des streams. Le canal 0 reste un producteur/une ressource Intuition potentiellement étrangers : ne pas le détourner. Les six canaux hauts, 16/32/64, ATTACH, AP20, palettes, bob, scène classique, DB et réarmement doivent rester inchangés hors nécessité prouvée du protocole.

## 2. Sources OS et ce qu'elles garantissent réellement

1. [RKRM Classic — User Copper Lists](https://wiki.amigaos.net/wiki/Classic_Graphics_Primitives#User_Copper_Lists) : le ViewPort porte `UCopIns`, les commandes CINIT/CWAIT/CMOVE/CEND construisent des instructions intermédiaires reprises par `MrgCop`. La liste *intermédiaire* peut résider hors Chip ; les **streams lus par DMA**, eux, doivent être en Chip. Les listes intermédiaires et matérielles ont des propriétaires et durées de vie distincts.
2. [RKRM Classic — Intuition Screens](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens#Intuition_Screens_and_the_Graphics_Library) : `MakeScreen` met à jour les listes d'un écran sans les installer ; `RethinkDisplay` fusionne les écrans et appelle le chemin `MrgCop` / `LoadView`. Cela affecte **tout l'affichage** et coûte plusieurs millisecondes ; ce n'est pas une fonction d'animation 50 Hz présumée.
3. [Autodoc LoadView](https://developer.amigaos3.net/autodocs/graphics.library/LoadView.html) : la nouvelle View est prise en charge lors d'un rafraîchissement ultérieur par le VBlank ; le résultat de l'appel n'est **pas** une preuve de fin DMA des anciens sprites. L'Autodoc avertit même que `LoadView(NULL)` n'arrête pas le DMA sprite sans traitement complémentaire.
4. [Source Commodore WaitTOF V39/V40](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/waittof.asm) : file de tâches signalées en VBlank, ordonnancement ensuite ; aucune échéance à ligne6.
5. [RKRM — modifications V39 de MakeScreen et RethinkDisplay](https://developer.amigaos3.net/sites/default/files/downloads/2024-02/RKRM%20changes%20and%20additions-%282024-02-21%29.pdf#page=98) : les retours ne sont plus `void` à partir de V39 (0 succès, non-zéro échec). Vérifier l'ABI assembler exacte avant appel, ne pas déduire les registres d'un prototype C.

**Non garanti par ces références** : propriété automatique du canal0/1, absence de producteurs concurrents, deadline au début d'une frame, instant précis du fetch SPRxPT, consommation de toutes les listes LOF/SHF, ni libération sûre des anciens streams après un nombre fixe de TOF. La réussite du nettoyage alpha.17 est distincte de ces garanties.

## 3. Contrat d'une première publication sûre

Les étapes ci-dessous décrivent les **conditions requises**, pas des fonctions déjà implémentées.

| Phase | Précondition / action | État autorisé |
| --- | --- | --- |
| S0 CLASSIQUE | Aucun propriétaire étranger usurpé ; six hauts et flux classique inchangés | Classique reste utilisable même si l'exclusif refuse |
| S1 STAGED | Nouvelle paire de streams allouée/pinnée en Chip ; image, POS/CTL, palette, 16/32/64, ATTACH validés ; nouvelle UCL **détachée** et complète, sans aucune écriture LOF affichée | Ancienne paire reste intacte ; aucun front publié |
| S2 HANDOFF_REQUESTED | Exclusivité logique de transaction ; identité View/VP, DB, producteurs, UCopIns, listes sélectionnables et canaux revalidée ; demander la reconstruction par **API Intuition** en contexte tâche, hors Disable ; gérer les retours d'erreur | Deux générations conservées, aucune Free/Erase |
| S3 HANDOFF_OBSERVED | Prouver l'adoption effective de la nouvelle liste pour le champ/la frame et la correspondance des pointeurs SPRxPT avec le stream voulu, en contrôlant View/VP, LOF et SHF si présente, ainsi que l'absence de changement concurrent | RC1 uniquement lorsque le contrat public de succès est réellement rempli ; pas de RC1 sur simple requête OS |
| S4 OLD_RETIRED | Après S3, vérifier **tous** les producteurs/listes et la fin effective de référence DMA à l'ancienne paire ; génération/pointeurs stables et retrait prouvé | Seulement alors libérer l'ancienne mémoire |
| Q UNCERTAIN | Publication OS demandée mais témoins incomplets, erreurs après effet, nouveau ViewPort/focus/DB, autre producteur, timing ou retrait non établis | État sticky -211, deux générations conservées ; pas de retry, Bank Free ni Erase forcé |

Le synchronisme de l'API `Aga Sprite` est à conserver : ne pas transformer silencieusement RC1 en simple « demande acceptée ». Si le chemin OS impose une latence, la mesurer ; toute modification éventuelle de la sémantique publique nécessitera une décision distincte.

L'observation d'un `WaitTOF`, même deux fois, **ne constitue pas isolément S3 ou S4**. Il faut relier les traces à la liste matérielle réellement sélectionnée et à la durée des streams. De même, `SafeMessage` de `ChangeScreenBuffer` concerne les bitplanes/DB et ne prouve pas à lui seul la fin du DMA sprite. Ne pas retenir `GfxBase->ActiView` seul comme témoin matériel suffisant.

## 4. Deux options et décision

**A — Témoin OS coopératif (à instruire en premier).** Préparer une nouvelle UCL entièrement détachée, raccorder seulement les canaux effectivement autorisés, puis utiliser le chemin documenté `MakeScreen/RethinkDisplay` sur l'écran Intuition propriétaire. Garder les anciennes générations pendant l'adoption. Ne jamais appeler de routine OS bloquante sous `Disable` ou un `Forbid` couvrant la fusion globale. Valider préalablement le protocole de remplacement/ownership de `UCopIns` et ses allocations : le fait qu'une UCL soit détachée ne prouve pas que le système puisse la remplacer sans fuite ou conflit. Avantage visé : pas de patch des huit WORD de la LOF déjà lue. Inconvénients : coût milliseconde, modification globale de View, besoin de preuve de retrait, gestion d'erreur et réentrance. **Non implémenté et non qualifié**.

**B — Préparation pour frame suivante (option ultérieure).** N'écrire une image déjà prête que lorsque le bloc SPRxPT de la frame courante a été **réellement consommé**, et que toutes les listes/altérnatives et producteurs sont identifiés, en garantissant l'écriture complète avant toute réexécution. Une position raster « après 14 » ne suffit pas : le fetch effectif, la sélection LOF/SHF, les autres écrans, interruptions et le redémarrage doivent être modélisés. Les anciennes paires restent pinnées jusqu'à la preuve DMA. Cette option ne doit **pas** être simulée par un simple relâchement des gardes <=6 et <10.

**Décision P1 :** commencer par une sonde fonctionnelle **non installable**, limitée à la voie OS, pour obtenir des témoins d'adoption et de retrait sur le V40.24 de la campagne. Si l'OS ne peut pas démontrer ces témoins ou ne sait pas préserver la propriété du canal, arrêter ce chemin et analyser l'option B ; pas de bascule implicite d'architecture ni de version minimale d'OS.

## 5. Preuves bloquantes avant une source native candidate

- **Provenance** : reconstruire depuis les emitters et builders S3a.3 autoritatifs, pas depuis une Lib désassemblée ; source `AGA_NATIVE_MIN_CPU: MC68020`, réserve PC16 et AP20 identiques, SHA exact des parents et du delta.
- **Éligibilité** : aucun écrasement de canal OS/étranger, cas masque 0/1, souris/focus, VP masqué ou visible, changement d'écran, palette, enchaînement haut/bas, épuisement mémoire.
- **Handoff** : RC1 sur le premier bas avec scénario tardif natif 18/14/14 **sans patch pendant fetch** ; trace des anciennes et nouvelles UCL, LOF/SHF, View/VP et générations, visibilité constatée, retour sans deadlock. Même test négatif sur l'image alpha.17 exacte.
- **Échec injecté** : échec allocation / MakeScreen / RethinkDisplay, pré-requête refusée, post-requête incertaine, double activation, appel répété, fermeture immédiate, concurrence DB/Swap, change screen/focus. Vérifier 0 vs -211, aucune libération live et absence de mutation étrangère.
- **Retrait** : lien démontré entre frame adoptée, liste effectivement utilisée, fin DMA, Bank Free et Close ; pas de restitution sur seul compteur VBlank. Deux relocations ; limites 16/32/64 et ATTACH ; OS V39+ selon contrats réels.
- **Qualification** : Gate A intégrale **sur image candidate exacte** puis Gate B WinUAE Runtime + rendu et fermeture, Gate C véritable Compiler, Gate D matériel séparé. La CI courante est rouge **à raison** sur l'exigence fonctionnelle alpha.17 et ne doit pas être rendue verte par exemption.

## 6. État de cette livraison P1

Cette livraison est **documentaire et source-backed**, pas un correctif natif : aucune allocation nouvelle, nouvelle syntaxe AMOS, Lib, ASC, ABK, release ou promotion. Le refus alpha.17 / -206 demeure l'oracle négatif. La prochaine modification de code justifiable est un **témoin étroit du handoff OS et du retrait**, testé sur une image non installable et avec conservation des gardes actuelles. Aucun 50 fps ou huit sprites garantis n'est revendiqué.
