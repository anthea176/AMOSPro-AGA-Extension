# G5-P5l-c2c6 — completion transactionnelle privée d'ouverture AGA, propriétaire 128 Bobs

**09/12/2026 — MC68020/68EC020 minimum. Pas de nouvelle Lib et aucune commande publique raccordée.**

## Source autoritative et objectif

Depuis [P5ll c2c5](G5_P5L_C2C5_P5LL_OPEN_ROLLBACK_128_2026-12-08.md), [CI 48174712972 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48174712972) : **70 CPU MC68020 PASS**, **12 AP20 PASS**. Candidate RAM P5ll **224520 octets**, SHA256 `7c0d769429b2573fe56e52d7504dd43eca4330c1fa398a9ad29af92e585babff`, 280 sections, groupe263 28724 octets, PC16 max28846, stub privé279 et **119 signatures AMOS inchangées**.

**But c2c6 :** sur un écran déjà ouvert par le **vrai B7 Screen Open original**, exécuter de manière ordonnée le boot du propriétaire P5k/P5d puis l'allocation des **deux snapshots B8**. Aucun nouveau gestionnaire d'écran, aucune copie des 128 Bobs et aucun format vidéo fixe.

- [Émetteur P5lm MC68020](../tools/m19_g5_p5lm_open_completion_transaction_emit.py) : append-only au source P5ll exact, blob Git source `68095f0c3baa040801665d38f9a7431a545177bd`, conserve P5k/P5lb/P5ll et les sources B7 originales.
- [Tests CPU source émis](../tools/test_m19_g5_p5lm_open_completion_transaction_cpu.py) : deux placements simulés, double page, propriétaire unique, refus de double completion sans fermeture du premier écran, callback falsifié, échec de première ou deuxième allocation B8, fermeture B7 source et libération P5ll.
- [Builder RAM AP20](../tools/build_m19_g5_p5lm_ap20_128_private_in_memory.py), [tests HUNK/PC16/API](../tools/test_m19_g5_p5lm_ap20_private_link.py), [workflow CI](../.github/workflows/m19-g5-p5lh-chip-retire.yml) : source P5ll SHA/longueur verrouillés, groupe natif 263 uniquement append-only, stub privé280, anciennes sections inchangées, **119 signatures publiques identiques**.

## Contrat exact P5lm

**Entrée** `p5lm_complete_open_128_entry` : A5 = propriétaire AMOS de l'écran B7 ouvert, A0 = callback P5i source réel ; sortie D2=0, D3=1 succès/0 refus. Préserve l'ABI AMOS.

1. Vérifie les marqueurs/prologues de callback P5i et de `guarded_close_entry` B7 original, les deux extrémités TypeOfMem et l'adresse obtenue par delta de **labels source**.
2. **Avant tout boot**, exige **Screen* encore vivant dans l'état AGA B7** (source A5+0x1c8, validation mémoire), puis P5k/P5lb/B8/pool totalement libres. Une completion répétée sur écran actif **refuse sans appeler Close**, sinon elle risquerait de fermer un écran déjà utilisé et d'orpheliner B8.
3. Appelle `p5k_boot_entry` (une table P5d 128 et son enregistrement callback) ; sur succès appelle `p5lb_b8_bind_entry` (deux pages physiques snapshot, allocation atomique, taille calculée depuis le vrai BitMap).
4. Si l'allocation B8 échoue, appelle le **B7 guarded Close source**, puis `p5ll_abort_unbound_open_after_close_128_entry` : celui-ci exige Screen* NULL, B8 et P5lb vides, P5k authentifié et B5 IDLE **avant** de retirer P5d/P5k. Un refus de fermeture ou de retrait ne force jamais `FreeMem`.
5. Si P5k boot échoue, le rollback P5d est celui du code source original P5k ; B7 Close est invoqué sur le chemin d'échec. Pas de succès tant que le B8 complet n'est pas lié.


**Régression idempotence détectée en CI (48250998465 FAIL, corrigée sur source)** : une nouvelle tentative après fermeture réallouait puis relibérait P5d avant de découvrir Screen* NULL. La première correction avec `life_preflight` P5d a été rejetée (CI 48251323466 FAIL sur ouverture normale) : ce service exige déjà une table P5d active. Le garde définitif vérifie donc l'état B7 AGA `Screen*` **avant toute allocation**, sans solliciter `life_preflight`. La CI corrigée doit prouver ouverture normale et refus après Close sans nouvelle allocation. Ce FAIL historique ne vaut pas validation du correctif : seule une CI ultérieure PASS le prouvera.

## Limites de validation

Il s'agit d'une **completion après le vrai Open**, **pas d'un remplacement du token public `Aga Screen Open`**. La fermeture publique `Close/End`, les dix propriétaires/consommateurs publics historiques à 64 Bobs et la sérialisation des routines via la tâche AMOS restent des **bloqueurs**. Les essais MC68020 modélisent Exec, graphics, Blitter, SafePort/WaitBlit et Close : aucune preuve de quiescence DMA sur vrai Amiga.

**Qualification c2c6 : CI CPU/AP20 à relever avant de déclarer PASS ; Gate A intégrale publication/B vrai Runtime/C vrai AMOS Compiler/D Amiga physique non exécutées.** Ne pas inventer d'essai manuel ni modifier `tests/current/`.

**Protégés :** `dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/SPRITE_PUBLIC.asc`, `tests/current/AGSP_HOTSPOT_TEST.ABK`, `tests/passed/` et archives.
