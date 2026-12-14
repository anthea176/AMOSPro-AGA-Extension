# Projet de campagne G0–G6 / 0.15 — un seul ASC B/C (PREPARE)

**Statut 14/12/2026 : protocole et matrice préparés, ASC non généré, aucune nouvelle Gate B/C exécutée.** Bloqué par le FAIL End/police alpha.26 ; overlay alpha.27 en RAM en cours de qualification, voir [rapport §12](../../../docs/G015_ALPHA26_SOURCE_COVERAGE_AND_BC_PLAN_2026-12-14.md#12-fail-endpolice-alpha26-et-correctif-alpha27-en-mémoire). Ne pas figer le prochain ASC sur un candidat non qualifié. [Audit vérifié G0](../../../docs/G015_ALPHA26_SOURCE_COVERAGE_AND_BC_PLAN_2026-12-14.md). La seule bibliothèque de test reste `dist/AMOSPro_AGA.Lib` **0.15.0-alpha.26** SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be` ; le seul ASC actif reste `tests/current/G5_G6_ALPHA26.asc`. `LAST_GOOD` et les banques de test historiques ne sont pas modifiées.

## Construction du futur ASC unique

Garder **un seul** `G015_ALPHA26_TRANSVERSAL.asc` ici, **en design** jusqu'à complétion des Gates A (préflight syntaxe, API exacte, CPU/modes et fichiers de banques). Ne pas le déplacer vers `tests/current/` ni écraser son ASC sans accord explicite. Reprendre les séquences validées **sur leur propre version** de [G6 transversal V3 historique](../../../docs/GENERALISATION_API_0_15.md) et [G5/G6 alpha.26 actif](../../../tests/current/G5_G6_ALPHA26.asc), mais **ne pas concaténer aveuglément** deux programmes ayant leurs propres banques, handlers d'erreur, labels, modes et compteurs.

**Ordre minimal de la campagne commune (réduire le temps manuel) :**

1. Vérifier la version de la Lib **installée sur WinUAE**, AMOS Professional et vrai Compiler, CPU 68030, chipset AGA, PAL et ModeID réel. Ne pas traiter la chaîne SHA attendue écrite dans l'ASC comme un hachage de la mémoire.
2. Écrans indexés de référence : **320×200×1 plan**, **320×256×4 plans**, **352×288×8 plans**, uniquement si ces trois couples sont réellement acceptés par `Aga Screen Open` avec un ModeID confirmé. Passer par `NbCouleurs=2,16,256`, pas par le nombre de bitplanes. Ne pas inventer un ModeID HiRes ; un 640×256 est optionnel après vérification OS.
3. **G1** : DB, Fill/Copy/Clear, primitives, palette et retours Safe/Disp avec oracles de bords ; nettoyage entre modes.
4. **G2/G3** : icône **16×16 FICON8/FICHIP8** à profondeur destination variable ; source et cache Chip ; capture et restage ; conversion ILBM/C2P avec `c2p.library` installée et version confirmée. Refus des couleurs inaccessibles et des données invalides avant présentation.
5. **G4/G5** : Sprite classique conditionnel et 64 Bobs AGBO. Éviter les destructions de banques à chaud dans une frame. Prévoir une séquence `BANK SWAP` de deux banques avec réenregistrement **AVANT** le premier Draw, en choisissant explicitement si les Bobs suivent le numéro logique ou l'image physique d'origine. Le refus sans rebind est un **test de sécurité isolé**, à conduire sur un autre écran car `DIRTY` interdit ensuite Swap.
6. **G6** : listes Copper RGB24 et RGB4 **successives**, jamais fusionner naïvement les registres et les couleurs; `Copper Off` selon le contrat de coexistence avec les Sprites. Le test `OS_COPPER_REBUILD` et le mode Sprites exclusif S3a.3/S3c sont **interdits / abandonnés**.
7. Toujours tester le retour propre : `Aga Sprite Off`, `Aga Bob Off`, `Aga Copper Off`, `Aga Screen Close`, `Amos To Front` et Chip/Fast RAM. **Aucun Swap après un échec Draw/Update.**

## Ressources : plan de réservation, pas une affectation forcée

Les banques **24** (AGBO) et **29** (AGSP) sont celles du test alpha.26 existant ; les banques **10/11** sont ciblées par le futur BANK SWAP ; les autres ressources (FICON8, FICHIP8, AGPC, ILBM, CBlock) doivent être choisies après contrôle d'occupation de l'environnement. **Ne pas présumer qu'un numéro est libre** et ne jamais écraser une banque préexistante. Vérifier le format exact, la profondeur des images, les index palette, le nombre de pixels et les tailles avant de les inclure dans l'ASC. Le fichier [AGSP_HOTSPOT_TEST.ABK](../../../tests/current/AGSP_HOTSPOT_TEST.ABK) reste inchangé.

La source sera **ASCII AMOS Professional**, aucune syntaxe BASIC générique. Pour les commandes et signatures : [README FR de l'API active](../../../README.fr.md), [règles sources](../../../EXTENSION_SOURCE_RULES.md). Préflight impératif dès que le fichier existe :

`python3 -B tools/amos_preflight.py --strict-target --fail-on-warnings tests/design/g015_alpha26/G015_ALPHA26_TRANSVERSAL.asc`

Le préflight est statique, **ce n'est ni AMOS Runtime ni le Compiler**.

## Étiquettes de sortie prévues (NON EXÉCUTÉES)

- `SOURCE_TAG G015_ALPHA26_TRANSVERSAL_V1`, identique dans les deux sorties, + version attendue, stade, état programme, modes réussis, RC, refus attendus, compteurs, ressources libérées.
- **Runtime réel B :** `SYS:G015_ALPHA26_RUNTIME.TXT`, marqueur `PRG_STATE=1`. Journal préservé même en erreur.
- **Vrai Compiler C :** créer et exécuter un nouvel exécutable du **même ASC**, journal `SYS:G015_ALPHA26_COMPILED.TXT`, `PRG_STATE=-1`. Jamais employer les marqueurs « compiled » d'un émulateur CPU pour attester C.
- Verdict `RESULT 1 ERR 0 CLEAN_ERR 0` uniquement si toutes les étapes **effectivement exécutées** ont réussi, avec Open/Close équilibrés, Swap autorisé, oracles pixel et contrôle visuel. Delta Chip/Fast à mesurer à fenêtre comparable, écart à analyser.
- **Gate D physique et mode `PRG_STATE=0` : NON TESTÉS.** Aucune installation, promotion, release ou changement de branche autorisé par cette fiche.

**Prochaine condition bloquante avant création de l'ASC :** vérifier les dépendances natives privées des six routes G2/G3 dont le groupe partagé CORE145/BOBS248 a changé entre alpha.20 et alpha.26, puis fixer les ressources et le ModeID. Ne pas demander une série d'essais manuels intermédiaires.
