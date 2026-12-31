# M21-G5B2 — audit et proposition de contrat (31/12/2026)

**Audit seulement, sans implémentation ni bascule.** main, parent de travail `a18c8fda6f3292e1cdbb9deb2654b8d8c9bddc21` (correctif CI Mixed Depth). Base exacte alpha.53G5B1, 264280 o, SHA256 `00bd6d09820cba97784adb3537dbc696ff02f37b70d0a133486c0d084676d57e`, blob `094d27addd6a1bd541ded633e6718328ca5338f8`. Builder [G5B1](../tools/build_m21_g5b1_in_memory.py) et [DPF](../tools/build_hwarf_dpf1_in_memory.py), source MC68020/68EC020 minimum. 126 noms, 127 signatures, 283 AP20 ; groupe 280 = 46386 o, limite unitaire 65534 o (19148 o libres théoriques, portées PC16 à vérifier séparément). Gate A G5B1 ciblée et [B/C auteur](M21_G5B1_BOB_OBJECTS_2026-12-31.md#validation-bc--31122026) PASS ; D/strict0 et timing non testés. Aucun changement de Lib, banc, LAST_GOOD ou archive.

## Routes actuelles (octets alpha.53, offsets décimaux dans groupe 280)

| API | Stub AP20 | Clé groupe:offset mono-PF | Entrée table DPF → cible |
|---|---:|---|---|
| Aga Bob Draw (0 arg) | 230 | FA:7872 | 2198 → 1276 |
| Aga Bob Clear (0 arg) | 243 | FA:EE7A | 2294 → 1276 |
| Aga Bob Update (0 arg) | 244 | FA:EE16 | 2286 → 1276 |
| Aga Swap | 228 | FA:BD94 | 1406 → 708 |
| Aga Screen Close | 229 | FA:7908 | 1462 → 790 |
| Aga Double Buffer | 18 | 92:0A5E | 1454 → 616 |
| Aga Bob | 221 | FA:7C40 | 2206 → 45006 |
| Aga Bob Off | 223 | FA:5B64 | 2190 → 45360 |
| Aga X/Y/I Bob | 246/247/248 | FA:F4FE/F52E/F55E | 2310/2318/2326 → 45386/45394/45402 |
| Aga Bob Bank Free | 245 | FA:EFE2 | 2302 → 45514 |
| Aga Bob Blit (one shot) | 219 | FA:58A0 | 1398 → 20536 |
| Aga Bob Batch | 207 | F9:0000 | 2158 → 41456 |
| Aga Bob Priority | 225 | FA:82FE | 2222 → 1276 (refus) |
| Aga Bob Auto Update | 242 | FA:BD1A | 2278 → 1276 (refus) |
| Aga Limit Bob | 227 | FA:850C | 2230 → 1292 (refus) |
| Aga Del/Ins Bob | 232/234 | FA:868E/86BC | 2238/2246 → 1362/1292 (refus) |
| Aga Bob Col | 236 | FA:A4C6 | 2254 → 1362 (refus) |
| Aga Bob Flip/Planes | 238/240 | FA:A624/BC52 | 2262/2270 → 1352 (refus) |
| Aga Sprite Bob Col | 202 | CB:7F90 | 2150 → 1362 (refus) |

Les trois premières routes partagent **m21_refuse_f_0** (D2=0,D3=0, A3 inchangé). Source du mapping : [make_routes](../tools/build_m21_alpha36_public_in_memory.py) et overrides DPF. [Gate](../src/native/m21/M21_ALPHA36_GROUP_GATE_MC68020.s) : sans owner DPF, reprise de la cible historique de groupe 250/mono-PF ; avec owner, route groupe 280. Pas de nouveau token. Ne jamais rediriger vers le frame guard M19 B7/B8 du mono-PF.

## Invariants à préserver

- [Owner public](../src/native/m21/M21_ALPHA36_PUBLIC_MC68020.s) : 2908 o dont 64 slots ×32 (offset 860), CPU only, bank/image/x/y, stamp, epoch ; notification Bnk.Change invalide toutes les inscriptions antérieures. Groupe 250 base réellement relogée en +624, pas d'adresse absolue. G5B1 Off et Free agissent sur les métadonnées, pas les pixels.
- [DB](../src/native/m21/M21_ALPHA36_DB_MC68020.s) : front PF1 fixe ; deux pages PF1 **détachées**, sélection de la page autorisée par M21DB_STAGEIDX +620, descripteurs +264/+584 et grant courant +108. Swap scelle les grants, publie la page par copie dirty avec WaitBlit/witness, change l'index seulement après succès, redonne le grant. PF2 non modifiable après sa première publication. Ne pas utiliser M21DB_FRONT comme index de sauvegarde.
- [m21_bob_check](../src/native/m21/HWARF_DPF_BOB_MC68020.s) valide propriétaire, DB, génération, grants, plans et disjonction des descripteurs. PF1 logique M21_LOG1 +572 ; profondeur physique +44 = max(PF1,PF2), padding nul. Le painter M19 (entry private_bob_blit) est déjà utilisé par Bob Blit : masque indépendant, non masqué pen 0 opaque, clipping, WaitBlit, fallback profondeur mixte. L'émetteur [symbols](../tools/hwarf_dpf_bob_emit.py) authentifie les entrées stage/résolution/painter ; ne pas réutiliser l'état de sélection globale pour chaque Bob persistant.
- [m21f_mark / prepare / copy / commit](../src/native/m21/HWARF_DPF_RECT_DIRTY_MC68020.s) marque par page, lignes et union X en groupes de 16 lignes ; commit propage les divergences vers l'autre page. Marquer **ancienne et nouvelle** emprises avant publication, même si les Bobs ont été Off/effacés/invalidés. PF2 et scroll autonome sans nouveau DMA ni accès aux bitplanes affichés.
- Toute sauvegarde de fond est distincte de l'AGBO, attachée à la page physique (identité du descripteur + génération + owner), non aux slots : Off, Free ou Bnk.Change ne doivent jamais rendre impossible un Clear des pixels déjà composités. Préserver les données de restauration jusqu'à Clear/Update/Close.

## Contrat proposé G5B2 (à valider)

PF1 seulement, DB live, grant valide, fonctions zéro argument 1/0, D2=0, A3 inchangé. Tri par ID croissant (arrière vers avant), 64 Bobs max. Aucun auto-update, priorité modifiable, limites personnalisées, Flip/Planes, collision, Sprite, animation, PF2 dynamique ou scrolling général dans ce lot. Mono-PF inchangé.

| Route | Préconditions / effet |
|---|---|
| Draw | Page courante CLEAN (pas de snapshot actif), au moins un SET réussi préalable ; préflight de tous les slots vivants avant écriture ; capturer une seule fois le fond de l'union des rectangles visibles, peindre dans l'ordre 1..64 ; page READY. Refus si déjà READY. Aucun Swap. |
| Clear | Page courante READY avec sauvegarde valable ; WaitBlit, restaurer uniquement l'ancienne union et marquer dirty ; page CLEAN. Aucun besoin de la banque source ; refuse absence/snapshot invalide. Aucun Swap. |
| Update | Préflight/alloc de la nouvelle sauvegarde AVANT toute restauration ; si READY, restaurer ancien fond, puis capturer nouveau fond et peindre ; si zéro Bob après des SET réussis, restaurer l'ancien fond et laisser CLEAN, succès (y compris les deux alternances). Refuser un premier Update sans SET. Aucun Swap. |
| Swap | Reprendre la route actuelle, sauf barrière avant publication en cas d'état incertain/de transaction partielle. READY reste attaché à sa page après la publication, ne pas effacer l'autre sauvegarde. Aucun auto-update ; côté appelant ne pas Swap après RC=0. |
| Close/End | Nettoyer snapshots uniquement après DMA terminé et fermeture/ownership confirmés, même après échec ; pas de fuite ni libération d'une allocation encore accessible. |

Deux sauvegardes locales, une par page, allouées à la demande ; union rectangulaire word-aligned, bornée au PF1 logique. Sauver les plans physiques requis par le descripteur (padding conservé), BltBitMap source copy $C0, accepter tous les plans puis WaitBlit. Descripteurs et spans non aliasés, Chip vérifiée ; pas de pointeur AGBO enregistré en tant que snapshot. Refus propre avant mutation pour mémoire insuffisante, bank stale, source geometry invalide, profondeur supérieure, grant absent ; déterminer hors écran via clipping signé 32-bit, pas de overflow. Pour préparer les 64 entrées, utiliser les explicit bank/image resolve et stage M19 validés, revalider epoch/stamp après staging global (pas de pointeurs conservés au-delà de leur durée de vie prouvée). Un échec après mutation met le owner en QUARANTINE, interdit Swap/graphismes jusqu'à Close ; aucune promesse de rollback incertain.

**Règle d'interaction indispensable** : sur la page READY, les autres écritures PF1 (Fill/Clear/Line/Quad, Bob Blit/Batch, AGAPIC/Image Region, IFF, Copy/Back Fill/Pattern, CBlock/cache/FIcon/FBlit, Text) doivent être refusées proprement jusqu'à Bob Clear/Update, afin de ne pas perdre des modifications de décor au Clear. Inventorier/exercer toutes les destinations réelles dans le builder, y compris les routes mixtes/copy et les écritures indirectes ; ne pas bloquer le PF2 initial si la route est prouvée indépendante, les palettes, les métadonnées, la sélection ou les lectures. Réutiliser les refus ABI par arité et contrôler le chemin d'instruction sans retour. Proposer une garde de phase centralisée pour éviter de modifier chaque moteur ; **la liste exhaustive et l'assemblage exact sont une condition de Gate A**, pas une preuve d'implémentation actuelle. Une variante qui laisserait les autres commandes écrire silencieusement sous une sauvegarde READY est refusée.

## Coût prévisionnel, non mesuré

- Native cible +2–5 Kio (estimation initiale, y compris wrapper, preflight, sauvegardes, gardes, close) ; 19148 o de marge théorique groupe 280 avant le lot, les branches longues/PC16 à contrôler. Pas de changement AP20 attendu.
- CPU : deux fiches snapshot estimées 2×64–128 o + flags ; liste de préflight 64×36–48 o (~2.25–3 Kio temporaire, hors registres), à allouer hors Chip si possible, mesurer stack/heap. Réutiliser les 2048 o slots actuels.
- Chip : deux régions compactes ; budget nominal `2 × 2 × ceil(Wunion/16) × Hunion × Dphys` octets si stride minimal, réel = 2 × BytesPerRow × Rows × Depth, allocator peut pad. 32×32×4 = 512 o par page ; 320×256×4 = 40960 o/page, 81920 o deux pages ; 352×288×4 = 50688 o/page, 101376 o deux. PF1 2 plans / PF2 4 => Dphys 4. En cas de croissance transactionnelle, un troisième temporaire peut ajouter jusqu'à une page (122880 o total à 320×256×4), hors metadata et cache AGBO déjà existant ; ne pas allouer deux pages pleines systématiquement. Refus si pas de Chip.
- Temps : préflight O(64) + sauvegarde/restauration de l'union puis somme des surfaces des Bobs ; aucune cadence garantie tant que non mesurée. Union large de Bobs éloignés peut coûter une page pleine ; dirty multicrect/optimisation seulement après mesure. Ne pas ralentir la route Swap hors activité Bob ; benchmark HWARF et mono-PF de contrôle.

## Validation proposée (avant bascule)

A — reconstruction double identique sur MC68020, AP20/ABI vraies routes Runtime/direct, A3/A5/A7/D2/D3, canaries, pas d'autre groupe modifié, deux Lib_Empty, branches PC16, sélection Compiler messages oui/non statique ; 4 couples logiques (2,2),(2,4),(4,2),(4,4). Oracles pixels : décor non uniforme, 1/2/8/16/64 Bobs, deux banques préparées avant SET, masque/opaque pen0, source moindre profondeur, recouvrement/ordre inverse visuel, coordonnées -32768/+32767, bords/un Bob entièrement hors écran, Off/Free/Erase/Bnk.Change/ABA et nouvelle inscription, alternance >2 swaps, Draw→Swap→Clear sur page non sauvegardée (refus), second Swap→Clear sur la page sauvegardée (succès), Update répété, 0 objets après Off, défaut mémoire et staging avant mutation, refus d'écriture sur READY, faute Blitter partielle, close/End/réouverture et mémoire, CRC PF2/padding/front hors Swap. Régressions G5B1, G5A1/A2, G3/G4, mono-PF B7/B8, HWARF scroll ; démontrer aucun effet si aucune sauvegarde.

B/C — un seul nouveau banc candidat (pas actif avant accord distinct), 4 couples de profondeur, décor verifié pixel-exact si capture possible sans invalider la scène (sinon oracle CPU et contrôle visuel), Bobs chevauchants et multiples banques, masques, mouvement/Off/retour, swaps répétés, refus diagnostics, restauration sans traînée, deltas Chip/Fast zéro après fermeture ; Runtime puis compilé sans Include Error Messages. D séparée. Bench 68020 cycle-exact noJIT séparé après fonctionnel, comparaison R2 49,96 FPS scroll / 23,07 FPS cube hors Bobs ; aucun FPS annoncé d'avance.

**Prochain acte : demande d'accord explicite sur ce contrat avant tout code natif, builder candidat, ASC, ou bascule.**
