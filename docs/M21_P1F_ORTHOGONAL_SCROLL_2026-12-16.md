# M21-P1f — animation orthogonale PF1 X / PF2 Y (16/12/2026)

Accord utilisateur explicite « va y » après cadrage P1f. Cible :
`main`, source CLI/HUNK AmigaOS V39+ MC68020 isolée, **sans nouvelle API
AMOS/AP20**, sans modification de Lib, LAST_GOOD ou ASC/ABK.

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

**Prochain test discriminant unique :** après reset/rechargement d'un
snapshot WinUAE jetable, exécuter `M21E44` **statique 4+4 P1e**
sans animation sur la même configuration, capturer rendu, log,
retour Shell, éventuelle alerte. Si `M21E44` provoque aussi
`0100000F`, auditer l'attachement, palette et durée de vie
PF2/Screen dans P1b/P1c/P1e. Si `M21E44` se ferme sans alerte,
isoler les écritures directes des plans P1f et les usages du
stride/allocations réelles. **Ne pas relancer M21F44 en l'état.**
Aucun nouveau HUNK, correctif natif, ABI, Lib ou AP20 par ce constat.
Gate A ciblée reste PASS sur octets source ; Gates B/C AMOS et D
physique NON TESTÉES, absence de tearing/double buffering NON VALIDÉES.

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
  ColorMap.Count >=32 et précontrôles Chip sur chaque bitplane.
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
P1d/P1e restent reconstruits byte-exacts, et alpha.28 protégée.
Ne jamais confondre CPU/OS simulé avec le chipset réel.

Pour WinUAE, **attendre la preuve visuelle du P1e 4+4 corrigé**
avec PREPARE/ATTACH/DETACH/CLOSE/CLEAN sur le même AGA.
Puis snapshot jetable, CLI :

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

**16/12/2026 — Gate A ciblée PASS.** [CI MC68020, HUNK reproductible, oracles pixels et régressions P1d/P1e](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49874796569) : run `49874796569`, commit source `f373a97d66b2829b93be9a1aac78a1fa1214d9da`. [Artefact HUNK M21F44](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49874796569/artifacts/17035381874), conservation CI 14 jours. [Politique CPU/livraison PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49874796387). L'essai visuel AmigaOS WinUAE du P1e 4+4 corrigé reste préalable à la tentative P1f. Gates B/C AMOS et D matérielle NON TESTÉES, absence de tearing et double buffering NON VALIDÉS.
