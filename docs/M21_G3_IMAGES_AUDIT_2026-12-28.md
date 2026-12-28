# M21-G3 — Images, caches et opérations graphiques — audit et contrat proposé (28/12/2026)

**PREPARE, en attente d'accord auteur sur ce contrat.** Branche main, base auditée `0d24552afb13b8359bcd7bc73faf2107f905dcde`, alpha.40G2B, 248384 octets, SHA256 `d27ef301884dba8148b7057601abfd134adecd5a26070c6618ae69d758f33194`, 126 noms / 127 signatures / 283 unités AP20, unité DPF 280 de 30554 octets, 281/282 vides. Builder source [build_hwarf_scroll50_in_memory.py](../tools/build_hwarf_scroll50_in_memory.py) --palette-g2b, [build_hwarf_dpf1_in_memory.py](../tools/build_hwarf_dpf1_in_memory.py), G2B exact. G2 A/B/C et visuel PASS dans leur périmètre, pas de promotion. Source et octets locaux recoupés avec les blobs main. Aucun code natif ni ASC écrit pour cette étude.

## Matrice des routes publiques exactes

Clé extraite des stubs RBSR de la Lib exacte, offset historique relatif à la base native (hex), cible DPF dans unité 280 en décimal (table à 1398, 123 entrées, déplacement relatif à la table). Les routes mono restent historiques. En contexte DPF, toutes les lignes marquées R renvoient actuellement zéro (instructions : aucun effet), **y compris les deux Info dont le retour d'erreur documenté est -1**. Le refus générique Info peut donc être interprété comme une métadonnée valide. Deux routes sont déjà natives, à conserver. Les 23 noms ci-dessous couvrent le périmètre image/cache/graphique prévu ; les fonctions C2P, Bobs persistants, texte et sprites relèvent des autres lots.

| Commande Aga | Stub AP20 | Clé groupe:offset | DPF 280 | Etat / proposition |
|---|---:|---|---:|---|
| Pic Info |26|146:15b6|1352|R → A, métadonnées fichier |
| Bank Image Info |253|251:0004|1352|R → A, métadonnées AGAPIC |
| F Icon Bank Create |117|146:9406|1352|R → A, banque indépendante |
| F Icon Bank Put |119|146:9542|1282|R → A, banque indépendante |
| F Chip Bank Create |121|146:990e|1352|R → A, banque indépendante |
| F Chip Stage |123|146:9a7c|1362|R → A, banque indépendante |
| Bank Image Draw |105|145:1408|15216|Natif m21_image_bank, conserver |
| Image Region |109|145:09c4|15224|Natif m21_image_region, conserver |
| Image Draw |101|145:0000|1292|R → A, variante pointeur v1 |
| Image Capture |103|146:6fe8|1302|R → A, capture v1 historique |
| Bank Image Capture |255|251:0448|1312|R → A, capture v1/v2 |
| Iff Load |24|146:0d1a|1276|R → B, pixels + palette |
| Blit Copy |31|146:217a|1302|R → B, copie intra-PF |
| Back Fill (instruction) |22|146:0c7c|1372|R → B, remplissage PF |
| Screen Pattern (instruction) |14|146:0742|1372|R → B, mire PF |
| F Icon |111|112:0000|1292|R → C, CPU |
| F Blit |114|115:0000|1292|R → C, Blitter |
| F Icon Capture |125|126:0000|1282|R → C, readback |
| C Block Capture |128|146:a454|1302|R → C, capture brute Chip |
| C Block Draw |130|146:af18|1282|R → C, restitution |
| C Block Restore |132|146:b8dc|1352|R → C, restitution position |
| Cache Blit |263|264:0000|1282|R → C, AGPC |
| Bob Batch |207|249:0000|1352|R → D, batch non persistant |

Contrôles existants à ne pas modifier : Blit Fill 33 /146:233e →1028, Clear 35 /146:2562 →1070, Line 266 /269:0000 →1112, Quad 268 /269:0004 →1154. Bob Blit 219 /250:58a0 →20536, déjà raccordé indépendamment ; régression G5 sans extension ici. Pas de nouvelle commande publique de sauvegarde pixels : les captures créent des banques AMOS sauvegardables par Save ; Palette Save est G2, ne pas inventer Aga Image Save.

### Sources et propriété

- [Resolver et mode DPF](../src/native/m21/M21_ALPHA36_PUBLIC_MC68020.s), [gate group](../src/native/m21/M21_ALPHA36_GROUP_GATE_MC68020.s), [générateur de routes](../tools/build_m21_alpha36_public_in_memory.py). Les 23 clés sont présentes : le fallback mono n'est pas atteint en présence de l'owner DPF. La table conserve la cible historique en absence de clé. Ne pas supprimer globalement le gate.
- [Image existante](../src/native/m21/HWARF_DPF_IMAGE_MC68020.s) et [emitter](../tools/hwarf_dpf_image_emit.py) : vérif owner version 3/DB actif, génération identique, sélection PF, disjoint, logique <= physique, modeID v2 demandé ou DPF vérifié, refus PF2 après publication, suivi dirty. Deux passes validation/dessin du decoder, source mixed-depth AGAPIC. Pas de remplacement ni de nouvelle copie des bitplanes.
- [Capture v2](../tools/m16_agapic_capture_v2_emit.py) (frame 224 o, max 4 194 304 pixels et payload 16 Mio, palette GetRGB32 historique sur le ColorMap global), [contrat v1/v2](AGAPIC_R84_V1_V2_CONTRACT_2026-11-14.md). Adapter acquisition/stride, capture locale et palette G2. Forme historique v1 et lecture pointeur : source [m16_bank_api_r54_emit.py](../tools/m16_bank_api_r54_emit.py), [mixed-depth](../tools/mixed_depth_in_memory.py).
- FICON8 Create/Put : [create](../tools/m18_ficon_bank_create_emit.py), [put](../tools/m18_ficon_bank_put_emit.py) sans écran ni DMA ; [FICHIP dynamic](../tools/m18_fichip_dynamic_emit.py). Pour Info et Create/Put/Stage, démontrer l'indépendance transitive (callbacks AMOS notamment) avant autorisation de fallback ciblé via une entrée/sentinelle explicite. Retour -1 des Info préservé. Aucun appel vers le chemin mono dépendant de State lorsqu'un DPF vit.
- [IFF L2B](../src/native/m19_p2d_l2b/M19_L2B_UNIT142_IFF_LOAD_BODY_MC68020.s) et [audit Safe](AUDIT_AGA_SWAP_IFF_BACKFILL_B8_PALETTES_2026-11-24.md) : historique sélectionne bitmap mono et palette globale ; adapter tous les points de destination, pas seulement la profondeur. [Blit Safe R27](../tools/m12_blit_safe_r27_emit.py).
- [FICON CPU](../tools/m19_g2_ficon_multiplane_cpu_emit.py), [Blit](../tools/m19_g2_ficon_chip_ap20_emit.py), [Capture](../tools/m19_g2_ficon_capture_emit.py), [CBlock](../tools/m19_g5_cblock_geometry_source.py), [Cache AGPC](../tools/m19_g015_agpc_multiplane_emit.py), [Batch](../tools/m19_g5_batch_word_capacity_source.py). Ces sources et les builders historiques préservent les contraintes de formats et doivent être repris avec leurs variantes/pins exacts, pas le désassemblage de la Lib.

## Contrat commun proposé

Cible MC68020/68EC020, aucun token ni changement de signature, même mono-PF bit exact hors éventuels changements de liaison vérifiés. PF sélectionné exclusivement, 1..4 plans logiques selon mode ; surfaces physiques potentiellement paddées (R3) mais seules les couleurs représentables sont acceptées. W/H/stride réels, clipping, arithmétique 32 bits vérifiée, aucun plafond 320×256. PF1 back logique/dirty par page et publication R4/F/G préservées ; PF2 écriture uniquement avant première publication (sauf évolution G7 séparée), lecture uniquement d'un descripteur valide et stable, proposition conservatrice : refuser les captures PF2 après publication dans G3, jusqu'à preuve dédiée. Dans chaque cas, les deux descripteurs doivent être non aliasés, d'une génération vivante, et respecter la propriété Safe. WaitBlit avant lectures CPU/écritures concurrentes, DMA Chip réel, aucun nouveau WaitTOF/Swap implicite sauf comportement historique IFF documenté et vérifié. Pen 0 PF2 transparent matériellement, mais toujours écrit en mode opaque ; aucun changement BPLCON4, pointeur, sprites ou PF opposé. Dirty : marquage destination réel ou conservateur avant écriture (jamais sous-estimé), aucun nouveau flip ; un refus sans écriture ne doit pas rendre PF2 dirty.

### A — banques et AGAPIC
Six routes indépendantes, trois routes image. Info accessible aussi sans écran ; pas de stockage lié au PF pour banques. Capture v1/v2 dans banque libre exclusivement, recueil des couleurs locales de G2 (2^D), indices locaux, mask indépendant et ModeID réel DPF (proposer compatibilité de réemploi v2 avec le même mode vérifié et la profondeur <= destination ; pas de réindexation automatique). Source rectangle intégral ; aucune capture de plans paddés, pas de banque remplacée si échec. Conserver limites de formats 16 Mio et 4 194 304 pixels. Forme Image Draw par pointeur reste v1 et soumise à identité banque vivante + longueur ; pas de deref arbitraire. Ne pas réinventer le decoder ni les deux routes déjà actives.

### B — IFF et opérations de base
IFF Load : examiner le fichier entier avant mutation (BMHD/CMAP/BODY, taille, compression ByteRun1 selon contrat mono, refus HAM/EHB, mode/profondeur et dimensions compatibles), destination et palette PF exclusivement. Palette partielle si conforme au contrat, pas de modification PF opposé. Préférer décodage temporaire d'une image validée avant commit ; si mémoire insuffisante refuser sans toucher pixels/palette. Blit Copy sur même PF et même page, chevauchement garanti par direction sûre ou scratch borné si contrat mono le permet (sinon refuser comme mono), géométrie à confirmer au sous-audit. Back Fill : instruction sans retour, réutiliser remplissage PF sélectionné avec couleur valide, aucun effet sur refus. Screen Pattern : instruction sans retour ; adapter uniquement mire et palette locales sans appeler les helpers mono ; vérifier la sémantique historique avant implementation, sinon conserver refus et soumettre décision. Aucune reprise de l'ancien chemin SafePort single-PF.

### C — cache et blocs
FICON8/FICHIP8 restent 16×16, 8 plans stockage, 1..4096 slots, mode 0/1 et validation des couleurs hautes ; cache préparé explicitement, Chip réel et ready contrôlé. Capture remet les plans hauts à zéro, pas de staging implicite. CBlock brut Chip, même profondeur logique capture/restitution, format inchangé et positions d'origine, alignements CPU8/CPU16/Blitter et limites mono (payload max 1 Mio), pas de clipping. Cache AGPC v1 strict 360 o, 16×16×8 et alpha indépendante, reject toute couleur non représentable avant DMA, cache v2 ModeID d'origine selon contrat (propager règle compatible vérifiée du DPF, pas de contournement de mode). Pas de création de cache automatique ou d'extension de format. Mettre à jour dirty uniquement pour écritures.

### D — BOB1 batch non persistant
Réutiliser les deux backends déjà validés en A/C, ordre BOB1, taille 16+20*N, capacité publique 1..65535 inchangée, pas de nouveau registre ni allocation de Bobs. Contrat historique : en cas d'erreur intermédiaire, les dessins précédents peuvent rester dans le back ; ne pas Swap. Préflight structure, sécurité et toutes les références possibles avant dessin ; pas de promesse de rollback pixel intégral. Ne pas étendre le modèle des 64 Bobs persistants.

## Coûts prévisionnels, pas des mesures

| Sous-lot | Taille native additionnelle indicative | RAM temporaire / invariant | Effort estimé |
|---|---:|---|---|
| A | 2–5 Kio | capture max payload/ligne selon émetteur ; GetRGB32 12×2^D <=192 o ; banques volontairement persistantes | 1–2 j |
| B | 2–5 Kio | IFF staging ~D×stride×H, ex. 40 Kio pour 320×256×4, plus parser ; Copy scratch au plus une ligne si nécessaire | 1–2 j |
| C | 4–9 Kio | formats existants FICON 12+288N/FICHIP 12+289N, CBlock max 1 Mio, AGPC 360 o ; scratch quelques centaines d'octets | 2–3 j |
| D | 0,5–2 Kio | BOB1 existant, frame locale, pas de nouveau buffer persistant | 0,5–1 j |

Estimation brute 8,5–21 Kio, ordre de grandeur 5–8 j d'ingénierie, non engagements. Unité 280 actuelle 30554 o, plafond format 65534 o mais portée signée PC16 ±32768 : **verrou de liaison dès G3A**. Ne pas supposer que la marge AP20 34980 o est directement exploitable. Tester chaque appel/branche/relocation, envisager découpage en unités avant les deux Lib_Empty ou appels longs intra-unité avec source et preuve de relocation ; aucun changement du dispatcher/ABI sans contrat et preuve. Si séparation d'unités nécessaire, soumettre le delta structurel avant implémentation. Pas de régression attendue des routes hot G1/G2 ; à mesurer, pas de FPS promis.

## Tests attendus et séquence de livraison

- Reproduire G2B bit exact avant construction ; vérifier AP20/ABI avec et sans messages, tous les stubs, deux Lib_Empty, MC68020, policy, source provenance, canaris/allocations/relocations. A/B/C ciblées distinctes ; Gate C manuelle sans Include Error Messages seulement, selon décision auteur.
- Gate A par sous-lot : toutes paires 1..4 plans logiques (16), chaque PF, padding et strides non triviaux, petits modes/largeurs non alignées et limites 32767 + overflow, placements runtime/direct, appels mono, refs banques invalides et injection mémoire/DOS/DMA. Oracles pixels indépendants, masque index zéro, invariance PF opposé et plans hauts, retour négatif des Info, refus PF2 publié, dirty/Swap et Close, doublons/aliases. AGAPIC roundtrip v1/v2 et palette locale, IFF tronqué/ByteRun1 / CMAP, FICON stages, cache Chip/Fast, CBlock méthodes 0/1/2, batch mixte et arrêt erreur.
- B/C : un ASC G3 unique après autorisation de bascule, banque(s) identifiées libres, mires générées localement ou ressources exactes déjà dans tests/current ; comparer captures/octets et visuel PF/opposé, ouvrir/fermer, répéter et contrôler RAM avant log, RESULT/ERR/stage/compteurs. Test 16/4 et 4/16, au moins une géométrie différente si ModeID supporté ; Runtime puis compilé sans messages.
- Régression G2 (13 routes, IFF palette), HWARF (49,96 FPS scroll / 23,07 FPS cube benchmarks R2 sur configuration identique), Mixed Depth mono historique, 256 couleurs et pointeur. Aucune extrapolation à D physique. Mesurer draw-only et frame complète séparément.
- Ne pas implémenter avant accord auteur sur G3A puis valider les deltas de chaque sous-lot. Garder G2 ASC actuel (qualifié) jusqu'à autorisation de migration avec le futur ASC G3 ; aucun fichier passé modifié, aucun changement de Lib active ou LAST_GOOD, ni publication/ZIP. Aucun G4–G7 commencé.
