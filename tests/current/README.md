# G015 alpha.28 — qualification WinUAE ciblée Runtime B / AMOS Compiler C

**Bascule de test autorisée le 15/12/2026 (« ok pour la bascule »).** [CI combinée 2612 contrôles CPU MC68020 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49417348315) · [préflight strict PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49418433588) · [reconstruction exacte PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49486672671). OS/AMOS/DMA modélisés. V1 Runtime FAIL au stage 102 ; V2 corrige le staging Chip et les traces. B/C V2 fonctionnelles PASS ; D non exécutée. Les deux journaux originaux sont archivés.

## Fichiers à utiliser ensemble

- [AMOSPro_AGA.Lib](../../dist/AMOSPro_AGA.Lib) : 0.15.0-alpha.28, 203680 octets, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`, blob `99d6dd029f828e66bc14088e746a89d5f2405015`, 119 noms/120 signatures/263 AP20, 64 Bobs. [Builder source](../../tools/build_m19_g015_remaining_in_memory.py), [vérification exacte](../../tools/verify_g015_alpha28_delivery.py).
- [G015_ALPHA28_RESIDUAL.asc](G015_ALPHA28_RESIDUAL.asc) : 84237 octets ASCII LF, SHA256 `aeb103b736eb3b4cd93dd4908ad3313bdb6b06ef4d7d5f4e4fc19ddd9430c224`, blob `d034ca90b18a6f3ba3dcc37462818ca7974086b1`, SOURCE_TAG G015_ALPHA28_RESIDUAL_V2 ; seul ASC courant.
- [G015_A28_AGPC_LOW_BANK10.ABK](G015_A28_AGPC_LOW_BANK10.ABK) : nouvelle mire v1, 380 octets, SHA256 `77ee1421d60b3bb7964000c455d16460eadfae32850593c1b4b36cc19d369fcd`, blob `6d8735ae4dd1f5d097df4d6a39446d4f1a1d3152`.
- [AGPC_P28_V1_BANK11.abk](AGPC_P28_V1_BANK11.abk) : 380 octets, blob `204f8882bb922068bf2e5b061f4c7fa80911ff67`.
- [AGPC_P28_V2_BANK13.abk](AGPC_P28_V2_BANK13.abk) : 380 octets, blob `96181fbeb786bc52ab28c0b0caa26201354ea166`.
- [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) : 8308 octets, blob `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`.

Les trois ABK historiques sont inchangées. Quatre ABK à côté de l'ASC et de l'exécutable ; banques 10,11,12,13,20,29 libres avant lancement (20 temporaire, nettoyée). Les trois AGPC sont chargés en 20 puis réservés explicitement en Chip Data (360 octets), payload et nom copiés et vérifiés ; flags 3 contrôlés. TypeOfMem natif reste la preuve de résidence Chip. Pas de c2p.library ni BankFont requis pour ce banc.

**LAST_GOOD = alpha.28** : même blob `99d6dd029f828e66bc14088e746a89d5f2405015`, 203680 octets et même SHA que la Lib active. [Promotion et limites](../../docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md). L'ancienne alpha.27 est préservée dans [Git figé](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/f25178a163e3c78ac49ae73e12ce9644d0189ad2/dist/AMOSPro_AGA_LAST_GOOD.Lib). Ne pas rejouer G0–G6.

## Correction V2 du banc uniquement

[Log V1 FAIL](../../docs/evidence/G015_A28_RUNTIME_V1_FAIL_2026-12-15.TXT) ; cinq réglages PF réussis en HiRes 1 plan, arrêt avant la première capture. [Diagnostic historique R88](../../docs/M19_P28_R88_CHIP_BANK_DIAGNOSTIC_2026-11-15.md) : Load peut placer un cache AGPC en Fast RAM. Cette omission du staging dans V1 est corrigée ; la cause précise du refus de V1 reste non prouvée. V2 trace les retours des commandes, attentes et allocations ; données et oracles V1 conservés. [Ancien ASC V1](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/51fac04aba9aea381e81dab064776fe898550980/tests/current/G015_ALPHA28_RESIDUAL.asc). Même Lib et mêmes quatre ABK, ne remplacer que l'ASC. Le nouveau journal porte SOURCE_TAG G015_ALPHA28_RESIDUAL_V2.

## Rejouer uniquement si nécessaire

1. Sauvegarder l'ancienne Lib installée, copier l'alpha.28 dans le même slot APSystem ; vérifier SHA256 de la copie installée. Redémarrer AMOS/WinUAE sans Save State. AGA PAL, 68030, JIT ON (configuration fonctionnelle habituelle ; consigner tout écart). Chip/Fast disponibles suffisantes.
2. Copier les quatre ABK et l'ASC dans le même répertoire Amiga-visible ; SYS: inscriptible. Programme vierge, Project → Merge ASCII. Lancer Runtime (PRG_STATE 1). Le banc enchaîne les écrans automatiquement. Observer les deux scènes de sprite traversant la bande opaque : PF0 derrière, PF3 devant, sans clignotement anormal. Retour AMOS et absence de Guru nécessaires. En cas d'échec, arrêter et transmettre le dernier stage/journal ou écran.
3. Si B revient normalement, compiler un nouvel exécutable avec le vrai AMOS Compiler, lancer le même ASC, observer le même rendu et la fermeture. Pas de réutilisation d'un ancien programme tokenisé/compilé.

## Résultats attendus par exécution

| Indicateur | Attendu |
| --- | ---: |
| CHIP_BANKS_STAGED | 3 |
| PF_OK | 55 |
| PIXEL_OK | 76 |
| SWAPS | 20 |
| VIS_SEQUENCE | 2 |
| OPENED / CLOSED | 11 / 11 |
| RESULT / ERR / CLEAN_ERR | 1 / 0 / 0 |
| VERDICT | PASS |

Neuf écrans cache : 1..8 plans et 8 plans HiRes, deux pages chacun ; 78 appels cache avec succès attendu, 16 refus attendus ; captures FICON contrôlent 16 lignes et 9 mots par ligne. Deux écrans entrelacés Playfield seuls. Refus ModeID incompatible, couleurs non représentables, modes PF invalides et après DB. Aucun End sur écran ouvert ; mémoire échantillonnée avant/après opérations avec journal encore ouvert (pas une preuve d'absence universelle de fuite). VIS_SEQUENCE atteste seulement l'exécution, pas la qualité du rendu. Mode réel et capacités AmigaOS à constater.

**À transmettre :** `SYS:G015_A28_RUNTIME.TXT` et `SYS:G015_A28_COMPILED.TXT`, retour visuel et réglages WinUAE si différents. PRG_STATE -1 pour C ; le log INTERPRETED est distinct et non demandé. Le SHA imprimé par l'ASC est attendu, pas mesuré en RAM. B/C fonctionnelles V2 confirmées par les journaux ; D et PRG_STATE 0 non testés. [Rapport](../../docs/G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md).

**Clôture :** [Runtime](../../docs/evidence/G015_A28_RUNTIME_2026-12-15.TXT) et [Compiler](../../docs/evidence/G015_A28_COMPILED_2026-12-15.TXT) PASS ; 55 PF, 76 captures, 78 succès cache, 16 refus, 20 swaps, 11/11 Close, deltas Chip/Fast 0 chacun. VIS_SEQUENCE 2 atteste l'exécution, pas un rendu mesuré. Accord auteur « ok allons y » pour promotion ; réserve End et D non testée. Le banc reste unique et figé pour régression ; M21-P0 ouvert sans nouvelle campagne active.
