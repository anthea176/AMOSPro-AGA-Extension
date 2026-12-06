# M19 S3a.3 — audit indépendant et refus natif alpha.17

## Conclusion et limites

Le premier refus exclusif a été localisé **avant rollback**, dans WinUAE Runtime, sur le code LIFE de l'alpha.17 vérifié en mémoire. La branche exécutée est `i3c16_i2h_irq_late`, issue de `i2h_irq_late` dans [EXCLUSIVE_SWAP, L193–207](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_SWAP_MC68020.s#L193). La première occurrence conserve **D0=18, D1=6** : la garde refuse la publication parce que le faisceau dépasse la borne 6. Les trois tentatives sont épuisées, puis le rollback retire proprement la transaction.

**L'acquisition du canal 1, la palette et la préparation de la première image ne sont pas la cause de ce refus observé.** La transaction a atteint la publication après leur validation. Ce résultat ne signifie pas que tous les autres chemins `-206` sont exempts de défauts.

Le défaut architectural établi est une condition de disponibilité non garantie : le chemin effectue un `WaitTOF`, des contrôles et parcours Copper, puis exige encore une position au plus égale à 6. Le contrat de `WaitTOF` ne promet pas ce délai. Optimiser le parcours réduit du travail mais ne transforme pas cette hypothèse en garantie.

Cet audit ne démontre ni l'impossibilité générale de huit sprites avec un User Copper, ni la cause d'une éventuelle disparition classique persistante. Il ne valide aucun correctif de publication. **La nouvelle exigence fonctionnelle CPU est rouge sur l'alpha.17 ; aucune nouvelle bibliothèque n'est activée.**

## 1. Périmètre, sources et identité

- `main` examinée : `7bbc80c1d2e6accb0521bf156b58f6cac1689abc`.
- Alpha.17 active : 245660 octets, SHA256 `5469476eee75b7b36a6104de333beb2392b74dcf3cf1c0638ee736f1085e4d94`.
- Source qualifiée historique : `8b8ef1bb0c7a5b9f9605c6f246aecd714edcec9a` ; [Gate A historique](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47583245897).
- Reconstruction d'audit par les builders autoritatifs : `dispatch.build`, `link_first_low_rollback`, `link_raster_retry`, `link_hidden_retired_tail`, `link_palette_scan`. Image source SHA256 `8108f47ff2c25a711ee54a211307af8ad2a75d68de018a1e95207ac198a40458`. Le seul remplacement du titre produit exactement les octets actifs.
- VASM épinglé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, compilé avec le compilateur Windows disponible ; Unicorn 2.1.4, Capstone 5.0.9. Le VASM 1.9 livré localement n'a pas été utilisé après son échec d'assemblage. Aucun assouplissement des assertions pour le faire passer.
- CPU des tests : MC68020. WinUAE observé : AGA/PAL, 68030, configuration JIT existante conservée, graphics.library 40.24.

Les règles sources, NEXT_SESSION, architecture, roadmap, README des tests, protocole de trace alpha.16 et le skill natif fourni ont été consultés. Les sources Commodore sont des références d'implémentation V40, pas une extension implicite du contrat public à toutes les versions.

Le groupe AP20 production 145, LIFE, a été trouvé à `$40212212`, taille 56596. Comparaison intégrale avec la bibliothèque active : seulement huit octets différents, correspondant à deux marqueurs `FE31 0092` relogés par AMOS en `BSR.W`. Tous les autres octets LIFE correspondent. La présence du texte `alpha.17` seule n'a pas été utilisée comme preuve suffisante. Les adresses de cette session ne doivent pas être réutilisées après un autre chargement.

## 2. Diagnostic natif avant rollback

Un seul point d'arrêt a été posé à `s3x_fl_first_return`, `$4021FA06`, soit base LIFE + dispatcher 34 + offset corps `$D7D2`, corroboré par le builder exact. Il est **après le retour de la tentative et avant l'effacement des preuves**, [FIRST_LOW_ROLLBACK L40](../src/native/m19_s3/M19_S3A3_FIRST_LOW_ROLLBACK_MC68020.s#L40). Aucun arrêt n'a été posé dans la fenêtre critique pour prétendre mesurer sa durée.

| Élément capturé | Valeur | Interprétation |
|---|---:|---|
| D0 au premier retour | 0 | refus propre interne, futur `-206` public |
| A0, root typé | `$4045ACD4` | transaction encore lisible |
| Pair / CTL | 4 / 1 | paire acquise, contrôleur prêt |
| READY | 1 | image non publiée, bail restitué après discard |
| Front / génération / SafeGen | 0 / 0 / 0 | aucune publication validée |
| ViewGen / journal | 60 / 16 | génération observée, largeur 16, pas de bit sticky |
| Première branche tardive | D0=18, D1=6 | condition de refus satisfaite |
| Historique après Enable | VPOS 18, 14, 14 | trois passages dans le chemin tardif |

**Précision de mesure :** seule la première valeur D0 a été relevée séparément avec `HH $4021faea`. Les deux autres valeurs 14 sont les VPOS de l'historique après Enable, pas deux lectures séparées des registres de retour de VBeamPos. Le rejeu CPU utilise un scénario représentatif 18/14/14 ; il ne prétend pas disposer de trois retours natifs indépendamment enregistrés.

Le vecteur Enable lu dans la mémoire capturée vise `$00F818A0`. Dans la ROM configurée, cette routine décrémente IDNestCnt, réactive éventuellement les interruptions et retourne sans modifier D0. Le vecteur VBeamPos vise `$00F88568`, qui lit le registre de position. Cela corrobore la valeur D0=18 conservée au début du chemin de déverrouillage. Les désassemblages ont servi uniquement à cet audit, jamais de source de production.

Le Copper **avant** rollback est également capturé : CPR count 577, CEND à l'index 563, préfixe `$0E41FFFE`, quatre MOVE vers SPR0/SPR1, puis `$2201FFFE`. Il diffère donc du Copper post-rollback du journal initial : les quatre MOVE exclusifs y ont déjà disparu. Comparer les deux états comme s'ils décrivaient la même transaction aurait été erroné.

Le journal encore en mémoire confirme `PRG_STATE 1`, `CLASSIC MOVING FRAMES 100`, fermeture classique réussie, puis Open et DB exclusifs réussis. Après reprise, l'écran final affiche `ERR 415`, `FIRST_RC -206`, `CLEAN_ERR 0`, `LOG CLOSE RC 0`. Le breakpoint a été retiré ; aucun reset ni changement de bibliothèque n'a été effectué.

Les relevés structurés et SHA des captures locales sont dans [l'évidence native](evidence/M19_S3A3_ALPHA17_NATIVE_REFUSAL_2026-12-06.json). Les dumps complets de RAM restent locaux ; ils ne sont pas publiés. Le débogueur peut affecter le coût d'exécution : ce relevé prouve le chemin pris pendant cette exécution, pas une durée maximale sur machine non déboguée ni sur Amiga physique.

## 3. Chemins susceptibles de rendre -206 à la première acquisition

`-206` est un **code de phase public partagé**, pas le retour direct d'un unique appel graphics.library. Le builder installe `I_PHASE=-206` avant la sélection ; un retour interne zéro laisse cette phase ressortir. Voir [dispatch_source L217](../tools/m19_s3a3_dispatch_source.py#L217) et [PUBLIC_MUTATION L359–403](../src/native/m19_s3/M19_S3A3_PUBLIC_MUTATION_MC68020.s#L359).

La cartographie suivante couvre les familles de sorties propres sur ce parcours. Les refus d'entrée qui possèdent leur propre phase, ainsi que les incertitudes `-211`, ne doivent pas être renommés `-206`.

| Étape | Gardes et sorties propres | Référence |
|---|---|---|
| Choix du canal | largeur commune, palette/couche, doublon ID, masques OS/logiques, canal étranger ; `s3a_none`, `s3a_bad` | [CHANNEL_PLAN L173–304](../src/native/m19_s3/M19_S3A3_CHANNEL_PLAN_MC68020.s#L173) |
| Adaptateur public bas | emprunt typé, requête, ID, scratch, slots, opération ; `s3xp_low_no` | [PUBLIC_LOW L35](../src/native/m19_s3/M19_S3A3_PUBLIC_LOW_MC68020.s#L35) |
| Propriétaire de paire | contexte, curseur, UCopIns préexistant, allocations, contrat du descripteur, acquisition propre refusée ; `s3x_ow_no`, `s3x_ow_clean` | [OWNER L20–217](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_OWNER_MC68020.s#L20), [nettoyage L348](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_OWNER_MC68020.s#L348) |
| Adaptateur logique | audit des reçus, disjonction des zones, VideoControl/GetRGB32, origine neutre, staging et géométrie ; `s3x_lr_no` | [LOGICAL L379](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_LOGICAL_MC68020.s#L379), [L508](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_LOGICAL_MC68020.s#L508), [L706](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_LOGICAL_MC68020.s#L706) |
| Bail | état/générations, quatre buffers, Gfx V40 et taille, DBList, contexte, DMA, CopInit, producteurs de pointeurs ; `s3x_le_no`, `s3x_le_guard_no` | [LEASE L24](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_LEASE_MC68020.s#L24), [L179–428](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_LEASE_MC68020.s#L179) |
| Frame détachée | bail renouvelé, entrée52, descripteurs, géométrie, sources disjointes, pack, publication ; `s3x_fr_no`, `s3x_fr_unlock_no` | [FRAME L29–220](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_FRAME_MC68020.s#L29) |
| Publication | identité/phase/front, buffers, contexte et génération ; **pré-écriture VBeamPos >6** ; `i2h_no`, `i2h_unlock_no`, `i2h_irq_late` | [SWAP L100–277](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_SWAP_MC68020.s#L100) |
| Retours | discard remet READY à 1 ; premier refus propre retire la nouvelle paire ; la couche publique conserve la phase `-206` | [LOGICAL L650](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_LOGICAL_MC68020.s#L650), [ROLLBACK L40](../src/native/m19_s3/M19_S3A3_FIRST_LOW_ROLLBACK_MC68020.s#L40) |

Pour l'exécution capturée, les étapes jusqu'au pack ont réussi. L'historique des trois branches tardives et le rejeu CPU éliminent un refus initial de palette, d'origine ou de bail comme explication de **ce** résultat. READY=1, pris seul, ne l'aurait pas permis : un échec géométrique ou un discard peuvent également laisser cette valeur.

## 4. Contrats OS, Copper, DMA et double buffering

### WaitTOF et publication

La [source/autodoc Commodore de WaitTOF](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/waittof.asm#L20) décrit une mise en attente de tâche, puis un signal à la VBlank. La reprise dépend des interruptions et de l'ordonnancement. Elle ne spécifie aucune borne « ligne 0 », « avant 6 » ou durée d'exécution du code appelé ensuite.

Dans [SWAP L175–207](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_SWAP_MC68020.s#L175), les contrôles complets `i2h_check` et `i2h_locate` sont **après** WaitTOF. Forbid sérialise les tâches ; il ne suspend pas le faisceau, le Copper ou le DMA. Disable protège l'écriture CPU contre les interruptions ; il ne suspend pas non plus le Copper. Les huit WORD de publication doivent donc réellement rester séparés du fetch matériel.

La branche tardive fait exactement ce qu'elle doit faire pour protéger l'ancienne image. Le problème est d'avoir construit la disponibilité publique du septième sprite autour de cette fenêtre, puis d'avoir qualifié sa réussite avec une horloge simulée favorable. Les [trois réessais](../src/native/m19_s3/M19_S3A3_RASTER_RETRY_MC68020.s#L15) ne changent pas le contrat d'ordonnancement.

### Intuition et sprites bas

Le plan choisit 2..7, puis 1, puis 0 pour les simples exclusifs : le septième simple vise bien le canal logique/matériel 1, [CHANNEL_PLAN L271–295](../src/native/m19_s3/M19_S3A3_CHANNEL_PLAN_MC68020.s#L271). Le mécanisme conserve un descripteur OS neutre pour le canal 1 et remplace les pointeurs des deux canaux bas par User Copper. Il n'acquiert pas le canal 0 auprès de graphics.library. Intuition reste donc un producteur à prendre en compte, même lorsque le curseur est masqué.

Les structures V40 privées, masques de réservation, CopInit et listes sélectionnables sont des **conditions d'éligibilité de cette implémentation**, pas une propriété générale des appels publics. Les gardes ne peuvent être supprimées parce que le curseur semble invisible. Voir [OWNER](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_OWNER_MC68020.s#L217), [LEASE](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_LEASE_MC68020.s#L317) et [simplesprites Commodore](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/simplesprites.asm).

### Palette et ABI

[LOGICAL L379–430](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_LOGICAL_MC68020.s#L379) utilise VideoControl à -708 (A0 ColorMap, A1 tags), puis GetRGB32 à -900 (A0 ColorMap, D0 premier, D1 nombre, A1 destination). Les quatre GET attendent les bases 16/16, résolution demandée255 et priorité PF1=4. Le buffer de 224 octets contient tags et 15 couleurs RGB32 (180 octets à +40).

La [source VideoControl V40](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/d/videocontrol.c#L328) confirme les valeurs via ti_Data et la mutation des tags GET en SET. Le modèle ne représente pas toute cette implémentation, mais le natif n'utilise pas les anciens tags après le retour. Aucune erreur d'ABI correspondante n'est établie ici. La réussite du parcours capturé confirme seulement les gardes effectivement franchies dans ce cas.

### Double buffering et générations

Deux buffers bitplanes d'écran et deux banques de streams sprites sont deux mécanismes distincts. Un SafeMessage de ChangeScreenBuffer n'est pas, à lui seul, une preuve que plus aucun DMA sprite ne référence un ancien stream. Le [pont DB](../src/native/m19_s3/M19_S3A3_PUBLIC_DB_SWAP_MC68020.s#L1), les identités de View/CPR/LOF et le [reclaim du bail](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_LEASE_MC68020.s#L81) doivent rester cohérents.

Les successeurs VP_HIDE constituent un cas normal observé, pas automatiquement un coproducteur visible. L'alpha.17 remplace la garde « aucun successeur » du retrait haut par une preuve bornée de chaîne masquée, [dispatch_source L38–118](../tools/m19_s3a3_dispatch_source.py#L38). Cette correction de fermeture est distincte du refus raster. Elle n'autorise pas une chaîne arbitraire, un écran entrelacé ou une mutation concurrente des listes.

## 5. Chemin classique et delta alpha.14 → alpha.15

Le delta natif introduit principalement les sources S3a.3 et les transformations du builder ; comparer seulement les anciens fichiers `.s` aurait manqué les modifications des unités Sprite et CORE reconstruites. [query_source L29–49](../tools/m19_s3a3_query_source.py#L29) garde le scanner historique lorsque le mode à root+1656 est nul. [dispatch_source L186–260](../tools/m19_s3a3_dispatch_source.py#L186) initialise XP_MODE à zéro et dérive les nouveaux chemins après audit typé. [DB_SWAP L96–125](../src/native/m19_s3/M19_S3A3_PUBLIC_DB_SWAP_MC68020.s#L96) puis [L287](../src/native/m19_s3/M19_S3A3_PUBLIC_DB_SWAP_MC68020.s#L287) délèguent le cas classique aux corps historiques.

Move, changement d'image et Flip passent néanmoins par des enveloppes publiques modifiées : la délégation ne permet pas de déclarer l'ensemble du chemin « inchangé octet pour octet ». Les registres, frame locale, discriminants et retours doivent rester dans la régression.

Le [banc livré avec alpha.15](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a533997b/tests/current/SPRITE_PUBLIC.asc) contient des `Aga Sprite Off(7)` avant la boucle de déplacement des six hauts. Une disparition après cet Off est donc attendue. Cela n'explique pas une disparition pendant une séquence où 7 reste actif.

Le V2 actuel maintient les sept pendant 100 itérations, avec changement d'image, Flip, getters avant/après Swap et deux VBL, [ASC L242–337](../tests/current/SPRITE_PUBLIC.asc#L242). Le Runtime capturé termine ces 100 itérations. **Des getters corrects ne prouvent pas la présence du sprite à chaque raster.** La disparition classique rapportée initialement n'est pas attribuée à une régression native déterminée par cet audit ; il faudrait une preuve DMA/Copper du canal 1 pendant un intervalle réellement invisible, indépendante de l'Off volontaire de l'ancien banc. Aucune validation visuelle exhaustive n'est revendiquée.

## 6. Pourquoi Gate A n'a pas signalé l'échec fonctionnel

1. [Mutation.token L84–95](../tools/test_m19_s3a3_dispatch_gate_a.py#L84) et les fixtures dérivées fournissent des positions de faisceau simulées. La qualification de palette utilise explicitement `(0,1)`, [L2702](../tools/test_m19_s3a3_dispatch_gate_a.py#L2702).
2. Les 6693 instructions comptées ne font pas avancer une horloge Copper/DMA. Le coût de l'OS, des interruptions et de la reprise de tâche n'y est pas converti en lignes.
3. La charge palette reproduit 528 MOVE ajoutés à un squelette : count538 dans le modèle, contre577 et CEND563 dans la capture native. Ce n'est pas une reproduction complète du Copper réel.
4. Les retours graphics/Intuition et les reçus hauts sont partiellement synthétiques. L'ABK réelle ne rend pas les services OS réels.
5. Les tests de retard prouvaient le bon refus et rollback. Ils ne pouvaient pas établir que le chemin normal rencontrerait une fenêtre favorable.
6. La fermeture initiale testée avec banques hautes/basse distinctes ne couvrait pas le Bank Free commun ni la chaîne de ViewPorts masqués observée sous WinUAE.

Rejeu local sur l'image native exacte, deux relocations : branches tardives puis premier retour `(D0=0, Pair=4, READY=1)`, RC public -206, zéro écriture de patch, reçus hauts conservés. Une **exigence fonctionnelle distincte** `require_native_first_publication` est ajoutée au parcours intégré : elle attend RC1 et échoue réellement sur cette image. Elle ne transforme pas `-206` propre en PASS d'utilisation. Son horloge avance entre deux lectures d'une même frame ; elle ne confond pas le premier échantillon de la tentative suivante avec la lecture post-écriture de la tentative courante.

Ce nouveau test n'est pas encore un oracle matériel complet. Une correction qui le ferait passer en relâchant une garde serait irrecevable. Le futur modèle doit représenter le fetch Copper, la frame d'activation, la durée de vie des streams et les producteurs concurrents du protocole retenu.

## 7. Nettoyage et banc ASC

Alpha.15 : CLEAN_ERR1 bloque intentionnellement les Erase du banc. Les 19608 octets Fast manquants et trois banques possédées ne suffisent donc pas à démontrer une fuite de l'allocateur natif. Il faut distinguer rétention prudente, cache, ressources OS et fuite irréversible.

Alpha.17 : le journal fourni indique Bank Free1, trois compteurs de banques à zéro, fermeture et CLEAN_ERR0. La nouvelle exécution native termine également avec CLEAN_ERR0 et fermeture du journal réussie. La différence Fast2304 est mesurée **journal ouvert**, [ASC L523–535](../tests/current/SPRITE_PUBLIC.asc#L523) ; elle ne prouve ni une fuite ni son absence après clôture. Un test de fuite doit comparer un état de référence équivalent après clôture et plusieurs cycles, avec comptabilité des allocations.

L'état incertain `-211` doit continuer à retenir les ressources, sans Erase forcé ni retry aveugle. [PUBLIC_MUTATION L382](../src/native/m19_s3/M19_S3A3_PUBLIC_MUTATION_MC68020.s#L382) conserve le cache potentiellement publié ; [ROLLBACK](../src/native/m19_s3/M19_S3A3_FIRST_LOW_ROLLBACK_MC68020.s#L40) ne retire que le nouvel epoch proprement refusé. Retour d'un Close void et absence de contexte souris restent des témoins indirects, pas une inspection exhaustive du DMA.

Le V2 est pertinent pour isoler classique puis premier refus exclusif. Son exécution Runtime confirme sa syntaxe sur ce parcours, pas le Compiler réel. Il s'arrête au premier bas : ni huit simples fonctionnels, ni quatre attachés, ni toutes les largeurs ne sont validés. `CM_TYPE` lit +18 et doit être renommé en `SPRITE_RES_DEFAULT` lors d'une révision de diagnostic ; le vrai Type est +1 dans [view.i V40](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/view.i#L56). Le titre alpha.15 n'identifie pas la bibliothèque chargée. Les lectures POST_FAILURE sont explicitement post-rollback et non atomiques. Aucun contournement BASIC ni second ASC actif n'est ajouté.

## 8. Plan minimal, fiable et hiérarchisé

**P0 — conserver le diagnostic et bloquer la fausse qualification fonctionnelle.** Livrer cette preuve et la régression rouge. Conserver intactes les gardes DMA, le refus propre, le sticky -211 et les allocations retenues. Ne pas produire une alpha suivante sur le seul gain d'instructions ou une quatrième tentative.

**P1 — corriger le contrat de publication avant son code.** Le changement nécessaire porte sur l'activation d'une frame, pas sur GetSprite ou l'ASC. Il faut choisir un protocole dont la sécurité et la disponibilité ne dépendent pas de la reprise d'une tâche avant la ligne6. Option conservatrice à étudier en premier : préparer la liste détachée puis faire gérer sa fusion/activation par graphics/Intuition, avec retrait différé des streams après confirmation de la frame réellement présentée. Son coût peut être supérieur ; il faut d'abord une référence fonctionnelle fiable.

Une autre option est une publication pour **la frame suivante**, après consommation prouvée du bloc de pointeurs de la frame courante. Elle exige une preuve explicite du passage du Copper, de l'absence de redémarrage/second producteur, de l'identité des deux listes et du moment où l'ancien stream cesse d'être référencé. Modifier simplement `6` et `10` pour accepter 18 serait dangereux : le bloc réel attend à la ligne14 et peut déjà être exécuté. La preuve actuelle « avant fetch » ne couvre pas « après fetch ». Un callback VBlank n'est pas une solution par son seul nom : priorité, durée maximale, verrous et appels autorisés doivent être démontrés.

**P2 — correction native limitée au protocole choisi.** Conserver API, planner, caches, staging, palette et chemins classiques. Réutiliser les builders actuels et leurs témoins source, modifier seulement publication/génération/reclaim nécessaires, puis montrer ancienne image FAIL / nouvelle image PASS sur la même exigence. Ajouter les cas avant/pendant/après fetch, débordement de frame, focus, DB pending, ViewPort masqué, fermeture immédiate, canaux étrangers, 16/32/64 et attachés. Aucun succès CPU sans cette preuve de durée de vie ne suffit.

**P3 — Gates de la candidate exacte.** Gate A intégrale avec le nouveau modèle ; ensuite, après autorisation de bascule d'une identité précise, B Runtime avec trace discriminante et visuel, puis C Compiler réel. D Amiga physique reste séparée. Le défaut classique doit disposer de son propre scénario DMA avant d'être déclaré corrigé.

**Pas de correctif natif empirique dans cette livraison.** Le refus causal est démontré ; une architecture de remplacement n'est pas encore qualifiée. Livrer un changement de fenêtre comme « correctif définitif » reproduirait précisément la stratégie que cet audit devait remettre en question. Le travail de correction reste ouvert sous P1/P2 ; aucune réussite de la nouvelle publication n'est revendiquée.

## 9. État de validation

| Contrôle | Résultat exact |
|---|---|
| Reconstruction alpha.17, SHA source et actif | identiques |
| Suites ciblées historiques locales | 194 helper +4 publics,54 acquisitions,54 mutations PASS |
| Rejeu causal CPU, deux relocations | refus natif reproduit ; fonctionnalité attendue non satisfaite |
| Nouvelle exigence fonctionnelle intégrée | FAIL attendu sur alpha.17, blocage maintenu |
| B Runtime alpha.17 avec capture avant rollback | FAIL -206, branche localisée ; nettoyage0 |
| C Compiler réel de cette campagne | non exécuté |
| D Amiga physique | non exécuté |
| Nouvelle candidate corrigée | inexistante, aucune activation |

LAST_GOOD, bibliothèque active, ABK, ASC et archives restent inchangés. Le présent audit corrige le diagnostic et la portée de la qualification ; il ne promeut aucune version.
