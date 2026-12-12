**12/12/2026 — Prototype relatif PASS, puis durcissement.** [CI relative 48998600999](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48998600999), job 150709639996, source `78f6b8ee1581048c6d3764ba951299791bd26dd4` : image RAM 196592 octets, SHA256 `8c72e0678c172abf0fb8e60192c5a9808687140b0ca645f931e5aaf28198ca5d`, 254 CORE (dont fiche 32), 1450 Sprite = 1704/2048, marge 344 ; PC16 max 6390, LIFE [944,936]. Quatre cycles natifs (Runtime/direct, 320×256/352×288, 3 Swap chacun, Close/réouverture ou End) PASS. La fusion et les 16 mots bitplanes sur Swap restent modélisés. Nouveau lot : Clear rejoint On/Off dans la garde du registre lié ; corroboration des extrémités UCopList/CopList/CopIns/CprList/LOF par TypeOfMem et exigence CHIP pour les 567 instructions utiles ; révocation persistante du PIN sur dérive détectée après corroboration de la fiche. Tests supplémentaires : Clear refusé avec Sprite engagé, échecs On/Off, mot palette corrompu puis restauré, fin LOF illisible, Close FALSE puis reprise, 53 scénarios historiques sans Copper. **Nouvelle CI et budgets exacts à confirmer.** TypeOfMem ne garantit ni l'identité de l'allocation ni l'absence de race ; reconstruction externe non observée, fusion réelle et DMA non validés. Toujours prototype fixe RGB4, sans intégration publique ni RGB24. Alpha.20 et LAST_GOOD inchangées.

# G6 — Stabilité Copper RGB4 pendant Swap

**12/12/2026 — Mono-VM PASS et étape relative.** [CI mono-VM 48996950224](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48996950224), job 150704312918, source `58b198455de75e72cfdd5c9c35421e8089b6478e` : 4 cycles PASS (Runtime/direct, 16/32 pixels Sprite, 320×256/352×288, BPLCON3 $0C40/$0840). 1316 octets Sprite + 200 Copper = 1516/2048, marge 532 ; prototype seul. Nouveau constructeur privé `tools/m19_g6_rgb4_relative_source.py` : fiche de 32 octets à la fin du CORE, aucun déplacement des offsets antérieurs, accès State relatif depuis le cadre public ou le record du registre v12 emprunté, contrôle de span supplémentaire. On/Off routés par leurs véritables stubs AP20 vers la queue du CORE, refus de tout lien de registre non nul (pas de lecture de compteur hors emprunt). Invalidation de la fiche avant Close/End via les deux branchements source existants et au succès d'Init ; les chemins de retrait historiques sont conservés. Le banc `tools/test_m19_g6_rgb4_relative_cpu.py` relie les six commandes Copper aux entrées réelles Open/DB, Swap, Sprite, Close et End ; deux placements, cycles Close/réouverture et End, 3 Swap par cycle. Les 16 mots de pointeurs bitplanes sont modifiés par le modèle OS sur Swap, pas par l'extension. CI relative À QUALIFIER ; taille exacte et succès non présumés. Fusion OS toujours simulée et motif Copper fixe ; comportement en cas de fermeture refusée, détection des reconstructions externes, validité des étendues et DMA réel restent à qualifier. Aucune Lib installable, aucun changement de capacité, RGB24 exclu.

**12/12/2026 — Reprise G6 après qualification alpha.20.** Nouveau [banc mono-VM](../../../tools/test_m19_g6_rgb4_shared_cpu.py), sans changement de la Lib. L’ancien transfert LIST=$50000, COP=$51000, DATA=$52000..$537FF dans la VM Sprite chevauchait le CORE à $50000 (64042 octets) : ne pas considérer cette implantation comme preuve d’intégration. Le nouveau modèle alloue UCopList, CopList, CopIns et LOF via un seul allocateur, exécute les six corps Copper authentifiés avec les entrées Sprite natives, lit le véritable registre via sa cellule et publie la fiche 32 octets depuis les structures vivantes après On réussi. Aucun compteur miroir. Deux placements, deux géométries, deux BPLCON3 de base, témoin alpha.20 refusant, puis variante privée, échecs On/Off et nettoyage explicite ; budget 2048 octets (512 Copper/1536 Sprite). CI à exécuter. Le PIN et la cellule sont encore des adresses de modèle, fusion OS simulée, aucune preuve de Swap réel, Close/End avec Copper actif, ni DMA. Pas d’intégration publique ni RGB24. Cette étape ne suffit pas pour autoriser une Lib installable.

**12 décembre 2026.** Journal WinUAE reçu pour l’essai sur alpha.14, PRG_STATE 1, graphics.library V40. L’auteur a dû utiliser `Set Buffer 200`. Le source reprend cette valeur. Le journal ne donne pas la taille minimale du tampon.

| Phase | Adresse LOF | Instructions jusqu’à CEND / capacité | Tampon |
|---|---|---|---|
| BASE, CLEAR | $5EDC8 | 559 / 571 | A |
| ON, SWAP2, IDLE | $73F50 | 567 / 580 | A |
| SWAP1, SWAP3 | $73F50 | 567 / 580 | B |
| OFF | $5EDC8 | 559 / 571 | B |

Aucune différence entre les deux lectures de chaque phase. Les trois échanges modifient seulement les 16 mots des pointeurs de bitplanes. BPLCON3 reste à $0C40 avant les quatre bandes. Les instructions de SWAP2 et IDLE sont identiques. Off renvoie 1 et détache UCopIns. Le journal se termine sur ERR 0 et SAMPLES 8. SHA-256 du journal privé `73b789dea2cd2fe8c5c692cd4828ff53a4efda66c72b37ef477aef689362c848`.

Le [prototype RAM](../../../src/native/m19_g6/G6_RGB4_SPRITE_MC68020.s) conserve une longueur utile stricte de 567 instructions, CEND inclus. Le contrôle de capacité accepte désormais une borne de 567 à 8 192 comme limite de lecture du descripteur. La capacité de la liste utilisateur est inchangée. Les cinq listes actives ont été rejouées localement dans le simulateur CPU avec un sprite sur le canal 2, sans lecture des 13 entrées après CEND. Les 21 anomalies de liste ou de contexte et les quatre corruptions en place sont refusées. Code privé de 1 316 + 68 = 1 384 octets. L’image RAM hors adaptateurs mesure 196 272 octets, SHA-256 `77fdad5c560970cf123a25ec7ebdc9934da59659de13d43e44905ab58ae4459b`.

## Reproduire le relevé

1. Garder la configuration AGA PAL en cycle exact. Importer [G6_SWAP.asc](G6_SWAP.asc) comme source ASCII dans AMOS Pro. Aucune banque ni image nécessaire.
2. Exécuter une fois sans changer d’écran. Le programme ouvre un écran de test, réalise trois échanges puis revient automatiquement dans AMOS. Il remplace son propre journal `RAM:G6_SWAP.TXT`.
3. Récupérer ce fichier avant de quitter WinUAE, même en cas d’erreur. ERR 0, SAMPLES 8 et IO 0 indiquent la fin normale de la collecte.

Le programme reprend [les bandes RGB4](../../../examples/copper.asc) et les contrôles de plages du [diagnostic S3a.2](../sprite_s3a2_runtime_diag/SPRITE_DIAG.asc). Il observe la liste longue active en mode progressif. Les huit phases sont BASE, CLEAR, ON, SWAP1, SWAP2, IDLE, SWAP3 et OFF. Deux lectures successives comptent les différences jusqu’au premier CEND.

## Analyse

Lancer `python tools/check_g6_rgb4_swap.py G6_SWAP.TXT` depuis la racine du dépôt. Le code de sortie 0 indique une trace compatible avec les contrôles effectués, 1 des écarts à examiner et 2 un journal incomplet ou invalide.

Le lecteur distingue les changements de pointeurs de bitplanes du reste de la liste. Il signale les variations des adresses, une alternance A/B/A/B absente, une différence pendant la pause ou une longueur active différente des 567 instructions du modèle privé. Il contrôle séparément la capacité annoncée et la longueur utilisée.

Les lectures ne sont pas atomiques. TypeOfMem aux extrémités ne garantit pas la propriété d’une allocation. Un journal stable n’exclut pas les modifications transitoires entre relevés. Aucun sprite applicatif n’est engagé car l’alpha.14 refuse cette combinaison. Cet essai ne qualifie ni la coexistence native ni le RGB24.

`python tools/test_g6_rgb4_swap.py` contrôle la source et les journaux synthétiques. Le journal utilisateur reste privé.
