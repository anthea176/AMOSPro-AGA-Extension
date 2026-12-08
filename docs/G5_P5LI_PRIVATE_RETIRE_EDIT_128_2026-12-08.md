# G5-P5l-c2c1 — retrait cache B7 avant edition AGBO 128 (prive)

**08/12/2026 — main, MC68020/68EC020 minimum. GATE A CIBLEE CPU PASS, 44 cas (deux implantations simulees). Aucun raccordement AP20 public ni nouvelle Lib.**

## Perimetre

La premiere tranche G5-P5l-c2c ajoute un unique **emitter prive append-only** au prefixe exact P5lh :

- [Emitter P5li](../tools/m19_g5_p5li_p1e_retire_then_edit_128_emit.py), [test CPU](../tools/test_m19_g5_p5li_p1e_retire_then_edit_128_cpu.py).
- [Workflow de regression existant](../.github/workflows/m19-g5-p5lh-chip-retire.yml), [CI 48161183527 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48161183527) sur le commit [33ce2537](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/33ce25372156a02ab3020f78536bed3b02fc5c41).
- Source ancree : blob Git de P5lh `b4bf8b1fe343764547e34db1809ed4cb52f40b6a`, bloc ancien natif prefixe byte-exact. La cible MC68020 est declaree dans l'emitter et le banc.

L'entree `p5li_p1e_retire_then_edit_128_entry` conserve les six arguments prives D1..D6 de P5lg. Elle appelle la source P5lh originale pour verifier l'etat B5 **IDLE**, l'owner AMOS et la coherence B8/P5d/P0f, puis pour liberer le cache B7 via **le vrai checked_release et WaitBlit**. Un refus P5lh interdit l'edition. Sur succes, elle restaure les arguments et appelle l'edition P5lg (AGBO canonique vide / suppression de la derniere image), avec son allocation AMOS detachee, son rollback et ses 128 estampilles.

**Borne de transaction importante** : si P5lh a libere le cache Chip puis si P5lg refuse une edition, la banque AMOS, ses objets, ses estampilles et les notifications restent inchanges, mais **le cache Chip demeure volontairement retire**. Cette tranche ne pretend pas a l'atomicite Bank+Chip. Elle n'etend pas les chemins P5lf non vides ni les routes publiques.

## Tests exacts sur source MC68020

La CI a execute [44 cas CPU P5li PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48161183527) sur deux placements simules. Elle couvre :

- refus sans enregistrement P5k, refus B5 READY sans liberte Chip ni mutation de banque ;
- refus d'un A5 etranger sans liberer le cache ;
- Swap du modele vers IDLE, nettoyage via P5lh / WaitBlit modelise et suppression de la derniere image P5lg ;
- insertion apres AGBO canonique vide ;
- rejet d'arguments P1e invalides, avec controle du maintien de la banque et retrait Chip deja autorise.

Les regressions historiques P5lh/P5lg/P5lf/P5le/P5ld/P5lc/P5lb/P5k et les **12 controles AP20 P5lh** ont passe dans le meme workflow. **Ces 12 AP20 portent sur l'ancienne candidate P5lh RAM de 223612 octets, SHA256 `37f495890764263a0436c7bdef46020cca84a428dc9ea3a94f39efb05cf50fa6` ; P5li n'est PAS encore lie a une candidate AP20.** Le rapport attendu `BLOCKED_PUBLIC_128` conserve ses dix consommateurs historiques 64.

Les services AMOS, Exec, graphics, Blitter, Safe/WaitBlit et DMA sont **MODELISES**. Gate A INTEGRALE de P5li non executee ; Gates B Runtime, C vrai AMOS Compiler, D Amiga physique et quiescence physique DMA non executees. Ne pas transformer les deux placements CPU en Gates B/C.

## Suite G5-P5l-c2c

1. Etablir l'invariant de publication publique 128 : toutes les routes Open/Bob/Off/Draw/P1e/P2d/Update/Clear/Swap/Close/End partagent le meme proprietaire P5d/P0f, aucun ancien 64 cache.
2. Traiter les 10 dependances publiques de l'audit par familles, avec CPU/ABI/AP20 et traces de refus ; garder un seul constructeur source de candidate RAM jusqu'a qualification.
3. Definir le nettoyage B7/B8/deux pages avec quiescence effective Safe/Disp/DMA, y compris les refus et echec Close/End. Ne jamais FreeVec une ressource encore referencée.
4. Gates A complete puis une seule campagne manuelle transversale Runtime B et Compiler C sur candidate **autorisee**, D physique distincte.

**Inchanges :** `dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/SPRITE_PUBLIC.asc`, `tests/current/AGSP_HOTSPOT_TEST.ABK`, tests valides et archives. Aucun test Sprite/Copper manuel relance, aucun changement de branche et aucune installation.
