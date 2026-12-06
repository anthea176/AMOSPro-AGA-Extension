# M19 S3a.3 — P18 : contrat de publication, priorité au -206

**06/12/2026 — audit de protocole et test hôte seulement, pas de correction Runtime.**
Origine : [alpha.17 audit indépendant](M19_S3A3_ALPHA17_INDEPENDENT_AUDIT_2026-12-06.md), WinUAE Runtime B FAIL `-206`, première garde de publication `i3c16_i2h_irq_late`, `VBeamPos=18 > 6`. L'acquisition du canal1 et le staging ont franchi leurs gardes dans ce cas. Le problème prouvé est la dépendance à la reprise de la tâche après `WaitTOF` avant la ligne6. Aucun essai de répétition ou élargissement de la fenêtre n'est un correctif valide.

## Décision de travail : arrêter d'ajouter des gardes sans publication

**Objectif prioritaire** : une vraie publication fonctionnelle et sa retraite DMA prouvée. Le root v15 et les guards P14–P17 ne constituent pas une candidate AMOS. Les helpers P5 ne sont pas activés ; Gate B alpha.17 reste rouge.

[Source effective](../src/native/m19_s3/M19_S3A3_EXCLUSIVE_SWAP_MC68020.s) : USER Copper `WAIT $0e41` = ligne **14**, quatre MOVE vers SPR0/SPR1, puis `WAIT $2201` = ligne **34**. La fenêtre alpha.17 vérifie `pre <= 6` et `post < 10`. Le VPOS18 observé se situe après la ligne14, **mais la lecture de VPOS seule ne prouve pas** que le Copper a effectivement exécuté le bloc, ni qu'il ne peut le rejouer.

## Chemin de correction retenu pour l'étude native

1. **Référence fonctionnelle OS**, avant toute optimisation : étudier un `UCopList` détaché mis à jour hors liste matériellement active et reconstruit par Intuition (`MakeScreen` puis `RethinkDisplay`) sur un écran propriétaire, avec les pointeurs encore épinglés. Cela impose de vérifier la propriété de la fenêtre/écran et les conséquences de la reconstruction globale ; **ne pas** appeler ces routines depuis Forbid/Disable. À tester sur une sonde spécifique avant tout raccordement au moteur et sans détournement du sprite0 OS.
2. **Alternative différée n+1** à examiner seulement si la reconstruction OS ne peut pas répondre au besoin : prouver indépendamment que les quatre MOVE ont été consommés dans la frame n, qu'aucun COPJMP/restart/second producteur ne peut les exécuter à nouveau, et que la mutation est terminée dans la même frame ; ne rendre le nouveau stream visible qu'en n+1, sans libérer l'ancien tant que l'absence de référence DMA n'a pas été démontrée. Le simple `VBeamPos>=14` ne suffit jamais.
3. **Prototypes de publication effectifs à comparer** : ancien alpha.17 doit rester FAIL au scénario `18/19`, nouveau protocole doit produire une première frame effectivement visible sans modifier le front déjà lu par le Copper ni les buffers des sprites classiques. Vérifier 16/32/64, attach, buffers DB, présence de canaux étrangers, focus, ViewPort masqués, erreurs d'allocation, fermeture et rollback. Qualifier les transitions et la réutilisation avec preuve indépendante du DMA.
4. **Gate A candidate exacte**, puis seulement après validation et autorisation d'installation Gate B Runtime WinUAE et visuel, C véritable Compiler, D physique séparée.

## Préflight rapide (NON preuve de fonctionnement)

- [Test P18 source et contrat](../tools/test_m19_s3a3_p18_publication_contract.py), [CI 47656020075 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47656020075) : cinq tests hôtes. Le test exige que le code alpha.17 conserve son rejet avant 6 et après 10, refuse la frame `18/19` sans témoin Copper indépendant, refuse toute tentative de publication différée sans identité et verrou d'emprunt, et interdit de déduire une retraite DMA d'un simple VBlank.
- La catégorie `defer_candidate` est **seulement un modèle d'éligibilité** et ne donne **aucune autorisation d'écrire dans une LOF active**. La vraie consommation Copper et l'exclusion de toute réexécution restent des preuves non disponibles. Les tests ne sont ni un banc matériel ni une correction.
- Lib alpha.17 245660o, LAST_GOOD 136708o, ASC et ABK inchangés. **`safe_to_free_any_stream=false`, `public_p5_integrated=false`, `installable=false`. Aucun nouveau binaire AP20.**

## Références de contrat OS

- [AmigaOS Classic Intuition Screens](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens) : `MakeScreen` et `RethinkDisplay`, reconstruction globale et coût important ; ce n'est pas une routine à invoquer à chaque mouvement.
- [Amiga ROM Kernel Reference, User Copper Lists](https://amigadev.elowar.com/read/ADCD_2.1/Libraries_Manual_guide/node036B.html) : fusion des listes intermédiaires dans les listes hardware par MrgCop.
- [AmigaOS Classic Graphics Primitives](https://wiki.amigaos.net/wiki/Classic_Graphics_Primitives) : distinction des listes intermédiaires et matérielles et nécessité de ne pas libérer ce que le Copper utilise encore.

**Suite immédiate : prototype natif de publication OS, pas P18bis de validation de pointeur.** Aucune installation ni libération DMA sans démonstration reproductible.
