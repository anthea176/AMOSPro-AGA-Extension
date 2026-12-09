# G5 / version 0.15 — Priority 128 et Limit 0..128, état source qualifié

**09 décembre 2026 — état source/CPU vérifié, branche `main`.** Récapitulatif des travaux depuis la [candidate G5 unique](G5_015_BOBS_128_SINGLE_CANDIDATE.md). Les six étapes Priority ont été préparées dans la **même racine P5d/P0f/P5k/B8/B7**, sans écraser `dist/AMOSPro_AGA.Lib`, LAST_GOOD, l'unique ASC actif, ABK, tests validés ni archives. **Aucune API supplémentaire n'est déclarée publique**, le compte reste **19 préparées +1 sélecteur Bank source-compatible /5 restantes** sur 25.

## Priorité d'affichage : preuves natives réelles, disponibilité encore privée

- [CI 48411809613 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48411809613) : peintre privé original **B7/P5I!** qui consume le plan 128 IDs dans les quatre modes (0 ID asc., 1 Y signé/ID asc., 2 ID desc., 3 Y signé/ID desc.). **102 CPU** scénarios pixels, no Swap.
- [CI 48412728903 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48412728903) : **130 CPU** scénarios capturant puis restaurant les deux véritables pages B8 ; le décor d'origine est préservé même en changeant d'ordre entre frames ; B5 DIRTY/READY interdit toute présentation incorrecte.
- [CI 48413043105 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48413043105) : **80 CPU** scénarios de la transaction explicite Update ordonné → original B7 guarded Swap, sans Swap après un échec.
- [CI 48414181917 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48414181917) : **106 CPU** scénarios pour le mode 0..3 lié au propriétaire et à l'epoch P5lb/B8, mode logique initial 0, refus d'un ancien écran/owner ou de READY/DIRTY. Correction du helper BSR/stack conservée.
- [CI 48414369851 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48414369851) : **134 CPU** scénarios du vrai peintre B7, y compris **128 Bobs simultanés**, deux banques AGBO et deux pages physiques, comparés **pixel à pixel** à un oracle signé/Y.
- [CI 48415252612 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48415252612) : **66 CPU** scénarios additionnels d'un dispatcher privé qui lit réellement le mode de l'écran pour Draw, Update et Update+Swap ; **636 CPU** tests du planificateur et HUNK/AP20 **653 PASS**. Le mode **2** est optimisé en parcours source inversé **O(128)** ; les modes Y utilisent encore un tri par insertion potentiellement quadratique. Cette CI garantit la cohérence fonctionnelle, **pas** un budget cycles 68020 réel.

**Bloqueur de publication Priority :** le **véritable `Aga Bob Priority` public**, `Aga Bob Draw`, `Aga Bob Update` et le `P5x Auto Update` relié à `Swap` doivent être synchronisés avec **P5t-b End et Open/Close**. Les nouveaux services restent privés ; les routes publiques existantes et leurs signatures ne sont pas altérées. Le tri est complètement testé en modèles CPU, **non** sur une machine réelle.

## Limit Bob : configuration 129 rectangles, pas encore clipping B7

[CI 48415526890 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48415526890), [source](../tools/m19_g5_015_limit_bob_128_emit.py) et [banc MC68020](../tools/test_m19_g5_015_limit_bob_128_cpu.py) : **130 contrôles CPU ciblés**, deux placements modélisés. Le setter privé accepte ID 0 global ou 1..128 individuels, **quatre LONGs sur A3 plus hauteur D3**, consomme A3+16 même en cas de refus, retourne D3=1/0, contrôle l'overflow signé 32-bit pour right/bottom exclusifs, refuse W/H invalides, efface avec quatre zéros et purge de façon différée les réglages de l'ancien écran lors du premier nouvel epoch valide. **129×16=2064 octets** de paramètres d'affichage statiques, **aucune seconde table d'objets P5d**, aucun nouveau cache Chip et aucun Swap.

**Bloqueur de publication Limit :** le **vrai B7 Safe Blitter et la collision Col** ne consomment pas encore ces limites ; pas de fausse qualification publique. Une étape privée d'intersection globale/locale (ajoutée après cette CI) doit passer sa propre qualification MC68020 avant d'être revendiquée comme validée.

## Image exacte et contrat de non-promotion

Dernière candidate RAM entièrement **SUCCESS** au jalon Limit setter, [CI 48415526890](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48415526890), commit source [`63c2939`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/63c293910c8237f82881f845b3572134103a5104) :

- **285 112 octets, 340 sections AP20**, racine native 339.
- SHA256 `3a8a879a0e3140eb683539a9d6fbd0cca93a8f0659a874d9d5b3e8054ccb71e4`.
- **653 contrôles AP20/HUNK**, **38 dispatchs MC68020**, **119 signatures AMOS inchangées**.
- **19 routes publiques préparées +1 `Aga Bob Bank` compatible, 5 en attente** : `Aga Bob Priority`, `Aga Limit Bob`, `Aga Bob Col`, `Aga Bob Flip`, `Aga Bob Planes`.
- **NON INSTALLABLE** : Gate A intégrale, vraie relocation Rjsr P5ah, réel `Aga Screen Open/End`, Runtime B, véritable AMOS Compiler C, SafePort/Blitter/DMA physique et Gate D **non qualifiés** pour cette image.
- Protéger `dist/AMOSPro_AGA.Lib` alpha.14 et LAST_GOOD ; ne pas relancer Sprite S3c annulé ni faire de promotion automatique.

**Prochain verrou concret** : relier effectivement le mode Priority au P5x AutoUpdate/P5t-b End, puis appliquer les limites globales/locales au peintre B7 et aux collisions, avec preuve CPU pixel puis vérifications Runtime/Compiler sur un même ASC transversal.
