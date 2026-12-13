# G5-ABA P2f — Gate A étendue, 64 Bobs, routes publiques et alpha.26 en RAM

## Complément P2h étendu : 610 contrôles/scénarios CPU ciblés PASS (13/12/2026)

**610 = 606 P2f/P2g précédents + 4 scénarios P2h positifs**. [CI **49170121892 SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49170121892), [CPU/delivery policy **49170121953 SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49170121953), [banc P2h étendu](../tools/test_m19_g5_g6_p2h_positive_sprite_cpu.py), commit source [`bfbef50`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/bfbef506e04d094243dfa7635f12c4ec61509f93).

Journal CI vérifié : **2 géométries × 2 placements CPU** — `320×256` et `352×288`, chacun en placements `runtime` et `direct` **modélisés** ; les quatre sorties `G5_P2H_G6_RGB24_SPRITE_POSITIVE_64_BOBS_MC68020_CPU_PASS` précisent `physical_pages_painted=2`, `rgb24_crosses_line_255=True`, `copper_off_with_sprite_refused=True`, 64 Bobs et deux publications natives Sprite 17 réussies (positions 96,80 puis 104,84). Le Bob 65 est refusé ; après deux `Aga Bob Update` et deux `Aga Swap`, les **deux pages** correspondent à l'oracle pixel-exact, les miroirs Copper restent intacts et Close nettoie les allocations du modèle. Ligne locale 230 testée dans les deux modes, et ligne 256 dans le mode 352×288.

**Identité identique**, aucune modification de code natif ni d'AP20 : candidat P2e en RAM **201184 octets SHA256 `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe`**, 260 unités/120 signatures, BOBS 65310/65534 (224 libres). La preview titrée alpha.26 reste RAM-only SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be`. Les contrôles de chemins protégés de la CI sont PASS.

**Portée inchangée : Gate A CPU ciblée, pas Gate A intégrale.** Les services AMOS/Exec/Graphics/Intuition/Blitter, fusion Copper et DMA restent **modélisés** ; les véritables **Gates B (WinUAE Runtime), C (AMOS Compiler), D (Amiga physique) alpha.26 NON TESTÉES**. [Préparation B/C distincte](G5_G6_ALPHA26_GATE_BC_PREPARATION_2026-12-13.md). **Ne pas installer/basculer de Lib sans autorisation explicite distincte**, ni toucher à `LAST_GOOD`, ASC/ABK actifs, archives ou tests passés. La section P2h à 608 ci-dessous reste l'**état historique précédent**.

**13 décembre 2026 — RÉSULTATS P2f CI PASS, SANS BINAIRE INSTALLÉ.** Dépôt `anthea176/AMOSPro-AGA-Extension`, branche **`main` uniquement**, CPU **MC68020/68EC020 minimum**. Le « ok go » autorise ici l'extension du banc CPU et une prévisualisation privée de version : **aucun remplacement de `dist/AMOSPro_AGA.Lib`, aucune promotion `LAST_GOOD`, aucun nouveau test manuel demandé**.

## Complément P2h : Sprite positif + RGB24 + 64 Bobs MC68020, même candidate exacte (13/12/2026)

**608 contrôles/scénarios CPU ciblés PASS** = 606 P2f/P2g précédents + **2 scénarios P2h positifs** (placements CPU `runtime` et `direct` modélisés, pas de véritable Runtime/Compiler AMOS). [**CI 49168884349 SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49168884349), [**policy CPU 49168884332 SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49168884332), [**banc P2h**](../tools/test_m19_g5_g6_p2h_positive_sprite_cpu.py), [**workflow**](../.github/workflows/m19-g5-aba-p2e-ap20-link.yml).

**Provenance doublement vérifiée.** Dans un dossier de travail CI isolé, le builder source G6 reconstruit *exactement* l'alpha.25 (**199216 octets, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`**). Le banc P2e [prépare](../tools/test_m19_g5_aba_p2e_ap20_candidate_cpu.py) séparément le groupe BOBS complet **65310 octets**, le groupe Sprite G6 **index 202**, et les **19 stubs RBSR** recalés, chacun issu du candidat source et contrôlé par SHA. Le banc riche assemble **en mémoire exclusivement** l'AP20 P2e (**201184 octets, SHA256 `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe`**) et vérifie cet exact SHA. Ni Lib installable alpha.25/alpha.26, ni ASC/ABK ne sont écrits.

L'ancien reçu d'entrée du banc historique (lié aux offsets BOBS alpha.14) est remplacé **dans le banc seulement**, et uniquement après vérification source du `Aga Screen Close` public **index 228, groupe 248**, du natif exact **55858 octets SHA256 `a52932b48cf94eabeb0fd9912832aacff22840ec19951903aab396f17e23dec2`**, des nouvelles étiquettes et des cinq callbacks Sprite/BOBS. Aucune routine native de production n'est retouchée.

Les deux placements utilisent **une seule VM Unicorn MC68020 chacun** avec les services AMOS/Exec/Graphics/Intuition, fusion Copper/LOF et Blitter **modélisés**, et une banque **AGSP authentique au format du projet** via le banc historique. Leurs journaux attestent :

- Installation d'une banque AGBO source, capture et masque ; enregistrement des **64 Bobs G5** depuis l'API source exacte P2e, sans peindre prématurément.
- Programmation native des bandes **Copper RGB24**, `On`, puis contrôle du reçu PIN, de la copie CopIns et du rendu fusionné simulé, y compris les conditions de couleur/WAIT.
- **Deux publications réussies du Sprite G6 logique 17 / image 1**, de `(96,80)` puis `(104,84)`, retour **1**, contrôlées par l'oracle des données planaires, hotspot et coordonnées ; le PIN G6 demeure identique.
- `Aga Bob Update` natif, **rendu pixel-exact des 64 Bobs sur la page arrière**, `Aga Swap` natif, Sprite déplacé, Sprite Off, Copper Off, Screen Close : resources Sprite/Copper/Bob libérées, banques intactes et pas de fuite détectée dans le **modèle**.

**Portée : Gate A CPU seulement**, même si la fixture nomme les placements `runtime` et `direct`. Ce test ne démontre ni DMA, synchro VBL, concurrence extérieure `RethinkDisplay` ni écran Amiga réel. Les véritables **Gates B (WinUAE Runtime), C (binaire AMOS Compiler), D (Amiga physique) de l'alpha.26 restent NON TESTÉES**. Les Gates B/C déjà obtenues pour **alpha.25** ne qualifient pas alpha.26. **224 octets de marge BOBS**. Lib alpha.25 active, `LAST_GOOD`, ASC, ABK, archives et source native inchangés ; aucune bascule de Lib ni promotion sans accord explicite de l'auteur.

## Complément G5/G6 : RGB24 et refus Sprite natif, même VM 64 Bobs (13/12/2026)

**606 contrôles CPU ciblés PASS** = 556 P2f/G5 + **50 G5/G6** (25 par placement CPU dit « interpreted »/« compiled »). [CI native exacte 49164920598 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49164920598), [politique CPU 49164920613 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49164920613), [banc](../tools/test_m19_g5_aba_p2f_64_bobs_exact_cpu.py), [préparation / SHA](../tools/test_m19_g5_aba_p2e_ap20_candidate_cpu.py).

La préparation reconstruit **la même candidate AP20 P2e en RAM** (201184 octets ; SHA256 `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe`), puis transmet au banc R88 isolé les **octets natifs SHA-authentifiés**, et uniquement ceux-ci : BOBS P2d 55858 octets ; G6 CORE **groupe 145**, Sprite **202**, RGB24 **259** (index public 258). Pas de Lib alpha.25/alpha.26 copiée ou installée, ni de modification des sources natives.

Dans **une seule VM Unicorn MC68020**, deux placements mémoire, avec AMOS/Exec/Graphics/Intuition/Blitter et fusion LOF **simulés** :

- **64 Bobs** : dessin pixel-exact et Swap natif PASS ; sélection de banque, buffers Copper et groupes natifs non altérés.
- **Copper RGB24 natif** : appel par son vrai pont public **RBSR/AP20 V2** (pas un saut direct dans l'unité), `Aga Copper RGB(0,$E72539)` ; 5 écritures COLOR/BPLCON3 suivies de CEND ; **7 entrées** dans la liste intermédiaire après Clear + Wait + RGB24. G6 `On` et `Off` natifs **RC=1** ; le modèle Intuition fusionne en **565 LONG** ; reçu G6 PIN publié, comparaison des **42 octets CopIns** enregistrée, puis PIN et ressources révoqués/libérés via `Off`. Cela ne démontre ni les couleurs affichées sur un écran réel ni les timings DMA.
- **Sprite natif** : exécution effective du **véritable point d'entrée AP20 Sprite** sur la même VM pendant Copper actif avec 64 Bobs, en présentant volontairement **l'identifiant logique invalide 0**. Retour de refus observé `$FFFFFF9B` (signé **−101**) dans les deux placements, sans mutation du PIN, du Copper, des buffers Bob ni de la sélection de banque. **Il ne s'agit pas d'une publication graphique réussie d'un Sprite.** La fixture R88 ne contient ni la banque AGSP ni le modèle graphics.library nécessaires à ce cas positif ; aucun succès n'a été simulé ou inventé.

**Qualification à compléter :** Sprite positif et son interaction dynamique avec RGB24 après On puis Swap, absence de race avec MrgCop/RethinkDisplay réel, chemin AMOS public complet et Compiler réel sur **alpha.26**, véritables Gates B Runtime WinUAE / C AMOS Compiler / D matériel. Les journaux B/C **alpha.25** existent mais **ne qualifient pas alpha.26**. BOBS AP20 conserve **224 octets de marge** ; Lib active alpha.25, LAST_GOOD, ASC, ABK et archives inchangés. **Toute bascule Lib exige l'accord séparé de l'auteur.**

## Complément G5/G6 : Copper natif et 64 Bobs dans une seule VM MC68020 (13/12/2026)

**584 contrôles CPU ciblés PASS** = 556 P2f/G5 antérieurs + **28 contrôles G5/G6** (14 par placement `interpreted` et `compiled` simulés). [CI 49162317149 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49162317149), [politique CPU 49162317168 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49162317168), [commit 86c2a14](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/86c2a14a8721e76dce04482b605c2e7921ab2fd5).

La préparation dans le checkout alpha.25 recompose la candidate AP20 P2e **en mémoire** (201184 o, SHA256 `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe`) et extrait séparément les groupes natifs **CORE Copper (AP20 index 145)** et **Sprite (index 202)**, avec leurs SHA256, tailles et offsets `Copper Clear/Wait/Move/End` authentifiés. Seuls ces groupes et le natif P2d exact sont transmis au banc R88 isolé ; **aucune Lib installable alpha.25/alpha.26 n'y est copiée**. Le banc exécute dans **la même VM Unicorn MC68020**, avec les mêmes structures OS mockées :

- **G6 :** les vrais corps natifs `Aga Copper Clear`, `Wait`, `Move` et `End` passent. La liste Copper créée contient 3 entrées après Clear + Wait + Move, terminées par End. Le registre de Move utilise le **décalage public `$180`**, pas l'adresse matérielle `$DFF180`.
- **G5 :** les 64 Bobs sont dessinés par le code natif exact avec oracle pixel-exact, puis le Swap natif passe ; les buffers Copper, le code CORE/Sprite et la sélection de banque restent inchangés pendant le dessin et le Swap.
- **Mémoire du banc :** après détection de deux chevauchements de fixtures, CORE/Sprite et buffers Copper sont séparés de l'état G5, du scratch R88 et de la plage de surveillance des bitplanes `$600000-$9fffff`. Cela valide les adresses **du banc**, pas le placement réel dans l'AMOS Compiler.

**Limites à conserver :** G6 **Sprite natif est SHA-vérifié et préservé en mémoire, mais pas exécuté**. G6 `Copper On/Off`, programmation **RGB24** et affichage réel non exécutés. Les appels OS (`AllocMem`, CInit, CWait, CMove, etc.), AMOS, Blitter, Copper DMA et deux « placements Compiler » sont simulés ; les vraies Gates **B Runtime WinUAE**, **C AMOS Compiler**, **D Amiga physique** de l'alpha.26 restent **NON TESTÉES**. Les chemins publics AMOS/AP20 complets ne sont pas démontrés en exécution intégrée. Suite : Sprite + On/Off/RGB24 combinés en Gate A CPU, puis demander **accord distinct** pour toute bascule Lib et qualification B/C.

## Complément P2f : collisions P2a, Flip P2b et Auto-update P2d (13/12/2026)

**556 contrôles MC68020 ciblés PASS** sur les mêmes octets natifs P2e extraits de la candidate AP20 en RAM : **201184 octets**, SHA256 `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe` ; extrait P2d **55858 octets**, SHA256 `a52932b48cf94eabeb0fd9912832aacff22840ec19951903aab396f17e23dec2`. Total = 266 contrôles P2f initiaux + 16 P1c + 144 P2c + **66 P2a** + **36 P2b** + **28 P2d**.

| Famille ajoutée | Contrôles PASS | Portée exacte |
| --- | ---: | --- |
| **P2a collision** | 66 | 12 paires sélectionnées indépendamment du CPU, collisions rectangles/masques sur mêmes banques et banques croisées, refus d'identifiants invalides/Bob inactif/propriétaire étranger, requêtes sans modification d'état |
| **P2b Flip** | 36 | Quatre Bobs retournés parmi 64 actifs ; horizontal/vertical/combiné, deux frames pixel-exactes, variantes Chip réutilisées sur la seconde, ressources libérées via le **vrai trampoline B8 Close** |
| **P2d Auto-update** | 28 | 64 Bobs dessinés automatiquement ; Swap OS refusé sans présentation partielle, reprise sans nouveau dessin, fermeture réinitialisant le mode ; **2 buffers CPU `AllocMem(MEMF_PUBLIC|MEMF_CLEAR)` alloués/libérés** dans chacun des deux placements |

Preuves GitHub Actions : [P2a 49155192382 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49155192382), [P2b 49155674703 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49155674703), [P2d exact et libérations 49156614042 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49156614042) ; politique CPU et destinations [49156614055 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49156614055). Banc : [test_m19_g5_aba_p2f_64_bobs_exact_cpu.py](../tools/test_m19_g5_aba_p2f_64_bobs_exact_cpu.py). Tous les essais sont réalisés sous **Unicorn MC68020**, deux placements mémoire, AMOS/Exec/Gfx/Blitter **simulés**. Le modèle a été étendu pour distinguer cache Chip P2b (`AllocMem` MEMF_CHIP) et sauvegardes CPU B8 (`AllocMem` MEMF_PUBLIC|MEMF_CLEAR), sans changer de code natif ni d'AP20.

**Qualification limitée** : ces tests entrent dans le code natif source-labellisé et vérifient son ABI registre/GetP ; ils **ne déroulent pas la chaîne publique intégrale AMOS/Compiler**. La coexistence fonctionnelle complète avec les entrées G6 Copper RGB24 et Sprites dans une VM commune reste **non exécutée** (seuls leurs stubs/liaisons et octets sont vérifiés). Gate A **ciblée, non exhaustive** ; alpha.26 Gates B Runtime WinUAE, C vrai AMOS Compiler, D Amiga physique **NON TESTÉES**. Alpha.25 installable, LAST_GOOD, unique ASC, ABK et archives **inchangés**. Bascule alpha.26 seulement sur autorisation distincte.

## Complément P2f : P1c + P2c sur le code natif exact (13/12/2026)

**426 contrôles CPU ciblés PASS** = 266 contrôles P2f initiaux + **16 P1c priorité** + **144 P2c Plans**. Les deux placements MC68020 simulés utilisent le **même candidat AP20 P2e en RAM** : 201184 octets, SHA256 `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe`, extrait natif P2d 55858 octets SHA256 `a52932b48cf94eabeb0fd9912832aacff22840ec19951903aab396f17e23dec2`. Aucun changement de source native, de Lib active ou de table AP20.

| Complément Gate A | PASS | Portée |
| --- | ---: | --- |
| P1c priorité | 16 | Quatre ordres de 64 Bobs pixel-exacts par placement, refus de modes invalides et propriétaire étranger, Close |
| P2c sélection des plans | 144 | 64 Bobs par placement, masques 255/0x81/0x24/0x42/0, oracle pixel-exact par plan, 5 refus par placement, FRONT intact et Close |

- [CI P1c 49154076705 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49154076705), [politique CPU 49154076698 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49154076698), [commit dca2510](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/dca25105e0c2137948331e62d99ce2af6b5bb755).
- [CI P2c 49154315261 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49154315261), [politique CPU 49154315263 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49154315263), [commit b61c821](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/b61c8214f26855218a11c6354d9d9b1f592abd05).
- [Banc P2f exact étendu](../tools/test_m19_g5_aba_p2f_64_bobs_exact_cpu.py), sans changer les 98 vérifications précédentes.

**Limites** : entrées P1c/P2c natives exécutées avec ABI de registres/GetP modélisée ; champ propriétaire initialisé par la fixture, sans vrai `Aga Screen Open`. AMOS/Exec/Gfx/Blitter mockés ; deux placements CPU ne valent pas le vrai AMOS Compiler. Pas encore de test unique de P2a collision, P2b Flip, P2d auto-update et G6 par tous les stubs AP20 dans une VM commune. Gate A **ciblée, non exhaustive** ; Gates B/C/D de l'alpha.26 **NON TESTÉES**. Ne pas installer alpha.26, ni modifier LAST_GOOD. Prochaine étape : consolider les chemins publics P2a/P2b/P2d/G6, puis demander séparément l'autorisation de bascule et la qualification WinUAE.

## Sources et identités gelées

| Élément | Octets | SHA256 |
| --- | ---: | --- |
| Lib active et tests existants, **alpha.25 inchangée** | 199 216 | `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12` |
| `LAST_GOOD`, protégée | 136 708 | `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc` |
| Source P2e **AP20 complète en mémoire**, titre encore alpha.25 | 201 184 | `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe` |
| **Prévisualisation alpha.26 en mémoire** : mêmes unités, tokens et appels, titre `$VER` uniquement modifié | **201 184** | `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be` |
| P2d natif exécuté, extrait de la candidate P2e AP20 exacte | **55 858** | `a52932b48cf94eabeb0fd9912832aacff22840ec19951903aab396f17e23dec2` |

La version alpha.26 n'est **ni distribuée, ni inscrite dans `dist/`, ni installée, ni qualifiée WinUAE**. C'est uniquement une preuve de l'identité versionnée d'une candidate future. Le **groupe BOBS AP20 index 248** comporte **65 310 octets**, sous le plafond Compiler V2 **65 534** (**224 octets de réserve**). 260 unités AP20 et 120 signatures publiques sont conservées.

## Résultat CI exact

**[GitHub Actions 49153276827 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49153276827)**, autorité du résultat P2f. [Politique CPU et livraison 49153276863 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49153276863). Outils : vasm Motorola MC68020 commit épinglé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, Unicorn **2.1.4**, Capstone **5.0.9**, machine68k **0.4.0**. Les deux placements « interpreted »/« compiled » sont des **modèles de relocalisation** (pas les véritables exécutables AMOS).

| Sous-campagne Gate A ciblée | Résultat CPU | Couverture réelle |
| --- | ---: | --- |
| P2e code natif extrait de l'AP20 exact | **80 PASS** | ABA pixels, AllocVec fail-closed, B7 Swap, Close/End/Safe/Disp |
| P2f dispatchs BOBS | **54 PASS** | 27 stubs × 2 placements, dont **26 routes exposées** et **1 stub Close hérité sans token public (index 204)** |
| P2f dispatchs G6 | **34 PASS** | 17 routes RGB24/Copper/Sprite × 2 placements ; dispatch seulement |
| P2f rendu BOBS | **98 PASS** | 64 Bobs, 2 banques, pixels exacts, ABA à adresse identique, échec de préflight et réouverture |
| **Total des contrôles ciblés** | **266 PASS** | Ne constitue pas une Gate A exhaustive de 120 signatures |

L'émetteur P2e est [`m19_g5_aba_p2e_source_link.py`](../tools/m19_g5_aba_p2e_source_link.py), la validation de toutes les routes [`test_m19_g5_aba_p2f_public_routes_gate_a.py`](../tools/test_m19_g5_aba_p2f_public_routes_gate_a.py), le banc des 64 Bobs [`test_m19_g5_aba_p2f_64_bobs_exact_cpu.py`](../tools/test_m19_g5_aba_p2f_64_bobs_exact_cpu.py), et le banc P2e natif [`test_m19_g5_aba_p2e_ap20_candidate_cpu.py`](../tools/test_m19_g5_aba_p2e_ap20_candidate_cpu.py).

### Concordance des AP20 et G6

- **239 unités AP20 non concernées inchangées octet pour octet**, **19 RBSR publics BOBS relocalisés** et une liaison RBSR Sprite→Bob interne relocalisée ; les anciennes unités G6/Copper et autres fonctions demeurent identiques. Les 27 stubs BOBS comprennent 8 offsets restés inchangés.
- Les **26 routes BOBS actuellement exposées** sont identifiées depuis le token réel, en distinguant instruction et fonction. Le dernier stub, **index 204**, est une ancienne entrée Close conservée mais **ne correspond plus à une commande exposée**. Ne pas annoncer 27 commandes publiques.
- Chaque dispatcher a été réellement exécuté en **deux placements CPU 68020 simulés**, avec résolution de la cible. **Cela ne teste pas toutes les sémantiques des services visés.**
- Les 17 routes G6 couvertes et les unités G6 restantes sont conservées. Aucune nouvelle preuve d'affichage Copper RGB24/sprites sous le runtime ou le Compiler pour alpha.26 n'est déduite des tests de dispatch.

### Banc 64 Bobs / deux banques / remplacement ABA

- **64 Bobs persistants**, pas 128 : Bob 1..32 depuis banque 10, un masque 1 bit réel; Bob 33..64 depuis banque 11, opaque. Géométrie oracle à plusieurs positions, deux images/banques réelles dans le banc CPU.
- **Rendu pixel-exact comparé** à un oracle indépendant, 32 `BltMask` + 32 `BltOpaque` par frame. Images Chip mises en cache pour deux banques. Plusieurs frames sans nouvelles allocations inutiles.
- **ABA contrôlé au même pointeur** pour la banque 11 (même génération, longueur et tête AMOS) avec bit source modifié ; la banque 10 conserve son pointeur/list chain. Notification du callback, nouveau dessin pixel-exact des 64 objets, pas de réutilisation de l'ancien Chip. Le simulateur construit l'ABA : **ne pas le présenter comme événement observé sur AmigaOS**.
- **Préflight invalide** (ID Bob64 hors banque, longueur de masque altérée) : aucun Blitter, aucun contenu BACK modifié, aucun callback/Chip engagé. Le garde B5/B7 verrouille le statut **`DIRTY`** avant préflight : même si la banque est réparée, **un deuxième Draw sur le même Screen reste refusé**, et `Aga Swap` est refusé pour éviter de présenter une page incomplète. Le retour fonctionnel vérifié exige **Close puis nouvelle ouverture**, après quoi les 64 Bobs se redessinent correctement. Un ancien banc P0j pré-B7 autorisait le retry immédiat : **cette règle n'est plus applicable à la candidate actuelle**.
- Close après dessin réussi et Close après refus libèrent les allocations privées, détachent le callback et réinitialisent le verrou ; aucune hypothèse de vraie répartition mémoire OS.

## Limites / suite

**Ce qui est démontré :** construction AP20 source-vérifiée à octets exacts, routes publiques BOBS vérifiées au niveau du dispatcher, absence de dérive des autres unités, 64 Bobs pixel-exact sous modèle de services, ABA à deux banques, contrôles B7/Safe/Disp/End existants.

**Ce qui n'est pas démontré :** tous les comportements publics P1c/P1e/P2a/P2b/P2c/P2d et G6 appelés à travers leurs **vrais stubs dans une même VM** ; interaction native entière Sprite/Bob/Copper sous vraie AMOS, Blitter/DMA asynchrone ou OS; interruptions matérielles, performance réelle; mutation silencieuse d'une banque sans notification et sans variation de taille; vraie **Gate B WinUAE Runtime**, **Gate C AMOS Compiler**, **Gate D Amiga physique**.

La prochaine qualification automatisable consiste à exécuter davantage de chemins publics réels de la candidate, P1c priorité, collision Sprite–Bob, Flip/Plans, auto-update et banque, avec le même SHA, sans saturer le budget BOBS. **Toute conversion de la prévisualisation alpha.26 en Lib de test active, changement d'ASC ou installation doit recevoir un accord distinct**, avec identité/version/chemin et plan B/C. `LAST_GOOD` et les preuves historiques restent intangibles.
