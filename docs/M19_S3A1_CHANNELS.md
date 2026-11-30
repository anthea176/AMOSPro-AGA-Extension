# M19 S3a.1 — canaux Sprite 2–7 indépendants

**30/11/2026 — Préparation de livraison alpha.10.** [Générateur de campagne](../tools/prepare_m19_s3a1_delivery.py), dérivé de l'ASC alpha.9 figé : même ABK, mêmes 64/28 checks de collision, 19 refus, 6816 octets et 23 pages historiques, plus 216 contrôles de six canaux / mixte / trois attachés, animation et réemploi pour 16/32/64, 9 pages. Génération hors dépôt, préflight strict et contrôle du journal ; après succès des dix shards Gate A, le job `delivery` reconstruit deux fois et journalise les octets indexés Lib/ASC/ABK (aucune écriture ou activation automatique). Activation autorisée par l'auteur après preuve exacte ; aucune promotion. B/C à effectuer ensuite sur la paire activée.

**30/11/2026 — P2b.2/P2c/P3 engagées ensemble (auteur « ok next jusqu a la lib tu traine »).** Cible alpha.10, sans validation intermédiaire demandée à l'auteur ; activation du couple exact uniquement après Gate A et contrôle de livraison. [Builder intégré](../tools/build_m19_s3a1_in_memory.py) reconstruit P1b exact, réassemble les sources Sprite/Close/Lifecycle v11, raccorde planner/palette/rang, Show/Move/Change et pré-Get mono-canal, garde voisin impair publié non authentifié, remappe les stubs AP20, contrôle taille/relocation/réserve. [Banc intégré](../tools/test_m19_s3a1_integrated_gate_a.py) et [CI](../.github/workflows/m19-s3a1-integrated-gate-a.yml), 10 shards. Aucun verdict anticipé ; compilation/liaison, couverture de régression et future ASC à confirmer. Alpha.9 et LAST_GOOD inchangées ; aucune promotion. Aucun travail dans une autre branche.

**30/11/2026 — P2b.1 Gate A ciblée PASS.** [CI 46494909577](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46494909577), commit `290fc99` : blank/Get 579 cas ; vrai registre/drain/Retire/Reclaim v11, V39/V40, deux implantations, 750 retraits de layouts et 420 cas complémentaires. Bundle 4614o SHA256 `250caf4a71aa3fb23aefbcdd9d212d7669c4ec7684ea66b4f79d18f58245fe88`. [Régression P2a PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46494909626). OS modélisé, B/C/D non testées.

**30/11/2026 — P1 engagé sur main après accord auteur « ok go ».** Le chantier dérive d'alpha.9 S2k validée A/B/C et visuellement, sans promotion de LAST_GOOD. [Roadmap approuvée](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md). [Qualification S2k](M19_S2K_NATIVE_BC_2026-11-30.md). Aucune nouvelle capacité publique ni candidate installable à P1.

## 1. Parent et audit source

Parent actif : 175200o, SHA256 `4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b`, blob `3cad03fe397d4ee3be7cdd6c386d847a03dee18c`. [Builder exact](../tools/build_m19_s2k_mixed_in_memory.py), blob `0ab25e04441717f067c3337fd7e2d5148a84d106` au HEAD `93117e880bf1863de6189606d21d12cf0c8845ac`. UNIT193 Sprite 28208o ; UNIT239 BOBS 63322o ; UNIT142 Close/End 65062o, **472o libres seulement**. 118 noms / 119 signatures / 248 AP20. Cible MC68020/68EC020+. Ne pas déduire le futur budget de Close/End de la seule capacité de l'îlot Sprite.

Sources autoritatives : [builder S2d](../tools/build_m19_s2d_in_memory.py), [overlay v10](../tools/m19_s2j_public_source.py), [public S2d](../src/native/m19_s2/M19_S2D_PUBLIC_MC68020.s), [registre](../src/native/m19_s2/M19_S2D_REGISTRY_MC68020.s), [palette et rang S2g](../src/native/m19_s2/M19_S2G_PRIORITY_MC68020.s), [retrait](../src/native/m19_s2/M19_S2D_EXT_RETIRE_MC68020.s), [slice Close/End](../tools/emit_m19_s2d_ext_close_slice.py). Les sources sont reconstruites par le builder, non tirées d'un désassemblage de la Lib.

Constat : v10 contient trois records de 228o, un par paire 2/3, 4/5, 6/7. Un simple possède également un blank et une réservation du compagnon impair. L'acquisition GetExtSpriteA, la publication initiale, les checks de table/CopInit, l'échange de frame, le retrait et la libération reposent sur ce contrat par paire. La paire 0/1 n'est jamais disponible dans S3a.1.

## 2. Contrat de conception S3a.1

| Attachés | Simples supplémentaires max | Canaux requis |
| ---: | ---: | ---: |
| 0 | 6 | 6 |
| 1 | 4 | 6 |
| 2 | 2 | 6 |
| 3 | 0 | 6 |

Maxima théoriques homogènes et mixtes sans fragmentation, sous réserve de palette, largeur commune, réservation OS et validation. Un attaché occupe une paire alignée even/odd. Un simple n'occupe qu'un canal, sans blank du voisin. Aucun déplacement automatique de l'objet existant pour défragmenter. Un attaché ne peut pas utiliser deux canaux isolés. Le canal matériel définit la priorité relative dans la paire, le rang public demeure 1, 2, 3. **Choix de conception P1 :** allocation auto du plus petit canal physique admissible ; couche explicite 1..3 restreint à sa paire, even avant odd. Deux simples peuvent donc partager le rang public ; leurs ID restent distincts. Aucune nouvelle signature publique. Migration d'un objet actif interdite comme en S2g.

Palette validée par les GET existants (pas de SET). Pour les simples, les deux canaux d'une paire utilisent la même tranche de trois couleurs : 2/3 → 21..23, 4/5 → 25..27, 6/7 → 29..31. Attaché : couleurs opaques à partir de 17 selon l'image. Le calcul historique `17+2*channel` n'est valide que pour les canaux pairs : adapter à `17+2*(channel & ~1)`. La largeur FMODE reste commune et aucune modification du pointeur OS.

## 3. P1 — noyau privé de planification

[Source MC68020](../src/native/m19_s3/M19_S3A1_CHANNEL_PLAN_MC68020.s), [oracle](../tools/m19_s3a1_channels.py), [banc CPU](../tools/test_m19_s3a1_channel_plan_gate_a.py), [CI](../.github/workflows/m19-s3a1-channel-plan-gate-a.yml).

Le noyau ne fait ni appel OS, ni allocation, ni publication. Il travaille sur un **root de test de disposition v11 proposée**, pas sur v10 et pas sur un registre auxiliaire persistant. Six records de 228o, au root+52, slots physiques 2..7. Champs historiques ID +96, largeur +12, kind +16, canal +20, state +24. Projection lue jusqu'au root+1419. En intégration, le root nommé devra évoluer en v11, 1484o si les 8 octets de limites globales suivent les 6 records (root+1420/+1424 et en-tête nommé 56o). Ce format n'est pas activé à P1.

D0 kind 2/4, D1 rang 0..3, D2 masque OS 8 bits, D3 compatibilité palette par paire 3 bits, D4 largeur, D5 ID 1..64 ; A0 root emprunté et étendue prouvée par l'appelant. Résultat canal 2..7, -1 indisponible (incluant doublon demandé, largeur incompatible), -2 entrée/snapshot non admissible. Vérifie count, slots physiques, ID uniques, width uniforme, kind, alignement attaché, recouvrement, records vides nuls, état31 et réservation OS des canaux détenus. Un état incertain refuse la NOUVELLE allocation ; le futur scanner de retrait devra accepter les receipts transitoires valides et ne pas les effacer. Le noyau ne valide pas les pointeurs OS, les caches, la palette, ni les droits de possession : ces validations restent obligatoires dans le public/Close. Helper de base palette séparé, sans lecture root.

Gate A P1 visée : parent exact reconstruit deux fois, assemblage déterministe VASM 020, 64000 configurations oracle (125 dispositions légales et toutes combinaisons de réservations externes/palettes/rang/kind), 7096 appels comparatifs par relocation CPU (2 adresses), refus, ABI complet, garde lecture/écriture stack-only, saturation/reprise de canal et helper palette. **30/11/2026 — P1 Gate A PASS.** [CI 46471305694](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46471305694) : oracle 64000 configurations, 7096 comparaisons + 36 refus + 55 bases palette par relocation CPU (2 adresses), saturation/reprise et mixte PASS. Noyau 584o SHA256 `1ae2aeb720dc9acbcfd52ed4749b54482715ee146f3a6f7cd23a4d63675f4e4f`. Aucune intégration publique. Aucune simulation d'acquisition native encore. Ne pas demander d'essai WinUAE pour P1.

## 4. Suite de l'intégration

- **P1b PASS** : [décongestion UNIT142](M19_S3A1_CLOSE_SPLIT.md), [CI 46484484425](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46484484425) 4/4. Registre v10 inchangé, UNIT142 63418o (2116 libres), gain 1644o, Lifecycle 1754o. Conserver la validation du chargement réel Close/End pour la future Gate C.

- **P2a PASS** : [registre v11](M19_S3A1_REGISTRY_V11.md), [CI 46493687916](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46493687916), 250 layouts, 750 retraits modélisés, 52 corruptions refusées, +794o au fragment. Liaison réelle et budget UNIT142 à vérifier avec P2b/P2c.
- **P2b.1 engagée** : [acquisition et retrait v11](M19_S3A1_LIFECYCLE.md), un blank/Get simple, masque de retrait indépendant, vraie liaison native au scan/drain v11 dans le banc CPU V39/V40 ; CI à relever. P2b.2 : Show/Move/Change, échange, Drop Stage, pré-Get public et interleavings ; ne jamais masquer/libérer le voisin comme s'il appartenait à l'objet. Attached inchangé dans son principe pair/odd.
- P2c : raccord public avec allocation/masque/couleur, sélection stable, priorité par canal, Getters/rang, cache et collisions S2k, contrôle de largeur/palette, Off/Bank Free/Close/End. Recalculer liens AP20 et réserve 16 Kio ; conserver 118/119/249 (base P1b) si aucune API ni autre unité n'est ajoutée. Pas d'activation partielle.
- P3 : Gate A intégrale sur l'image exacte, 6 simples/3 attachés et configurations mixtes, saturation, fragmentation, libérations/reprises, voisin étranger intouché, palette commune, limites/flip/animation/collisions, échecs OS et restaurations. Après validation et autorisation : unique ASC de test, WinUAE Runtime B et vrai Compiler C séparés, observation visuelle ; contrôle Fast RAM par cycles avec journal hors RAM à prévoir en qualification S3c. D physique séparée.

S3a.2 et S3a.3 ne sont pas engagées. Pas d'activation, de promotion, de nouvelle branche, ni d'intervention dans les autres dépôts.
