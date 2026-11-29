# S2h — ergonomie Sprite, 0.15.0-alpha.6 (source candidate)

**29/11/2026 — S2h 0.15.0-alpha.6 : candidate de TEST active sur `main`, bascule autorisée « CI finis next ».** [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46244806974) : 11 suites + contrôle final, double reconstruction et identité commune. Source `739da59e73bd561398162e12a773b95ed16fcbf2`. Lib 164988o SHA256 `c7004a2f9b59b8c6ee4fab612ca900857447f564b0d33f9b1c4eba17e9a83c87`, blob `b4cb6dae279ba3fafa361484f8d4f5802eeaba4e` ; ASC 19800o SHA256 `719318ea100a028afdc6a2c689d61854e19a8e08dd05c9af2b49594d0c9dbcef`, blob `398573c75a9d4577e41d1d5998ace430640594d1` ; ABK 6836o SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a` inchangée. Les 126 blocs de reçu ont été recomposés et leurs trois SHA256 recalculés. MC68020+, 111 noms / 112 signatures / 234 AP20, UNIT142 65062o, UNIT225 20616o, PC16 max 3658 avec réserve 16384o, registre v9 696o/records 196o. 5 fonctions : X/Y/I Sprite, Sprite Layer, Sprite Hotspot. Alpha.5 A/B/C PASS historique, [audit historique PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46245257348). Nouvelle campagne unique : réimport ASCII, Runtime puis Compiler réel, confirmation visuelle. B/C/D alpha.6 NON TESTÉES ; CI post-activation à relever. LAST_GOOD L2b, archives et banques inchangées, aucune promotion ni release.

Les sections ci-dessous décrivent la préparation source-only historique ; la campagne est désormais active. Rebuild : `tools/build_m19_s2h_in_memory.py --vasm <chemin>` ; `tools/verify_m19_s2h_delivery.py` vérifie l'identité et la filiation sans écriture. Le changement de résolution du parent conserve les octets qualifiés.

**29/11/2026 : développement autorisé « let s go ».** Parent actif alpha.5, SHA256 `8b80ee88ec0221097972191571fab73cc80e6f2429c707cfd6c9d69e0e2544e1`, [preuve A/B/C](M19_S2G_PLAYFIELD_NATIVE_BC_2026-11-29.md). Source autoritative [builder alpha.5](../tools/build_m19_s2g_playfield_in_memory.py) blob a45680affd79ac94e3507c241090d67c94470829. [Overlay opt-in](../tools/m19_s2h_ergonomics_source.py) et [noyau](../src/native/m19_s2/M19_S2H_ERGONOMICS_MC68020.s) MC68020 minimum. Ne pas utiliser les exports audit comme sources de production.

## Contrat proposé pour la candidate

| Fonction | Résultat |
| --- | --- |
| Aga X Sprite(N) | Dernière ancre X logique signée 32 bits. |
| Aga Y Sprite(N) | Dernière ancre Y logique signée 32 bits. |
| Aga I Sprite(N) | Image actuellement publiée (1..4096). |
| Aga Sprite Layer(N) | Rang 1..3 (paires 2/3, 4/5, 6/7). |
| Aga Sprite Hotspot(Image,X,Y) | Édite le hotspot signé 16 bits de l'image dans la banque AGSP sélectionnée ; 1 accepté, 0 refus. |

Getters : -32769 si absent, identifiant invalide, contexte non détenu, registre invalide, publication incertaine/pending ou emprunt impossible. Pour X/Y la coordonnée réelle peut elle-même valoir -32769 (l'ancien API accepte 32 bits) : I Sprite distingue le cas. Pas de modification DMA ni de nouvelle allocation par un getter ; emprunt du registre validé, lecture des métadonnées logiques uniquement. Les coordonnées de la structure OS sont clippées, et les sprites hors écran ont une origine bornée : elles ne permettent PAS de retrouver l'ancre. Ajouter deux LONGs au record, v9 196 octets (ancien v8 188), allocation racine 696 octets (ancienne 672), ABI v9 `$000902B8`. Les deux unités Sprite et Close/End doivent adopter la même version ; anciens schémas refusés. Commit des coordonnées après succès Show/Move/Exchange, pas sur refus préalable. Nettoyage efface les 196 octets. Pas de changement du format AGSP, du nombre de paires ou des anciennes signatures.

Setter conservateur : écran détenu et banque AGSP valide, aucun registre nommé actif/pending/étranger. Pas d'édition à chaud ; Off de tous les sprites avant modification puis Show. Valide ID et coordonnées, réutilise résolution et validation de la banque existantes, vérifie de nouveau snapshot avant écriture. Même hotspot = succès sans incrément ; sinon écrit le champ +28 de l'entrée puis incrémente génération +24 du header, refuse dépassement. Pas de reconstruction ou édition de la mémoire DMA. Enregistrer avec Save AMOS si souhaité. Cette décision évite de désynchroniser les caches immuables et la génération de la banque. Les signatures AMOS et le comportement réel doivent être validés par les Gates B/C de la candidate.

## Build et qualification

[Constructeur source-only](../tools/build_m19_s2h_in_memory.py) : reconstruit le parent exact et utilise l'overlay v9 uniquement en mode ergonomics. Repartit les nouveaux GetP/Rbsr **avant** l'îlot Sprite, préserve l'ordre et le sens de toutes les signatures héritées, réserve PC16 16 Kio, conserve l'îlot playfield et le socle Bob. Objectif 111 noms / 112 signatures / 234 AP20. [Banc CPU](../tools/test_m19_s2h_gate_a.py) deux layouts, trois largeurs, V39/40 modélisées : getters avant/après, hors écran, refus, bank erase, édition idempotente et invalides, retour Off/Close/BankFree. CI ciblée à relever ; reconstruction et Gate A intégrale du nouveau binaire restent à terminer. Aucun test AMOS intermédiaire demandé, pas de Lib active nouvelle tant que Gate A et campagne complète ne sont pas prêtes.

Anciennes CI : corriger les deux allowlists de builders P2i/P2k, l'export strict multi-unité et le vérificateur Bob P2d pour alpha.5. Pas de changement de la Lib alpha.5, ASC, ABK ou LAST_GOOD. État : **source-only, B/C/D non testées**.

## Future campagne visuelle B/C (non active)

[ASC et banque](../tests/proto/sprite_s2h_ergonomics/) : reprendre les quatre modes de priorité de l'alpha.5, setter avant acquisition, refus d'édition active et hors limites, lectures sur ancre normale puis entièrement hors écran et après changement d'image, retour à l'image initiale et lecture après Off. Attendus : 624 déplacements hérités, 8 supplémentaires, GET_OK=48, HOT_OK=8, HOT_BAD=12, OFF_GET=12, RESULT=1, ERR=0, CLEAN_ERR=0 et confirmation visuelle. Journal RAM:M19_S2H_RUNTIME.TXT / RAM:M19_S2H_COMPILED.TXT. La banque livrée est l'originale alpha.5 octet pour octet ; modification RAM uniquement. [Contrôles statiques](../tools/test_m19_s2h_visual_asc_static.py) dans CI S2h. Ne lancer qu'après livraison de la Lib qualifiée.

## Gate A intégrale

Réutilisation des 11 suites de qualification alpha.5 sur **la candidate S2h exacte**, en ajoutant les nouvelles commandes et leurs refus aux suites Runtime/Compiler modélisées. [Runner](../tools/test_m19_s2h_full_gate_a.py) ; double reconstruction et reçu Lib/ASC/ABK dans le job link ; chacun des 11 jobs enregistre une identité uniquement après succès et le job final exige leur concordance. Aucun passage en `dist/` automatique. Vérification supplémentaire : invariance des unités et des stubs hérités (remappage AP20 explicite), cohérence du nouvel ABI Close/End/Sprite, génération AGSP saturée, ancre (0,0) avec ancienne signature. Les résultats CI restent à relever.
