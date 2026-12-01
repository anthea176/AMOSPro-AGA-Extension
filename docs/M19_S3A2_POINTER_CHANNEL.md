# M19 S3a.2 — canal 1 sans atteinte au pointeur OS

**01/12/2026 — P1 engagé source-only après accord auteur « ok go ».** Parent actif alpha.10 S3a.1, [A/B/C et visuel PASS](M19_S3A1_NATIVE_BC_2026-12-01.md), 178228o SHA256 `53307d958554be08d8cb399291d02aeade542d45873bf028234701b9a9253ecf`. MC68020+. [Source autoritative alpha.10](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/77923dce0fc6f30b1fcc70a4afad53d1a70b5672/tools/build_m19_s3a1_in_memory.py). [P1 source natif](../src/native/m19_s3/M19_S3A2_CHANNEL_PLAN_MC68020.s), [oracle](../tools/m19_s3a2_channels.py), [test CPU](../tools/test_m19_s3a2_channel_plan_gate_a.py), [CI](../.github/workflows/m19-s3a2-channel-plan-gate-a.yml). CI à relever ; aucun PASS nouveau anticipé.

## 1. Contrat et décisions conservatrices

Le canal 0 reste OS. Le canal 1 n'est pas présumé libre : OS réservé, descripteurs/streams, Copper LOF/SHF, pointeur attaché ou contexte non prouvé interdisent l'acquisition. Ne pas déduire la disponibilité de `Aga Mouse Cursor(0)`. La paire 0/1 partage les couleurs (simples 17..19 sous le contrat de palette actuel) et la priorité : **aucune écriture ColorMap, BPLCON2/BPLCON4, DMA ou manipulation du pointeur OS ajoutée pour S3a.2**. La largeur/FMODE doit rester compatible avec le pointeur ; aucune modification implicite. Vérifier ce contrat sur les deux versions V39/V40, puis en conditions natives ; les bits de preuve du P1 ne constituent pas une preuve OS.

Conserver l'ordre de choix 2,3,4,5,6,7 ; canal 1 uniquement en dernier recours de l'allocation AUTO (couche 0), pour un simple 2 plans compatible avec les couleurs existantes. Les couches explicites 1..3 continuent de viser 2/3,4/5,6/7. Aucun attaché sur 0/1, aucune migration automatique, aucune nouvelle signature en P1. L'éventuel Getter de rang 0 pour un objet canal 1 reste un contrat à confirmer à l'intégration (ne pas confondre rang lu et AUTO en entrée). `Aga Sprite Playfield` conserve sa protection de la paire 0/1 ; ne pas promettre une priorité indépendante du pointeur. Le maximum visé est sept simples ou trois attachés et un simple sous conditions. Si la preuve OS ne peut être établie, le comportement à six canaux reste disponible et sûr.

## 2. P1 — planificateur privé

Projection proposée v12, pas de registre persistant livré : six slots historiques au root+52, chaque record de 228o, suivis du slot 6 (canal 1) à +1420. Fin projection +1648 ; si ce schéma est retenu pour P2, globals +1648/+1652 et allocation nommée 1712o (header +56). Version v11 refusée par le futur emprunt v12 avant lecture du slot supplémentaire ; aucun cast ni conversion destructive. Le maintien des offsets 2..7 limite les changements ; tous les consommateurs de masques, slots, scan/drain, collision et géométrie restent à auditer.

Le noyau est dérivé du source P1 S3a.1 qualifié ; aucun appel OS, allocation, publication ou mutation persistante. ABI : A0 projection empruntée et étendue prouvée, D0 kind, D1 rang, D2 masque réservé OS, D3 bits 0..2 palettes des trois paires historiques / bit3 compatibilité palette paire0, D4 largeur, D5 ID, D6 masque de preuves :
- bit0 : pointeur OS normal, non attaché, canal 0 réellement réservé ;
- bit1 : références canal 1 absentes ou exact reçu détenu ;
- bit2 : largeur/FMODE compatible avec l'opération et pointeur ;
- bit3 : priorité et mapping palette de la paire 0 prouvés sans mutation.

Quatre preuves cumulatives, OS bit0=1 / bit1=0 et palette compatible nécessaires au nouveau choix canal1. Si un objet canal1 est déjà publié et la preuve dérive, refuser les nouvelles allocations ; **ce refus n'est pas une stratégie de retrait**. Le futur drain devra gérer les états incertains sans libérer ni écraser le pointeur. D0 retourne canal 2..7 ou 1, -1 indisponible, -2 entrée/snapshot malformé ou dérive. Doublons ID, largeur incompatible et fragmentation restent refusés. D1-D7/A0-A6 préservés, aucune écriture hors pile. Helper palette pure, 17 pour canal1 simple et -1 pour canal0 ou canal1 attaché.

## 3. Qualification et suite

Gate A P1 visée : parent alpha.10 reconstruit deux fois depuis le commit qualifié de main, deux assemblages VASM -m68020 identiques, oracle 65536 comparaisons au choix historique et fallback, 7024 appels de planification par relocation CPU (deux implantations), refus d'entrée et de snapshot, saturation/reprise, mélange, garde des lectures/écritures, ABI et helper palette. Tous les scénarios réels et intégrés restent à faire ; les preuves D6 sont des entrées du banc, non des résultats de graphics.library.

P2a : registre v12 commun et tous les parcours (dont Close/End et collisions), vérifier UNIT142/PC16 et réserve 16 Kio. P2b : établir les véritables gardes pointeur/OS, acquisitions, relecture après appels et retrait indépendant ; démontrer qu'aucune opération sur 1 ne modifie les références/ressources de 0, préserver les voisins et traiter les changements du pointeur. Si impossible, arrêter cette extension plutôt que forcer une allocation. P2c : intégration source-only et régression publique avec garde v11 historique ; P3 : Gate A intégrale exacte, une campagne AMOS B/C et visuelle après autorisation de livraison. Tester pointeur normal, masqué/réaffiché, mouvement, saturation, réservations externes, retour Workbench et fermeture. Gate D distincte. S3a.3 non engagée.

Lib/ASC/ABK alpha.10 et LAST_GOOD inchangés. L'ancienne Gate A intégrée S3a.1 devient manuelle ; seule la nouvelle Gate P1 est automatiquement ciblée jusqu'à intégration. Aucun nouveau binaire installable, aucun nouveau test WinUAE demandé.
