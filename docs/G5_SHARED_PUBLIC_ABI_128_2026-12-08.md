# G5-P5k-a — Bob/Off/Draw 128 sur un propriétaire commun, AP20 privé en RAM

**8 décembre 2026 — Cible MC68020/68EC020 minimum. Tests CPU ciblés PASS. Raccordement PUBLIC NON ACTIVÉ.** Aucun binaire dist/ installé, aucun token AMOS ajouté ou modifié, aucune campagne manuelle lancée.

## Reçu GitHub

- [Source de l'adaptateur natif P5k](../tools/m19_g5_p5k_public_compat_128_emit.py) : append-only au P5i 8216 octets (SHA256 d'origine **7d621e5dd139e8d0ec81925d273477f60b76d32e311f336fb196f167afc57e7a**). Entrées privées compatibles **avec la forme des arguments AMOS** Bob, Bob Off, Draw, boot et unbind. **Aucune commande publique remplacée**.
- [Builder complet AP20 P4b/P5j/P5k RAM](../tools/build_m19_g5_p5k_ap20_128_private_in_memory.py), [test de liaison et exécution des vraies unités](../tools/test_m19_g5_p5k_ap20_private_cpu.py), [workflow full CI](../.github/workflows/m19-g5-p5k-ap20-private-128.yml).
- **[CI full 48127110838 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48127110838)** : **63 contrôles MC68020 PASS**, dont **42 exécutant les VRAIS octets natifs des groupes AP20 Bob248 et P5k263**, 2 implantations CPU simulées, 128 Bobs simultanément actifs, rendu masqué/opaque et clipping pixel-exact. Les 21 autres contrôles couvrent source/liaison, stubs/dispatch Runtime/Compiler **modélisés**, HUNK, PC16 et invariants ABI.
- **[CI autonome 48123313210 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48123313210)** : **92 contrôles MC68020 PASS** de l'adaptateur P5k hors AP20 et **92 contrôles P5i de non-régression PASS** ; [test de l'adaptateur](../tools/test_m19_g5_p5k_public_compat_128_cpu.py), [workflow autonome](../.github/workflows/m19-g5-p5k-public-abi-128.yml).
- Candidate AP20 en RAM **205104 octets**, SHA256 **a1e27deda4d852eb475de7c1a97be67a57948f3cc30a8ee9f524220fe1e7d61a**, **264 sections**. Parent G5-P5j : 203824 octets, SHA256 **daefa0476c575960ec07b909b98d5095c4bca78b375d17cf1fcb4f6f141b93c1**. Parent initial G5-P4b source-pinné : 194956 octets, SHA256 **f7390a306a685eb0d032ebb345ebeff4aedf6af8680a2d6d49a7cc7f3659ded1**.
- **CORE145 : 64042 octets inchangés** ; **BOBS248 : 63986 octets inchangés** ; nouvelle unité native **groupe263 : 9476 octets**, dont 34 octets V2 de dispatch et 9442 de P5k émis. Plafond réel d'une unité Compiler V2 : **65534 octets** ; **PC16 max 6390**.
- **257 sections publiques historiques octet pour octet inchangées**, **119 signatures et 118 noms** identiques. Six **stubs RBSR privés 257 à 262**, sans token, dirigent vers le groupe263 : P5i Draw historique, boot, Bob Set, Bob Off, Bob Draw, unbind. **Aucune commande AMOS publique redirigée.**
- Dans la configuration B7 standalone des tests autonomes, source P5k native **9442 octets SHA256 d5d90c8187d833b88a7324be607d0766cc1927e1cea6290c88cc1389e095646b**. La variante AP20 utilise les décalages source exacts de son groupe BOBS248 ; ne pas substituer à la variante AP20 son empreinte standalone.

## Unification réalisée (pour l'instant dans les entrées privées)

- Un seul **object_open_entry** P5d : Exec AllocMem(128×24=3072 octets, MEMF_PUBLIC|MEMF_CLEAR) ; garde propriétaire **A5** et preuve shadow owner/pointeur, TypeOfMem aux deux extrémités, CPU 020. Une seule table externe, **pas** de copie dans l'ancienne table publique 64.
- Une seule table P0f de **128×16** signatures d'identité ; **p5k_bob_set_entry** y écrit via **identity_bind_entry**. **p5k_bob_draw_entry** parcourt exactement la **même** table via P5i/P5h, puis le vrai peintre B7 P0c/P0d.
- Forme AMOS Bob : **D3=image, (A3)+ = Y,X,numéro** (trois LONG) ; Bob Off : D3=numéro ; Draw : aucun argument. Retour D2=0 / D3=1 ou 0, ABI AMOS et pile vérifiées sous Unicorn. Ceci est un **contrat d'entrées privées** ; ne pas annoncer la commande publique 128 utilisable.
- Bob lit la sélection **bank_active_state** du **groupe B7 authentique**, vérifie l'identité de la liste **Cur_Banks** associée à A5 et compare le pointeur AGBO sélectionné au vrai **Bnk.GetAdr** ; ne sélectionne pas temporairement une banque, ne modifie pas une autre banque.
- TypeOfMem et marqueur **P5I!** authentifient le callback B7, les plages de garde B5 et de banque. Toute modification d'objet est refusée quand B5 est **DIRTY** ou **READY**, ou en cas de propriétaire erroné, de sélection périmée ou de callback non conforme.
- La trame complète est contrôlée par P5h (toutes banques actives, **toutes les images même inutilisées**, géométrie/padding et masques) **avant tout pixel**. Ensuite P5i exécute la préparation Chip et le Safe Blitter original B7, jamais un Swap implicite. En cas d'échec en cours de dessin, B5 demeure DIRTY et la présentation est refusée.
- Boot et unbind sont **strictement privés**. Unbind refuse tant que P5d est encore alloué et tant que la garde B5 n'est pas au repos. Il **ne constitue pas** une preuve de Close/End public après quiescence B8/Blitter.

## Anomalies diagnostiquées pendant les tests AP20

**La candidate source native n'a pas été modifiée pour ces corrections.**

1. Le banc historique run_select sautait à l'offset zéro de l'ancien émetteur R88 autonome, ce qui n'est **pas** l'emplacement du vrai sélecteur au sein du groupe AP20 complet. L'émetteur Get Bob préfixe ses labels : l'entrée de sélection correcte est **bank_bank_select**, extraite du reçu source P4b.
2. Après l'écriture de nouvelles unités AP20 sur des adresses **déjà exécutées**, Unicorn **2.1.4 conservait d'anciens blocs traduits (TB)** et sautait au milieu des mots d'extension de P0a, provoquant un refus avant Bnk.GetAdr. Le banc utilise dorénavant **uc.ctl_remove_cache(begin,end)** pour les deux plages natives remappées **avant** de reprendre l'émulation. Correctif du banc Unicorn, **pas un contournement dans l'extension ni dans AMOS**. Référence upstream : [Unicorn FAQ - translation cache](https://github.com/unicorn-engine/unicorn/blob/master/docs/FAQ.md).
3. L'identité de banque B7 est une structure de **12 octets** (3 LONG big-endian). Un test comparait son premier octet à 10 ; il décode désormais le LONG numéro de banque, puis vérifie la sélection complète. La CI finale passe tous les scénarios.

Les CI échouées des itérations précédentes ne sont pas des validations. **Seule la CI full 48127110838 qualifie cette composition AP20**. Les deux implantations Runtime/Compiler sont **des modèles de relocation et de services**, pas AMOS ni le vrai Compiler exécutés.

## Blocages réels avant 128 Bobs PUBLICS

**BLOCKED_PUBLIC_128 est conservé**, notamment pour les 10 familles historiques 64-only. Les commandes publiques Open/Bob/Off/Draw, les opérations P1e édition bancaire, P2d auto-update, B8 avec **deux pages physiques**, et les chemins publics Close/End ne sont **pas encore** unifiés ni redirigés vers P5k. Faire seulement pointer le Draw public vers P5k créerait deux états incompatibles, avec un risque de référence libérée ou de trame non présentable.

**Suite G5-P5l :** assembler le cycle de vie écran/objets unifié et brancher les consommateurs P1e/P2d et B8 deux pages, avec nettoyage après quiescence DMA, sauvegardes/restaurations d'arrière-plan par page et refus sûr de toute destruction incomplète. Ne rediriger les stubs publics qu'une fois ces contrats testés de bout en bout dans **une candidate unique en RAM** respectant les limites AP20/PC16. Gate A globale intégrée, **Gate B AMOS Runtime**, **Gate C véritable AMOS Compiler**, **Gate D physique** : **NON EXÉCUTÉES pour P5k**. Aucun nouveau banc manuel pour le moment.

**Fichiers protégés octet pour octet :** dist/AMOSPro_AGA.Lib alpha.14, dist/AMOSPro_AGA_LAST_GOOD.Lib, tests/current/SPRITE_PUBLIC.asc, tests/current/AGSP_HOTSPOT_TEST.ABK, tests/passed/ et archives.
