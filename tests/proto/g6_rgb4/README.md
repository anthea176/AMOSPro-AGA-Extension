# G6 — Stabilité Copper RGB4 pendant Swap

**12 décembre 2026.** Essai préparé pour WinUAE sur alpha.14. Aucun résultat AmigaOS à ce stade.

1. Garder la configuration AGA PAL en cycle exact. Importer [G6_SWAP.asc](G6_SWAP.asc) comme source ASCII dans AMOS Pro. Aucune banque ni image nécessaire.
2. Exécuter une fois sans changer d’écran. Le programme ouvre un écran de test, réalise trois échanges puis revient automatiquement dans AMOS. Il remplace son propre journal `RAM:G6_SWAP.TXT`.
3. Récupérer ce fichier avant de quitter WinUAE, même en cas d’erreur. ERR 0, SAMPLES 8 et IO 0 indiquent la fin normale de la collecte.

Le programme reprend [les bandes RGB4](../../../examples/copper.asc) et les contrôles de plages du [diagnostic S3a.2](../sprite_s3a2_runtime_diag/SPRITE_DIAG.asc). Il observe la liste longue active en mode progressif. Les huit phases sont BASE, CLEAR, ON, SWAP1, SWAP2, IDLE, SWAP3 et OFF. Deux lectures successives comptent les différences jusqu’au premier CEND.

## Analyse

Lancer `python tools/check_g6_rgb4_swap.py G6_SWAP.TXT` depuis la racine du dépôt. Le code de sortie 0 indique une trace compatible avec les contrôles effectués, 1 des écarts à examiner et 2 un journal incomplet ou invalide.

Le lecteur distingue les changements de pointeurs de bitplanes du reste de la liste. Il signale les variations des adresses, une alternance A/B/A/B absente, une différence pendant la pause ou une capacité différente des 567 instructions du modèle privé. Un descripteur plus grand que la longueur jusqu’à CEND peut être valide côté OS. Dans ce cas, revoir la garde du prototype.

Les lectures ne sont pas atomiques. TypeOfMem aux extrémités ne garantit pas la propriété d’une allocation. Un journal stable n’exclut pas les modifications transitoires entre relevés. Aucun sprite applicatif n’est engagé car l’alpha.14 refuse cette combinaison. Cet essai ne qualifie ni la coexistence native ni le RGB24.

`python tools/test_g6_rgb4_swap.py` contrôle la source et les journaux synthétiques. Le journal utilisateur reste privé.
