# M21-P1a — découverte des ModeID Dual Playfield (source native isolée)

**Actualisation native P1a/P1b — 15/12/2026 :** les vérifications VASM/CPU MC68020 initialement notées « non exécutées » dans l'étape source-only ci-dessous ont **depuis été exécutées et qualifiées en Gate A ciblée**. P1a VASM reproductible 360 octets + 6/6 tests CPU OS simulé PASS ; P1b VASM reproductible 932 octets + 6/6 tests CPU OS simulé PASS. [Reçu courant P1a/P1b](M21_P1B_NATIVE_SOURCE_GATE_A_2026-12-15.md) · [CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49609516202). **Aucun affichage DPF, ni AmigaOS réel, ni nouvelle Lib**. La suite historique ci-dessous conserve le statut exact de P1a avant ces essais.

**15 décembre 2026 — P1a SOURCE-ONLY, vérification statique/modèle hôte.** Accord auteur « ok continu » après M21-P0. Dépôt `anthea176/AMOSPro-AGA-Extension`, branche `main` uniquement. Base protégée `0.15.0-alpha.28` : 203680 octets, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`. **Aucun branchement AP20, aucune nouvelle commande AMOS, aucun remplacement de Lib/ASC/ABK/LAST_GOOD.**

## Objectif borné

Avant la moindre conversion d'écran Intuition, découvrir les modes réellement annoncés par la Display Database. La source [M21_P1A_DPF_MODE_SCAN_MC68020.s](../src/native/m21/M21_P1A_DPF_MODE_SCAN_MC68020.s) ne fait **que lire** : `NextDisplayInfo()`, `GetDisplayInfoData(DTAG_DISP)`, `GetDisplayInfoData(DTAG_DIMS)`. Aucun `OpenScreen`, `MakeScreen`, `RethinkDisplay`, accès Copper/DMA, ni écriture de champ `ViewPort`.

Le code traite chaque ModeID **complet sur 32 bits**, sans interpréter les bits 16 supérieurs comme un masque de capacités. Il lit `DisplayInfo.PropertyFlags` (`DIPF_IS_DUALPF=2`, `DIPF_IS_AA=$00010000`), `DisplayInfo.NotAvailable`, et `DimensionInfo.MaxDepth` depuis la structure effectivement retournée. Les propriétés HAM/EHB/FOREIGN sont exclues de ce premier inventaire de modes DPF indexés. Les modes historiques et les modes AGA peuvent donc tous deux apparaître, sans être considérés comme supportant automatiquement 4+4 plans.

### Contrat d'appel privé, non AMOS

| Élément | Convention |
| --- | --- |
| Cible | MC68020/68EC020 minimum ; VASM et conventions natives du projet, **aucun assemblage démontré** |
| Entrées | `A6` graphics.library V39+ détenue par l'appelant, `A0` table allouée et accessible sur `capacity*12` octets, `D0` capacité 1..64 |
| Sorties | `D0` nombre d'enregistrements, `D1` ModeID visités, `D2` statut (0 fini, 1 plein, 2 budget atteint, -1 arguments invalides, -2 library invalide) |
| Registres | Préserve `D3-D7/A0-A6`; ne consomme aucun paramètre AMOS `A3` |
| Enregistrement | `ULONG ModeID`, `ULONG PropertyFlags`, `UWORD MaxDepth`, `UWORD réservé=0` (12 octets) |
| Limites | 64 résultats au maximum, 1024 identifiants examinés au maximum, refuser répétition du même ModeID et tailles/headers incohérents |
| Mémoire | L'appelant reste propriétaire de la table et garantit sa plage valide. Le précontrôle du pointeur vérifie seulement nullité, adresse basse et alignement : **ce n'est pas une validation complète de la mémoire allouée**. |

### Références primaires lues

- [Autodoc `graphics.library/NextDisplayInfo`](https://d0.se/autodocs/graphics.library/NextDisplayInfo) : argument et retour ModeID dans D0, -1 borne d'itération.
- [Autodoc `graphics.library/GetDisplayInfoData`](https://d0.se/autodocs/graphics.library/GetDisplayInfoData) : registres A0/A1/D0/D1/D2, nombre d'octets retournés, possibilité du handle NULL + ModeID.
- [NDK `graphics/displayinfo.h` 39.13](https://d0.se/include/graphics/displayinfo.h) : `DisplayInfo.NotAvailable` à +16, `PropertyFlags` à +18, `DimensionInfo.MaxDepth` à +16, propriétés DPF/AA/HAM/EHB.
- [Display Database](https://wiki.amigaos.net/wiki/Display_Database) : ModeID opaque sur 32 bits ; le vieux champ `ViewPort.Modes` n'est pas un substitut général.
- [Intuition — exemple DPF](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens) : conversion écran standard, second RasInfo, MakeScreen/RethinkDisplay, **garde explicite du mot haut nul** dans l'exemple historique.
- [Documentation technique chipset AGA](https://www.ikod.se/references/amiga-aga-guide/new-features-for-aa/) : possibilité matérielle 4+4, **non assimilable à une garantie AmigaOS/Intuition ou WinUAE**.

## Tests réellement exécutés

`python -B tools/test_m21_p1a_source.py` : **7 tests PASS dans un environnement Python hôte**, sur la source exacte avant livraison. Contrôles de provenance/offsets/LVO, absence d'appels OS de mutation, bornes de table/budget, filtrage DPF/AA, refus HAM/EHB/foreign, cas d'en-tête invalide et répétition d'ID. Le modèle est **indépendant du CPU** : il n'exécute pas le 68k et n'est pas une preuve d'assemblage ni une Gate A complète.

Le test de politique CPU/chemins est laissé à la CI GitHub sur le commit réel ; consigner son statut distinctement. Pas de nouvelle Lib de test, pas de banc AMOS actif ni de résultat graphique revendiqué.

## Suite nécessaire : P1b discriminant

1. Vérifier par VASM le module exact (CPU, ABI, pile, branches, octets) **sans** installer de Lib et sans nouveau token.
2. Préparer, après audit des appels et de l'ownership, un banc natif isolé qui relève les ModeID DPF réellement disponibles sur WinUAE/AmigaOS, avec journal des valeurs complètes. Un résultat vide est une donnée valide, non une invitation à inventer un ModeID.
3. Seulement si les modes conviennent, qualifier `OpenScreenTagList` standard, les deux bitmaps/RasInfo, bases palettes, `MakeScreen/RethinkDisplay` et leur rollback symétrique. Distinguer mode à mot haut nul, ModeID étendu, profondeur effective et 4+4 observé.
4. Retour propre AMOS/OS, répétitions et échecs injectés ; Gates B Runtime/C Compiler et D matériel **ultérieures et distinctes**. Interdiction de détourner directement le Copper ou de retirer la garde single-PF actuelle.

**Verdict : P1a = première routine native isolée et vérifiée au niveau source/modèle, pas P1 terminé.** La faisabilité effective DPF AGA et la compatibilité des modes 256 couleurs restent non déduites de ce résultat.
