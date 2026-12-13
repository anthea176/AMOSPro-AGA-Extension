# G5-ABA P2c — garde de frame MC68020 et placement AP20

**13 décembre 2026 — P2c PRIVÉ SOURCE ONLY : 72 contrôles CPU PASS ; aucun Draw public ni Lib modifié.**

## Base exacte

- `main` ; bibliothèque active `dist/AMOSPro_AGA.Lib` **0.15.0-alpha.25** de **199 216 octets**, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. `LAST_GOOD` **136 708 octets**, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, protégé.
- Sources de provenance : [registre P0c 256](../tools/m19_g5_agbo_registry_full_source.py), [pont P2b](../tools/m19_g5_aba_p2b_chip_bridge_emit.py), [émetteur source P2d](../tools/m19_p2d_bob_auto_update_emit.py), [wrapper V2 AP20](../tools/compiler_bridge_v2_probe.py), [liaison AP20](../tools/ap20_v2_island_dispatch.py).
- CI [G5 P2c 49146554385 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49146554385), [politique native/destination 49146554461 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49146554461). **Gate A ciblée sur source privée et services AMOS/Exec/Gfx MOCKÉS** : ni WinUAE Runtime B, ni véritable AMOS Compiler C, ni Amiga physique D.

## Ce qui a été implémenté

[Émetteur `m19_g5_aba_p2c_frame_gate_emit.py`](../tools/m19_g5_aba_p2c_frame_gate_emit.py) : réémet byte-exact le pont P2b (y compris les 444 octets de callback P2a et la correction du registre 256), puis y ajoute **240 octets** de garde de frame privé. **21 368 octets natifs** au total, SHA256 `85bdaf8b023edce67a29600582146b8c5a8433549e56888750a4f21b94678001`.

Entrée **`p2c_frame_guard_entry`** : A5 = programme AMOS propriétaire, A4 = GfxBase valide ; sortie D2=0, D3=1/0, autres registres/pile préservés. Elle :

1. Lit l'époque P2a armée et refuse si son compteur est empoisonné, absent ou étranger.
2. Appelle le **vrai `image_frame_preflight_entry` P0h/P0j** : toutes les images Bobs actives et les identités sont contrôlées **avant** de recopier la mémoire Chip.
3. Parcourt les **64 slots Bob dans l'ordre stable**, ignore ceux qui sont inactifs, relit les actifs via `relay_read_entry` puis `relay_checked_read_entry` et appelle `p2b_resolve_entry` pour leur banque d'origine. En cas d'échec de stage, refuse **sans publier** l'ancien cache.
4. Relit l'époque en fin de parcours : un changement pendant la validation provoque le refus complet.

Cette routine **ne dessine pas**, ne modifie pas le sélecteur de banque AMOS, ne Swap pas et ne remplace ni `B7 DIRTY/READY`, ni les gardes Blitter/DMA. L'armement P2a, le raccordement au véritable Draw et le désarmement lié à Close/End publics nécessitent encore une liaison native intégrale.

## Tests réels exécutés (émulation CPU, pas WinUAE)

Le [banc P2c](../tools/test_m19_g5_aba_p2c_frame_gate_cpu.py) a exécuté dans Unicorn **MC68020** deux placements fictifs, baptisés `interpreted` et `compiled` : **20 contrôles pour ABA et banque seule + 16 pour les deux banques, à chaque placement = 72 PASS**. Couverture :

- Prototype source réel et sauvegarde des registres, 64 slots, absence de callback et refus d'un propriétaire étranger.
- Garde avant premier cache scellé, puis frames répétées **sans copie Chip supplémentaire**.
- `BANK SHRINK` sans notification, ABA exact avec remplacement de pixels mais identité identique, échec forcé d'`AllocVec`, puis restage réussi ; l'ancien buffer n'est jamais publié par le garde.
- Deux Bobs indépendants sur banques 10 et 11 : une notification globale provoque une nouvelle validation par banque **au premier accès seulement**, sélection AMOS préservée.
- `ERASE`, refus de frame, `Close` idempotent et libération du registre privé.

La même CI a conservé les tests P2a **42 CPU / 5 HOST**, P2b **84 CPU**, P0f **50+44**, P0c **64**, G5 ABA historique **128**, P0j End/Safe/Disp **88** et multiframe **793**, tous PASS dans leurs périmètres respectifs. Le **défaut ABA de l'alpha.25 reste intact** : aucune fonction publique ne pointe vers P2c.

## Audit AP20 exact (aucun binaire synthétique livrable)

Le [banc de taille/lien AP20](../tools/test_m19_g5_aba_p2c_ap20_budget.py) est exécuté sur la **Lib alpha.25 réelle du checkout**, distincte du sandbox historique R88. Il vérifie ses 260 parties AP20, le SHA de l'émetteur P2d et la fenêtre P0c source de la banque active.

| Grandeur | Résultat exact |
|---|---:|
| Unité BOBS | index AP20 **248** |
| Taille actuelle | **63 342 o** |
| Plafond réel V2 Compiler | **65 534 o** |
| Réserve actuelle | **2 192 o** |
| Ajout de P2a+P2b | **1 920 o** |
| Ajout du garde P2c | **240 o** |
| Taille hypothétique après ajout | **65 502 o** |
| Marge résiduelle hypothétique | **32 o** |
| Position insertion P0j dans BOBS | **26 246** |
| Stubs AP20 BOBS devant l'insertion | **8** |
| Stubs BOBS à relier derrière l'insertion | **19** |
| Déplacement absolu PC16 maximal actuel entre stubs/groupes | **6 390** |

**Attention : cette taille n'est pas une Lib reconstruite.** Aucun splice exécutable ni correction de branches n'a été tenté. Les **19 stubs qui pointent au-delà de 26 246** ne peuvent pas conserver leurs anciens offsets après un ajout interne de 2 160 octets. Les BSR/BRA internes doivent aussi être **réémis depuis les sources** ; `pc16_displacements()` sur un simple blob allongé ne garantit pas la validité de ces branches, ni les conditions Runtime/Compiler.

La réserve de **32 o** ne prouve pas qu'on puisse ajouter les hooks du Draw, le cycle Close/End, les contrôles d'armement et les retours d'erreur. **Ne pas forcer une réécriture binaire ni des NOPs pour entrer dans le groupe.**

## Décision de conception P2d avant Lib de test

La meilleure prochaine opération est un **plan de redistribution / factorisation source**, non une promotion immédiate :

- Privilégier la **fusion du garde d'époque dans le parcours de Bob déjà présent** plutôt qu'un second parcours de 64 slots pour éviter les coûts CPU et économiser des octets. Chaque contrôle restage avant toute exposition du cache, sans toucher au parcours graphique validé.
- Si le budget ou les distances PC16 refusent ce raccordement, examiner une **séparation d'un sous-composant en unité AP20 dédiée** avec son état propriétaire partagé et une **liaison vérifiée** ; une simple duplication d'unité P0j recréerait un registre Chip distinct et serait incorrecte.
- Qualifier une candidate **émise intégralement depuis les builders** : 19 stubs remappés, labels/branches relatifs, registre 256, GetP/AP20/ABI, 64 Bobs, mémoire Chip, 4 Mi-pixels/16 Mio, G6 RGB24/Sprites/Copper et fermetures. Exiger une Gate A complète sur le SHA exact, puis B Runtime/C Compiler et D indépendamment.

**Conclusion P2c : source privée fonctionnelle en CPU mock, problème de dimensionnement et de liaison AP20 démontré, pas de Lib installable.** Accord de bascule supplémentaire nécessaire pour toucher à `dist/AMOSPro_AGA.Lib`; `LAST_GOOD`, `tests/current/` et les sources historiques restent inchangés.
