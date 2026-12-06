# M19 S3a.3 — P3a : sonde WinUAE de handoff Intuition

**06/12/2026 — P3a WinUAE OS/visuel PASS (retour auteur RC=60, rendu OK), trace binaire vérifiée.** P3a ne valide ni le DMA sprite, ni la correction alpha.17 / -206, ni les Gates B/C/D de la Lib. Voir [P1](M19_S3A3_PUBLICATION_HANDOFF_P1_2026-12-06.md) et [P2](M19_S3A3_HANDOFF_P2_2026-12-06.md).

## Résultat WinUAE réel — 06/12/2026

Le testeur rapporte **Shell `RC=60` et rendu OK** sur la sonde P3a ; cette validation visuelle est un retour de l'auteur (aucune capture enregistrée dans ce rapport). **Le hash du HUNK réellement lancé dans WinUAE n'est pas incorporé à la trace** : les 2064 octets et le SHA256 ci-dessous identifient le binaire *livré* dans GitHub, pas une empreinte indépendamment relevée sur Amiga. Le fichier utilisateur `M19_P3A_HANDOFF.BIN` (128 octets, SHA256 `da280cffc341da50482c3be390c052c4ed77455b5c592f4eb411197ef48c925a`) a été analysé avec le [parseur exact du dépôt](../tools/test_m19_s3a3_handoff_p3a_trace.py) : **PASS**. Les 18 self-tests du parseur sont également PASS. [Reçu JSON décodé](evidence/M19_S3A3_P3A_WINUAE_HANDOFF_RECEIPT_2026-12-06.json), sans téléchargement ni publication du dump brut.

| Témoin issu du fichier | Valeur |
| --- | --- |
| Stage final / RC dans le dump | 17 / 60 |
| État interne P2 / rétention | 3 REQUESTED / HELD 1 |
| Screen / ViewPort | `$401AFD88` / `$401AFDB4` (VP = Screen +44) |
| UCL A / UCL B | `$4000C1B8` / `$40195880` (distinctes) |
| LOF CPU avant / après | `$0005C010` / `$0005C908` (distinctes) |
| Régions CHIP témoins | `$0001E428`, `$0001E470`, `$0001E4B8`, `$0001E500` |

**Verdict P3a : vrai handoff Intuition fonctionnel et rendu observé sous WinUAE — PASS.** Les adresses de la trace sont propres à cette session. Le parseur conserve `copper_execution_proven=false`, car il n'a pas capturé le PC Copper ou le fetch matériel ; le rendu rapporté constitue une observation visuelle distincte. **Sprite DMA : NON TESTÉ ; fin de références DMA et autorisation de libération : NON PROUVÉES.** Aucun statut de Gate A/B/C/D de l'alpha.17 ne change. Prochaine sonde à concevoir : **P3b**, avec acquisition autorisée de canaux et observation des vrais pointeurs sprites pendant la transition, sans libération forcée.

## Livraison exacte sur main

- [Exécutable HUNK de test](../tests/proto/sprite_s3a3_copper/S3A3_P3A_OS_HANDOFF) : **2064 octets**, SHA256 **777f3679593d7024e98c73419bc7f97233a87f4f31b8acdd89a447477d98e6bf**, blob Git **c0edfdd973a08b3db60f290b9164cdfd5acef587**, commit de livraison **f4dc2e75d922ba221bee35d4ea132b1dbfe99bb8**.
- [Source natif MC68020](../tests/proto/sprite_s3a3_copper/S3A3_P3A_OS_HANDOFF_MC68020.s), indépendant de l'extension AMOS et du builder AP20.
- [CI P3a PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47634361092) sur la source exacte **9da08f8a6116ccaec91590dafe32a7557d726b19** : double assemblage plat/HUNK identique, octets vérifiés, VASM épinglé 8b85ef6eb7d257bf29a56ddc63cf2be20a317256, **16 scénarios CPU Unicorn/MC68020** sur deux adresses avec LVO simulées et **18 tests du parseur**, SHA des Lib protégées vérifiés. Aucune exécution WinUAE revendiquée.
- [Banc CPU](../tools/test_m19_s3a3_handoff_p3a_mc68020.py), [parseur](../tools/test_m19_s3a3_handoff_p3a_trace.py), [workflow](../.github/workflows/m19-s3a3-handoff-p3a-winuae.yml).

## Ce que P3a teste exactement

La sonde ouvre un **Custom Screen Intuition détenu par elle**, 320×256×8 en PAL/AGA, puis construit deux User Copper Lists (UCL) indépendantes via les appels graphics.library. Elles écrivent uniquement **COLOR00 à partir du raster 100** : il n'existe dans cette sonde **aucune écriture de registre SPRxPT ni DMACON**.

1. Installation d'UCL A avec MakeScreen/RethinkDisplay ; environ **3 s** en PAL, moitié basse bleue.
2. Préparation de quatre régions témoins CHIP disjointes, non référencées par les listes ; construction du contexte privé P2.
3. Appel de [P2_OS](../src/native/m19_s3/M19_S3A3_HANDOFF_P2_MC68020.s), bascule UCL A→B, **vrais appels Intuition** MakeScreen/RethinkDisplay. Hors Forbid bref, le système reste coopératif.
4. Si les appels OS répondent favorablement : environ **12 s** supplémentaires, moitié basse magenta. Capture des pointeurs CPU de View / LOF avant/après et de l'état de la transaction.
5. Le gardien P2_RETIRE refuse toujours la libération ; création d'une trace de **128 octets**, fermeture demandée à Intuition, retour DOS **60** : requête OS acceptée, mais fin DMA non prouvée.

P3a ne contient pas de sprites présentés. Ce test isole les mécanismes d'activation OS ; l'expérience suivante P3b devra vérifier un flux sprite effectivement lu par DMA, sans régression de propriété ou de retrait.

## Test côté WinUAE

Première configuration à reproduire : **AGA/PAL, 68030, AmigaOS 3.1 avec graphics.library 40.24, JIT habituel**. Le minimum assembleur reste MC68020 ; on fera ensuite une campagne séparée sans JIT / cycle exact pour le timing DMA.

Après synchronisation du dépôt, transférer l'exécutable depuis **tests/proto/sprite_s3a3_copper/S3A3_P3A_OS_HANDOFF** vers un volume Amiga. Dans le **Shell** :

~~~text
S3A3_P3A_OS_HANDOFF
Echo $RC
~~~

**Attendu :** bas de l'écran bleu pendant environ 3 s, puis magenta pendant environ 12 s, retour au Shell, **RC=60**. Ce RC n'est volontairement pas 0 : il évite de qualifier par erreur le retrait DMA. Si le bas de l'écran ne change pas malgré RC60, retenir le **FAIL visuel** et ne pas annoncer un handoff fonctionnel.

La sonde écrit, sur chemin complet :

~~~text
RAM:M19_P3A_HANDOFF.BIN
~~~

**Copier le fichier RAM sur un volume permanent ou partagé avant de redémarrer WinUAE.** Sur le PC, dans le dépôt :

~~~text
python tools/test_m19_s3a3_handoff_p3a_trace.py --receipt M19_P3A_HANDOFF.BIN
~~~

Le parseur vérifie les valeurs logicielles de génération, UCL, View et LOF. Il indique toujours **copper_execution_proven=false**, **sprite_dma_fence_proven=false**, **can_release_sprite_streams=false**. Une adresse LOF lue côté GfxBase n'est pas le pointeur matériel exécuté.

**ATTENTION : test à usage unique par session.** En attendant un vrai protocole de retrait, l'ancienne UCL et les allocations témoins restent volontairement retenues. Après sauvegarde du relevé et des captures, **réinitialiser WinUAE avant un nouvel essai** pour éviter l'accumulation mémoire.

## Captures complémentaires et frontière de preuve

Pendant la phase concernée, le débogueur WinUAE (**Shift+F12**, selon la configuration) offre **o 0 / o 1** pour voir les listes Copper, **sp** pour les sprites et **v <ligne>** pour les cycles DMA ; vérifier le détail par **?** dans la version utilisée. [Liste de commandes](https://wickedgame.info/winuae-debugger/). La commande **v** n'est fiable pour le détail des cycles que si l'émulation est **cycle exact** : aucune preuve de DMA cycle-par-cycle ne doit être tirée de la première campagne JIT ON. Photographier l'écran à l'état A puis B, et si possible relever la liste Copper **pendant** B plutôt qu'après CloseScreen.

Ce programme ne présente aucun nouveau sprite ; une mire de sprites manquante n'est donc pas une régression de P3a. Pour P3b, il faudra les vraies captures LOF/SHF, SPR0/1PTH/PTL, fetch sprite, lignes de publication et générations de buffers.

## Codes de retour

| RC | Sens |
| --- | --- |
| **60** | Demande Intuition acceptée, trace RAM sauvée, DMA non qualifié |
| **61** | Demande effectuée, échec de sauvegarde RAM |
| **10–17** | Échec local à l'étape indiquée |
| **211** | Incertitude après tentative de handoff ; ressources retenues |
| **212** | CloseScreen a échoué ; ne pas relancer |

**Protection :** dist/AMOSPro_AGA.Lib alpha.17 (245660o), dist/AMOSPro_AGA_LAST_GOOD.Lib (136708o), tests/current/SPRITE_PUBLIC.asc et AGSP_HOTSPOT_TEST.ABK sont inchangés. Aucun nouveau ASC actif, aucune alpha.18, aucune promotion ni build de production.
