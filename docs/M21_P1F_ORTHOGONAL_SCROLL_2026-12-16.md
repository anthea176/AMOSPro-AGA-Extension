# M21-P1f — animation orthogonale PF1 X / PF2 Y (16/12/2026)

Accord utilisateur explicite « va y » après cadrage P1f. Cible :
`main`, source CLI/HUNK AmigaOS V39+ MC68020 isolée, **sans nouvelle API
AMOS/AP20**, sans modification de Lib, LAST_GOOD ou ASC/ABK.

## 17/12/2026 — R2, palette et priorité 4+4

L'auteur a déjà exécuté M21E44. Aucun rejeu des anciens exécutables.
Seul le nouveau **M21F44 R2 CM256** est à qualifier sous WinUAE.
La première alerte reste un échec. La provenance exacte de l'adresse
signalée par Exec reste inconnue.

- Le précédent HUNK demandait FULLPALETTE avec 32 entrées constatées.
  Dans [graphics V40](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/newcolorstuff.asm#L1584-L1595),
  ce choix active 256 couleurs. [BuildAAColours](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/c/buildvp.c#L1391-L1457)
  dimensionne la liste selon Count mais parcourt les huit banques.
  Le masque complet peut donc dépasser les tables et la capacité prévue.
  Ce mécanisme est compatible avec l'alerte. La ROM effectivement utilisée
  n'a pas été tracée.
- Les deux sondes 4+4 demandent [SA_ColorMapEntries](https://d0.se/autodocs/intuition.library/OpenScreen)
  à 256 et contrôlent Count avant VideoControl. SA_Quiet et SA_FullPalette
  ont chacun leur propre tag Intuition. Les 32 couleurs utilisées restent
  réparties en deux groupes de 16.
- [VideoControl V40](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/d/videocontrol.c#L315-L340)
  expose les bases dans l'ordre inverse sur un écran neuf. Pour GET 8/0
  comme sur la capture, la sonde envoie 16/0. Pour GET 0/8, elle envoie
  0/16. Elle refuse les autres paires. Sauvegarde des valeurs brutes et
  de [ti_Data pour FULLPALETTE](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/d/videocontrol.c#L413-L425).
  Un SET partiel en erreur déclenche la restauration avant fermeture.
- P1f exige le [mode LORESDPF2_KEY](https://d0.se/include/graphics/modeid.i)
  $0440 inventorié avec DIPF_IS_PF2PRI. La capture donne $001CEAE6 et
  profondeur 8. Le détachement restitue les deux bits modifiés sans écraser
  les autres indicateurs vivants du ViewPort. E44 statique garde $0400.

### Contrôles locaux sur la base main 6efacd75

VASM 8b85ef6e avec -Fhunkexe -m68020 -no-opt -nosym, deux assemblages identiques.

| HUNK | Octets | SHA256 |
| --- | ---: | --- |
| M21F44 R2 | 8328 | d2dfb64f3496c73cd3c1ee069ef718d6594c89f140e8987b2a3926f6c66a5848 |
| M21E44 R2 | 7724 | 155689d28891154550722752692365d71b75aa804dd0128a2e78f84d2b619995 |

Le test charge le HUNK animé avec ses relocations dans Unicorn 2.1.4
MC68020. Vérifications réussies sur les 192 images, composition modélisée,
marges des huit plans, deux WaitTOF de retrait, CloseScreen avant FreeBitMap,
retour CLI et cinq refus (mode, priorité, MakeScreen, Count 32, SET partiel).
M21SCAN, M21VIEW, E22 et E33 restent identiques par SHA. E22/E33
conservent l'ancien risque de palette et servent uniquement de témoins.
Aucune exécution réelle de R2 sur AmigaOS, WinUAE ou matériel à ce stade.

## 16/12/2026 — première observation WinUAE : FAIL mémoire (non qualifié)

L'auteur a fourni deux captures de M21F44 (hors Git, non archivées
comme journaux texte). Capture visuelle : colonnes colorées verticales
du PF1 visibles ; bandes horizontales attendues du PF2 **non
démontrées** par cette image. Capture Shell : SCAN COUNT=$00000018,
VISITED=$00000044, MODE=$00000400 disponible, CM COUNT=$00000020,
OLD PF1=$00000008, OLD PF2=$00000000, VCSET=$00000001,
AGA CHIPREV=$0000001F, PREPARE/ATTACH/DETACH/CLOSE RESULT=1,
M21F FRAMES=$000000C0, puis CLEAN.

**Après/au voisinage du retour Shell, alerte système Recoverable
`0100 000F` : FAIL WinUAE P1f.** NDK
[exec/alerts.i — AN_BadFreeAddr](https://d0.se/include/exec/alerts.i)
définit ce code comme un en-tête mémoire introuvable, typiquement
adresse invalide donnée à FreeMem(). L'appel fautif exact n'est
**pas identifié** : P1b CloseScreen, FreeBitMap, nettoyage DOS/HUNK
et dommage mémoire antérieur restent des hypothèses.
Un `CLEAN` imprimé ne garantit pas la sûreté des libérations ni le
silence des alertes différées. Ne pas reclasser cette sonde PASS.

Le test statique proposé le 16/12 avait déjà été effectué par l'auteur.
Les anciens exécutables sont retirés des essais. Conserver les preuves
ci-dessus sans en déduire une validation de R2.

## Affichage

- `M21F44` : PF1 320x200, 4 plans ; PF2 352x224 alloués, 4 plans.
  Zone visible commune : 320x200. Strides OS lus séparément.
- PF1 : huit barres colorées de 8 pixels, décalage d'un pixel
  vers la gauche à chaque image ; 64 pixels par cycle.
- PF2 : quatre bandes de 16 lignes (pens locaux 0,5,10,15),
  décalage vertical d'une ligne vers le haut à chaque image.
  Le pen 0 de PF2 est **transparent** ; fond PF1 visible.
- 192 images, `WaitTOF` après écriture des deux playfields.
  Le rendu est **en mémoire Chip affichée** : tearing possible.
  Aucun double buffering ni synchronisation Safe/Disp qualifiés.
- L'allocation des plans est au minimum 32000 + 39424 =
  **71424 octets Chip**, hors structures, padding, ressources OS.
  Le banc utilise le contrat P1e des palettes : bases 0/16,
  ColorMap.Count >=256 et précontrôles Chip sur chaque bitplane.
- Réemploi de M21-P1b Prepare/Close, P1c Attach/Detach,
  `VideoControl` GET/SET/RESTORE et `LoadRGB32`. Les échecs
  de reconstruction qui rendent l'ownership incertain entraînent
  `UNSAFE RETIRE` avec conservation des ressources.

[Wrapper](../src/native/m21/M21_P1F_SCROLLTEST_MC68020.s) ·
[noyau 68k](../src/native/m21/M21_P1F_SCROLL_MC68020.s) ·
[test instructions MC68020](../tools/test_m21_p1f_native_cpu.py) ·
[test HUNK](../tools/test_m21_p1f_hunk.py) ·
[workflow Gate A](../.github/workflows/m21-p1a-native-gate-a.yml).

## Qualification et essai réel

Gate A : deux assemblages VASM épinglé MC68020, CPU Unicorn
sur instructions assemblées avec OS simulé, oracles pixels,
stride différent, gardes de marges, registres et état de refus.
P1d et P1e 2+2/3+3 restent byte-exacts, et alpha.28 protégée.
Ne jamais confondre CPU/OS simulé avec le chipset réel.

Sur un snapshot WinUAE jetable, utiliser uniquement le nouveau M21F44.
Vérifier la bannière R2 CM256 MODE=$00000440 et CM COUNT=$00000100.

```amigados
DH1:M21/M21F44 >RAM:M21_F44.TXT
Type RAM:M21_F44.TXT
```

Attendus : colonnes PF1 allant à gauche ; bandes PF2
montant, avec trous transparents ; `M21F FRAMES=$000000C0`,
puis DETACH/CLOSE/CLEAN et retour Shell. Captures/Chip-Fast
avant-après et phénomènes de tearing à rapporter. Un journal
seul ne démontre ni les pixels visibles ni la qualité vidéo.
Si `UNSAFE RETIRE`, ne pas interrompre : restaurer le snapshot.

**Historique du 16/12/2026 — ancien HUNK à ne pas relancer.** [CI MC68020, HUNK reproductible, oracles pixels et régressions P1d/P1e](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49874796569) : run `49874796569`, commit source `f373a97d66b2829b93be9a1aac78a1fa1214d9da`. [Artefact HUNK M21F44](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49874796569/artifacts/17035381874), conservation CI 14 jours. [Politique CPU/livraison PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49874796387). Gates B/C AMOS et D matérielle NON TESTÉES, absence de tearing et double buffering NON VALIDÉS.
