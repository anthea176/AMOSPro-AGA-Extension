# G5-P5f — Précontrôle privé des 128 Bobs, banques et présence d’image

**8 décembre 2026 — SOURCE + CPU MC68020 ciblé PASS, AP20/B7/B8 toujours non raccordés.**

## Reçu GitHub

- [Émetteur natif](../tools/m19_g5_frame_preflight_128_emit.py), [banc CPU](../tools/test_m19_g5_frame_preflight_128_cpu.py), [workflow](../.github/workflows/m19-g5-frame-preflight-128.yml).
- **[CI 48100521430 : SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48100521430)** sur commit [`1f6eed30`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/1f6eed30c917f53270551cc493a5dd0a11eb04e8).
- **208 scénarios ciblés CPU MC68020 PASS**, 4 configurations (2 placements × profondeurs 1 et 8 plans), plus [72 régressions P5e](G5_CONSUMERS_P1E_P2D_2026-12-08.md) PASS et audit de blocage public conforme.
- Binaire natif **isolé, non AP20**, 5 692 octets, SHA256 `80eb7b140576b590c6f08df436ad5d210a0fc06dc84fe3c14de4796c9f6508ba`. Préfixe P5e byte-exact, 70 instructions MC68020 supplémentaires reconnues par Capstone. Provenance P5d/P5e et builder de référence P4b maintenue.

## Fonctionnalité réelle des deux entrées

| Entrée privée | Preflight exhaustif avant rendu | Retour |
| --- | --- | --- |
| `frame_bank_128_entry` | Validité de l’îlot P5d-a (owner A5, racine et shadow, `TypeOfMem`), flag actif 0/1 de chaque Bob ; appel de **P0f `identity_check`** sur *chaque* actif (bank payload via `Bnk.GetAdr`, génération, head, adresse, taille, AGBO validé) | D3=1 si tous valides, sinon 0 |
| `frame_image_128_entry` | Tous les contrôles ci-dessus, puis **présence de l’ID demandé dans le répertoire AGBO v1** (`count` de 1 à 4096, entrées de 40 octets après header de 32 octets) | D3=1 si toutes les images actives existent, sinon 0 |

Les deux entrées préservent les registres AMOS hors résultat numérique D2=0/D3=0 ou 1. Elles n’exécutent ni Chip staging, ni Blitter, ni Swap. Le parcours des 128 slots suit leur ID, sans dépendance au numéro de banque actuellement sélectionné ; un slot inactif est sauté.

**Contrat d’image limité à la présence** : le format AGBO v1 impose un compteur/déploiement de répertoire précis ; le test ne prétend pas vérifier tous les champs `width/height/depth/stride/pix_off/pix_len/mask_off/mask_len`, ni les dimensions d’écran réelles et le clipping. Ces contrôles restent nécessaires dans le nouveau P0j/B7 avant le premier pixel. Les contraintes d’image générales ne doivent pas être recopiées depuis les caps arbitraires de l’ancien P0j.

## Correctif du premier essai

La première CI (48100103565) a correctement refusé le parcours après plusieurs Bind. Un diagnostic intermédiaire (48100321513) a isolé un défaut de registre : le nouveau précontrôle stockait son **mode** dans D5, mais `life_preflight` P5d-a utilise D5 comme scratch de fin de plage. Les deux modes vérifiaient donc la présence d’image.

Le correctif [`1f6eed30`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/1f6eed30c917f53270551cc493a5dd0a11eb04e8) sauvegarde le mode dans le **cadre de pile privé** avant `life_preflight`. Un Bob 128 lié à une **image absente** donne alors `frame_bank=1`, `frame_image=0` comme prévu ; la restauration de l’image rend `frame_image=1`. Les deux premières CI restent des échecs historiques, la preuve actuelle est uniquement 48100521430.

## Tests réels du modèle CPU

- P5d-a Open/Reset/Close privé avec allocation 3072 octets `AllocMem/FreeMem`, propriétaire erroné et identité du pointeur.
- Banque 10 et 11 avec AGBO produits par les tests historiques `Get Aga Bob`, sélection indépendante de l’identité en banque, Bnk.GetAdr capturé sur services AMOS simulés.
- Bobs **1/64/65/127/128**, image présente/absente, banque dont la génération change, AMOS `Cur_Banks` coupé, flags d’activité corrompus, erreur de `TypeOfMem`.
- Tests à deux profondeurs 1 et 8 ; registres, pile, canaris, pixels préexistants, table d’objets et signatures vérifiés inchangés par les entrées de précontrôle.
- **AmigaOS et AMOS simulés** avec Unicorn, **vraies instructions 68k émises** exécutées. Ce banc ne valide ni le Compiler V2 en exécution, ni le chipset AGA, ni la compatibilité des autres dimensions/profondeurs.

## Reste bloquant avant candidate publique

1. **P0j complet 128** : vérifier image, géométrie, profondeur/stride réels, masque/planes et bornes calculées sans plafond logiciel arbitraire, tous les slots avant toute copie.
2. **P0h/P0i/B7** : remplacer partout les parcours historiques 64, relier les nouveaux stamps/objets et assurer refus global/transaction atomique avant tout Blitter.
3. **P1e/P2d/B8** : relier les vraies transactions aux 128 records ; réparer Restore/Clear/Retry sur **deux pages physiques**, sans Swap après refus.
4. **Close/End** : fermer les utilisateurs du tableau externe avant `FreeMem`, aucun pointeur pendant ni double libération.
5. Construire depuis G5-P4b une **candidate AP20 entièrement en mémoire**, vérifier budget CORE145 exact, PC16, relocations, ABI, puis Gate A complète ; seulement ensuite un banc transversal Runtime **B** / véritable Compiler **C**. Gate **D** physique séparée.

**Verdict : G5-P5f CPU ciblé PASS ; moteur public 128 toujours `BLOCKED_PUBLIC_128` ; Gates A intégrale/B/C/D non exécutées.** La Lib active **0.15.0-alpha.14**, `LAST_GOOD`, les ASC/ABK et archives restent octet pour octet inchangés. Le nombre 128 est un palier privé transitoire, pas la borne générale du futur moteur.
