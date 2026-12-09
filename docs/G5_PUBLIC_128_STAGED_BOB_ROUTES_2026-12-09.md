# G5-P5p — Essai AP20 en RAM des routes Bob/Off/Draw 128

**09/12/2026 — MC68020/68EC020 minimum. BANC NON INSTALLABLE.
Ne modifier ni dist/, ni LAST_GOOD, ni tests/current/, ni tests/passed/.**

## Parent réellement qualifié

G5-P5lo BUSY r2 : [CI native/AP20 48261825441 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48261825441)
sur `2f6b1370`, **84 cas CPU + 12 AP20 PASS**. Image RAM
226216 octets, SHA256 `3602c7a7b547d97ade04cd512a9dfae1d107e6a12de18ba919c8d51f936d1b5c`,
283 sections, groupe263 30388 octets, PC16 max30534. B5 BUSY=3 pendant
l'appel au restaurateur B8 puis remise à IDLE seulement si SafePort+WaitBlit
réussissent. C'est une preuve CPU/OS modélisé et HUNK ciblée, **pas** une
qualification de sérialisation réelle ou de DMA.

## Nouveau travail P5p : relier trois entrées dans un HUNK transitoire

[Builder de mise en place en RAM](../tools/m19_g5_public_128_staged_bob_routes.py)
et [test](../tools/test_m19_g5_public_128_staged_bob_routes.py) :

| Signature AMOS conservée | Entrée source privée existante |
| --- | --- |
| `aga bob` — `I0,0,0,0` | `p5k_bob_set_entry` |
| `aga bob off` — `I0` | `p5k_bob_off_entry` |
| `aga bob draw` — `0` | `p5k_bob_draw_entry` |

Le builder reconstitue exactement l'image P5lo depuis le builder P4b et
les emitters épinglés. L'original a **119 signatures** et les commandes
publiques historiques pointent toujours sur le moteur 64.

Pour vérifier la compatibilité RBSR/PC16 sans installer un état mixte :

1. Conserver intégralement les anciens stubs publics, unités natives et
   signatures de commandes, sans rebâtir ni désassembler la Lib installée.
2. Insérer trois stubs d'essai RBSR **au voisinage physique du groupe 263
   d'origine**, avec `GetP` avant les deux commandes paramétrées. Faire
   suivre la véritable unité P5lo source inchangée et rebaser les anciens
   stubs privés qui pointent vers son nouvel indice.
3. Ne modifier **que les trois indices de jetons** concernés, uniquement
   dans la copie HUNK RAM. Contrôler leur grammaire, l'ensemble des PC16,
   les sections HUNK, les offsets natifs et le retour réel du dispatcher
   sous deux placements CPU modélisés.
4. Exiger en fin de test que l'audit des **dix chemins historiques 64**
   reste bloquant. Il n'y a **aucun** public Open/End, Close 128, P1e/P2d
   ni B8 unifié par ce montage.

**Important :** cette expérience prouve seulement que les trois routes
pourraient être représentées proprement dans une structure AP20 de test.
Elle **ne prouve pas** que mélanger ces routes 128 avec les sept autres
consommateurs publics restés 64 serait sûr. **Le HUNK transitoire ne doit
jamais être exporté comme `AMOSPro_AGA.Lib`.**

**Indices réellement relevés en CI sur la candidate P5p :**

| Commande | Indice public d'origine | Nouvel indice dans la copie RAM | PC16 direct initial (hors portée) |
| --- | ---: | ---: | ---: |
| `aga bob` | 220 | 264 | +69678 octets |
| `aga bob off` | 222 | 266 | +69666 octets |
| `aga bob draw` | 229 | 267 | +69618 octets |

Le groupe privé source 263 devient 268, après deux marqueurs `GetP` et trois relais. Les références privées de part et d'autre de l'unité sont corrigées ; les sections publiques historiques 0..256 demeurent octet pour octet. **Aucun jeton public de la Lib installée n'est modifié.**

## Qualification

- [CI P5p 48264443260 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48264443260) sur `632363bd` : **92 CPU P5k PASS +33 contrôles AP20/HUNK/PC16/dispatch PASS** ; candidate RAM 226256 octets SHA256 `6cd82327bba58b30dc01d6dcb6fbdd9b841de0b45d84eda883f991edfc4d6abb`, 288 sections, source native d'origine inchangée dans le groupe268, **119 signatures AMOS intactes**, PC16 max30534. Deux placements de dispatch modèle, pas le vrai AMOS Compiler.
- Politique CPU et chemins : vérification distincte.
- Gates A intégrale publication / B vrai AMOS Runtime / C vrai AMOS
  Compiler / D Amiga physique : **non exécutées**.
- `dist/AMOSPro_AGA.Lib` alpha.14 et LAST_GOOD, ASC/ABK inchangés.

**Suite :** résoudre le propriétaire Open/Close/End et les autres dépendances
de 64 avant toute reconfiguration des véritables jetons publics.
