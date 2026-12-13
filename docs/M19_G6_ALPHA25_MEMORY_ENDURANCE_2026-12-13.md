# G6 alpha.25 — protocole d'endurance mémoire (préparé, non exécuté)

**But :** distinguer la rétention normale du journal `RAM:`, les allocations temporaires récupérées, une fragmentation/initialisation à coût unique et une véritable accumulation Fast/Chip sur des cycles répétés. Ce protocole ne modifie ni la Lib ni le banc AMOS actif.

## Témoin de départ

- Candidate : `dist/AMOSPro_AGA.Lib` alpha.25, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`.
- Banc existant : `tests/current/G6_TRANSVERSAL.asc`, tag `G6_ALPHA25_RGB24_V1`, mêmes ABK et chemins.
- Une exécution normale parcourt 320×256 puis 352×288, trois Swaps chacune, Off et Close. Runtime B (`PRG_STATE 1`) et vrai Compiler C (`-1`) sont des séries séparées.
- Référence d'un seul run : Chip Δ0 dans les deux modes ; Fast −90704 Runtime, −5448 Compiler. Le Runtime écrit une transcription Copper volumineuse sur `RAM:`, ce qui peut polluer la mesure ; il est interdit de qualifier ces deltas comme fuites sans répétition.

## Mesures

1. Relever précisément la configuration WinUAE (AGA PAL, CPU, JIT activé/désactivé, mémoire Chip/Fast, versions OS et AMOS/Compiler), le SHA sur le disque de la Lib effectivement installée et un état mémoire de départ **après** stabilisation, hors journal. Ne pas présumer que le SHA imprimé par l'ASC mesure la Lib installée.
2. Démarrer avec `RAM:` vidé des anciens journaux pertinents. Faire **5 cycles de chauffe** du même banc pour stabiliser les allocations et la session, puis relever un nouvel état de référence. S'assurer que chaque run rend la main sans erreur et que ses banques temporaires sont libérées.
3. Effectuer **50 exécutions successives Runtime** dans une même session AMOS, sans redémarrage entre cycles. Pour chaque cycle : constater `RESULT 1 / ERR 0 / CLEAN_ERR 0`, les six Swaps, les deux Close ; relever la mémoire libre **après le retour à l'environnement**, et noter séparément la taille cumulée des fichiers dans `RAM:`. Sauvegarder les journaux de diagnostic utiles vers un volume persistant sous des noms distincts avant suppression de `RAM:` ; ne pas effacer de preuves non sauvegardées.
4. Si les moyens de mesure le permettent, mesurer la Fast libre **après suppression du journal `RAM:` et stabilisation**, à un point identique chaque fois. Relever au minimum les cycles 0, 1, 5, 10, 20, 30 et 50 ; idéalement chaque cycle. Les mesures de fin d'ASC avec journal ouvert sont conservées mais ne servent pas, seules, au diagnostic de fuite.
5. Redémarrer proprement l'environnement, puis effectuer le **même protocole sur 50 exécutions du binaire issu du vrai AMOS Compiler**, sans réutiliser un ancien binaire. Relever `PRG_STATE=-1`. Garder les campagnes séparées : le programme compilé ne possède pas la volumineuse capture D25 du Runtime.
6. Si la Fast hors journaux décroît nettement et sans plateau, reproduire après réinitialisation à l'identique. Comparer les tailles de journaux et la variation des allocations libres ; établir à partir des mesures si le phénomène appartient à l'extension, au Runtime/Compiler, au système ou au mécanisme de journalisation. Aucun seuil arbitraire en octets ne constitue à lui seul une preuve.

## Tableau de relevés minimal

| Mode | Cycle | Fast libre hors `RAM:` | Chip libre | Taille `RAM:` | Verdict / erreur | Commentaire |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Runtime | 0 (après chauffe) | À relever | À relever | 0 après purge | Référence | Même session |
| Runtime | 1 / 5 / 10 / 20 / 30 / 50 | À relever | À relever | À relever | À relever | Aucune relance OS |
| Compiler | 0 (après chauffe) | À relever | À relever | 0 après purge | Référence | Session distincte |
| Compiler | 1 / 5 / 10 / 20 / 30 / 50 | À relever | À relever | À relever | À relever | Même binaire |

**Critère de conclusion :** une baisse répétée d'un point de mesure stable, après libération des journaux, sans plateau et confirmée sur une seconde campagne serait compatible avec une fuite et justifierait une instrumentation ciblée. Une stabilisation après chauffe ou une récupération à la purge orienterait vers allocations persistantes/temporaires ou journalisation. La fragmentation peut affecter les blocs disponibles même quand la quantité libre est stable : si nécessaire relever aussi le plus grand bloc Fast libre.

**État : préparé sur main, NON EXÉCUTÉ.** Aucun nouvel ASC, outil natif ou modification du banc unique n'est demandé à l'auteur pour ce document. Toute instrumentation ultérieure du programme AMOS ou de la Lib exige son périmètre et son accord propres.
