# M19 S3a.1-P1b — Décongestion UNIT142 par unité de cycle de vie

**30/11/2026 — P1b Gate A ciblée PASS 4/4.** [CI 46484484425](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46484484425), commit `ed71b2c` : reconstruction double, trois layouts CPU (Runtime, Compiler direct, relais), chacun 576 mouvements, 576 changements, 87 négatifs, 51 cycles de nettoyage, 24 Close/End indépendants, 375 appels Lifecycle. Image mémoire 175312o SHA256 `2f888968ae7393c648fc425f63134bf14bf9bed9ed1db1c29943b08069cb9652`, UNIT142 63418o / 2116 libres (gain 1644o), Lifecycle 1754o, 249 AP20, 118/119. Gate A ciblée seulement ; B/C/D non testées, en particulier le chargement Compiler Close/End sans référence Sprite. Alpha.9 et paire active inchangées.

**30/11/2026 — P1b : link PASS, CPU FAIL, banc corrigé.** [CI 46477168198](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46477168198), commit `09926ce` : double reconstruction PASS, Runtime/direct/relais FAIL au premier Show (`-112`, largeur 16, V39, trois simples). Image en mémoire 175312o SHA256 `2f888968ae7393c648fc425f63134bf14bf9bed9ed1db1c29943b08069cb9652`, blob `eff66d76535bdb1ffe718dd99bde1b77d6bdd53c`, 249 AP20, 118 noms/119 signatures ; UNIT142 63418o / 2116 libres (gain 1644o), span local 52o, Lifecycle 1754o, PC16 Close 66/58. Cause identifiée dans le banc Split : réécriture complète de UNIT142 après initialisation de State, annulant le pointeur Screen. Correctif autorisé (« ok go »), [commit ed71b2c](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/ed71b2c91c8a4dc880cb49f6f4b17889199cf969), limité au banc : écrire uniquement les deux BSR.W relocalisés, vérifier les stubs et comparer toute l'unité au snapshot vivant hors des huit octets de relocation, contrôler State avant/après. Aucun garde ni scénario retiré, builder et natif inchangés. [Nouvelle CI 46484484425](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46484484425) à relever ; P1b non validée, B/C/D non testées. Alpha.9 / ASC / ABK / LAST_GOOD inchangés.

**30/11/2026 — P1b premier run FAIL (4/4 jobs).** [CI 46474553163](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46474553163) : VASM error 3007 `undefined symbol <s2d_c_span>` ; le validateur de cache `M19_S2F_RECEIPT_MC68020.s` utilise aussi ce helper. Correction source-only : conserver une copie locale du helper exact dans UNIT142, extraite du même émetteur compact, assemblée séparément et comparée aux octets du suffixe parent. L'unité Lifecycle conserve sa copie interne inchangée. Aucun garde ni assertion supprimé : normalisation des seuls BSR.W vers Retire, Reclaim ou span, vérification de tous les octets hérités. Le gain net est de 1696o moins taille du helper ; mesure réelle à relever. La première CI reste FAIL, nouvelle qualification requise. Alpha.9 / ASC / ABK / LAST_GOOD intacts.

**30/11/2026 — étape source-only autorisée (« ok allons y »).** Séparer la réorganisation AP20 de la migration v11, sans changer les fonctions alpha.9. **30/11/2026 — P1 Gate A PASS.** [CI 46471305694](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46471305694) : oracle 64000 configurations, 7096 comparaisons + 36 refus + 55 bases palette par relocation CPU (2 adresses), saturation/reprise et mixte PASS. Noyau 584o SHA256 `1ae2aeb720dc9acbcfd52ed4749b54482715ee146f3a6f7cd23a4d63675f4e4f`. Aucune intégration publique.

## Parent exact et choix d'extraction

Alpha.9 active 175200o SHA256 `4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b`, blob `3cad03fe397d4ee3be7cdd6c386d847a03dee18c`. HEAD avant chantier `d4674957c3c511e19ee3d5636ed3a2bd3c8a6b30`, builder mixte source `0ab25e04441717f067c3337fd7e2d5148a84d106`, builder S2d `6f351dedc7a3f09398d0e11adc1d488efa2bad0a`. 118 noms/119 signatures/248 AP20, MC68020+. [A/B/C et visuel parent](M19_S2K_NATIVE_BC_2026-11-30.md). Les modifications concurrentes SIGNAL_AGA sont préservées.

L'[émetteur compact](../tools/emit_m19_s2d_ext_close_slice.py) produit le bloc indépendant Retire/Reclaim et helpers en fin de UNIT142, après root à 63334o (16o). Premier transfert ciblé : 1712o de corps source, pas tout le registre. Aucun garde supprimé ; aucun changement de logique DMA. La cellule root et les anchors historiques State/Bob restent fixes. Deux appels privés conservant A0/A6, retours D0/D1, quarantaine et garanties de libération.

| Taille cible calculée, à vérifier en CI | Parent | P1b |
| --- | ---: | ---: |
| UNIT142 | 65062 | 63366 + taille span |
| Marge UNIT142 | 472 | 2168 - taille span |
| Corps compact Retire/Reclaim dans UNIT142 | 1712 | 16 (stubs) + helper span local |
| Nouvelle unité Lifecycle | 0 | 1754 |
| AP20 | 248 | 249 |
| Commandes / signatures | 118/119 | 118/119 |

Gain attendu 1696o moins la taille du helper span dans UNIT142, pas gain de taille globale. Les évolutions du retrait s'ajoutent à l'unité séparée. La migration du scan/drain v11 peut encore imposer une extraction supplémentaire ; la marge restante ne garantit pas la capacité P2a. Mesurer après assemblage. Aucune affirmation de gain de performance.

## Construction et liaison

[Bridge](../src/native/m19_s3/M19_S3A1_CLOSE_BRIDGE_MC68020.s), [builder P1b](../tools/build_m19_s3a1_close_split_in_memory.py). Les deux builders historiques gagnent un observer optionnel sans changer leur sortie par défaut. P1b reconstruit le vrai alpha.9 et assemble les deux nouveaux fragments depuis la source temporaire préparée, vérifie le corps transféré octet pour octet et n'autorise dans le préfixe UNIT142 que les BSR.W vers les deux symboles et le helper span. Stubs source à placeholders uniques, remplacés par Rbsr + groupe/offset + RTS. Groupe Lifecycle 143 immédiatement derrière UNIT142, sans commande publique. Remappage tokens, stubs et Rbsr Sprite→BOBS (UNIT194/240). Taille max par unité 65534o, PC16 vérifié séparément ; 16 Kio de croissance simulée Lifecycle et Sprite. Portées prévues 14/6 + taille span pour les stubs Close, 310/16694 pour Sprite→BOBS.

## Gate A ciblée

[CI](../.github/workflows/m19-s3a1-close-split-gate-a.yml) : quatre jobs (link double build, Runtime CPU, Compiler direct CPU, Compiler relais CPU) sur la reconstruction exacte ; régression large existante V39/V40, trois largeurs, huit combinaisons simple/attaché, swaps, frame, Off/Bank Free, Close/End, refus OS et reprise après état incertain. [Banc](../tools/test_m19_s3a1_close_split_gate_a.py) : 24 scénarios supplémentaires Close/End par layout, avec/sans trois objets, code Sprite rendu inaccessible après mise en place. Le modèle appelle les entrées natives historiques Close/End ; il ne valide pas le chargeur AMOS Compiler réel lorsque seul Close/End est référencé. Vérifier ce cas par essai natif lors de la future livraison.

P1b source-only, **Gate A ciblée PASS**, pas de Lib installable, pas de modification de l'ASC/ABK/LAST_GOOD. La non-régression intégrale P3 devra adapter tous les indices et implantations qui supposent UNIT142 monolithique. P2a v11, P2b mono-canal, P2c raccord public restent à faire après validation de cette frontière. Aucun test WinUAE maintenant. Aucune branche créée.
