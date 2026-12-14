# G5/AGBO alpha.26 — notifications AMOS, ABA et registres de banques (14/12/2026)

## Résultat et statut

**Gate A ciblée : SUCCESS pour la sécurité des notifications et les refus attendus. BANK SWAP fonctionnel reste OUVERT en modèle CPU.** [CI complète 49359663695](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49359663695) : vrais octets natifs MC68020 **provenant de la source P2e** sous Unicorn, mais **AMOS / Exec / Graphics / Blitter / dispatcher Bnk.Change modélisés**. Les deux implantations mémoire nommées « interpreted » et « compiled » **ne sont PAS les Gates B/C AMOS**.

**Identité du test** : `main` ; seule Lib de test `dist/AMOSPro_AGA.Lib`, **0.15.0-alpha.26**, **201184 octets**, SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be`. Les octets de l'unité BOBS source-vérifiée sont extraits de la reconstruction P2e SHA256 `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe`, reconstruite byte-exact après titre alpha.26. **260 AP20 / 120 signatures, 64 Bobs, unité BOBS 65310/65534 octets (224 libres)**, inchangés.

- [Banc exact des événements](../tools/test_m19_g5_aba_alpha26_amos_events_cpu.py) : **5 scénarios × 2 implantations CPU**, total **66 contrôles déclarés par implantation / 132**, avec vérification pixels, allocations, callbacks, Close, refus Blitter/Swap.
- [Workflow CI source et émulation](../.github/workflows/m19-g5-p4b-agbo-alpha26.yml) : source VASM MC68020 épinglé, empreintes et AP20, format AGBO 1..8 plans, source P2e en RAM, fixture R88 historique dans `$RUNNER_TEMP`, nouvelle matrice de notifications, régressions P2f des 64 Bobs et contrôle indépendant **255/256/257 banques**. Aucune installation ni paquet Lib.
- **Rattrapage de qualification** : [Gates B Runtime et C véritable AMOS Compiler alpha.26 PASS](M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md) sur **l'ancien banc G5/G6 inchangé** : aucune nouvelle Gate B/C n'est revendiquée pour les mutations de banque du présent rapport. D physique toujours non testée.

## Contrats AMOS de référence, lus directement

Source externe épinglée à `marc365/AMOS-Professional-365`, commit `3e8f53196b80cbb2e01342a89a3545d080bf0de4` :

| Événement | Source AMOS officielle | Règle observée en source |
| --- | --- | --- |
| `ERASE`, même si numéro absent | [`+Lib.s` 2178–2202](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BLib.s#L2178-L2202) | `Bnk.Change` après effacement ; événement global même si rien d'utile ne change. |
| `BANK SWAP` | [`+Lib.s` 2207–2238](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BLib.s#L2207-L2238) | Échange **les numéros** des banques présentes et notifie, sans déplacer leur charge utile. |
| `RESERVE AS DATA/CHIP...` | [`+Lib.s` 2400–2437](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BLib.s#L2400-L2437) | Notification après `Bnk.Reserve` réussi ; refus de mémoire distinct. |
| `BANK SHRINK` | [`+Lib.s` 2440–2448](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BLib.s#L2440-L2448) | Aucun `Bnk.Change` ; la **taille réelle** doit être contrôlée indépendamment de l'époque. |
| `PLOAD` | [`+Lib.s` 4252–4264](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BLib.s#L4252-L4264) | `Bnk.Change` **avant** la lecture des données et avant le traitement du retour Out-of-Memory. Le callback ne peut pas restaurer des pixels à ce moment. |
| Dispatcher `Bnk.Change` | [`+B.s` 1311–1337](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BB.s#L1311-L1337) | Appelle le quatrième callback de chaque extension avec A0 = tête courante de `Cur_Banks` ; **pas d'ID de banque modifiée**. |

Sur l'alpha.26, l'[initialiseur UNIT142](../src/native/m19_p2d/M19_UNIT142_INIT_ENTRY_MC68020.s) ne publie que `A5+456/+460/+464`. Le callback `A5+468` est **installé dynamiquement après le préflight de Draw** par [le lien G5-P2d](../tools/m19_g5_aba_p2d_draw_join_emit.py) et [l'émetteur d'époque P2a](../tools/m19_g5_aba_epoch_emit.py), désarmé sur Close/End réussi. La version alpha.25 initialement auditée [ici](G5_AGBO_ABA_AMOS_NOTIFICATION_AUDIT_2026-12-13.md) **n'avait pas encore cette intégration native** : son statut historique ne doit pas être repris pour alpha.26.

## Relevés sur vrais octets natifs, services simulés

| Banc, deux placements CPU | État observé | Limite de preuve |
| --- | --- | --- |
| `PLOAD` pré-copie sur banque provisoirement invalide | **PASS** : callback sans lecture AGBO ni allocation/Blitter, buffers Chip inchangés ; après remplissage valide de même adresse/taille/génération, **64 Bobs** et nouveau rendu exact, deux banques restagées. | L'opération `PLOAD` est reproduite en fixture, non exécutée par AMOS. |
| `BANK SHRINK` sans notification | **PASS SÉCURITÉ** : longueur physique tronquée de 2 octets, frame `RC=0`, `DIRTY`, **0 nouvelle peinture**, Swap refusé, Close propre. | Pas de vraie réallocation AMOS `Bnk.Schrink`, uniquement l'effet discriminant sur longueur. |
| `ERASE` d'une banque absente | **PASS** : callback global, 64 Bobs conservés ; frame suivante pixel-exact, une recopie Chip par chacune des **2 banques sources** (et non une par Bob). | Coût CPU et mémoire réel d'une banque 16 Mio non mesurés. |
| `ERASE` d'une banque utilisée | **PASS SÉCURITÉ** : source disparue de la chaîne, frame `RC=0`, aucun dessin ni Swap, Close libère les contextes Chip. | Le listage et le callback sont simulés. |
| Callback étranger déjà présent `A5+468` | **PASS SÉCURITÉ** : refus du nouveau Draw, pas de vol du slot étranger, pas de rendu/Swap, Close n'efface pas le propriétaire tiers. | L'identité et la durée de vie du slot sur véritable AMOS restent à confirmer. |
| `BANK SWAP` de 2 banques AGBO actives | **SÉCURITÉ OK, FONCTIONNALITÉ OUVERTE** : échange des numéros (+8) et notification ; **Draw RC=0, état DIRTY, 0 peinture, 0 nouvelle allocation Chip, Swap refusé**. Les Bobs et les buffers sont libérés proprement par Close ; **la frame avec banques permutées n'est PAS produite**. | Ce test ne prouve ni support fonctionnel, ni échec sur WinUAE : aucune vraie commande AMOS `BANK SWAP` n'a été exécutée. |
| Registre 255/256/257 | **PASS Gate A indépendant : 90 contrôles**, 256 banques réellement capturées/stagées dans la fixture P0c, refus de la 257e sans allocation, libération/réinsertion, Close idempotent ; P0j : 254 nœuds de préparation + 2 stages réels, refus 257e. | Émetteurs **historique alpha.25** et modèle CPU ; le bloc de correction est conservé byte-exact dans l'unité BOBS alpha.26 vérifiée par le banc de reconstruction G5. Pas de Runtime réel à 256 banques. |

**Régressions complémentaires rejouées dans la même CI :** 80 contrôles CPU P2e ; P2f 64 Bobs, ABA même adresse avec changement de pixels, plans 1..8 au niveau hôte, Bobs masqués/opaques, collision, Flip, priorité, Update, cohabitation Copper, refus `DIRTY/Swap`. Les mots « interpreted » / « compiled » des bancs CPU désignent **deux implantations mémoire modélisées**, pas un programme interprété ou compilé AMOS.

## Diagnostic de BANK SWAP et prochaine décision

**Résultat reproductible sur les deux placements**, [CI 49359663695](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49359663695) : après échange des identifiants de deux banques possédant chacune 32 Bobs, `Draw RC=0`, `status=DIRTY (1)`, `paint_delta=0`, `chip_alloc_delta=0` pendant l'opération refusée, **aucun Swap**. Le retour sûr est prouvé **dans la fixture**. **La cause native exacte et le contrat attendu de rebinding automatique après échange restent à arbitrer**, sans déclarer un bug réel WinUAE sur cette seule preuve.

**Décision à prendre avant code natif :** après `BANK SWAP` de deux numéros, les Bobs persistants doivent-ils (A) **suivre leur numéro logique** et afficher la banque désormais affectée à ce numéro, ou (B) **rester liés à leur image d'origine**, ou (C) **exiger un réenregistrement explicite** ? Les trois contrats ne sont pas équivalents. Préparer un patch source minimal seulement une fois cette sémantique choisie, analyser son coût dans **224 octets de marge AP20 BOBS** et ses effets sur le cache/ownership, puis tests CPU + une campagne B/C groupée autorisée. Un refus sûr en l'état est préférable à présenter des pixels périmés comme valides.

**Limites structurelles :** les mutations non notifiées à même adresse/génération/taille (`Poke`, extensions tierces dont Compact) ne peuvent pas être universellement détectées par ce seul compteur global ; les collisions d'empreinte ne constituent pas une preuve d'identité. Le callback ne connaît pas la banque touchée et peut restager des banques indépendantes après un événement sans effet. Une vraie couverture AMOS Runtime B, AMOS Compiler C, endurance, et Amiga physique D pour les mutations de banque reste ouverte.

**Aucun fichier `dist/`, `tests/current/`, `tests/passed/`, `docs/evidence/` ni `src/native/` n'est modifié.** Les tests et ce rapport ne constituent ni un correctif moteur, ni une nouvelle version alpha, ni une promotion `LAST_GOOD`.
