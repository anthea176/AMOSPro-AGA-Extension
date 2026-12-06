# M19 S3a.3 — P3b : deux générations de vrais flux sprite1, handoff Intuition

**06/12/2026 — WinUAE réel : RC=62 et rendu OK rapportés par l'auteur ; trace P3b de 192 octets analysée PASS.**
Suite de [P3a OS/visuel PASS](M19_S3A3_HANDOFF_P3A_WINUAE_PROBE_2026-12-06.md). P3b est une **sonde AmigaDOS, pas un correctif ni un binaire de l'extension**.

## Résultat WinUAE réel du 06/12/2026

L'auteur a exécuté la sonde P3b et fourni **RC=62, rendu OK**, puis `M19_P3B_SPRITE.BIN`. Le binaire de trace reçu fait **192 octets**, SHA256 `555be6d87047b0ba89ca3ef66eff551f24f7a0c539269e6cd06c2417722ce9a0`. L'ensemble des invariants du [parseur officiel P3b](../tools/test_m19_s3a3_handoff_p3b_trace.py) **PASS** ; les 31 tests internes de la CI étaient PASS. Le résultat brut n'est pas archivé dans le dépôt ; [reçu JSON détaillé](evidence/M19_S3A3_P3B_WINUAE_SPRITE_HANDOFF_RECEIPT_2026-12-06.json).

| Élément trace CPU | Valeur |
| --- | --- |
| Stage / RC / P2 | 17 / 62 / REQUESTED 3, HELD 1 |
| Écran / ViewPort | `$401AF2B8` / `$401AF2E4` (Screen +44) |
| UCL A / UCL B | `$40193060` / `$40193370` |
| LOF CPU ancien / nouveau | `$00064208` / `$00064B18` |
| Flux sprite1 Chip A / B | `$00061208` / `$00063208` |
| Canal / format | n°1 possédé explicitement, 16 pixels |
| En-tête POS/CTL | `$8C589C00`, début V140, fin V156 |

**Verdict P3b : chemin Intuition et changement visuel du vrai sprite 1 — PASS en WinUAE.** Le résultat visuel provient du testeur ; aucune capture de débogueur WinUAE ni mesure des fetch DMA n'a été fournie. Le hash de l'exécutable HUNK réellement lancé dans l'émulation n'est pas intégré au reçu ; le SHA256 HUNK ci-dessous est celui du **binaire livré**, pas un hash relevé chez le testeur.

**Ce que P3b ne prouve toujours pas :** identité de la LOF effectivement exécutée en chaque cycle, fetch matériel SPR1, absence de référence DMA résiduelle à l'ancien stream, sécurité de FreeMem ou de FreeSprite. Les deux streams restent retenus. La Gate B de l'alpha.17 demeure **FAIL -206** sans modification de production. Prochaine étape : **P3c capture indépendante Copper/SPR1 DMA et protocole de retraite fail-closed**, avant tout nouveau binaire de l'extension.

## Identité de l'exécutable

- [Exécutable HUNK de test](../tests/proto/sprite_s3a3_copper/S3A3_P3B_SPRITE_HANDOFF) — **3120 octets**, SHA256 **216ae5c67b9783ccf778728e70233d3ea95b1e32ca0830d11fe1c80ab05cb1c2**, blob Git **2e666c52fe735d021ef6d919e26032c93986aa3a**, commit de livraison **e38786c3ce79f16e07120a466937a6ed66ca4b7c**.
- [Source 68k MC68020](../tests/proto/sprite_s3a3_copper/S3A3_P3B_SPRITE_HANDOFF_MC68020.s) : dérivée du P3a (source blob 1c70dd26063fcf044b4966a936356879c29faa65) et de la sonde P1b (blob aa85257e4cc2c7f4a68c1e57b86eebb7e33ea302). Réutilise [P2_OS](../src/native/m19_s3/M19_S3A3_HANDOFF_P2_MC68020.s) sans modification.
- [CI P3b PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47636236127), source exacte **0de8a36c02749c29b379885f2282d9663c58cfdf** : VASM MC68020 épinglé, deux assemblages plats et HUNK identiques, structure HUNK vérifiée, **28 cas de vraies instructions MC68020 sur deux relocations avec services OS simulés**, **31 contrôles du parseur**, politique CPU/chemins PASS. Cette CI **n'exécute pas la vraie ROM** et **ne prouve pas** le fetch matériel.
- [Banc CPU](../tools/test_m19_s3a3_handoff_p3b_cpu.py), [parseur 192 octets](../tools/test_m19_s3a3_handoff_p3b_trace.py), [workflow CI](../.github/workflows/m19-s3a3-handoff-p3b-sprite.yml).

## Ce que fait réellement P3b

1. Ouvre un **écran Intuition propre**, AGA/PAL, 320×256×8 (modeID $21000) et une fenêtre propriétaire. Pointeur de fenêtre transparent ; **jamais** GetSprite(0) ou FreeSprite(0).
2. Crée un descripteur **ExtSprite 16×16 neutre**, deux bitplanes de pixels nuls, puis demande explicitement le canal **1** avec GetExtSpriteA. Le retour exact 1, la largeur 16 et les témoins V40 d'allocation sont vérifiés. MoveSprite sur **ce canal acquis** fournit le POS/CTL neutre ; le descripteur OS reste transparent et non attaché.
3. Alloue **16 384 octets Chip** MEMF_CHIP|MEMF_CLEAR, scindés en **quatre régions de 4096 octets**. Les régions old0/new0 sont des gardes non référencées par les listes ; old1 contient un sprite1 **rouge (pen1)** et new1 le même sprite **jaune (pen2)**. Chacun a en-tête OS validé, **16 lignes de 4 octets** et terminateur nul, sans mutation après publication.
4. Construit les deux UCL indépendantes **avant affichage**. Un CWAIT à la ligne32 précède les CMOVE de **SPR1PTH/PTL** vers le flux A ou B, puis le réarmement SPR1POS/CTL selon l'en-tête fourni par MoveSprite. Une seconde attente à la ligne100 positionne COLOR00 : **bleu A**, **magenta B**. **Aucune écriture directe CPU aux registres Custom ni à la LOF active**.
5. Affiche la phase A environ **3 secondes** (150 WaitTOF PAL). Demande ensuite la bascule UCL A→B via **P2_OS**, qui remplace ViewPort.UCopIns sous un bref Forbid puis appelle MakeScreen/RethinkDisplay **hors verrou**. Affiche la phase B environ **12 secondes** (600 WaitTOF PAL).
6. Constate le retour positif des APIs, l'UCL B dans le ViewPort, appelle P2_RETIRE (**refus inconditionnel de reclaim**), écrit un reçu binaire de **192 octets**, demande une fermeture par Intuition puis rend volontairement **RC=62**.

**Important :** les deux flux et l'ancienne UCL restent **conservés**. Même après CloseScreen, aucun témoin n'autorise à libérer leur mémoire ; le canal 1 OS est également laissé réservé pour éviter une réutilisation concurrente. **Ne lancer qu'une seule fois par session WinUAE, puis redémarrer l'émulateur.** C'est un compromis réservé à une sonde instrumentée, **pas** un cycle de vie utilisable en production.

## Test WinUAE

Environnement de référence : **AGA PAL, AmigaOS 3.1 / graphics.library 40.24, CPU 68030 et JIT tel que pour P3a**. La cible assemblée est MC68020 ; une observation DMA cycle par cycle exigera une campagne ultérieure sans JIT en cycle exact.

Après synchronisation GitHub, transférer l'exécutable depuis **tests/proto/sprite_s3a3_copper/** vers le Shell Amiga :

~~~text
S3A3_P3B_SPRITE_HANDOFF
Echo $RC
~~~

### Ce qu'il faut voir

- **Phase A (~3 s) :** bas de l'écran **bleu** et un **sprite rouge 16×16** près de (48,96).
- **Phase B (~12 s) :** bas de l'écran **magenta**, même sprite désormais **jaune** au même endroit.
- Retour au Shell ; **RC=62** si la requête OS, le témoin CPU et la sauvegarde RAM ont réussi. **RC62 seul n'est pas une validation visuelle** : si le sprite disparaît, suit la souris, reste rouge ou clignote, noter **FAIL visuel** et conserver l'observation exacte.

La trace attendue s'appelle :

~~~text
RAM:M19_P3B_SPRITE.BIN
~~~

**Copier cette trace sur disque/partage avant tout reset.** Elle doit faire **192 octets**. Sur le PC avec le dépôt synchronisé :

~~~text
python tools/test_m19_s3a3_handoff_p3b_trace.py --receipt M19_P3B_SPRITE.BIN
~~~

Le parseur contrôle le canal possédé (1), la largeur16, les en-têtes POS/CTL, le réarmement, les quatre sous-buffers Chip, l'état P2 REQUESTED / HELD et les adresses UCL/LOF CPU. Il garde **sprite_dma_fetch_verified=false**, **old_stream_dma_retirement_proven=false** et **safe_to_free_old_stream=false** même lorsque les champs CPU sont cohérents.

Si le programme freeze ou Guru : ne **pas** forcer de fermeture mémoire ; relever PC/SR et l'écran puis redémarrer WinUAE. Cette sonde est **une seule tentative par session**.

## Preuves supplémentaires nécessaires

Pour passer de « sprite visible et bascule par Intuition » à la qualification DMA : capturer durant A puis B, via le débogueur WinUAE, les listes **effectivement exécutées** (o 0, o 1 selon l'aide intégrée), les pointeurs **SPR1PTH/PTL**, la phase/ligne et si possible les cycles sprite1 en mode **cycle exact** (JIT désactivé). Contraster avec les adresses old1/new1 du reçu. Le retour CPU GfxBase.View.LOF seul n'atteste pas que cette liste a été lue par le Copper.

**Ce test ne démontre PAS :** fin du DMA sur l'ancien buffer, sécurité d'un FreeMem, compatibilité 32/64/ATTACH, disparition du problème d'exclusivité bas de l'alpha.17, Gate B AMOS Runtime, Gate C Compiler, Gate D matériel. Le programme conserve tous les streams, sans protocole de retraite ; **P3c devra étudier ce protocole séparément après résultat P3b**.

## Codes retour

| RC | Interprétation |
| --- | --- |
| **62** | Requête Intuition acceptée, UCL B observée côté CPU, trace sauvegardée ; **DMA NON qualifié** |
| 63 | Requête effectuée, trace RAM non sauvegardée |
| 12–15 | Refus lors de l'ouverture / allocations / acquisitions / construction |
| 213 | État incertain ou échec lors de la bascule |
| 214 | CloseScreen a refusé la fermeture ; **ressources conservées** |

**Protections** : dist/AMOSPro_AGA.Lib alpha.17 245660o, dist/AMOSPro_AGA_LAST_GOOD.Lib 136708o, tests/current/SPRITE_PUBLIC.asc et AGSP_HOTSPOT_TEST.ABK inchangés. **Aucune alpha.18, aucune nouvelle entrée AP20, aucune promotion, aucun changement de branche.**
