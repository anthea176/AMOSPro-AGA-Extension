# M19 S3a.3 — P4 : raccord AMOS vers handoff Intuition, source uniquement

**06/12/2026 — P4 source MC68020 assemblée, 64 cas CPU/OS mock PASS, non intégrée à la Lib.** Suite du défaut [alpha.17 -206 précisément localisé](M19_S3A3_ALPHA17_INDEPENDENT_AUDIT_2026-12-06.md) et des sondes indépendantes [P3a](M19_S3A3_HANDOFF_P3A_WINUAE_PROBE_2026-12-06.md) / [P3b](M19_S3A3_HANDOFF_P3B_SPRITE_WINUAE_PROBE_2026-12-06.md) / [P3c](M19_S3A3_HANDOFF_P3C_NEUTRAL_DMA_2026-12-06.md), toutes déclarées visuellement fonctionnelles par l'auteur **avec JIT activé**. Aucune nécessité de rejouer ces sondes ni de désactiver JIT pour ce travail.

## Fait causal et hypothèse à corriger

L'alpha.17 publie en modifiant **la LOF déjà active** sous Disable dans `src/native/m19_s3/M19_S3A3_EXCLUSIVE_SWAP_MC68020.s`, gardée par `i2h_irq_late` (raster <= 6 en variante naturelle). Runtime a réellement lu **18, puis 14/14 dans le journal** et refusé le premier sprite exclusif : sortie publique `-206` et rollback propre. Ni `WaitTOF` ni la vitesse CPU/JIT ne garantissent un retour avant la ligne6. Augmenter la borne, ajouter des retries ou écrire après la fenêtre n'est pas une correction.

Les trois sondes réussies ont montré le chemin différent : construire les User Copper Lists détachées, puis demander `Intuition/MakeScreen` et `RethinkDisplay` sur l'écran **réellement possédé**. Elles **ne** prouvent **pas** encore la fin des fetch DMA ni le droit de libérer l'ancien flux.

## Code source réellement livré P4

- [Pont MC68020](../src/native/m19_s3/M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s) ; source Git blob `4a7c8d9264ab1951828ac7dde8ed5882324bcc71`. Réutilise sans modification [P2_OS](../src/native/m19_s3/M19_S3A3_HANDOFF_P2_MC68020.s) blob `9f832fdec3d25b79dd1e5baf8c0f9981cdd88ed6`.
- [Banc CPU/OS](../tools/test_m19_s3a3_first_low_os_bridge_cpu.py), blob `d81a1cfd92b6caf506050587317b5c89fe0d6d77`; [workflow](../.github/workflows/m19-s3a3-first-low-os-bridge.yml).
- [CI source P4 47639368912 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47639368912), VASM épinglé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, `-m68020 -Fbin -no-opt`, deux assemblages identiques. **1120 octets** de code plat, SHA256 `ad30d67c03301ca5a411acd638680c264bea797856abe029bfc07c02fcd1e23c`. **64/64 scénarios CPU/OS simulés PASS** : 2 relocations × 2 index de front × 16 cas (positif, garde/race prépubli, refus, MakeScreen/RethinkDisplay ambigu). [Politique CPU/chemins 47639368910 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47639368910). Les appels OS réels ne sont pas exécutés par cette CI.

Les trois entrées privées exposent `P4_BIND`, `P4_REQUEST`, `P4_RETIRE`. `P4_BIND` relève les identités Screen, Window, ViewPort, GfxBase, View/LOF, UCL active et les 4 buffers front/back de l'unique root AMOS avant de remplir un contexte P2 **neuf de 60 octets**. `P4_REQUEST` délègue à P2_OS : remplacement de `UCopIns` sous Forbid court, appels Intuition **hors Forbid**, retour 1 accepté ou -211 incertain. `P4_RETIRE` retourne toujours 0. **Aucune écriture directe dans la LOF, aucun accès canal0, aucun FreeMem/FreeSprite, aucun changement de token AP20.**

## Contrat manquant AVANT raccord au public

**P4 n'est PAS encore le correctif alpha.17 :** les préconditions de `P4_BIND` sont fournies par le futur appelant, pas construites par P4 lui-même. Il manque :

1. **Deuxième UCL complète et détachée** : l'unique `UCopIns` du propriétaire actuel est la liste LIVE. Il faut une nouvelle UCL indépendante, préconstruite pour tous les canaux, sans modifier l'ancienne LOF ni la source encore consommée. Aucune corruption de la propriété de la souris/canal0 ni des 6 canaux hauts ne doit être introduite.
2. **Durée de vie persistante** : le contexte P2 60o + la nouvelle UCL + ses allocations doivent survivre au retour de la commande et rester rattachés au propriétaire AMOS. Le tail natif actuel `S3X_TAIL_BYTES=192` (offsets root 1656..1847) est **occupé** : session16, curseur4, paire56, witness64, swap32, viewgen/safegen/ready12, reserved+journal8. Il n'y a **pas** 60 octets libres pour détourner un champ ; ajouter de l'état exigera une allocation et un suivi d'ownership explicites, ou une extension contrôlée du stockage root et de toutes les gardes correspondantes.
3. **Contrat RC1 synchronisé** : le retour `P2_OS=1` signifie **demande OS acceptée**, pas adoption prouvée du front dans toutes les listes sélectionnables. `Aga Sprite` ne doit pas retourner `1` avant un témoin cohérent du rendu matériel et du cycle de vie, ni transformer `-206` en faux succès.
4. **Gestion des échecs et nettoyage** : toute erreur après un possible changement d'UCopIns est sticky `-211`; les deux générations restent détenues. `Bank Free`, Close et réarmement doivent refuser Free des buffers encore DMA-référencés. Le `P2_RETIRE` actuel reste inconditionnellement bloqué, ce qui empêche encore un cycle complet sans fuite : il faut une preuve de retraite et un protocole OS/DMACON, pas seulement 1 ou 2 VBlank.
5. **Validation intégrée** : greffer le code uniquement via le builder/emitters autoritatifs, vérifier l'image AP20 et les relocations, puis exécuter `require_native_first_publication` de `tools/test_m19_s3a3_dispatch_gate_a.py` sur le scénario réel 18/14/14 **avec RC1**, plus les cas refus/focus/mouse/DB/16–64/ATTACH/fermeture. L'assertion alpha.17 reste rouge **à raison** tant que le chemin complet n'est pas actif.

En conséquence : **P4 est une avancée source/CPU qualifiée, pas une nouvelle Lib ni une Gate B réparée.** Ne pas activer alpha.18, ne pas promouvoir LAST_GOOD. L'alpha.17 et ses tests demeurent inchangés. Pour la suite, créer/posséder la nouvelle UCL et le contexte P2 dans le root AMOS sous contrôle strict des producteurs, puis valider le cycle complet et seulement ensuite envisager la reconstruction de candidate.

## Provenance et protection

- Production active : `dist/AMOSPro_AGA.Lib`, 245660o SHA256 `5469476eee75b7b36a6104de333beb2392b74dcf3cf1c0638ee736f1085e4d94`, blob `485356fd41953b158ded197bcb79280a0a01ca87`, **Runtime B FAIL -206**.
- `dist/AMOSPro_AGA_LAST_GOOD.Lib`, blob `2809b4b409eea9e234df1b96bf2b08bd393d8c85`, protégée.
- `tests/current/SPRITE_PUBLIC.asc`, blob `a38997d5ae9c03374bca2fda833983a9f7e7701e`, et `AGSP_HOTSPOT_TEST.ABK`, blob `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`, inchangés.
- Aucune branche créée, aucun transfert vers Oracle/Fer & Flamme, aucun changement de configuration utilisateur JIT.
