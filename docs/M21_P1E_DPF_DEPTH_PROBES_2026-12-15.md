# M21-P1e — sondes Dual Playfield 2+2, 3+3, 4+4 sur WinUAE (source isolée)

**17/12/2026 — Historique, ne pas relancer les anciens HUNK.** M21E44 a déjà été testé. E22 et E33 sont conservés comme témoins SHA uniquement. Le [correctif 4+4](M21_P1F_ORTHOGONAL_SCROLL_2026-12-16.md) remplace les consignes d'essai ci-dessous.

**Reçu final P1e (15/12/2026)** — [CI M21 PASS, run 49626065416](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49626065416) · [**artefact M21E22 / M21E33 / M21E44 (version définitive)**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49626065416/artifacts/16920991613). VASM MC68020 HUNK deux constructions identiques, tests natifs P1e **4/4 PASS** sous Unicorn avec OS simulé, modèles HUNK PASS, P1a/b/c non régressés ; AmigaOS réel P1e NON TESTÉ. Le dernier ajustement affiche dans chaque journal `VISUAL 320x200 N+N` au lieu du message historique 1+1. **Les artefacts précédents sont obsolètes pour la qualification P1e.**

**15/12/2026 — trois exécutables AmigaOS CLI MC68020 construits en CI, tests WinUAE P1e non exécutés.** Accord auteur « ok go » après réception des trois captures P1d montrant la première scène 1+1 et une fermeture propre. Branche `main` uniquement. Aucun remplacement de `AMOSPro_AGA.Lib`, de `LAST_GOOD`, du banc ASC, aucune nouvelle unité AP20 ni commande AMOS.

## 1. Point de départ : résultats réels P1d fournis par l'auteur

Les captures envoyées dans cette conversation montrent **M21SCAN sur WinUAE**, une scène visible de bandes magenta/cyan et le Shell après `M21VIEW`. Elles ne sont pas archivées comme fichiers de preuves GitHub ; le présent relevé les décrit sans inventer des mesures absentes.

- Sortie visible de M21SCAN : `SCAN COUNT=$00000018 VISITED=$00000044 STATUS=$00000000`, soit **24 entrées DPF retenues sur 68 ModeID inspectés**, inventaire terminé. `MODE=$00000400 FLAGS=$001CEAE2 MAXDEPTH=$00000008` visible ; plusieurs ModeID AGA étendus tels que `$00021400` et `$00029400` sont également listés. La valeur de profondeur **8 annoncée par la Display Database ne prouve pas** un rendu 4+4.
- Sortie M21VIEW : `PREPARE RESULT=1 REASON=0`, `ATTACH RESULT=1 REASON=0`, `VISUAL 320x200x1+1`, `DETACH RESULT=1 REASON=0`, `CLOSE RESULT=1 REASON=0`, puis `CLEAN`. Les deux motifs colorés visibles et le retour AmigaShell concordent avec ce résultat.
- Commentaire utilisateur : **« chip ok »** ; aucune mesure exacte avant/après de mémoire Chip/Fast ni aucun test de longue endurance fournis. Le mouvement de souris et plusieurs ouvertures/fermetures consécutives ne sont pas attestés par une seule capture.

**Qualification à ce stade : sonde P1d native 1+1 visuellement exécutée dans WinUAE avec nettoyage positif.** Pas de qualification AMOS Runtime B ou Compiler C et pas de validation physique D.

## 2. Livrables P1e réels

[CI M21/P1e PASS — run 49626065416](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49626065416) · [**artefact M21E22 + M21E33 + M21E44**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49626065416/artifacts/16920991613) (conservation GitHub Actions : 14 jours).

| Exécutable | ModeID accepté | Profondeurs PF1 + PF2 | PF2 palette base | Taille | SHA256 |
| --- | --- | --- | --- | --- | --- |
| `M21E22` | `$00000400` réel | 2+2 | 8 | **7508 octets** | `dd371698b7298108aeb1864fde7bd647b1cd79713b91aec11a8b7eb7bf0edcbd` |
| `M21E33` | `$00000400` réel | 3+3 | 8 | **7508 octets** | `ae1c0822380b1ad8bab09a95c318cf6547f62022d5e7205ace06a889733c876d` |
| `M21E44` | `$00000400` réel | 4+4 | 16 | **7504 octets** | `5eb690427be4e17fcf6409ef16e30ac26ccfe362d511e248f2600b99f1deb84c` |

- [Source de sélection des trois variantes](../src/native/m21/M21_P1E_VIDEOTEST_MC68020.s) : trois constantes de profondeur, palette et besoin de taille de ColorMap ; inclut le [CLI P1d existant](../src/native/m21/M21_P1D_OS_CLI_MC68020.s).
- [Helper P1e MC68020](../src/native/m21/M21_P1E_PLANES_PALETTE_MC68020.s) : vérifie tous les plans des deux BitMaps avant toute écriture ; sélectionne et remplit les plans sur **200 lignes visibles** en utilisant **leurs strides effectifs distincts** ; interroge/configure/restaure les bases palettes via `graphics.library/VideoControl` et construit deux tables `LoadRGB32` indexées.
- [Tests modèles + HUNK](../tools/test_m21_p1e_hunk.py) : 4 familles PASS, couverture de tous les indices 0..3, 0..7, 0..15 de chaque PF, bornes du stride, tag de palette et refusal, HUNK validés. Chaque exécutable est assemblé deux fois identiquement par VASM épinglé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, `-Fhunkexe -m68020 -no-opt -nosym`.
- **Non-régression bit à bit** : M21SCAN reste 1928 octets/SHA256 `e7e2a2e78a349119ced49fdca4f8a3de6216c54ba705c61609db78aee271398d` ; M21VIEW reste 5416 octets/SHA256 `cd9053d7d330cda26c9a2fbca84e4c91a8e76264f50064adde3dae09248be48e`. La CI compare les binaires exacts, pas seulement la logique source.

**Preuve : construction HUNK native MC68020 et modèles PASS ; nouvelles instructions P1e effectivement exécutées sous Unicorn MC68020 avec AmigaOS simulé (4/4 familles CPU PASS).** Matrice : bitplanes et strides séparés, écriture bornée avec octet sentinelle, refus Chip avant toute écriture, transactions GET/SET/RESTORE de VideoControl et LoadRGB32, ColorMap trop petite refusée. Les véritables routines AmigaOS, Copper et DMA restent **NON TESTÉS** dans ces sondes P1e. Ce n'est pas une Gate B/C/D AMOS.

## 3. Contrat vidéo et fermeture

- Écran PF1 `320×200`, profondeur `N` ; PF2 alloué `352×224`, profondeur `N` ; `N=2,3,4`. Pas d'hypothèse de stride constant : chaque bitmap est interrogé par `GetBitMapAttr` et sa `BytesPerRow` effective. Pour chaque plan, `Exec.TypeOfMem` confirme la Chip RAM au premier et dernier octet visibles avant écriture. Le programme refuse un bitmap non standard, non displayable ou de profondeur incorrecte.
- Motifs distincts : PF1 `$55/$33/$0F/$FF`, PF2 `$F0/$CC/$AA/$FF` ; le quatrième plan commute d'une ligne à l'autre. Le banc couvre théoriquement tous les indices locaux des deux playfields et des zones transparentes PF2, **mais la visibilité des couleurs se juge sur la capture WinUAE**.
- `VideoControl` interroge `VTAG_PF1_BASE_GET`, `VTAG_PF2_BASE_GET`, `VTAG_FULLPALETTE_GET` ; sauve leurs valeurs, vérifie `ColorMap.Count`, puis applique `VTAG_PF1_BASE_SET=0`, `VTAG_PF2_BASE_SET=8` ou `16`, `VTAG_FULLPALETTE_SET`. **Le chargement `LoadRGB32` intervient après P1c ATTACH et `MakeScreen/RethinkDisplay`**, pas entre modification de palette et reconstruction. À la fin, les bases et l'état FULLPALETTE initiaux sont rétablis **avant P1c DETACH** (et sa reconstruction).
- Pour éviter un accès palette hors bornes, refus propre avant publication si `ColorMap.Count < 12` en 2+2, `<16` en 3+3, `<32` en 4+4. La `ColorMap` et le `Screen` restent **possédés par Intuition**. L'échec d'un `VideoControl` interrompt l'essai, jamais une écriture dans une table plus petite.
- Toute erreur de `MakeScreen`/`RethinkDisplay`, de restauration du tag palette ou de `CloseScreen` qui laisse des références douteuses provoque la conservation du processus HUNK et de ses données ; **ne pas tuer le programme**. Sur snapshot WinUAE, remettre l'émulateur à l'état sauvegardé.

Remarque : le modeID historique `$00000400` annonce `MaxDepth=8` et le flag AGA dans la ROM examinée, mais **aucune des captures P1d ne démontre 2+2, 3+3 ou 4+4**. Pour ces essais, les mécanismes de séparation palette et les restrictions propres au chipset AGA restent à qualifier. On n'active pas les ModeID AGA étendus, le scrolling, le double buffering ou les sprites dans ce lot.

## 4. Procédure de test WinUAE

Conserver la même **configuration AGA/68020 sans JIT** que pour le 1+1 réussi, ou noter toute différence. Utiliser une configuration WinUAE **jetable / snapshot sauvegardé**, aucune Lib installée à remplacer.

Extraire les trois fichiers depuis l'artefact P1e dans un dossier WinUAE accessible depuis Shell (exemple `DH1:M21/`) et leur donner au besoin la protection exécutable via `Protect ... +e`. **Tester un seul exécutable à la fois**, uniquement après retour `CLEAN` de la version précédente.

```amigados
DH1:M21/M21E22 >RAM:M21_E22.TXT
Type RAM:M21_E22.TXT

DH1:M21/M21E33 >RAM:M21_E33.TXT
Type RAM:M21_E33.TXT

DH1:M21/M21E44 >RAM:M21_E44.TXT
Type RAM:M21_E44.TXT
```

**Ordre obligatoire : 2+2 → 3+3 → 4+4.** Si l'une des versions ne revient pas proprement au Shell, **ne pas tenter la suivante**. Pour le 4+4, ne passer à cet essai qu'après les deux précédents concluants.

Pour chaque essai, relever :
1. La ligne `M21E22` / `M21E33` / `M21E44`, la ligne `CM COUNT=$... OLD PF1=$... OLD PF2=$... VCSET=$...`, et les retours des phases `PREPARE`, `ATTACH`, `DETACH`, `CLOSE`, `CLEAN`.
2. Une capture montrant **les couleurs et motifs du PF1 à travers les pixels transparents du PF2**. Noter scintillements, lignes corrompues, stabilité du pointeur et bords.
3. Le retour Shell/Workbench, puis `Avail` avant/après si disponible ; noter le nombre de relances et le delta Chip/Fast réel (aucun delta chiffré n'est encore fourni).

Un refus avant ATTACH accompagné de `PALETTE REFUSED` et `CLEAN` est une **protection réussie**, **pas** une preuve de fonctionnement de la profondeur demandée. Un `ATTACH RESULT=1` sans deux motifs distincts visibles n'est pas une réussite visuelle.

### En cas de blocage

- `NO LEGACY ... MODE` : aucun écran ouvert ; scanner le ModeID sur la configuration effective.
- `PALETTE REFUSED` : la ColorMap effective ou VideoControl ne permet pas la palette prévue ; lire `CM COUNT`, ne pas contourner en écrivant au-delà de Count.
- `DRAW REFUSED` : une surface ou un plan n'a pas passé la vérification des attributs/Chip ; aucun attachement effectué.
- `ATTACH RESULT=0 REASON=2` : propriété de mode/profondeur non qualifiée par P1c ; le système refuse la demande sans suppression du garde.
- `UNSAFE RETIRE` : **ne pas CTRL-C / Break / Kill** ; conserver le processus, réinitialiser WinUAE à partir du snapshot. Fournir le dernier log plutôt que tenter une libération forcée.

## 5. Références officielles utilisées

- [AmigaOS — Classic Intuition Screens, conversion DPF coopérative et limite du ModeID 32 bits](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens).
- [NDK graphics/view.i V39.32, ColorMap.Count et bases PF](https://d0.se/include/graphics/view.i).
- [NDK graphics/videocontrol.i V37.9, constantes VTAG PF1/PF2 et FULLPALETTE](https://d0.se/include/graphics/videocontrol.i).
- [Autodoc graphics.library/VideoControl](https://d0.se/autodocs/graphics.library/VideoControl) : tag GET/SET, V39, retour 0, nécessité de reconstruire le ViewPort avant de changer les couleurs après modification des bases.
- [Autodoc graphics.library/LoadRGB32](https://d0.se/autodocs/graphics.library/LoadRGB32), [GetBitMapAttr](https://d0.se/autodocs/graphics.library/GetBitMapAttr).

**Frontière P1e : source, construction HUNK, tests CPU natifs MC68020/OS simulé et CI Gate A ciblés PASS ; tests WinUAE des profondeurs 2+2/3+3/4+4 NON EXÉCUTÉS, PAS de Gate B/C/D AMOS.** Attendre les journaux et captures de l'auteur avant toute intégration AP20 ou changement de Lib.
