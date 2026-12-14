# 0.15 — deux généralisations résiduelles avant M21

15/12/2026 — accord auteur « GO ... » après identification de Aga Cache Blit et Aga Sprite Playfield. Main uniquement. Alpha.27 active et LAST_GOOD identiques, 201184 octets SHA256 ffaa3172b4f3c4c4afa86f1de687ecb1a7c041f717d9f58342c7729b0573af82. Pas de nouvelle Lib installable, pas de changement ASC/ABK ni de promotion. Réserve End Runtime acceptée inchangée.

## AGPC — qualification CPU source PASS

- Emission historique authentifiée par le contrôle du groupe BOBS 248, fenêtre $1464..$1B7E ; code issu de l'émetteur P2.8 et non du désassemblage.
- [Wrapper](../tools/m19_g015_agpc_multiplane_emit.py) et [noyau](../tools/m19_g015_agpc_chip_core_emit.py) dérivés du source P2.8 et du G2 multi-plans. AGPC 360 octets, 16×16, huit plans de stockage, alpha indépendante, ModeID v2 et Safe inchangés. Destination de 1 à 8 plans et profondeur BitMap cohérente ; hautes couleurs non représentables refusées avant Safe même si masquées, sans troncature. Pas de limite arbitraire 4096 dans ce nouveau noyau. Aucun remplacement du noyau FICHIP.
- [Builder RAM](../tools/build_m19_g015_agpc_in_memory.py) : îlot append-only 260/261/262 ; seul champ fonction du token Cache Blit redirigé ; corps original conservé, 260 anciennes entrées byte-exactes, anciennes distances PC16 inchangées. Le nouveau titre alpha.28 est prospectif et non livrable. 203204 octets en RAM (+2020), 263 AP20, PC16 max 6390, coût CHIP permanent inchangé. Pas de mesure de vitesse.
- [Banc CPU](../tools/test_m19_g015_agpc_multiplane_cpu.py) : 1..8 plans, v1/v2, opaque/alpha indépendante, bords, deux pages, géométries au-delà de 4096, refus, ABI, canaris et deux placements AP20 modélisés. [Workflow](../.github/workflows/m19-g015-agpc-multiplane.yml). **PASS : 856 cas (640 draw, 184 guards, 32 wide)** sur [CI 49416597053](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49416597053), SHA256 RAM 41cec73dc8f793932b06fc946e47ee3e637c202bb3e31de28028ce5d0587d3b6. B/C/D non exécutées.

## Playfield — source combinée préparée, CI à relever

[Source MC68020](../src/native/m19_s2/M19_G015_PLAYFIELD_MC68020.s), [builder RAM combiné](../tools/build_m19_g015_remaining_in_memory.py), [banc CPU](../tools/test_m19_g015_variable_playfield_cpu.py), [workflow](../.github/workflows/m19-g015-remaining-combined.yml).

- Source historique réassemblée après retrait documenté du plafond graphics.library V40 (S3a.2), égalité avec unité 256 alpha.27 exigée avant toute substitution. CORE, BOBS et tous les autres groupes inchangés. AP20 et signatures inchangés depuis candidat AGPC.
- Géométrie State/ViewPort et couleurs/profondeur cohérentes, ModeID effectif figé, capacité via GetDisplayInfoData (DIPF_IS_SPRITES et DIPF_IS_SPRITES_CHNG_PRI). Pas de liste blanche de ModeID. Modes étrangers/HAM/EHB/dual-playfield et contextes non prouvés refusés.
- Audits LOF et SHF séparés si interlace, bits BPLCON2 hors priorités conservés par champ. Refus des Copper jumps/SKIP, ownership, registre, DB/UCopList, rollback et -211 conservés. [NDK view.h](https://d0.se/include/graphics/view.h), [displayinfo.h](https://d0.se/include/graphics/displayinfo.h), [copper.h](https://d0.se/include/graphics/copper.h), [gfxbase.h](https://d0.se/include/graphics/gfxbase.h).
- B/C/D non exécutées ; la CI modélisée ne valide pas les vrais Copper compilés par Intuition ni le DMA. **PREPARE**, résultat à relever.

M21 reste bloqué jusqu'à la clôture des deux corrections et à la décision de livraison. Les tests précédents restent historiques, ne pas refaire intégralement G0–G6 en manuel.
