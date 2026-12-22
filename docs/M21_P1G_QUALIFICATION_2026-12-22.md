# M21-P1g — qualification 16/16 pour HWARF

22/12/2026, reprise expressément autorisée sur main : « ok va y pour P1g sur la base de l'alpha.35, sur main uniquement ». Parent `2115ff6a2b52c56b0899a3aeb7c2961d688bd797`. **Sonde indépendante validée visuellement par l’auteur sous WinUAE ; pas de commande AMOS nouvelle.**

- Active alpha.35, 216308 o, SHA256 `b509a8e53f55f59dd9b7260f961d7efc4fc4faeecf36f80fcf9f07925b1f0208`, blob `b95c90a26d40a543c057ec0909aea292bb73b3a3` ; builder `tools/build_quad_compiler_alpha35.py` ; AP20 272, deux dernières unités vides.
- LAST_GOOD alpha.28, blob `99d6dd029f828e66bc14088e746a89d5f2405015` ; banc Mixed Depth, blob `889d895df8ae4c1da392f6e9d3ec702e123cc1d9`. Aucune modification des trois fichiers ni des archives.
- P1f R1 : alerte Exec 0100 000F, origine exacte non établie. R2 impose ColorMap >=256, mode $0440 réellement inventorié avec PF2 prioritaire et vérification Alice/Lisa ; R2 n'a pas reçu de validation WinUAE documentée. Ne pas relancer les anciens HUNK.

## 1. Sonde unique M21G44

P1g sélectionne le chemin R2 existant par un nouveau symbole de build ; les anciens SCAN/VIEW/E22/E33/E44/F44 restent identiques octet pour octet. Nouveau [wrapper](../src/native/m21/M21_P1G_QUALIFY_MC68020.s) et [diagnostics](../src/native/m21/M21_P1G_DIAGNOSTICS_MC68020.s). Aucun takeover, API publique, ABK, Copper personnalisé ou DB.

- Deux cycles autonomes dans un seul processus : préparation écran privé, validation Chip de huit plans, bases de palette, attachement, rendu, restauration, détachement, CloseScreen puis WaitBlit/FreeBitMap PF2. Toute ouverture suivante est conditionnée au succès du cycle précédent. Intuition est ouverte une fois ; les tags GET mutés par VideoControl sont réinitialisés avant chaque nouveau cycle.
- Readback public VideoControl après publication et avant LoadRGB32 : ColorMap identique, Count >=256, bases conformes au SET, FULLPALETTE active. Non-conformité : pas de rendu, restauration/retire. Si identité ColorMap modifiée, aucune utilisation du pointeur sauvegardé et maintien en état incertain. Aucun contournement de la garde de mode.
- Chaque cycle : mire statique 2 secondes, puis 128 pas d'animation CPU sur les bitplanes visibles. PF1 colonnes avec indices 0..15 (bleu) se déplacent à gauche ; PF2 bandes horizontales indices 0..15 (chaudes) montent. Les bandes PF2 pen 0 sont transparentes ; l'arrière-plan bleu doit apparaître à travers elles. Deux palettes à 16 valeurs RGB distinctes, pen0 noir. Le pen0 PF2 n'est pas une couleur opaque dans cette composition.
- 320x200 visible, PF2 alloué 352x224, stride minimal 40 et 44, 71424 octets de données planaires Chip minimum. Dimensions choisies pour la mire seule ; la future API ne sera pas limitée à ce format ou à une profondeur arbitraire. Strides OS indépendants et écriture bornée. Modes étendus, profondeur asymétrique et scrolling matériel hors qualification P1g.
- Mémoire : Exec.AvailMem (D1 MEMF_CHIP=2 / MEMF_FAST=4, LVO -216) avant et après chaque cycle, avec les mêmes bibliothèques ouvertes. Voir [Autodoc AvailMem](https://developer.amigaos3.net/autodocs/exec.library/AvailMem.html) et [LVO](https://d0.se/autodocs/exec.library). Ce sont des instantanés, variations OS possibles ; aucun seuil artificiel ni preuve de non-fuite sur un seul delta. CLEAN seul ne prouve pas l'absence d'alerte différée.
- Sources OS réutilisées : [contrats et références P0](M21_P0_DUAL_PLAYFIELD_2026-12-15.md), [analyse R2 palette V40](M21_P1F_ORTHOGONAL_SCROLL_2026-12-16.md), NDK V39 offsets et tags déjà vérifiés. Conditions de publication et de retrait héritées, aucun nouveau registre matériel.
- Ce test écrit dans la page affichée ; ni anti-tearing, ni 50 FPS, ni performance représentative HWARF ne sont établis. Le scroll réellement matériel et le DB sont des lots ultérieurs.

## 2. Gate A locale

VASM projet MC68020 -Fhunkexe -no-opt -nosym, deux assemblages identiques :
`M21G44` **9060 octets**, SHA256 `5d130b76458c97df213f076601f8762eec6aea0f9c54e364e15fc8411d26b534`.

[Test HUNK relogé](../tools/test_m21_p1g_hunk.py) : Unicorn 2.1.4 MC68020, OS simulé, 2×128 frames et 2 mires statiques, indices 0..15 réellement lus dans les huit plans, composition logicielle, marges/strides, ABI/stack et chaîne de retrait. Six refus propres (mode absent, flag priorité absent, MakeScreen, CM32, SET partiel, readback incohérent) ; refus CloseScreen : conserve écran et bitmap, aucun Free ni CloseLibrary/retour. Échantillons mémoire simulés, pas de mesure WinUAE.

Suites historiques P1a/b/c/e/f PASS (7 statiques + 6/6/11/6/2 familles natives) ; HUNK SCAN/VIEW/E22/E33/E44/F44 reconstruits inchangés ; P1d/e/f tests HUNK PASS. Politique CPU et livraison self-tests PASS. Le workflow M21 est synchronisé avec alpha.35 ; seul **M21G44** est publié comme artefact, les anciens HUNK sont reconstruits uniquement pour non-régression.

## 3. Protocole historique de l’essai auteur

Récupérer l'artefact `m21-p1g-4plus4-qualification` de la [CI M21](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m21-p1a-native-gate-a.yml). A1200, AGA, 68020 cycle-exact noJIT, PAL si profil habituel, snapshot jetable. Ne pas installer de Lib et ne pas changer les réglages AMOS.

```amigados
DH1:M21/M21G44 >RAM:M21G44.TXT
Type RAM:M21G44.TXT
```

Attendus deux fois : `CM COUNT=$00000100`, `PALETTE READBACK=$00000001`, deux mires distinctes avec zones transparentes PF2, `M21G FRAMES=$00000080`, DETACH/CLOSE RESULT=1 et CLEAN. Quatre lignes MEM (avant/après cycles 1 et 2). Retour Shell sans alerte Guru ni corruption. Fournir le TXT et un seul retour visuel, pas de rejeu P1e/P1f. Si UNSAFE RETIRE ne pas interrompre le HUNK : restaurer le snapshot. Si alerte même après CLEAN, la qualification échoue.

Prochaine étape conditionnée au réel 4+4 et à la fermeture : P2 routes de dessin pour PF1/PF2 sur alpha.35 ; AP20 réservé final et single-PF 1..8 intacts. Pas de remplacement de Lib avant autorisation. Gates AMOS B/C et matériel D non exécutées.


## 4. Résultat auteur — 22/12/2026

**P1g : qualification native ciblée WinUAE PASS, visuel OK déclaré par l’auteur** (« retour visuel ok »). Le [relevé écran original](evidence/M21G44_WINUAE_2026-12-22.webp) (105128 octets, SHA256 `b1afe0af39f0bc0f66e31eaa5dccb6eeb6aed4420b226f4946e217d0f8f2c3fa`) est préservé sans retouche. Il montre la fenêtre de sortie après les deux cycles ; la scène elle-même n’est pas photographiée. La capture seule ne contenait pas le journal complet ; voir le complément TXT ci-dessous. Pas de mesure FPS ni de nouvelle identification des paramètres exacts WinUAE. Le profil demandé était A1200 68020 cycle-exact noJIT.

| Vérification visible | Cycle 1 | Cycle 2 |
| --- | --- | --- |
| Préparation / CM256 / VCSET | Hors capture | RESULT 1, REASON 0, CM 256, anciennes bases brutes 8/0, VCSET 1 |
| Attach | RESULT 1 / REASON 0 | RESULT 1 / REASON 0 |
| Palette readback | 1 | 1 |
| Frames | 128 | 128 |
| Detach | RESULT 1 / REASON 0 | RESULT 1 / REASON 0 |
| Close | RESULT 1 / REASON 0 | RESULT 1 / REASON 0 |
| CLEAN | Oui | Oui |

| Relevé mémoire | Chip (octets) | Fast (octets) |
| --- | ---: | ---: |
| Cycle 1 après Close | 1924616 | 140713064 |
| Cycle 2 avant Prepare | 1924616 | 140713064 |
| Cycle 2 après Close | 1924616 | 140713064 |
| Delta du cycle 2 | 0 | 0 |

La mémoire avant cycle 1 n’est pas visible : ne pas inventer son delta. Les trois relevés sont égaux ($001D5E08 / $08631C68). Pas d’alerte sur la capture de retour ; la confirmation visuelle et les deux CLEAN permettent de clôturer P1g pour ce test, sans généraliser à l’endurance, aux modes étendus, au matériel D, au DB, au scrolling matériel ni aux Gates AMOS B/C.

CI exacte sur `10e3ec35deb00a0e9b50648647a3b9f870fc2ab4` : [M21 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51165076043), [documentation PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51165076022), [CPU/livraison PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51165076061). [HUNK qualifié](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51165076043/artifacts/17593090816). Libs et banc Mixed Depth inchangés.

**NEXT : proposition P2a** : auditer un routage de dessin PF explicite indépendant du chemin single-PF, en particulier Clear/Fill, Line et Quad ; ne pas supposer que le double buffering, la sélection des palettes ou la liaison AMOS sont déjà validés. Présenter le périmètre et les signatures à l’auteur avant écriture native ; activation séparée.


### Complément : journal TXT complet fourni par l’auteur

[Journal original](evidence/M21G44_WINUAE_2026-12-22.TXT), 2579 octets, SHA256 `dccd5b115b31f7517dd667f7eda6359f12b1f211bc722f09f1ccce949017e082`. Copié à l’identique depuis le fichier auteur nommé `1`. Les valeurs Fast diffèrent de celles de la capture : conserver les deux relevés distincts et ne pas les fusionner.

- Inventaire : 24 modes DPF sur 68 visités, STATUS 0, MAXDEPTH 8 ; mode retenu $00000440.
- 2/2 PREPARE, ATTACH, DETACH et CLOSE RESULT 1 / REASON 0 ; deux fois ColorMap 256, bases brutes 8/0, VCSET 1, CHIPREV $1F, palette readback 1, 128 frames et CLEAN. Aucun message d’erreur dans le journal.
- Mesures mémoire complètes :

| Cycle | Chip avant | Chip après | Delta Chip | Fast avant | Fast après | Delta Fast |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1924616 | 1924616 | 0 | 140719280 | 140719280 | 0 |
| 2 | 1924616 | 1924616 | 0 | 140719280 | 140718240 | -1040 |

Conclusion : P1g fonctionnel et visuel PASS maintenu ; Chip stable sur les deux cycles du journal. Fast stable au cycle 1, variation de -1040 octets au cycle 2. AvailMem est une mesure système instantanée, avec DOS et journalisation actifs ; aucune attribution à une fuite M21, aucune absence de fuite démontrée. Surveiller la tendance lors de la prochaine qualification, sans transformer cette variation isolée en échec fonctionnel. Pas de nouvelle campagne manuelle P1g demandée. B/C AMOS, D, FPS et endurance restent non qualifiés.
