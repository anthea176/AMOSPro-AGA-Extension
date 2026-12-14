# 0.15 — deux généralisations résiduelles avant M21

15/12/2026 — accord auteur « GO ... » après identification de Aga Cache Blit et Aga Sprite Playfield. Main uniquement. Alpha.27 active et LAST_GOOD identiques, 201184 octets SHA256 ffaa3172b4f3c4c4afa86f1de687ecb1a7c041f717d9f58342c7729b0573af82. Pas de nouvelle Lib installable, pas de changement ASC/ABK ni de promotion. Réserve End Runtime acceptée inchangée.

## AGPC — source préparée, qualification à relever

- Emission historique authentifiée par le futur contrôle du groupe BOBS 248, fenêtre $1464..$1B7E ; code issu de l'émetteur P2.8 et non du désassemblage.
- [Wrapper](../tools/m19_g015_agpc_multiplane_emit.py) et [noyau](../tools/m19_g015_agpc_chip_core_emit.py) dérivés du source P2.8 et du G2 multi-plans. AGPC 360 octets, 16×16, huit plans de stockage, alpha indépendante, ModeID v2 et Safe inchangés. Destination de 1 à 8 plans et profondeur BitMap cohérente ; hautes couleurs non représentables refusées avant Safe même si masquées, sans troncature. Pas de limite arbitraire 4096 dans ce nouveau noyau. Aucun remplacement du noyau FICHIP.
- [Builder RAM](../tools/build_m19_g015_agpc_in_memory.py) : îlot append-only 260/261/262 ; seul champ fonction du token Cache Blit redirigé ; corps original conservé, 260 anciennes entrées byte-exactes, anciennes distances PC16 à vérifier. Le nouveau titre alpha.28 est prospectif et non livrable. Taille à mesurer en CI (environ 2 Kio supplémentaires), coût CHIP permanent inchangé. Pas de mesure de vitesse.
- [Banc CPU](../tools/test_m19_g015_agpc_multiplane_cpu.py) : 1..8 plans, v1/v2, opaque/alpha indépendante, bords, deux pages, géométries au-delà de 4096, refus, ABI, canaris et deux placements AP20 modélisés. [Workflow](../.github/workflows/m19-g015-agpc-multiplane.yml). **PREPARE : aucun PASS revendiqué avant lecture des résultats.** B/C/D non exécutées.

## Playfield — deuxième correction, pas encore intégrée

Supprimer les restrictions 320×256×8 et PAL fixe via la géométrie effective et DisplayInfo, conserver ownership, registre de sprites, refus DB/UCopList, vérification BPLCON2, rollback et retour -211. Vérifier séparément les listes LOF/SHF pour les modes entrelacés ; ne pas assimiler une preuve LOF progressive à une preuve des deux trames. Aucune modification native Playfield dans ce lot.

M21 reste bloqué jusqu'à la clôture des deux corrections et à la décision de livraison. Les tests précédents restent historiques, ne pas refaire intégralement G0–G6 en manuel.
