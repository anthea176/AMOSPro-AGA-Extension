# Sprites matériels AGA — feuille de route S0 à S3

## Plan approuvé — ergonomie, canaux et stabilisation

**29/11/2026 — Roadmap Sprite approuvée par l'auteur.** Accord sur la parité fonctionnelle utile avec les Bobs et sur l'étude des canaux 0/1 (« ca me va et pour les canal 0/1 qui est reservé à la souris », puis « ok pour ces roodmap a inscrire la ou il faut »). Prochaine cible : S2h / 0.15.0-alpha.6. Aucun développement ni changement de Lib autorisé par ce seul accord documentaire. La 0.15.0-alpha.5 reste la référence active A/B/C sur V40.24 ; V39 réelle et D non testées. Les nouvelles commandes ci-dessous sont des objectifs d'API, signatures et contrats à qualifier, pas des fonctions disponibles.

### Parité utile avec le moteur Bob

Référence : [API française alpha.5](../README.fr.md). 23 noms publics Bob contre 6 noms Sprite (7 signatures). Les fonctionnalités communes déjà présentes sont la banque, la capture, le placement/changement d'image, le retrait, la libération des ressources et les priorités. Les Bobs restent dessinés dans les bitplanes par le Blitter, avec masque indépendant ; les Sprites matériels disposent de leur propre DMA, du clipping écran, d'un hotspot signé par image et de la transparence locale 0. Ne pas créer de fausse symétrie entre les deux moteurs : Bob Blit, Draw, Clear, Planes et Make/No Mask n'ont pas d'équivalent Sprite nécessaire. Bob Auto Update n'est pas à reproduire dans le moteur actuel. Batch/Update Sprite restent des études d'ergonomie pour une publication groupée, sans Swap implicite.

| Jalon | Travail à réaliser | Points de validation |
| --- | --- | --- |
| **S2h — alpha.6** | Proposer `Aga X Sprite`, `Aga Y Sprite`, `Aga I Sprite`, `Aga Sprite Hotspot`, lecture de rang matériel | Coordonnées d'ancrage signées, identifiant d'image, distinction objet absent/OFF/pending, objet hors écran, banque source effacée, hotspot actif et persistant AGSP. Étudier la cohérence du retour absent avec les getters Bob (-32769) ; aucun contrat de signature ou sentinelle figé par anticipation. |
| **S2i — banques** | Proposer `Aga Del Sprite`, `Aga Ins Sprite`, lecture palette locale | ID stables, contrôles des limites et du format AGSP v1, mise à jour transactionnelle, refus/retour arrière, traitement explicite des objets actifs et des caches DMA ; ne jamais libérer une image encore référencée. Save/Load réel. |
| **S2j — géométrie** | Proposer `Aga Sprite Flip` (normal/H/V/HV) et `Aga Limit Sprite` (globale/individuelle) | Ancre stable, transformation du hotspot, variantes pixels cohérentes avec clipping et collision, largeur DMA inchangée, limites signées, retour arrière. |
| **S2k — interactions** | Proposer `Aga Sprite Col` et collision mixte Sprite/Bob, rectangle puis pixel | Masque issu des pixels réellement opaques, variantes retournées, clipping, ancre et limites. Ne pas assimiler une collision géométrique à la visibilité après priorité de rendu, ni promettre les registres de collision OCS. |
| **S3a — canaux** | Optimisation progressive décrite ci-dessous | Garde de possession OS et palette, largeur commune, attachement par paire, priorité et restitution vérifiées. |
| **S3b — multiplexage** | Réutilisation verticale conditionnelle des canaux, ordonnanceur, conflits et animation multi-objets | Contrat séparé, pas de limite de 56 objets copiée d'AMOS OCS. Après stabilisation du moteur classique ; version ultérieure à 0.15.0. |
| **S3c — mesures et qualification** | Benchmarks Bob/Sprite, scènes mixtes, CPU 68020/14 MHz JIT OFF, configurations accélérées, coût DMA et temps de frame, mise à jour groupée ; AMAL facultatif ensuite | Mesures classiques avant publication 0.15.0, mesures complémentaires après S3b. Séparer draw-only, coût de scène et animation. Gates A/B/C et D distinctes. |

### S3a — exploitation des canaux et protection du pointeur

La candidate alpha.5 réserve volontairement toute la paire 0/1 et attribue 2/3, 4/5, 6/7 aux objets logiques. Même un Sprite simple réserve une paire. La protection de la paire 0/1 ne prouve pas que le système possède en permanence les deux canaux. Intuition emploie normalement le canal 0 pour son pointeur ; sa propriété effective, la réservation du canal 1 et leurs contraintes doivent être établies sur chaque contexte pris en charge.

| Étape | Mode visé | Simples 3 couleurs | Attachés 15 couleurs |
| --- | --- | ---: | ---: |
| Alpha.5 — actuel | Trois paires, 0/1 protégée | 3 | 3 |
| S3a.1 | Canaux 2 à 7 indépendants, 0/1 protégée | 6 | 3 |
| S3a.2 | Canal 1 indépendant si réellement disponible, pointeur OS conservé | 7 | 3 |
| S3a.3 | Mode exclusif facultatif, sans pointeur OS et possession vérifiée de 0/1 | 8 | 4 |

Ces valeurs désignent des **maxima théoriques** de configurations homogènes, sans multiplexage. Les modes mixtes dépendent des ressources restantes, de la palette partagée, des paires attachées, de la largeur commune, de la réservation système et de la priorité effective. Ne pas promettre sept ou huit objets actifs avant preuve.

- **S3a.1 :** dissocier les deux canaux des paires 2/3, 4/5, 6/7 pour des Sprites simples, sans dégrader les objets attachés. Contrôler les masques d'occupation, l'identité logique, les palettes communes par paire, l'ordre matériel et les refus sans mutation. Préserver les priorités actuelles des paires.
- **S3a.2 :** étudier le canal 1 en gardant le pointeur normal. Les couleurs, la priorité de la paire 0/1 et les droits d'Intuition ne doivent pas être modifiés à son détriment. Aucun emprunt d'un canal réservé par le système.
- **S3a.3 :** étudier un mode exclusif explicitement sélectionné pour les jeux joystick/clavier. Il ne sera pas activé par défaut. `Aga Mouse Cursor(0)` installe aujourd'hui un pointeur transparent et **ne libère pas** le canal 0. Prouver la restitution effective du canal via les API OS, et la réacquisition sûre du pointeur lors du retour au mode normal, de la fermeture, d'une erreur, de End/Ctrl+C ou du retour Workbench. Définir un refus sûr si la propriété exclusive ou le retour ne sont pas prouvés. Le mode exclusif reste facultatif : l'impossibilité de récupérer 0/1 ne bloque pas la stabilisation du moteur classique.
- **Priorité :** réexaminer le contrat `Aga Sprite Playfield` avant l'exploitation de 0/1 ; les modes actuels protègent cette paire et ne permettent pas de la masquer derrière les bitplanes. Garder la sémantique historique par défaut. Aucun changement de priorité à chaud, écriture Copper vivante ou registre DMA direct sans preuve dédiée.

### Cible de livraison et méthode

S2h en premier, puis S2i/S2j/S2k et S3a. Stabiliser une 0.15.0 classique avant le multiplexage S3b. Les études S3a.2/3 restent conditionnées à la faisabilité OS et à la préservation des fonctionnalités validées. La qualification S3c du socle classique est à réaliser avant publication ; le complément multiplexage intervient ensuite. M21/M20 conservent leur ordre dans la roadmap générale ; la date et la version de S3b restent à fixer. MC68020 minimum, source native autoritative, Gate A complète avant bascule. Une seule campagne fonctionnelle visuelle par jalon livré, avec ressources à côté de l'ASC, chemin `Dir$`, et CI automatisée en amont. Ne pas multiplier les sondes intermédiaires ; ne pas demander de nouveau test alpha.5 pour cette mise à jour. V39 réelle et matériel physique restent non qualifiés. Pas de promotion automatique de LAST_GOOD, ni d'autorisation implicite d'implémenter une nouvelle Lib.

## Historique du chantier

Les décisions et preuves datées ci-dessous restent conservées. Le plan approuvé ci-dessus prévaut sur les anciens états et propositions.

**28/11/2026 — S2c-P1e Gates B Runtime et C Compiler fonctionnelles PASS** (PRG_STATE=1/-1, RESULT=1 ERR=0 CLEAN_ERR=0, PASS_S2C_MIXED). Chaque mode : 3 Open/Close, 12 Show, 450 Change, 450 Move, 3 Off, 9 retraits auto, 3 saturations -206, AGAPIC 6/6, AGSP 4 plans 6/6 et 3 refus. Chip/Fast sans perte nette ; Fast temporaire 1464 octets récupérée. Attribution à la Lib active par contexte, SHA installé, visuel complet, relance indépendante et D non attestés. L'auteur demande de renforcer le contraste des prochaines campagnes. S2c-E1 reste active (160896 octets, SHA256 `7a4060cb3df1b40cad223af4640ee4be3e19ebb6add9dc0d4ab44aaf2ae1f310`), aucune promotion de LAST_GOOD. [Preuves](M19_S2C_P1E_RUNTIME_COMPILER_2026-11-28.md).

**Chantier suivant : 0.15.0-alpha.1 (M19 S2d)** : capture/repack puis affichage Sprite 16/32/64px ; largeur commune par contexte, API existante, couleur franche et motifs asymétriques. Source-only jusqu'à preuve Gate A et bascule explicitement autorisée. Cible publique 0.15.0 ; objectif final 1.0.0. Ne pas renommer les binaires historiques. [Plan](M19_S2D_WIDE_SPRITES_0_15_0.md).

Les états précédents ci-dessous sont historiques.

**27/11/2026 — S2r-P1 A/B/C fonctionnelles PASS dans le périmètre du banc.** B Runtime 1/1 (`PRG_STATE=1`, Fast transitoire 128 octets récupérés), C vrai Compiler 1/1 (`-1`, aucun écart cycle), 4/4 Capture/Meta/Negative/Draw, 300 changements/déplacements, 2/2 Open/Close, ERR=CLEAN_ERR=0, pertes nettes Chip/Fast nulles. Capture WinUAE fournie : trois rectangles rouges et trois Sprites distincts simultanés. Pas de preuve de seconde relance indépendante, de SHA installé ou Gate D physique. CI post-activation en échec sur l'accès Git superficiel au prédécesseur S2b ; [correction 21 workflows fetch-depth: 0](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/5c20ee6fca24b5248a7510c29d6586dfac3bfc0f) livrée, résultat final à relever. S2r active inchangée ; LAST_GOOD L2b protégée. Autorisation auteur « oui va y » pour corriger CI et consigner les preuves ; S2c après requalification CI, pas de promotion ni nouvelle Lib. [Résultats et journaux](M19_S2R_RUNTIME_COMPILER_2026-11-27.md).

**27/11/2026 — S2r-P1 candidate active sur main, autorisation auteur « ok va y ».** [Gate A complète PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46059388877) : 8 jobs, 1200 changements Sprite, 600 cycles Show/Off, 20 fermetures et négatifs, 392 contrôles AGAPIC déplacés, DB/IFF/Swap/capture, 184 Pattern, 172 SafePort, 10 suites Bob. [Double construction et préflight ASC strict PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46059623366). Lib 154352 octets SHA256 `7e1dbfc26f9ae455b7cd8eca01a272c1ea1c7b83ad5a0739f631fd766959553a` blob `61d8211e449ffd9cb41e3fb2b6ec9efdf352c88c` ; ASC 11806 octets SHA256 `d06f3c296d45a8766acdf678b03675c99ee702baf776a2f2f50e2da5aa8939e3` blob `f1985251d4d37e978c4ec61b5e06f81fb3559ee4` ; même AGSP_S2B_MULTI.ABK 1012 octets blob `c122c79976bce5afad051f487d77af8cc296f2cc`. UNIT142 63350 (2184 libres), UNIT207 13756 (18978 libres PC16), nouvel îlot 214=3640, PC16 max 13786, 105 commandes / 219 AP20, MC68020+. Gates B/C/D réelles de S2r NON TESTÉES. S2b A/B/C historique dans Git ; LAST_GOOD L2b et toutes ABK protégées. Aucune promotion, autre branche, archive ou release. [Rapport](M19_S2R_REPARTITION_2026-11-27.md).

**27/11/2026 — S2b-P1 : Gates A/B/C PASS pour le banc multi-Sprites.** B Runtime (`PRG_STATE=1`) 1/1 et C vrai Compiler (`-1`) 1/1, 300 changements et 300 déplacements chacun, 2/2 ouvertures/fermetures, 6 retraits automatiques, saturation -206 conforme, ERR/CLEAN_ERR=0, pertes Chip/Fast par cycle et écran nulles. CI post-activation `502739d` : 42 succès, 1 skipped, 0 échec. D physique non testée ; observation visuelle, relance Runtime indépendante sans reset et SHA installé non attestés par les logs. Lib/ASC/ABK et LAST_GOOD L2b inchangées. Auteur « ok allons y » : consigner preuves puis audit/répartition source-only sans nouvelle API, préserver ABI et requalifier avant S2c ; aucune promotion ni bascule de nouvelle Lib autorisée par ce relevé. [Résultats et journaux](M19_S2B_RUNTIME_COMPILER_2026-11-27.md).

**27/11/2026 — S2a-P1 clôturée fonctionnellement.** Gate A complète PASS, CI post-activation 39 PASS / 1 skipped / 0 échec, B Runtime 2/2 et C vrai Compiler 1/1 PASS stricts, 300 changements, 300 déplacements, six fermetures, zéro perte nette ou temporaire mesurée ; animation confirmée par l'auteur (« oui lanimation est ok on peux continuer »). D non testée. S2b engagé, S2a reste active et LAST_GOOD L2b protégée. [Résultats et journaux](M19_S2A_RUNTIME_COMPILER_2026-11-27.md). [S2b](M19_S2B_MULTI_SPRITE_2026-11-27.md).

**26/11/2026 — S2a engagé, premier composant source seul.** [S2a — staging et contrat](M19_S2A_FRAME_STAGE_2026-11-26.md). P2m reste active ; pas de nouveau token, Lib, ASC ou promotion. CI composant à relever ; intégration/publication DMA et Gates B/C/D S2a non acquises.

> **Contrat auteur AGSP v1 (22/11/2026) :** banque AMOS DATA multi-images `AGSP` distincte de `AGBO` et des Sprite OCS, images capturées depuis IFF indexé à palette CMAP RGB24. 3 couleurs opaques par canal S1 (2bpp), 4..15 en S2 attaché (4bpp), >15 refus ; palette locale et hotspot par image. [Spécification testable](M19_S1_AGSP_V1_FORMAT_2026-11-22.md) et [contrat API S1 actualisé](AGA_HARDWARE_SPRITES_S1_API_CONTRACT_DRAFT_2026-11-22.md). Modèle hôte + tests seulement, pas de DMA/WinUAE S1 validé.


> **Décision S1 22/11/2026 :** capturer directement les Sprites depuis une **planche IFF/ILBM indexée à palette CMAP RGB24 chargée sur l'écran AGA**. Plus de banque Sprite `.abk` ni de Work 64 octets pour l'utilisateur. S1 16px/3 couleurs opaques ; S2 32/64px et 15 couleurs avec deux canaux attachés. [Contrat S1 révisé](AGA_HARDWARE_SPRITES_S1_API_CONTRACT_DRAFT_2026-11-22.md). Pas encore de nouvelles commandes ni validation du détachement DMA.

> **Etat courant au 22/11/2026 :** S0a/b/c ont des preuves Runtime, **S0d est valide Gates B (Runtime) et C (vrai AMOS Compiler)**, animations F et raster confirmes visuellement en deux modes. [Journal Runtime](evidence/M19_S0D_ROB_RUNTIME_2026-11-22.TXT) et [journal Compiler](evidence/M19_S0D_ROB_COMPILED_2026-11-22.TXT). **Aucune validation de surete DMA materielle generale, pas de Gate D.** [Premier contrat de commandes S1 : PROPOSITION A APPROUVER](AGA_HARDWARE_SPRITES_S1_API_CONTRACT_DRAFT_2026-11-22.md) ; noms, signature, format banque, palette et cleanup sont encore soumis a validation. Aucun token, code natif ou binaire S1 livre.


> **Etape S0d (22/11/2026)** : [premier Sprite 16x16 S0c Runtime et visuel PASS](evidence/M19_S0C_VIS_RUNTIME_2026-11-22.TXT), 100 mouvements, retour AMOS et banque Chip liberee selon log ; absence d'artefacts confirmee par auteur. [Banc unique S0d](../tests/design/sprites_aga/SPRITE_PROBE.asc) en cours de qualification pour 3 cycles Open/Close et interactions curseur/Copper. Aucune validation Compiler ou hardware et aucune preuve formelle de DMA-detach.


> **Actualisation S0 (21/11/2026)** : [audit d'intégration détaillé](AGA_HARDWARE_SPRITES_S0_INTEGRATION_2026-11-21.md), **12 tests hôtes PASS** pour le modèle de propriété des canaux ; ni code natif ni fonctionnement DMA démontré. P2d `LAST_GOOD` inchangée, S1 non commencée.


> **Priorité actuelle après clôture P2d Bob (21/11/2026) : REPRENDRE S0.** Moteur Bob P0–P2 clos et P2d promue `LAST_GOOD` après Gates B/C WinUAE sur le banc intégré. Les mentions historiques « R84 LAST_GOOD » ci-dessous reflètent le contexte de conception du 15/11, **pas** la bibliothèque actuelle. Audit S0 NDK/ABI/Intuition/Copper à terminer avant tout prototype S1 (Sprite 16 pixels), et sans modification de P2d promue.


**Décision auteur du 15 novembre 2026 : prévoir le chantier Sprites matériels AGA, séparément du moteur Bob AGA.**  
**Statut : contrat d'intention et plan d'étude seulement ; aucune nouvelle API `Aga Sprite` implémentée, aucun nouveau test matériel ou Compiler exécuté.**  
Dépôt : `anthea176/AMOSPro-AGA-Extension`, **branche `main` exclusivement**. Pas de modification de R84 `LAST_GOOD`, de la candidate R88, ni de promotion automatique.

## 1. Deux moteurs distincts et complémentaires

- **Bobs AGA (M19)** : objets **logiciels** affichés dans les bitplanes de l'écran AGA privé par le Blitter, jusqu'à 8 plans / 256 couleurs, dimensions variables, masques et banques ABK multi-images. Contrat approuvé : [M19 Bobs multi-images](M19_BOBS_MULTI_IMAGE_ABK_API_DESIGN.md), phases **P0/P1/P2**.
- **Sprites matériels AGA (ce document)** : objets **affichés par les canaux DMA Sprite du chipset**, superposés à l'écran, sans recopie ni restauration de décor par le Blitter. Contraintes spécifiques de largeur, palette, canaux, Copper, priorité et Chip RAM. Phases **S0/S1/S2/S3**.
- **À mutualiser après preuve** : éventuellement des métadonnées logiques (ID, X/Y, frame, visibilité, hotspot), outils de capture/indexation et cycle de vie des allocations. **Ne pas supposer des formats binaires Sprite et Bob interchangeables**, ni imposer une banque ABK commune sans essai documenté.
- **AMAL facultatif et ultérieur** : il peut fournir des coordonnées/frames à un objet, mais ne doit pas devenir le moteur de dessin ou accéder aux ressources DMA/bitplanes depuis une interruption. Voir [plan historique M19 / AMAL](M19_SPRITES_BOBS_AMAL_PLAN.md).

**Ordre recommandé :** préserver la priorité du **socle Bob M19 P0** déjà décidé ; préparer l'audit S0 en parallèle documentaire, puis coder les Sprites sur une candidate expérimentale distincte et contrôlée. Les jalons S0–S3 **ne sont pas une promesse de livraison** ni une autorisation de changement du binaire.

## 2. Capacités de référence : matériel AGA vs AMOS natif

| Point | Matériel AGA / AMOS | Conséquence pour l'extension |
| --- | --- | --- |
| Canaux matériels | **8 canaux Sprite** matériels (0..7) | Les objets logiciels AMOS « computed Sprites » ne créent **pas** de canaux matériels supplémentaires. |
| Couleurs d'un canal indépendant | **3 couleurs visibles + transparent** (2 bits/pixel) | Ne pas promettre 256 couleurs simultanées sur un Sprite. |
| Paire de canaux attachés | **15 couleurs visibles + transparent** (4 bits/pixel, deux canaux mobilisés) | Au plus quatre paires matérielles attachées simultanément, hors multiplexage. |
| Largeur AGA | **16, 32 ou 64 pixels**, selon le mode Sprite `FMODE` ; largeur du fetch réglée au niveau du display | **`FMODE` n'est pas une largeur libre indépendante par canal** ; vérifier effets DMA, alignement et compatibilité avec le mode vidéo de l'écran privé. |
| Palette AGA | Sélection de **tranches de 16 entrées** dans la palette AGA de 256 couleurs, via la configuration Sprite (`BPLCON4` notamment) | Les choix de tranches sont **partagés/contraints par la configuration matérielle** ; une palette 256 couleurs disponible ne signifie pas une couleur libre par pixel Sprite. Vérifier les interactions avec les bitplanes, le curseur et l'affichage. |
| Mémoire et affichage | Données DMA Sprite en **véritable Chip RAM**, accès synchronisé avec le balayage | Allocation, taille, alignement et durée de vie à valider avant tout affichage ; copie depuis Fast si nécessaire. |
| Positionnement | Sprites en **coordonnées matérielles** ; AMOS natif expose `X Hard`, `Y Hard`, `X Screen`, `Y Screen` | Définir une API AGA ergonomique en coordonnées logiques/écran et vérifier offsets d'affichage, overscan, haute résolution et hotspot. |
| Ressources système | Intuition/graphics.library/Copper peuvent réserver des canaux, notamment celui du pointeur | Ne jamais réécrire des pointeurs Sprite ou registres DMA que le système possède ; définir la stratégie de possession/cleanup avant programmation. |
| Multiplexage | Un canal peut servir à plusieurs Sprites sur **différentes plages verticales** sous contraintes de timing | Nombre d'objets supérieur à huit **possible sous conditions**, non garanti ; allocation temporelle et limites DMA à mesurer. |

**Attention au vocabulaire AMOS :** le [manuel, chapitre 7.01](https://amospromanual.dev/07-01-hardware-sprites.html) décrit jusqu'à **56 « computed Sprites »**, produits par regroupement/réutilisation de canaux OCS. Ce n'est **ni** une promesse de 56 canaux AGA **ni** une fonction disponible automatiquement sur l'écran AGA privé. Le chapitre décrit aussi les commandes `Sprite` (0..63, dont 8..63 « computed »), `Get Sprite`, `Del Sprite`, `Ins Sprite`, `Get Sprite Palette`, `Sprite Update` (On/Off), `Sprite Off`, `X Sprite`, `Y Sprite`, `I Sprite`, les conversions de coordonnées et `Hot Spot`. Ces **commandes AMOS natives ne sont pas équivalentes à des commandes AGA de l'extension**.

**Validation préalable des registres :** les documents publics consultés ne doivent pas suffire pour figer les **valeurs de bits de `FMODE`, `BPLCON3`, `BPLCON4`**. Au moment d'implémenter, confronter les tables aux includes NDK et au code chipset existant, puis réaliser un test WinUAE discriminant. Aucun `move.w` « magique » ajouté d'après une seule source externe.

## 3. Feuille de route technique

### S0 — Audit matériel et intégration Intuition (bloquant)

1. Examiner **le code exact de l'écran privé** (`Aga Screen Open`, gestion ViewPort/Copper, `Safe`/`Disp`, `Aga Swap`, `Aga Screen Close`), propriétaires des canaux Sprite, curseur souris et allocations système.
2. Vérifier possibilités et limites de `graphics.library` / API système pour **16/32/64 pixels AGA**. Choisir la stratégie d'allocation Sprite/Copper sans écraser une ressource Intuition ; aucun accès DMA « brut » non maîtrisé.
3. Relever la configuration réelle des registres de display/`FMODE`/palettes et les contraintes d'alignement, de taille Chip, de priorité Sprite/bitplanes et de timing DMA.
4. Définir le contrat de coordonnées : origine de l'écran privé, offsets hardware, profondeur/format des palettes, hotspot, haute résolution et modes d'affichage.
5. Vérifier la présence de **huit canaux physiques** tout en identifiant **ceux effectivement disponibles** dans les scénarios testés. Documenter le fonctionnement du pointeur (souvent canal 0) sans supposer sa disponibilité.
6. Produire un **schéma mémoire + protocole test S1** avant d'ajouter des tokens AP20. **Statut : modèle de propriété S0 testé sur hôte, matériel/ABI S0 non clôturés.**

### S1 — Premier Sprite matériel autonome (16 pixels)

- Prototype d'un Sprite **16 px de large**, 3 couleurs + transparent, sur l'écran AGA privé ; affichage, changement de position/frame et désactivation ; test avec Bob(s) AGA en arrière-plan.
- Étudier la création/capture d'images Sprite depuis l'écran AGA **sans convertisseur PC obligatoire** ; réserver une vraie allocation Chip et garantir sa durée de vie pendant le DMA. **Format, banque et syntaxe publique à définir après S0**.
- Séparer la mise à jour des Sprites d'`Aga Swap` : **pas de changement de page AGA implicite**. Vérifier le moment de changement de pointeurs Sprite/affichage par rapport au balayage et à `Disp` ; ni `Wait Vbl` ni `Safe` ne sont à eux seuls des garanties universelles.
- Vérifier coexistence avec le pointeur souris, le Copper/OS, la fermeture, les erreurs, l'absence d'artefacts/ Guru. **Aucune allocation/libération dans une interruption.**
- Tests : **Gate A** source/CPU, **Gate B** AMOS Runtime WinUAE, **Gate C** vrai AMOS Compiler pour le même scénario, séparées ; **Gate D** machine physique ultérieure. Aucun PASS ne peut être anticipé.

### S2 — Modes AGA avancés et ergonomie (plan d'origine, historique)

- **Sprites attachés** (15 couleurs + transparent), coût de deux canaux et règles de paires ; index de palette et sélection des tranches `BPLCON4`.
- **Largeurs 32 / 64 pixels AGA** ; changements `FMODE` compatibles avec le display, formats DMA, alignement et consommation de bande passante. Tester un mode de largeur par contexte avant d'envisager des changements mid-frame.
- Fonctionnalités AMOS pertinentes à étudier : **banques Sprite**, `Get Sprite`, `Sprite Off`, `Sprite Update`, lecture X/Y/image, hotspot, palettes, animation de frame. Les **nouveaux noms d'API AGA ne sont pas décidés**.
- Contrôler transparence, affichage hors écran, coordonnées, hi-res, priorité relative aux bitplanes et écrans multiples éventuels.
- Benchmarks reproductibles : CPU 68020/14 MHz JIT OFF et configurations plus rapides, charge DMA et temps de frame ; *draw-only* séparé du coût de scène et d'animation.

### S3 — Multiplexage, animation et interactions (plan d'origine, historique)

- Réutilisation **verticale** des canaux Sprite : ordonnancement des objets, conflits de plages, limite de largeur/quantité et charge Copper. Une solution « computed Sprites » AGA demande son propre contrat ; ne pas recopier la limite « 56 » du système AMOS OCS.
- Animation multi-objets et, éventuellement, **AMAL manuel**, uniquement dans le thread principal et après preuve de compatibilité.
- Collisions : rectangle puis masque si utile ; préciser la différence avec les collisions hardware et les commandes AMOS natives `Sprite Col`/`Col`. Ne pas promettre l'automatisme du gestionnaire OCS.
- Tests de robustesse : saturation canaux, conflits d'allocations, mélange Bobs/Sprites, Copper, souris, `Aga Screen Close` et re-open, retour AMOS, Compiler et matériel réel.

## 4. Gestion des ressources / erreurs — contrat transversal

- **Séparation Bob / Sprite** : les images Bob 1..8 bitplanes restent gérées par le Blitter ; la Sprite DMA exige une **représentation matérielle distincte**, compatible avec 2 ou 4 bits/pixel. Une capture 256 couleurs n'est pas affichable telle quelle comme Sprite : validation/re-mappage contrôlé des indices requis, sinon refus explicite.
- **Gestion des banques** : la numérotation des banques AMOS et l'éventuel format `ABK` multi-images Sprite **sont à définir** ; ne pas réserver arbitrairement banque n°1 ni réutiliser de force le numéro d'une banque Bob. La sauvegarde `Save`/`Load` native est une cible d'ergonomie, pas une compatibilité prouvée pour ce format encore inexistant.
- **Chip RAM** : pas de commande AMCAF obligatoire ni de copie manuelle par l'utilisateur ; la prise en charge automatique est **un objectif à qualifier en S0/S1**, sans supposer `Load`→Chip automatiquement.
- **Propriété hardware** : aucun canal Sprite, pointeur OS ou entrée Copper modifié sans possession vérifiée ; libération seulement quand le hardware ne l'utilise plus. Nettoyage complet sur erreur, fermeture et redémarrage d'écran.
- **Concurrence** : aucune opération d'allocation/libération ou de dessin dans les interruptions ; état d'objets mis à jour depuis la boucle principale. `Aga Swap` reste explicite pour les bitplanes ; les Sprites ne doivent pas déclencher un swap à l'insu du programmeur.
- **Statuts** : documenter séparément faits matériels vérifiés, hypothèses d'implémentation, code écrit, tests statiques, Runtime/Compiler WinUAE et Amiga réel. Aucun gain/performance/nombre d'objets simultanés inventé.

## 5. Décision initiale de priorité et état du chantier (historique)

| Chantier | État | Prochain travail autorisé par cette note |
| --- | --- | --- |
| **M19 — Bobs AGA** | Contrat fonctionnel et feuille P0/P1/P2 approuvés ; nouveau moteur multi-images **non implémenté** dans ce contrat | P0a : vérification de la syntaxe AP20/Compiler, banque multi-images et capture sous AMOS |
| **Sprites AGA S0** | **À étudier ; aucune commande nouvelle validée** | Audit lecture seule écran/Intuition/Copper/sprites et protocole d'essai |
| **Sprites AGA S1/S2/S3** | **Non implémentés / non testés** | Développement par étapes après S0 et décision explicite sur API et ressources |

**Ne pas confondre** les anciens prototypes M19 `Aga Bob Batch`/AGPC ou les exemples AMAL avec la future API Bob multi-images ni le moteur Sprite matériel. Aucune compilation ou validation WinUAE ne découle de cette feuille de route.

## 6. Références

- [AMOS Professional, chapitre 7.01 — Hardware Sprites](https://amospromanual.dev/07-01-hardware-sprites.html) : matériel OCS, « computed Sprites », commande Sprite/Off/Update et banque images.
- [AMOS Professional, chapitre 7.02 — Blitter Objects](https://amospromanual.dev/07-02-blitter-objects.html) : distinction Bob et Sprite.
- [AmigaOS Documentation — Hardware Sprites](https://wiki.amigaos.net/wiki/Hardware_Sprites) : canaux, ownership système, Chip RAM.
- [AGA Sprite Enhancements — arisamiga](https://arisamiga.github.io/amiga-bootcamp/01_hardware/aga_a1200_a4000/aga_sprites/) : largeur AGA, FMODE, palette BPLCON4, DMA (à recouper pour les valeurs de registres).
- [Plan M19 historique Sprites/Bobs/AMAL](M19_SPRITES_BOBS_AMAL_PLAN.md) : prototypes et Gates antérieurs ; ne pas effacer les résultats validés.
- [M19 Bobs — contrat multi-images](M19_BOBS_MULTI_IMAGE_ABK_API_DESIGN.md) : interface Bob approuvée, distincte du futur contrat Sprite.

**Mise à jour documentaire uniquement. Aucune nouvelle API Sprite, aucun binaire, test actif ou release modifiés.**
