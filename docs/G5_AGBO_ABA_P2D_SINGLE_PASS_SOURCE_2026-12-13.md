# G5-ABA P2d — intégration source Draw mono-parcours et conservation G5

**13 décembre 2026 — P2d privé MC68020, non installé.** Étape autorisée par le « ok go » de l'auteur. **Aucune modification de `dist/AMOSPro_AGA.Lib`, de `LAST_GOOD`, des ASC/ABK ni des sources historiques.** Branche unique : `main`.

## Base de preuve et état

- Bibliothèque de TEST active **0.15.0-alpha.25** : **199 216 octets**, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. `LAST_GOOD` distinct, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`.
- Problème original : remplacement ABA forcé d'une banque AGBO **au même pointeur, taille, génération et tête**, mais pixels différents ; le P0j alpha.25 accepte par erreur l'ancien cache Chip. Voir [P1](G5_AGBO_ABA_AMOS_NOTIFICATION_AUDIT_2026-12-13.md), [P2a](G5_AGBO_ABA_P2A_EVENT_EPOCH_2026-12-13.md), [P2b](G5_AGBO_ABA_P2B_CHIP_BRIDGE_2026-12-13.md) et [P2c](G5_AGBO_ABA_P2C_FRAME_GATE_AP20_2026-12-13.md).
- Cible **MC68020 / 68EC020 minimum**. Toute la campagne ci-dessous exécute du vrai code source-réémis sous Unicorn/AMOS-Exec-Gfx **mockés**, pas un programme WinUAE Runtime B ni un vrai exécutable AMOS Compiler C.

## Source privée et raccordement

[Source `m19_g5_aba_p2d_draw_join_emit.py`](../tools/m19_g5_aba_p2d_draw_join_emit.py) : vérifie les SHA Git blob historiques de quatre émetteurs P0j, les réémet d'abord byte-exact, puis compile dans des **namespaces Python privés** quatre modifications de source à ancrage unique. Elle ne modifie aucun fichier source historique :

1. **P0j-b3** : l'image résout le cache Chip via `p2b_lookup_entry`, **refuse** la copie ancienne au lieu du `explicit_bank_lookup_entry` historique non protégé.
2. **P0j-b4** : après le **précontrôle existant de toutes les images Bobs**, `arm_entry` installe le `Bnk.Change` propriétaire. Dans **le parcours Draw existant** et pour chaque Bob actif, `p2b_resolve_entry` reconstruit paresseusement la banque Chip si l'époque a changé avant le Blitter. **Aucun troisième parcours des 64 slots**.
3. **P0j-b5 Close** : désarmement uniquement lorsque le vrai écran est fermé et la barrière B7 réinitialisée ; jamais lors d'un Close encore en échec.
4. **P0j-b7-m1 multiframe / End** : conservé dans sa variante **m1** (B7 initial refuse le second Draw). Le callback de banque n'est détaché qu'après réussite du véritable End ; un timeout Safe/Disp conserve les ressources et le hook.

**Source native P0j/B7-m1 combinée : 23 796 octets**, SHA256 `3c58c99ec18e2e9c6f1dec70594c28b244b68a3397b089b4e87af938d7af5e9a`. Le résultat contient l'émetteur P2a de 444 o, le pont P2b, et conserve les garde-fous existants `DIRTY/READY`, preflight image, Safe/Blitter/WaitBlit et Swap sans les présenter comme modifiés dans l'alpha.25.

[Banc `test_m19_g5_aba_p2d_single_pass_cpu.py`](../tools/test_m19_g5_aba_p2d_single_pass_cpu.py) : **80 contrôles MC68020 PASS** sur deux placements simulés, dont rendu pixels exacts après ABA, 2e frame fonctionnelle, allocations sans recopie inutile, échec AllocVec refusé sans DMA ni Swap, Close réussi désarmant le hook, timeout End conservant le hook puis End complet le retirant. Preflight image invalide refuse la frame avant armement.

## Chaîne P2d complète et budget

[Audit `m19_g5_aba_p2d_full_layout_probe.py`](../tools/m19_g5_aba_p2d_full_layout_probe.py) : reconstruit **en mémoire** tous les émetteurs BOBS P2d au moyen d'injections Python temporaires et rétablit ensuite les sources originales. Chaîne contrôlée : P0j/B7-m1, B8, Bank Free, P1a getter, P1b hotspot, P1c priorité, P1d limite, P1e edit, P2a collision, P2b Flip, P2c Plans et P2d Auto Update.

| Mesure issue des sources et de l'alpha.25 | Octets |
|---|---:|
| Source P2d historique réémise (SHA vérifié) | **53 890** |
| Source P2d complète P2d+ABA mono-parcours | **55 858** |
| Écart de source (même contexte) | **+1 968** |
| Unité AP20 BOBS active (index 248) | **63 342** |
| Unité BOBS hypothétique après ajout | **65 310** |
| Plafond réel AP20 Compiler | **65 534** |
| **Marge théorique restante** | **224** |

SHA256 de la chaîne P2d complète *avant réapplication des variantes G5* : `b279e672a8fa4796cf27b08dfb8a358bf5c02b4443841312450d5affb1a6b78a`. Les chiffres constituent **un budget de taille**, pas une preuve de viabilité AP20, de PC16 ou de rendu G6.

### Préserver les axes G5 32767

L'émetteur P2d historique réémis possède encore des comparaisons d'axes historiques. Un simple remplacement des octets de l'alpha.25 ferait donc **réapparaître les limites antérieures** malgré le PASS du correctif ABA.

[Émetteur `m19_g5_aba_p2d_geometry_overlay.py`](../tools/m19_g5_aba_p2d_geometry_overlay.py) : reprend les **13 sources 68020 SHA-pinnées** et la règle officielle `m19_g5_bob_geometry_source.py`, retrouve leurs positions **à partir des labels de la chaîne P2d reconstruite** et impose les **37 fenêtres de code** avec **117 octets modifiés**, exclusivement dans les frontières démontrées. Toute dérive d'instruction, de source, de taille ou de fenêtre fait échouer la qualification ; la longueur du code P2d reste **55 858 octets**. Un contrôle indépendant garantit que la correction source de refus de la **257e banque** reste présente. C'est un **travail source privé** : les banques, le vrai binaire G6 et la bibliothèque restent intacts.

## Preuves CI du source complet

- [**CI native G5 49148659348 — SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49148659348) : réémission P2d complète, overlay des 13 sources/37 fenêtres/117 octets, 80 contrôles CPU pour le Draw protégé et toutes les régressions P2a/P2b/P2c/P0f/P0c/B7 End/Safe/Disp/793 multiframe PASS.
- SHA256 après application des fenêtres G5 à la source P2d privée de 55 858 octets : `ce159b594920e125d1940510007221f763403ce7f5abc12079e487ff71d6d062`. Les sources historiques ont été réémises après les injections temporaires et retrouvées byte-exactes ; aucune candidate AP20 n'a été empaquetée.
- [**CI native/provenance & chemins 49148659359**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49148659359) : statut à considérer séparément de la CI source/CPU. Ni WinUAE Runtime B ni Compiler C.

## Blocage restant avant candidat AP20 de test

**Aucune Lib AP20 intégrée n'est sortie du banc.** Le groupe BOBS réel alpha.25 contient un préfixe source historique, un bloc P2d et un **suffixe G6** (RGB24, Copper/Sprite et autres ajouts). Les points suivants sont bloquants :

1. Remapper et valider sur la **candidate exacte** les **19 stubs publics AP20** dont les offsets pointent après la zone réémise ; vérifier toutes les relocalisations PC16/PC32, callbacks et réentrées des unités.
2. Reconstruire sans régression les **octets G6 spécifiques à l'alpha.25**, notamment ses branches internes et celles vers le P2d modifié. Ne jamais coller un suffixe binaire G6 à une nouvelle base et déclarer la liaison correcte sans les sources/audits.
3. Prouver **tous** les chemins publics consommateurs de Chip (Draw normal, priorité, hotspot, édition/transformations, auto-update, collision), la validation de données AGBO et les conditions `Bnk.Change` pendant Close/End. Le banc 80 CPU vérifie le P0j/B7-m1, et la reconstruction des autres modules ne prouve **pas** encore leurs scénarios ABA CPU.
4. Faire Gate A intégrale **sur le SHA d'une véritable candidate AP20 reconstruite en mémoire**, puis demander un **accord distinct pour remplacer** `dist/AMOSPro_AGA.Lib` (unique point de distribution). **Gates B Runtime et C Compiler réelles**, D physique séparée.

Contrat AMOS connu : `PLOAD` notifie **avant** le transfert, `BANK SHRINK` n'émet pas de notification mais est détecté via sa taille ; Compact et des écritures non notifiées à taille identique restent **hors garantie**. Aucun hash 16 Mio par frame n'est ajouté.

**Conclusion : le Draw P0j/B7-m1 ABA est protégé dans une source native privée, la chaîne P2d est réémise et les axes G5 sont préservés ; la liaison AP20/G6 complète et toute bascule restent à faire.**
