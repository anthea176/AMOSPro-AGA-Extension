# M19 S3a.3 — P15 : sources privées P4/P5/P7/P8 liées dans LIFE AP20

**06/12/2026 — SOURCE ONLY / qualification CI à constater.** Travail consécutif à [P14](M19_S3A3_P14_V15_AP20_MEMORY_2026-12-06.md), sur `main` exact à l'ouverture `9e05c54d41a03a5b6d3b7eab4d0d580e11987074`. Aucun changement de Lib active, de LAST_GOOD, des commandes utilisateur, de l'ASC ni de l'ABK. **Aucune activation P5 ni nouvelle publication Copper.**

## Objectif fonctionnel

P14 a lié la structure root v15 dans un AP20 privé réel (215780o), mais les helpers P4/P5/P7/P8 étaient encore assemblés uniquement en unités autonomes. P15 relie leur **source 68020 existant et intact** en append *inert* dans **LIFE 143**, pour vérifier le dernier chemin de compilation avant d'étudier un relais privé CORE. Il ne crée ni stub CORE, ni token, ni appel public.

Le wrapper [P8](../src/native/m19_s3/M19_S3A3_FIRST_LOW_LOF_WITNESS_MC68020.s) inclut [P7](../src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s), puis [P5](../src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s), [P4](../src/native/m19_s3/M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s) et [P2](../src/native/m19_s3/M19_S3A3_HANDOFF_P2_MC68020.s), sans réécriture de leurs octets ni leurs conventions. Une empreinte blob Git fixe de chaque source est exigée.

## Contrat et tests

- [Builder P15](../tools/build_m19_s3a3_p15_private_ap20_in_memory.py) réutilise le builder P14, le checkpoint v14 exact, le schéma v15 et le même émetteur `revise_core`/ `pack_linked_revision`. Son seul nouveau contenu est un include P8 en queue de LIFE. La préparation copie dans le répertoire temporaire les cinq includes exactement vérifiés ; les fichiers originaux ne sont pas modifiés.
- La table de labels source relève les adresses privées `P2_RETIRE`, `P4_BIND`, `P5_PREPARE`, `P5_REQUEST`, `P5_RETIRE`, `P7_CANCEL`, `P8_VERIFY` dans LIFE, avec garde d'unicité, de bornes et d'ordre. Elle sert uniquement de **témoin**, aucun appel public à ces adresses n'est généré.
- Le wrapper P8 est **réassemblé deux fois indépendamment** avec VASM épinglé `-m68020 -no-opt`, puis la queue de l'unité LIFE issue du vrai lien AP20 est comparée octet à octet à cet assemblage autonome. Le témoin déjà qualifié P8 est **3486 octets**, SHA256 `34afa392d7976411a926a95c4f7c1b40018a0e70da81051c9ebc8d2b35b2a116`. Toute différence fait échouer la CI.
- [Workflow P14/P15](../.github/workflows/m19-s3a3-v15-ap20-in-memory.yml) reconstruit la source historique isolée, vérifie le parent v14 SHA256 exact, conserve les mêmes audits AP20/PC16 et compare les fichiers protégés avant/après.

Un PASS n'exige **aucune écriture** dans `dist` ; le statut reste `private_helper_referenced_by_core=false`, `helper_not_public=true`, `safe_to_link_public_ap20=false`, `safe_to_free_any_stream=false`, `installable=false`, `gate_A_complete=false`.

## Ce que P15 ne prouve pas

Un assemblage identique ne garantit pas la sûreté d'exécuter les helpers depuis AMOS : le protocole de borrow root+v15 et l'ownership Intuition restent à intégrer et à qualifier. Les simulations CPU P4–P8 sont antérieures ; aucune nouvelle Gate B/C/D ni nouvelle preuve Copper hardware/DMA n'est revendiquée. Le retrait des flux Chip demeure bloqué (`P2_RETIRE` ne devient jamais une autorisation). Le Runtime alpha.17 reste **FAIL -206**.

## Suite

Si P15 est vert, le raccord suivant devra être une **entrée privée authentifiée** CORE→LIFE, uniquement après signature du contrat ABI, contrôle de racine nommée et preuve que les anciens chemins Runtime/Compiler ne peuvent pas atteindre les helpers par hasard. Le caractère inerte doit être conservé jusqu'à la qualification. Ne pas remplacer la Lib active sans nouvelle autorisation.
