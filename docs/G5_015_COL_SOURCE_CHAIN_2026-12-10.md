# G5 / 0.15 — chaîne native privée de collision P0f/P0j/P2a à 128 Bobs

**État au 10 décembre 2026 — `main`, source `bb193371e87d77ec7bff8ddcbf9f021dac3db471`.** [CI G5 48497784278 : SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48497784278) et [politique CPU/chemins 48497784229 : SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48497784229). **Préflight AP20/MC68020 ciblé uniquement**, pas de Gate A intégrale.

## Fonctionnalité privée réellement exécutée

1. `m19_g5_015_bob_col_pair_chip_128_emit.py` : les identifiants 1..128 utilisent les **deux enregistrements P0f authentifiés**, puis `P0j-b3` résout les images et masques des **banques originales** dans le cache Chip B7 déjà existant ; résultat de travail **120 octets** (deux fois 24+36), sans nouvelle allocation.
2. `m19_g5_015_bob_col_pair_geometry_128_emit.py` : depuis les 120 octets, construit **deux descripteurs P2a de 40 octets** (80 octets), rectangulaires, écrêtés et bornés, en réutilisant l'émetteur P2a historique **SHA-pinné** ; limite d'ID **128**, largeur/hauteur du format AGBO WORD, écran positif paramétrable, contrôles de débordement signé.
3. `m19_g5_015_bob_col_source_kernel_128_emit.py` : **sans descripteur indépendant fourni par l'appelant**, appelle le vrai noyau P2a MC68020 en modes `0` (rectangles) et `1` (masques pixels), puis **relit P0f et compare les deux enregistrements** avant de retourner la collision.
4. Retour privé : **D3 = -1** (refus), **0** (absence de collision), **1** (collision), **D2 = 0**. Pile et registres AMOS, en particulier **A3**, conservés. Une anomalie A3 est apparue aux premiers essais CI, puis a été corrigée en sauvegardant puis rétablissant A3. Le résultat de référence est le **dernier CI SUCCESS**, non les anciens runs rouges.

Le banc `tools/test_m19_g5_015_bob_col_source_kernel_128_cpu.py` confirme **58 contrôles CPU MC68020 PASS** en deux placements Unicorn, avec Bobs **65 et 128**, masques des deux banques originales, oracle pixel hôte, rectangles global/local, erreur d'ID/mode/écran/propriétaire et empreinte périmée. Le banc de géométrie précédent ajoute **42 contrôles CPU PASS**. Les services AMOS/Exec/B7 et DMA sont **modélisés** : les noms de placement `interpreted` et `compiled` ne sont pas des Gates B/C.

## Image candidate RAM vérifiée, NON INSTALLABLE

| Propriété | Reçu exact |
|---|---|
| Builder unique | `tools/build_m19_g5_015_bob_single_candidate_ram.py` |
| Taille candidate | **292 808 octets** |
| SHA256 | `39dc46cd6046bb926d56996778c42cbb7860c91e5d34e20bcdcafcd0edad8294` |
| AP20 | **340 sections**, propriétaire natif **groupe 339** |
| Contrôles HUNK/AP20 | **653 PASS**, 38 dispatchs MC68020 |
| Signatures AMOS | **119 inchangées** |
| Capacité fonctionnelle | **128 Bobs MAX**, IDs 1..128 |
| API publique | **19 routes préparées + 1 Bank compatible / 5 en attente** |
| Statut | **PRIVATE / RAM ONLY / NON INSTALLABLE** |

Les cinq commandes en attente sont `Aga Bob Priority`, `Aga Limit Bob`, `Aga Bob Col`, `Aga Bob Flip`, `Aga Bob Planes`. La CI maintient le verdict d'audit **10 consommateurs historiques à 64 objets : BLOCKED_PUBLIC_128** ; ce blocage attendu n'est pas assimilé à un échec du job G5.

## Bloqueurs réels et prochaine reprise

- Les **hotspots AGBO** proviennent encore de données *trusted caller / fixture hôte* : retrouver les WORDs **depuis les répertoires AGBO des banques originales** et les lier à l'empreinte P0f/P0j dans une transaction native, sans accepter une paire indépendante.
- Le tableau **Limit 129×16** et les dimensions d'écran sont encore fournis comme zones internes de confiance : vérifier leur propriétaire **P5lb/B8**, leur epoch et les bornes de la vraie surface, puis brancher l'écrêtage au rendu B7/Col.
- **Flip** : la transformation logique du hotspot a un test privé, mais la **variante Chip de l'image et du masque** n'est pas matérialisée. Ne jamais annoncer une collision pixel correcte pour un Flip sans cette variante.
- Terminer la fermeture des **25 API**, l'Open/End réel, les relocations Runtime/Compiler, les tests SafePort/Blitter/DMA, puis **Gate A intégrale, B réelle WinUAE, C vrai AMOS Compiler et D matériel** selon disponibilité et décision de livraison. Ne pas déclencher de tests manuels Sprite S3c (annulés).

**Protections conservées :** `dist/AMOSPro_AGA.Lib` **0.15.0-alpha.14**, 180 636 octets, SHA256 `e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7` ; `dist/AMOSPro_AGA_LAST_GOOD.Lib` P2d-L2b, 136 708 octets, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`. Aucun changement des `tests/current/`, `tests/passed/`, ABK ni archives, aucune promotion, branche alternative ou release.
