# M21 G5C1a — AGSP metadata, alpha.61G5C1A source candidate
**01/01/2027 — TEST active ; Gates A/B/C PASS, visuel RAS auteur.**
Contrat [G5C1 audit](M21_G5C1_AGSP_BANK_AUDIT_2027-01-01.md), approuvé par auteur.
Parent alpha.60G5B4 SHA256 01e59d6344dbdf820ec3297feda0ef1664d0d65b66110b93e034f724b157eaef.
Aucune modification de dist, LAST_GOOD, tests/current, tests/passed ou archive.
## Delta
- [Native](../src/native/m21/M21_G5C1A_AGSP_MC68020.s), [builder](../tools/build_m21_g5c1a_in_memory.py).
- Alternative sans champ d'owner : interception des 6 offsets dans le gate local du groupe 203,
  seule modification du préfixe ancien +20..23 puis append. Toutes autres routes passent
  par le gate antérieur ; groupe 280 et owner 8332 octets intacts.
  Aucun token/ABI AP20 supplémentaire ; les fonctions conservent 1/0 et RGB24/-1.
- Sélection canonique unique, mêmes helpers AGSP validés et code S2i
  plan/emit repris par génération source ; commit P1i cloné avec guard
  DPF après Lst.Cree. Les symboles sont recoupés par sites d'appel
  du parent reproduit exact (SHA groupe 203 et cibles contrôlés), pas un nouveau
  binaire historique injecté. Registre AGSP v12 validé par les helpers
  privés historiques, root global-only vérifié, aucun canal pris.
  Libération du borrow sans RemSemaphore ni reclaim, même pour un root vide étranger.
- Bank Free limité à la sélection avec preuve de registre sans objets ;
  Get, Show, Off, priorité, flip, collisions ne changent pas.
## Gate A
[CPU](../tools/test_m21_g5c1a_cpu.py) : dispositions AP20 runtime/direct
modélisées, deux PF, payload AGSP indépendant, rollback, sélection,
palette, hotspot, refus, registry et fallback ancien. CI ajoute G5B4
et G5B3c2, rebuild exact deux fois et SHA du candidat.
VASM Linux et Unicorn non disponibles dans la session locale ;
syntaxe Python et génération/receipts source vérifiés, assemblage
et exécution CPU délégués à la CI. Aucun PASS natif revendiqué avant CI.
## Futur test
[Prototype ASC](../tests/proto/m21_g5c1a/M21_G5C1A_AGSP_BANK.asc)
non actif ; quatre couples de profondeurs, metadata avant DB et sur PF2,
Free non destructif, refus, visuel PF1/PF2. Sans Get/Show.
Après Gate A et accord de bascule : Runtime Prg State=1, puis Compiler
Prg State=-1 **sans Include Error Messages**, logs RAM M21_G5C1A_RUNTIME.TXT
et M21_G5C1A_COMPILED.TXT. Attendus RESULT 1, ERR 0, 4 cas,
20 edits, 20 refus, 4 closes ; relever Chip/Fast et visuel, D séparée.

## CI initiale
[53187468655](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53187468655) : parent exact et protections PASS ; VASM erreur 2027, label requis pour branche locale longue. Correction : labels réels sur segments contigus du groupe parent et contrôle de préfixe byte-exact. Nouvelle CI requise.

## CI 2 — assemblage et test spécifique PASS, régression à corriger
[53187844291](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53187844291) : deux reconstructions identiques, 277044 octets ; SHA256 `1dd83f629b5ff580071df691f68d60fe3edcbb22c8a6e08041bcf25c192b94da` ; groupe 203 38326 octets (+3658), groupe 280 intact. `M21_G5C1A_CPU_PASS 4 layout/PF pairs`. Le modèle historique `context_size` ne reconnaissait pas alpha.61 et attendait 848 au lieu de 8332 octets au FreeMem de l'owner ; l'oracle garde les contrôles d'intégralité et de libération, avec valeur de taille exacte alpha.61. Aucune modification du binaire candidat. Nouvelle CI intégrale requise (G5B4 et G5B3C2).

## CI 3 — Gate A PASS
[53188442756](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53188442756), commit `077665ec5f036b908b7df3c7c26275017e688e1c` :
- Deux builds byte-exact, 277044 octets, SHA256 `1dd83f629b5ff580071df691f68d60fe3edcbb22c8a6e08041bcf25c192b94da`.
- `G5C1A_OWNER_SIZE_EXPECTED 8332`, `M21_G5C1A_CPU_PASS 4`, `M21_G5B4_CPU_PASS 12`, `M21_G5B3C2_CPU_PASS 12`, `G5C1A_SOURCE_CPU_GATE_A_PASS`.
- Les 13 workflows déclenchés par ce commit sont verts. Préflight et intégrité des chemins protégés PASS.
- Aucun test Amiga Runtime/Compiler ni validation graphique matérielle à ce stade. Lib active alpha.60G5B4, LAST_GOOD, banc actif, Mixed Depth et archives inchangés. Bascule alpha.61G5C1A soumise à accord explicite de l'auteur.

## Activation autorisée
[Reconstruction exacte](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53191716483), SHA256 `1dd83f629b5ff580071df691f68d60fe3edcbb22c8a6e08041bcf25c192b94da`, blob `67f70eaeb10a5ea41eb4861108d62774d03d4be9`. Lib TEST et banc unique activés ; G5B4 archivé byte-exact, LAST_GOOD, Mixed Depth et archives existantes inchangés. B/C/visuel/D non testés.


## Validation Gate B/C auteur — 01/01/2027
Lib active alpha.61G5C1A : les deux journaux reçus, même tag M21_G5C1A_V1, CPU_ATTNFLAGS 32823. Verdict graphique auteur RAS.
| Mesure | Runtime (Prg State 1) | Compiler (Prg State -1) |
| --- | ---: | ---: |
| RESULT / ERR / STAGE | 1 / 0 / 50 | 1 / 0 / 50 |
| CASES / EDITS / REFUSALS | 4 / 20 / 20 | 4 / 20 / 20 |
| CLOSE_RETURNED / VERDICT | 4 / PASS | 4 / PASS |
| CHIP_DELTA / FAST_DELTA | 0 / 0 | 0 / 0 |
- [Runtime brut](evidence/M21_G5C1A_RUNTIME_2027-01-01.TXT), SHA256 `84453457c392638230532860858249f51a03752578ca8d3262e87ef6b26886fc`.
- [Compiler brut](evidence/M21_G5C1A_COMPILED_2027-01-01.TXT), SHA256 `16f7618b456a0636e5f21b2c5f4535f4ffffb9d227fd0f7175f5ab0dc273cbbd`.
- A/B/C PASS, visuel RAS ; D et mesure de performance non établies. Périmètre métadonnées uniquement, pas de capture ni affichage matériel.
- CI post-bascule c45ecf9 : 14/29 PASS, 15 anciens workflows appelaient le vérificateur de livraison G5B4 sur alpha.61. Correction des appels vers vérificateur G5C1a ; aucun changement de code natif, binaire ni ASC. CI corrigée : 17/17 PASS sur [4fc8612](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/4fc86124fe8cff97572e8fff286a95368432fb4e/checks).
- Suite : [audit et contrat G5C1b](M21_G5C1B_AGSP_CAPTURE_AUDIT_2027-01-01.md), accord préalable avant implémentation.
