# M19 S3a.3 — P3c : sprite1 A→B→neutre, preuve Copper/DMA à acquérir

**06/12/2026 — WinUAE réel : RC=64, rendu OK rapportés par l'auteur ; relevé P3c 320 octets et invariants du parseur PASS.**
Continuation du [P3b WinUAE RC62/visuel/trace PASS](M19_S3A3_HANDOFF_P3B_SPRITE_WINUAE_PROBE_2026-12-06.md). P3c est une **sonde AmigaDOS, pas un correctif ni un binaire de l'extension**.

## Résultat WinUAE réel du 06/12/2026

L'auteur a exécuté la sonde P3c et rapporte **RC=64, tout est bon** : la séquence visuelle attendue A rouge/bleu → B jaune/magenta → C sprite neutralisé/vert est **PASS selon son observation**. Le fichier fourni `M19_P3C_RETIRE.BIN` fait exactement **320 octets**, SHA256 `bf0aca5b8a5911cec1b546f95786f894d2205b2b94fe9db15488720715478459`. Le [parseur officiel P3c](../tools/test_m19_s3a3_handoff_p3c_trace.py) a été exécuté sur les octets reçus : **PASS** ; ses **52 autotests PASS**. [Reçu JSON détaillé](evidence/M19_S3A3_P3C_WINUAE_NEUTRAL_RECEIPT_2026-12-06.json), sans diffusion du dump brut.

| Témoin CPU | Valeur |
| --- | --- |
| Stage / RC / phase / canal | `19 / 64 / 3 / sprite1`, largeur16 |
| P2 A→B / B→C | `REQUESTED=3` pour les deux, `HELD=1` pour les deux, epochs 1 et 2 |
| Écran / ViewPort | `$401B0720` / `$401B074C` (Screen +44) |
| UCL A / B / C | `$40195E30` / `$40195E70` / `$401962B8` |
| Sprite Chip A rouge / B jaune / C neutre | `$00062478` / `$00064478` / `$00066478` |
| LOF CPU A / B / C | `$00067478` / `$00067D88` / `$00067478` |
| En-tête OS POS/CTL | `$8C589C00`, V140–V156 |
| DMA_RELEASE / DMA_FETCH déclarés | `0 / 0` : aucune preuve de matériel ni de retrait |

**Nuance LOF :** le pointeur CPU du LOF C reprend l'adresse du LOF A. Ce recyclage d'adresse est compatible avec un cycle de reconstruction des listes, mais **ne démontre pas** l'identité, le contenu ou la chronologie de la liste effectivement exécutée. Les UCL A/B/C et les streams Chip A/B/C sont bien distincts ; les trois adresses LOF n'ont pas l'obligation d'être uniques.

**Verdict P3c : OS/trace/visuel PASS ; sûreté de retrait DMA NON QUALIFIÉE.** Ni débogage WinUAE cycle-exact, ni capture de COP1LC/SPR1PT/cycles DMA, ni vérification du hash du HUNK réellement lancé dans l'invité n'ont été fournis. Le programme continue de retenir les trois flux et **P2_RETIRE reste inconditionnellement bloqué**. Les sections d'essai qui suivent décrivent le protocole originel ; la première étape est maintenant réalisée, l'instrumentation matérielle reste à faire.

## Livraison exacte sur main

- [Exécutable HUNK de test](../tests/proto/sprite_s3a3_copper/S3A3_P3C_RETIRE_PROBE) — **3568 octets**, SHA256 **96d80d137566b348ab073e957faf36eda8a1a6d413cf147efb89068198049d4c**, blob Git **fb967102c33233175daa6105cec1d0dbc49697c0**, commit de livraison **ae8859de14932cdcaf3c20aad3e5fd802f650fd2**.
- [Source 68k MC68020](../tests/proto/sprite_s3a3_copper/S3A3_P3C_RETIRE_PROBE_MC68020.s), issue du P3b source blob b384d60ecd9f2daf6a2830d35bb3878280578dd2. [Helper privé P2](../src/native/m19_s3/M19_S3A3_HANDOFF_P2_MC68020.s), blob 9f832fdec3d25b79dd1e5baf8c0f9981cdd88ed6, inchangé.
- [CI P3c PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47637772397) sur source exacte **b37b8f6b6c258ab3a440e6d84ea378a6a8a196ec** : VASM MC68020 épinglé, double assemblage plat et HUNK identiques, format/empreinte contrôlés, **36 scénarios CPU/OS mock** à deux adresses (refus des deux handoffs, concurrence sur UCopIns, échecs d'allocation) et **52 contrôles du parseur**. [Politique CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47637772549). Cette CI n'exécute pas la vraie ROM et ne valide pas le DMA.
- [Banc CPU](../tools/test_m19_s3a3_handoff_p3c_cpu.py), [parseur 320 octets](../tools/test_m19_s3a3_handoff_p3c_trace.py), [workflow CI](../.github/workflows/m19-s3a3-handoff-p3c-retirement.yml).

## Scénario : 3 listes réellement distinctes

P3c possède son propre écran Intuition AGA PAL 320×256×8 et une fenêtre. Canal sprite **1 acquis exclusivement par GetExtSpriteA(1)** ; le canal 0 / pointeur système n'est jamais acquis ni libéré. Un descripteur ExtSprite OS neutre produit les mots POS/CTL (16 px). Les flux DMA privés sont disjoints dans **24576 octets Chip MEMF_CLEAR**, découpés en six blocs de 4096 octets (trois actifs 1/3/5 et trois gardes 0/2/4).

| Phase | Affichage attendu | Stream Chip | Durée PAL nominale |
| --- | --- | --- | --- |
| A | **Sprite rouge**, moitié basse **bleue** | Bloc1, pixels pen1 | 500 WaitTOF, ≈10 s |
| B | **Sprite jaune**, moitié basse **magenta** | Bloc3, pixels pen2 | 1000 WaitTOF, ≈20 s |
| C | **Aucun sprite**, moitié basse **verte** | Bloc5, 4096 octets tous nuls | 1000 WaitTOF, ≈20 s |

Les trois UCL sont construites **avant A**, avec CWAIT ligne32 et CMOVE sprite1 SPR1PTH/PTL puis SPR1POS/CTL, puis COLOR00 à ligne100. Aucun accès CPU direct aux registres Custom, aucune écriture à la LOF déjà publiée. La première UCL est installée par MakeScreen/RethinkDisplay. La deuxième est publiée par **P2_OS A→B**, la troisième par un **nouveau P2_OS B→C** : Forbid bref autour du ViewPort détenu ; appels Intuition hors Forbid.

Le programme garde **les deux contextes P2 en état HELD** et appelle P2_RETIRE sur chacun, lequel refuse systématiquement le reclaim. Les trois UCL, les six sous-régions Chip et le canal1 restent retenus même après la demande de fermeture de l'écran. **Un seul lancement par session WinUAE ; copier le fichier RAM puis redémarrer l'émulateur.** Ne pas répéter en boucle.

## Premier essai WinUAE (sans débogueur)

Après synchronisation GitHub **main**, transférer l'exécutable dans le système Amiga. Shell :

~~~text
S3A3_P3C_RETIRE_PROBE
Echo $RC
~~~

Attendu : **rouge/bleu → jaune/magenta → sprite disparu/vert → Shell RC=64**. Aucun scintillement persistant, corruption ou mouvement lié à la souris. Si le sprite reste visible en C, **visuel FAIL**, même avec RC64.

À copier **avant reset** :

~~~text
RAM:M19_P3C_RETIRE.BIN
~~~

Il doit faire **320 octets**. Sur le PC, dans le dépôt :

~~~text
python tools/test_m19_s3a3_handoff_p3c_trace.py --receipt M19_P3C_RETIRE.BIN
~~~

Le parseur vérifie les **deux contextes P2** (epochs1/2, HELD1, REQUESTED3), les trois UCL, les trois adresses LOF CPU et les trois flux Chip **bloc1 / bloc3 / bloc5**, le canal1 et l'en-tête POS/CTL. Il exige explicitement que **DMA_RELEASE=0, DMA_FETCH=0** et retourne toujours **safe_to_free_any_stream=false**. Même RC64 + visuel PASS ne démontrent pas un retrait effectif des lectures DMA.

## Instrumentation indépendante WinUAE — deuxième essai contrôlé

**Redémarrer WinUAE avant cette deuxième session**, pour éviter toute réutilisation d'allocations antérieures. Le protocole est plus fiable avec **AGA PAL, JIT OFF, cycle-exact chipset**, sur la configuration WinUAE choisie ; conserver sa version exacte, CPU, Kickstart et options. Lancer P3c et, pendant chaque phase (10 / 20 / 20 s), ouvrir le débogueur avec **Shift+F12** (raccourci standard, peut être modifié dans Input). Cela met l'exécution en pause.

Dans le débogueur WinUAE, relever **au minimum** :

~~~text
c
o 0
o 1
v 132 0 32
~~~

- **c** : état des Custom registers, notamment COP1LC et SPR1PT si affichés.
- **o 0 / o 1** : désassemblage des Copper lists sélectionnées par le débogueur. Repérer les écritures à SPR1PTH/PTL et les adresses fusionnées réellement parcourues ; ne pas assimiler un ViewPort.UCopIns à une liste hardware.
- **v 132 0 32** : DMA sur les lignes autour du sprite (début OS POS/CTL ~V140 sur P3b ; **vérifier le VSTART de la nouvelle trace P3c**), fiable uniquement en **cycle-exact**. Noter les cycles sprite1 et adresses mémoire si indiquées.
- **sp adresse** : visualisation d'une zone sprite Chip, par exemple l'adresse A/B/C **relevée dans le reçu de la même session** ; ne pas réutiliser les anciennes adresses P3b qui sont propres à sa session.

**Capturer les résultats distincts A/B/C** (texte ou photos) avec nom de phase, VPOS/HPOS, et deux champs LOF/SHF si WinUAE affiche les deux ; noter en C si des fetch sprite1 subsistent et vers quelle plage. La simple absence visuelle d'un sprite ou des centaines de WaitTOF ne suffit pas à démontrer l'absence de DMA.

Commande **g** dans le débogueur pour reprendre le CPU. Ne rien modifier dans les Custom registers ; ne pas utiliser de commande de désactivation globale ou de FreeSprite(0). Sauvegarder la trace finale **RAM:M19_P3C_RETIRE.BIN** avant reset.

Documentation WinUAE : [aide clavier Shift+F12](https://winuaehelp.vware.at/emulation/keyboar.html), [commandes o / c / v / sp / g](https://wickedgame.info/winuae-debugger/). L'Autodoc [LoadView](https://d0.se/autodocs/graphics.library/LoadView) avertit qu'une View remplacée ou NULL **n'arrête pas automatiquement le DMA sprite** ; [Intuition](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens#Intuition_Screens_and_the_Graphics_Library) confirme que MakeScreen + RethinkDisplay reconstruit l'affichage, sans barrière de retrait DMA.

## Critères et blocage de la mémoire

- **P3c OS CPU PASS** : fichier 320 octets, stage19, RC64, ATTACH3, deux contextes P2 REQUESTED3 et HELD1.
- **P3c visuel PASS** : sprite rouge en A, jaune en B, absent en C, fonds bleu/magenta/vert.
- **Observation Copper/DMA** : un relevé indépendant de l'exécution réelle et des lectures vers les blocs A/B/C est encore requis. Un simple jeu de snapshots c / o / v est un **échantillon**, pas une preuve universelle de fin de toute lecture future.
- **Autorisation FreeMem/FreeSprite** : **REFUSÉE** tant qu'un protocole OS/DMACON validé et propre à ce contexte n'a pas garanti la fin de *toutes* les références des listes actives/LOF/SHF et du sprite, y compris après fermeture d'écran et restauration du pointeur. P2_RETIRE est inchangé ; ni le HUNK ni le parseur ne peuvent autoriser une libération.

**Conséquence projet :** la Gate B de l'alpha.17 demeure **FAIL -206**, C/D non exécutées. Cette campagne ne livre aucune alpha.18, ne remplace ni dist/AMOSPro_AGA.Lib, ni dist/AMOSPro_AGA_LAST_GOOD.Lib, ni tests/current/SPRITE_PUBLIC.asc/AGSP_HOTSPOT_TEST.ABK. Aucun changement de branche.
