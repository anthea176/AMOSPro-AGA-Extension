# G5-P5ad — export privé relocatable du callback B7/P5I! (RAM)

**9 décembre 2026 — MC68020/68EC020 minimum. NON INSTALLABLE.**

- [Émetteur B7 append-only](../tools/m19_g5_p5ad_b7_callback_export_128_emit.py)
- [Builder AP20 RAM](../tools/build_m19_g5_p5ad_b7_callback_export_in_memory.py)
- [Banc CPU MC68020 et liaison AP20](../tools/test_m19_g5_p5ad_b7_callback_export_cpu_ap20.py)
- [Workflow CI](../.github/workflows/m19-g5-p5ad-b7-callback-export.yml)
- **[Run 48357964054 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48357964054)**
- [Provenance du véritable Open et de B7 — P5ac](G5_P5AC_OPEN_B7_SOURCE_ABI_AUDIT_2026-12-09.md)
- [Parent P5ab (six routes sur une racine)](G5_P5AB_SIX_PUBLIC_ROUTES_ONE_OWNER_2026-12-09.md)

## Modification effective : pas de nouvelle adresse globale

Le vrai callback `P5I!` reste dans l'unité native B7, **groupe248**
avant insertion, **offset groupe 63346 incluant les 34 octets du
dispatcher V2**. La source P4b est reconstruite par son builder épinglé
et la suite exacte P5j/B7 est réémise à partir de ses symboles. Aucun
code B7 précédent n'est réécrit.

L'émetteur P5ad ajoute uniquement **10 octets** à la fin de cette
même unité : `LEA d16(PC),A0`, `MOVEQ #1,D3`,
`MOVEQ #0,D2`, `RTS`. Le `LEA` utilise le **PC du mot
d'extension** (entrée + 2), non l'adresse qui suit ce mot ; cette
convention a été corrigée dans les assertions et **exécutée sur un
vrai modèle CPU MC68020 sous Unicorn**. L'adresse de retour `A0`
est celle de `P5I!` **dans le groupe actuellement chargé**, sans
hypothèse sur l'adresse mémoire du groupe.

| Propriété vérifiée | Valeur |
| --- | ---: |
| Ancien groupe B7 | 248 |
| Nouveau relais AP20 privé RBSR | **index 248** |
| Nouveau groupe B7 | **249** |
| Callback `P5I!` (groupe relatif) | **63346** |
| Entrée de l'export (groupe relatif) | **63986** |
| Offset RBSR unsigned de l'export | **63952** |
| Taille totale du groupe B7 | **63996 octets** |
| Taille ajoutée à B7 | **10 octets** |
| Racine P5aa/Bob/Swap/Close après translation | **groupe314** |
| Open public (inchangé) | **fonction index12/groupe145/offset62656** |

Le relais est inséré immédiatement **avant le natif B7**, afin que le
`RBSR` reste en portée PC16 signée dans l'interpréteur. Les indices
des sections suivantes, les groupes cibles de toutes les références
`RBSR` et les indices de tokens qui en dépendent sont recalculés et
validés. La nouvelle racine P5aa **314 est octet-exacte** à l'ancienne
313 ; les six commandes publiques utilisent toujours une même racine
128. Noms, signatures, rôles et ordre d'arguments des **119 signatures**
AMOS inchangés. Le vrai Open ne pointe pas vers ce nouvel export.

## Reçu exact et CI

**[CI ciblée 48357964054 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48357964054)**

- Image HUNK AP20 RAM : **272800 octets / 315 sections**.
- SHA256 : **`a232e9cf749fdbe98722aff73ab8e3a3f3f4b8a5ed9f173201c70451023c3002`**.
- **324 contrôles** source/AP20/ABI/PC16 et modèle CPU : PASS.
- **Deux exécutions du getter natif MC68020**, avec deux adresses de
  chargement distinctes : `A0=base+B7_callback_offset`,
  `D2=0`, `D3=1`, `A3`/les registres conservés, pile et
  octets natifs inchangés.
- **Deux modèles de dispatch AP20**, interpréteur et relocation
  Compiler : entrée du groupe B7 atteinte ; ce sont des modèles
  et **pas le véritable AMOS Compiler**.
- Portée PC16 maximale **32416**, sous la limite 32766.
- CPU policy, VASM épinglé, sources/Git/HUNK, absence de
  modification des artefacts protégés : PASS.
- Les **dix consommateurs historiques 64 objets restent
  explicitement bloquants**, aucune suppression artificielle du
  contrôle.

## Limites / prochaine étape

**Le getter n'est pas encore le handoff complet d'Open.** Il fournit
une adresse privée relocatable si un appelant passe par le relais
AP20 ; il n'ouvre pas d'écran, ne valide pas à lui seul l'ownership,
ne modifie aucun callback End, n'alloue pas B8 et ne fait aucun DMA.

La prochaine opération doit prouver l'**enchaînement source/ABI**
`Open original (quatre paramètres) → succès réel → export B7 →
finaliseur P5aa` **dans le vrai modèle de commandes AP20**, avec
préservation de `A3`, valeur numérique et échecs transactionnels.
L'existence de trois relais AP20 ne prouve **pas** que le Compiler
réécrit une suite de `RBSR` dans le même stub : ne pas publier de
token Open tant que ce contrat est incertain. Ne jamais supposer
une adresse absolue B7/AGA/313 ou un nouvel offset A5 libre.

**Gates :** CPU/AP20 ciblée PASS. Gate A intégrale, Runtime B,
véritable AMOS Compiler C, matériel physique D et vrai DMA :
**NON EXÉCUTÉS**.

`dist/AMOSPro_AGA.Lib` alpha.14 et
`dist/AMOSPro_AGA_LAST_GOOD.Lib` inchangées ; aucun ASC/ABK,
archive, test passé, autre branche ou binaire installable modifié.
