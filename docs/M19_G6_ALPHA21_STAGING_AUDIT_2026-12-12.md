# G6 — Préparation alpha.21 et audit Copper / Sprites / Bob

**Date : 12/12/2026. Cible : MC68020/68EC020 minimum. Dépôt : main.**

## Décision de périmètre

Préparer **une candidate alpha.21 en mémoire seulement**, à partir de la source native G6 privée et de l'alpha.20 exacte. **Aucune Lib installable n'est livrée, aucune promotion n'est autorisée.** Le prototype n'a pas encore le niveau de preuve OS/DMA nécessaire à une installation ou à une Gate B/C. Ne pas modifier `dist/AMOSPro_AGA.Lib`, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/G6_TRANSVERSAL.asc`, les banques et les preuves historiques.

## Deux CI complémentaires, sans reprise de la campagne entière

| Vérification | Preuve | Résultat exact |
| --- | --- | --- |
| Coexistence CPU : 320×256 et 352×288, Copper RGB4 + deux Sprites + Bob masqué | [G6 relative, run 49024791570](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49024791570), job 150794666195 | 2/2 PASS. |
| Multi-Sprites et refus variables | Même job interrompu à 45 min | 26/26 cycles et 58/58 refus PASS ; Gate A globale non obtenue. |
| Cinq familles de régressions **sans Copper** | [Historique seul, run 49029791763](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49029791763), job 150810786832 | **53/53 PASS** : 25 transactions, 6 commandes, 18 cycles de vie, 2 Bob actifs, 2 Bob/mixte. |
| Identité exacte du code privé rejoué | Journal de la CI historique | 196 640 octets, SHA256 `664a20fd331a1e7ea6b138630dc6e32ddcea40537d8344bbea5c57bcf58429bf`. |
| Intégrité des fichiers protégés | Étape `Verify protected files unchanged` | PASS sur les deux CI. |

Ces deux CI **ne sont pas une Gate A monolithique**, et leurs fixtures modélisent AmigaOS. Ne pas transférer la qualification B/C **de l'alpha.20** vers le prototype.

## Provenance et intégration source

- Lib installée autoritative alpha.20 : 194 888 octets, SHA256 `24905aa5b62a9468d91ec6f46a674c3b11b8253f820599361595ceaadc68a33d`. Parent alpha.14 historique : SHA256 `e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7`.
- Builder privé : `tools/m19_g6_rgb4_relative_source.py` ; résout les sources `d98c73d...`, les unités CORE/Sprite et les stubs AP20, via VASM `8b85ef6...`. Ne pas construire depuis un désassemblage de `.Lib`.
- Consommation observée dans la CI interrompue : **1 752/2 048 octets** (CORE +280 dont reçu PIN 32, Sprite +1 472), marge 296 ; image source privée de 196 640 octets. Ces nombres sont ceux de la variante exacte `c120494`, pas une mesure de RAM Chip réelle.
- `tools/test_m19_g6_alpha21_staging.py` vérifie les empreintes exactes, le nombre de groupes AP20 (257), les tokens, les seuls groupes modifiés, les branches PC16, la structure AP20 et le budget ; il **préserve le titre AP20 et les octets exacts** du prototype G6, en mémoire seulement. `alpha.21` nomme ici le jalon de préparation ; il ne s'agit pas d'une version installable. Il ne génère ni ZIP ni fichier sous `dist`.
- CI de staging : [workflow dédié](../.github/workflows/m19-g6-alpha21-staging.yml). Deux essais CPU représentatifs uniquement, jamais la matrice de 45 minutes.

**Écarts de banc (métadonnées uniquement).** [Staging 49035202904](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49035202904) : FAIL après reconstruction SHA exacte sur l'hypothèse fausse que le titre AP20 contenait `alpha.20`. [Staging 49035592969](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49035592969) : nouveau FAIL après reconstruction identique, cette fois sur l'hypothèse fausse que le titre du prototype privé devait égaler celui d'alpha.20. Dans les deux cas, **aucun essai CPU de staging n'avait commencé**, pas de défaut natif observé. [Correctif de banc `f70c5e3`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/f70c5e39c2a0a2f2e55bdff5d97a2f895458f679) : vérifier le SHA complet du prototype et conserver son titre AP20 tel que produit, sans le comparer ni le réécrire. La seule mutation reste la préparation/qualification du script, jamais la Lib. [Troisième CI de staging 49035910008](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49035910008), commit `f70c5e39` : **PASS**. Image privée exacte 196640 octets, SHA256 `664a20fd331a1e7ea6b138630dc6e32ddcea40537d8344bbea5c57bcf58429bf` ; groupes AP20 modifiés **[36, 38, 40, 145, 202]** identiques à l'attendu, tokens/PC16/AP20 contrôlés, budget 1752/2048, deux scénarios CPU courts PASS (Copper+Sprites+Bob runtime 320×256 Close ; cycle Sprite/Copper direct 352×288 End), préflight AMOS PASS, politique CPU PASS, fichiers protégés intacts. **Aucun artefact dans dist** ; alpha.21 reste un jalon de staging, pas une Lib installable.

## Audit technique — propriété, mutations et sécurité

| Sujet | Source / constat vérifié | Risque ou qualification encore ouverte |
| --- | --- | --- |
| Ownership Copper | `CORE_TAIL` dans le builder : interception des entrées On/Off/Clear, invalidation PIN avant Close/End et Init ; refus de ces commandes si registre Sprite non vide. | Validation sur vrai AmigaOS : cycle de vie UserCopperList/CprList/LOF, renouvellement du viewport, retour et cleanup après échec partiel. |
| Liste fusionnée | `relative_sprite_link` valide les données du prototype à partir d'un **préfixe fixe de 558 instructions**, puis contrôle le suffixe RGB4 variable (1 à 1 022 entrées utiles). | **Bloquant pour compatibilité générale** : préfixe progressif propre à la fixture, autres réorganisations OS, autres modes et reconstructions non démontrés. |
| Palettes | Contrôle d'une palette initiale de 32 COLOR RGB4, de la restauration de BPLCON3 et des MOVE/WAIT. Le banc écrit aussi COLOR00. | Tester priorités réelles, banques AGA, BPLCON3/BPLCON4 et possibles conflits avec les couleurs Sprite. Pas de Copper RGB24 dans ce lot. |
| Mémoire | `g6_span_a1` et `TypeOfMem` contrôlent des étendues et un reçu PIN de 32 octets ; dérive détectée = révocation persistante (-115). | **Bloquant** : les points de contrôle de `TypeOfMem` ne garantissent ni identité/allocation unique ni absence de race/ABA ni durée de vie DMA. La validation OS/Chip réelle manque. |
| Sprites | Ordonnancement S3a.2 conservé, canaux 2–7, simples et attachés ; canal 1 exclu avec UCopIns ; tests de collisions/réutilisation/Close et refus PASS en modèle. | Vérifier acquisition/libération réelle des canaux et le canal du pointeur OS. Ne pas toucher à un Sprite étranger ni forcer un registre matériel. |
| Bob, Swap et Blitter | Oracle G4 réutilisé sans changement ; pixels/masque/collisions, deux buffers, échecs Safe, double Close CPU PASS. | Synchronisation DMA Blitter/bitplanes/Copper et écran visible, restauration des ressources OS réelles non prouvées. |
| Performances | Profil Unicorn du banc à six Sprites : jusqu'à **252 564 instructions de contrôle** cumulées sur six déplacements, liste de 1 022 entrées. | Ce n'est **ni un comptage de cycles MC68020 ni une mesure FPS**. Coût réel à caractériser, sans supprimer les vérifications entre appels. |

**Risque additionnel à vérifier :** le wrapper `g6_on` construit le reçu PIN à partir de lectures natives directes de pointeurs View/ViewPort/LOF après le succès d'On (`CORE_TAIL`, lignes source 125–165). Le simulateur possède des allocations stables ; il ne prouve ni la stabilité temporelle de ces pointeurs dans AmigaOS ni la sûreté d'un accès lors d'une reconstruction concurrente. La procédure de publication doit être revue sous le contrat OS exact avant toute Lib installable.

**Stratégie de sûreté :** conserver la revérification à chaque appel Sprite. Le diagnostic antérieur démontre qu'une clé de cache peut rester identique alors qu'une instruction Copper change entre deux appels. Les vérifications des données ne doivent pas être supprimées sur la seule base d'un cache de pointeurs. Toute optimisation ultérieure doit rejouer les injections aux frontières entrée/préparation/mutation OS et être quantifiée.

## Un seul programme AMOS transversal (brouillon, non lancé)

Fichier : [`tests/proto/g6_rgb4/G6_ALPHA21_CONCURRENT_DRAFT.asc`](../tests/proto/g6_rgb4/G6_ALPHA21_CONCURRENT_DRAFT.asc). C'est **un seul ASC** hors `tests/current`, qui exerce deux géométries d'essai (320×256, 352×288), Copper RGB4, deux Sprites, un Bob capturé, `Aga Bob Update`, `Aga Swap`, refus de `Aga Copper Off` avec Sprites actifs, libération, fermeture et journal Runtime/Compiler séparé. Il reprend uniquement des formes de commandes attestées dans `G6_TRANSVERSAL.asc` et `G6_SWAP.asc`.

Le préflight statique ne remplace ni la tokenisation AMOS ni les Gates B/C. Le brouillon ne doit pas être exécuté avec alpha.20 pour prétendre tester la coexistence (la coexistence publique n'y est pas installée). Les deux modes du brouillon sont des **points d'essai**, pas une restriction d'API à 320×256×8. La généralisation de 0.15 doit rester indépendante des tailles et profondeurs compatibles.

## Critères avant toute autorisation de Lib installable

1. Démontrer la compatibilité effective de la liste OS fusionnée, de ses reconstructions et de la durée de vie des pointeurs DMA, sans intervention dans un champ privé de l'OS. Si le préfixe fixe persiste, documenter son refus explicite plutôt que déclarer l'API générale.
2. Clarifier les interactions palettes Sprite/Copper, BPLCON3/BPLCON4, canaux, retours de On/Off et ressources Chip/Fast.
3. Vérifier la robustesse CPU/ABI/AP20 et la provenance exacte d'une **candidate installable expressément autorisée**, sans altérer alpha.20 ou LAST_GOOD. Relever son SHA.
4. **Une Gate B** (Runtime) puis **une Gate C** (vrai Compiler) sur **le même ASC** et le binaire exact, avec logs/pixels/fermeture. Gate D physique reste indépendante.
5. Conserver les 64 Bobs persistants, l'absence de Sprite exclusif S3a.3, les contraintes générales 0.15 et le Copper RGB24 comme chantier séparé.

**État : préparation et audit ; pas de Lib installable, pas de qualification matérielle ni d'essai WinUAE revendiqués.**
