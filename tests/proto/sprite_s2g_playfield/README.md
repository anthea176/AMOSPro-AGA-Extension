# S2g-P2 / P1 — VideoControl V39/V40 (prototype OS, non distribué)

## Premier Runtime V40 — V1 INCOMPLETE

Journal auteur [M19_S2GPF_V1_V40_RUNTIME.TXT](../../../docs/evidence/M19_S2GPF_V1_V40_RUNTIME.TXT), 459 octets CRLF, SHA256 `47e2cc78278f00e1db4f1d59817909ffbd9a3803c355c7287a44035737dd76f8`. V40.24, mode $00021000, 48 octets de DisplayInfo, flags $001CEBE0, PF1=4 PF2=4 VP.SpritePriorities=$24. COP_OK=0, BPLCON2=$FFFF est la sentinelle -1, pas une lecture du registre. ERR9, TRIALS=0 : aucun SET, aucune preuve d'immédiateté. Close retourné, pertes Chip/Fast nulles. V1 préflight PASS [46200159548](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200159548), source historique au commit [6ee4f9a](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/6ee4f9a5fb7dc4280b6f52cc58faf00dbe296bac).

## V2 — Relancer sous V40 d'abord

- **Même Lib alpha.4** (162432o SHA256 `7c68fb4ba1f903fe11a0c079b37d4f8d54a5a8dcc8bce96b6de4c791b5be9e1d`). AGA PAL, 68030/JIT ON, snapshot avant essai, vérifier copie installée.
- Programme vierge, Project > Merge ASCII, [PLAYFIELD_PROBE.asc](PLAYFIELD_PROBE.asc), Runtime PRG_STATE=1. Aucun ABK/IFF ; banque Work temporaire de 128 octets dans 100..255. Ne pas changer d'écran pendant l'essai. Aucun sprite actif, aucun DB.
- Récupérer `RAM:M19_S2GPF_RUNTIME.TXT` (SOURCE_TAG M19_S2GPF_OS_V2). Attendre le retour automatique. En cas de freeze/Guru, conserver le dernier journal et restaurer le snapshot. V39 à qualifier ensuite séparément.

## Correction du diagnostic

V1 pouvait abandonner silencieusement sur une garde de pointeur, d'alignement ou de parcours. Les offsets NDK restent identiques. V2 affiche les pointeurs, MaxCount, flags mémoire, CopLStart, les MOVE BPLCON2 et le code COP_WHY. Le parcours borné inclut les WAIT successifs jusqu'à $FFFF/$FFFE. Un ViewPort unique permet de lire toute la LOF ; sinon l'intervalle doit être borné par le CopLStart du suivant. La LOF doit correspondre à GfxBase.LOFlist ; jump, ambiguïté ou liste non terminée donnent COP_OK=0. Il s'agit d'un instantané logiciel, pas d'une lecture matérielle du registre.

Huit essais indépendants (PF1/PF2, valeurs 1..4), chacun sur un **écran privé neuf**, baseline GET 4/4 et VP_PRI $24 vérifiée. Même en cas de Copper non lisible, la sonde peut mesurer SET/GET/IMMEDIATE et vérifier le retour des valeurs logicielles, puis fermer cet écran avant le suivant. Pas de reconstruction à chaud, d'écriture du Copper, de registre matériel, de ViewPort ou de descripteur. Écritures directes seulement dans la banque Work pour les tags, ColorMap privée modifiée uniquement par VideoControl. Si la restauration logicielle échoue, arrêter les essais et fermer. Ne pas assimiler restauration logicielle à restauration effective de la liste.

- `RESULT 1 / ERR 0 / TRIALS 8 / RESTORED 8 / SOFT_RESTORED 8 / COP_TRIALS 8 / OPENED 8 / CLOSED 8 / DIRTY 0 / OBSERVATION_COMPLETE` : mesures complètes, y compris snapshots Copper, pas encore preuve de recouvrement réel.
- `RESULT 0 / ERR 0 / OBSERVATION_PARTIAL_COPPER` : mesures OS exploitables et fermeture des huit écrans, preuve Copper incomplète. Ne pas lever le verrou P1.
- COP_WHY 1 cprlist inaccessible ; 2 MaxCount hors borne ; 3 mémoire non Chip/inaccessible ; 4 LOF différente ; 5 portée multi-viewport non prouvée ; 6 fin/jump/absence/ambiguïté BPLCON2 ; 7 références changées ; 0 succès.
- ERR1 mode ; 2 AGA ; 3/4 banque ; 5 Open ; 6/7 contexte ; 8 ModeID/capacité ; 9 GET baseline ; 10 baseline inattendue ; 11 SET non envoyé ; 12 GET post-SET ; 13 restauration en échec.

VTAG_IMMEDIATE est un pointeur vers LONG initialisé à -1 ; la valeur zéro indique que l'OS déclare les changements immédiats. Les GET seuls ne prouvent pas les pixels. Relever les deux champs matériels de BPLCON2 avant décision PF1/PF2. TypeOfMem ne prouve que des régions, pas l'allocation. V2 non exécutée ; **[préflight statique PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200570530)**, 11098 octets, SHA256 `fe8d135f629af732ba1ef4b92407ff58aaeab82f546d185d9bc9646bdea38e5c`, blob `748178abdd6ecce39321190950e278cc146f1270`. Un avertissement ZERO_COUNT_LOOP ligne 375 : `_CN=0` explicitement refusé avant la boucle. SHA des quatre fichiers protégés vérifiées. [CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200570559). V39, rendu réel, sprites actifs, DB, Swap et Compiler non testés. Aucun changement du triplet alpha.4 ni LAST_GOOD, pas de nouvelle API/binaire.

## Références

- [Autodoc VideoControl](https://d0.se/autodocs/graphics.library/VideoControl), [tags](https://d0.se/include/graphics/videocontrol.h), [ViewPort/View](https://d0.se/include/graphics/view.h), [Copper structures](https://d0.se/include/graphics/copper.h), [GfxBase](https://d0.se/include/graphics/gfxbase.h), [BPLCON2](https://amigadev.elowar.com/read/ADCD_2.1/Hardware_Manual_guide/node0159.html).
- [Patron palette](../sprite_s1_palette/SPRITE_PALETTE_PROBE.asc), [OS audit](../sprite_s1_os_audit/SPRITE_OS_PROBE.asc).
