# G5C1b — alpha.62G5C1B candidate source
**01/01/2027 — contrat approuvé par auteur, source-only au départ, Gate A PASS le 02/01/2027.**
[Contrat préalable](M21_G5C1B_AGSP_CAPTURE_AUDIT_2027-01-01.md), parent alpha.61 SHA256 `1dd83f629b5ff580071df691f68d60fe3edcbb22c8a6e08041bcf25c192b94da`.
- [Gate 203](../src/native/m21/M21_G5C1B_AGSP_CAPTURE_MC68020.s) : append, seul offset Get 8, fallback C1a/mono inchangé. Frame 1668 o (708+960), deux scratch AllocVec dont work 4120+128*W. Guard bank+owner+registry réutilisé avec témoin complet de capture y compris RGB24 ; commit P1i cloné avec guard après Lst.Cree. Noyaux S2d capture/repack assemblés depuis sources existantes. Aucun affichage sprite.
- [Façade 280](../src/native/m21/M21_G5C1B_CAPTURE_FACADE_MC68020.s) : append, accès via owner+540 (resolver +42) et delta source vérifié. Réutilise g3b_resolve, g5b2_write_allowed, m21o_cm ; grant, pitch, physique, padding, mode, ColorMap, scroll, spans et sélection avant toute lecture de pixels. RGB24 local snapshot ; WaitBlit puis recheck. Owner +0, aucune nouvelle entrée AP20, aucun changement de table 280.
- [Builder](../tools/build_m21_g5c1b_in_memory.py) : parent alpha61 exact, anciens groupes identiques sauf déplacement BRA.L +20..23 du groupe203, append 203/280 et titre. Deux Lib_Empty, limites PC16, Compiler Yes/No statiques. Version/SHA/taille réels à relever en CI, aucun binaire produit localement.
- [CPU](../tools/test_m21_g5c1b_cpu.py) : exécution des vraies routes sur deux placements avec mocks OS, oracle AGSP indépendant, 4 layouts profondeur, deux pages PF1, PF2, couleurs, transparence, refus et races jusqu'au publisher, C1a/G5B4/G5B3c2 régressions prévues. Pas de PASS natif local : vasm/unicorn indisponibles.
- [ASC prototype](../tests/proto/m21_g5c1b/M21_G5C1B_CAPTURE.asc) : 4 couples, 12 captures, 20 refus, oracle plan/palette/génération, swaps et 4 closes. Préflight strict PASS local ; aucun test Runtime/Compiler effectué. Bascule distincte uniquement après CI verte et accord auteur.
- Lib active alpha.61, LAST_GOOD, ASC actif, Mixed Depth et archives protégés. Pas de modification d'API ou promotion. D non testée.

## Gate A — 02/01/2027

- [CI initiale](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53195907640) : deux builds identiques, annulée à 20 minutes (surcoût du hook Python par instruction). Aucun PASS attribué à cette exécution.
- [Reçu](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53196893473) : reconstruction exacte des groupes.
- [CI corrigée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53217817789) : deux builds identiques, 281236 o SHA256 `a4b4595653733379c96df222d1d4d170488f75031e7cbedfb6d7b0c8cd54c39c`. G5C1b 8, G5C1a 4, G5B4 12, G5B3c2 12 combinaisons CPU PASS, owner 8332. Hooks limités aux services AMOS/Exec/Gfx, aucune assertion supprimée, aucun changement de code natif.
- Bascule TEST autorisée sur main : Lib exacte, ASC G5C1b ; G5C1a déplacé à l'identique vers tests/passed. LAST_GOOD, Mixed Depth et autres archives inchangés. B/C/D à établir.

## Validation Gates B/C — 02/01/2027

Auteur « ras » (aucun problème graphique). Logs exacts reçus : tag M21_G5C1B_V1, version 0.15.0-alpha.62G5C1B, CPU_ATTNFLAGS 32823. SHA de Lib attribué par contexte de campagne, non imprimé par ASC.

| Mode | Prg State | RESULT / ERR / STAGE / PASS | CASES / EDITS / REFUSALS / CLOSE_RETURNED | Chip / Fast delta | Verdict |
|---|---:|---|---|---|---|
| Runtime | 1 | 1 / 0 / 50 / 5 | 4 / 12 / 20 / 4 | 0 / 0 | PASS |
| Compiler (sans Include Error Messages, protocole auteur) | -1 | 1 / 0 / 50 / 5 | 4 / 12 / 20 / 4 | 0 / 0 | PASS |

- [Runtime brut](evidence/M21_G5C1B_RUNTIME_2027-01-02.TXT), SHA256 `85cfebaf818bd1986d83572d72a53935ae393df1ba83e17c2687d3781d152d13`.
- [Compiler brut](evidence/M21_G5C1B_COMPILED_2027-01-02.TXT), SHA256 `6eafd128c8fcfe9eaf9598ae81bac0ce292d1fb493d420bc033bfb653cd137bb`.
- CI post-bascule commit `a735fbfb24a0940cc56f36bfc03b0f44a7bdddb7` : 30/30 PASS, dont [G5C1b](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53218485587), [politiques](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53218485774). D physique, strict0, mesures endurance/non-JIT non établies. Aucun affichage DMA Sprite testé dans G5C1b.
- G5C1b clos fonctionnellement, aucune promotion. [Audit G5C2](M21_G5C2_SPRITE_DMA_AUDIT_2027-01-02.md) à valider.
