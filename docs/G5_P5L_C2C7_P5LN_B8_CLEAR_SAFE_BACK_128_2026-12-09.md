# G5-P5l-c2c7 — B8 Clear BACK 128 Bobs, étape privée

**09/12/2026 — MC68020/68EC020 minimum ; aucune modification publique.**

## Parent qualifié et source

[CI G5-P5l-c2c6 48251691447 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48251691447) : **62 contrôles CPU MC68020 P5lm PASS** et **12 AP20/HUNK/PC16 PASS**. Candidate RAM source P5lm **225116 octets**, SHA256 `b6fa1fbe009c2adcfc3c9f5a474b1999e51eb8065f912a3fa44af307a30847a4`, **281 sections**, groupe263 **29314 octets**, PC16 max **29444**, stub privé280, **119 signatures AMOS identiques**. Pas de Runtime/Compiler réel ni de preuve DMA physique.

## Ce qui est ajouté

- [Émetteur P5ln](../tools/m19_g5_p5ln_b8_clear_back_128_emit.py) : append-only au source P5lm exact, blob Git source **`375b1cfccbdd01d3bd8c149826d263f886595026`**, sans nouveau propriétaire P5d ni snapshot B8.
- [Tests CPU MC68020](../tools/test_m19_g5_p5ln_b8_clear_back_128_cpu.py) : source natif émis sous deux implantations, deux pages physiques et profondeurs 1/4/8 plans avec BytesPerRow/Rows variables, refus avant capture, propriétaire étranger, epoch erroné, B5 DIRTY/READY, contrôle anti-écrasement de la page front, absence de libération prématurée et fermeture source B7.
- [Builder RAM AP20](../tools/build_m19_g5_p5ln_ap20_128_private_in_memory.py) et [test HUNK/PC16/API](../tools/test_m19_g5_p5ln_ap20_private_link.py) : P5lm parent SHA/longueur exacts, groupe263 append-only, stub privé **281**, anciennes sections inchangées, toutes les **119 signatures publiques byte-exact**.

### Contrat de la primitive privée `p5ln_clear_safe_back_128_entry`

La routine est une **composante sûre, limitée, de remplacement de l'ancien B8 Clear 64**, et non un `Aga Bob Clear` public complet :

1. `p5lc_consumer_guard` valide l'unique propriétaire P5d/P0f **128**, le B8 commun, l'epoch et **B5 IDLE**.
2. Elle vérifie la structure `DBState*` réellement reliée à B8, avec `TypeOfMem` sur ses extrémités, puis lit le `front` physique effectif 0 ou 1. Aucun mode vidéo, largeur, hauteur, profondeur ou stride fixé dans ce nouveau service.
3. Elle exige le snapshot **déjà valide** de la vraie page **BACK** (bit1 pour back0, bit2 pour back1), sans capture automatique qui effacerait le décor.
4. Appelle `p5lb_b8_restore_entry` : restauration du **Bitmap physique non affiché** via la séquence SafePort/WaitBlit et l'ancienne source B8. Aucun `Swap`, aucune modification d'un Bob, aucun reset inventé de l'état B5.
5. Si une restauration amorcée échoue, tente de placer le B7 en état **DIRTY** via le callback original authentifié (jamais un succès forcé). Aucun `FreeMem` ou Close.

**Limitation voulue :** B5 DIRTY/READY est refusé. L'ancien Clear historique pouvait récupérer davantage de cas, notamment DIRTY ; ce nouveau service ne remplace donc pas encore le Clear public ni les dix bloqueurs 64. La transaction globale autour du rendu et les éventuels échecs partiels de copie doivent encore être vérifiés au-delà de l'émulation CPU.

## Statut / protection

**CI CPU et AP20 c2c7 : en qualification**, aucun résultat PASS c2c7 revendiqué sans log. [Workflow](../.github/workflows/m19-g5-p5lh-chip-retire.yml). Les Gates B AMOS Runtime, C vrai AMOS Compiler, D physique, et Gate A intégrale publication restent **NON EXÉCUTÉES**. Les six sources et fichiers protégés demeurent inchangés : `dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/SPRITE_PUBLIC.asc`, `tests/current/AGSP_HOTSPOT_TEST.ABK`, `tests/passed/` et archives.
