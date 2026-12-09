# G5-P5z — armement et rollback de l'Open 128 Bobs (privé, RAM seulement)

**09/12/2026 — cible MC68020/68EC020 minimum. Aucune Lib installable.**

- [Émetteur natif G5-P5z](../tools/m19_g5_p5z_open_arm_rollback_128_emit.py)
- [Builder RAM AP20](../tools/build_m19_g5_p5z_open_arm_rollback_128_in_memory.py)
- [Tests CPU natifs](../tools/test_m19_g5_p5z_open_arm_rollback_128_cpu.py)
- [Test HUNK/relocation/dispatcher](../tools/test_m19_g5_p5z_open_arm_rollback_128_ap20_link.py)
- [Workflow CI](../.github/workflows/m19-g5-p5z-open-arm-rollback-128.yml)
- **[CI 48343013090 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48343013090)**

## Objectif exact, frontière non résolue

Le code précédent avait :
- **P5s** : source originale AGA Screen Open déjà terminée, P5k 128
  objets + deux pages B8 allouées, callback End P5r armé ;
- **P5t-b** : armement authentifié du callback End final, également
  capable de DIRTY/READY et d'une fermeture sûre ;
- **P5y** : chemin public *Close* en RAM fonctionnel, mais sans route
  automatique depuis la fonction Open.

**G5-P5z complète uniquement le sous-ensemble après P5s** :
1. Appel du véritable `p5tb_arm_dirty_ready_end_128_entry` depuis la
   même unité native, après une ouverture P5s source validée.
2. Sur succès, **D2=0, D3=1** et vrai End P5t-b propriétaire des deux
   callbacks AMOS A5+$1CC/$1D0.
3. Sur refus, appel du **véritable** `p5t_private_close_split` source,
   index local zéro dans le même groupe, avec ses contrôles exacts
   propriétaire/epoch/B5/End/Safe/Disp/Screen.
4. Si cette fermeture réussit, le résultat de **l'ouverture** reste
   **D2=0, D3=0** ; B8 et P5d/P5k sont libérés uniquement par les
   chemins déjà authentifiés, sans double appel au Close OS.
5. Si Close refuse (BUSY, statut incohérent, callbacks étrangers,
   timeout Safe/Disp), aucun End étranger n'est écrasé et aucune
   ressource pouvant être utilisée par le DMA n'est libérée prématurément.

La routine préserve D0-D7/A0-A6 hormis D2/D3 numériques ; A3 intact.
Aucune dimension fixe ni limitation 320×256×8 nouvelle.

**La fonction publique `Aga Screen Open` n'est PAS redirigée.**
L'audit réel de l'image P5z a relevé :
- `aga screen open` : **fonction** signature `00,0,0,0`,
  **index 12**, ancien **groupe 145 / offset 62656** ;
- P5s est dans un autre groupe de l'image, et P5t-b/P5z dans
  le groupe **294**. Une liaison inter-groupe source/Compiler sûre
  reste à concevoir et qualifier ; il est interdit d'inventer une
  adresse absolue de groupe ou un saut implicite hors contrat AP20.
- Ce fichier n'est pas présenté comme un Open utilisable sous AMOS.

## Provenance et taille

Parent G5-P5y exact : **234956 octets, 302 sections**,
SHA256 `8d8225cd934e2eb0794cd3de383bc166c7505f9a56c7669afb50d70ed32603d3`.
Émetteur P5y épinglé par Git blob
`189914b56e97df21ba4acb0236348184f7761382`.

G5-P5z ajoute exactement **38 octets** à la fin de la source native
G5-P5y (5352 octets), sans modifier son préfixe. Nouvelle unité native
groupe **294**, **5390 octets**, SHA256
`0e1a20c5bbb0fefa7d5dd9a8e784099274989d2f3625cfbc5f955c1ad9aebceb`.

Nouveau relais privé RBSR AP20 **302** → groupe294/offset **5352**.
La table complète de tokens publics est **octet pour octet identique**
à G5-P5y ; 119 signatures AMOS inchangées.

Candidate HUNK **RAM seulement** : **235020 octets**, **303 sections**,
SHA256 `474b9dbface5c6ebacc83bb44831f7a62390c5e2f22c64d720b00df64bcde87c`,
PC16 max **32416**, strictement sous 32766.
**Dix consommateurs historiques 64** encore détectés et bloquants.

## Preuves CI réelles (48343013090)

| Série | PASS |
|---|---:|
| G5-P5z CPU natif MC68020 (deux placements) | 152 |
| Régression G5-P5y Close | 115 |
| Régression P5t-b End/Close/Recovery | 235 |
| G5-P5z HUNK/AP20/PC16, signature, modèle de dispatcher ×2 | 500 |

Les essais G5-P5z comprennent : armement réussi, Bob **ID128**,
Auto Update, fermeture P5y et End ; double ARM sans fermeture intempestive ;
rollback authentifié sur état B5 DIRTY/READY ; refus BUSY avec reprise ;
callbacks étrangers ou demi-patchés ; mauvais propriétaire A5 ;
timeout SafePort/WaitTOF avec conservation des deux snapshots et reprise ;
échec initial d'allocation P5s sans deuxième libération. Toutes les
routines concernées sont **les vrais octets MC68020 source émis**,
avec appels OS/Blitter **modélisés**.

Le constructeur vérifie la provenance exacte et l'identité de toutes
les sections AP20 préexistantes, à l'exception de l'append du groupe294 ;
les deux modes de dispatch RBSR sont des **modèles CPU**, pas les
véritables interpréteur AMOS/AMOS Compiler.

**NON INSTALLABLE** : Open public toujours historique, 10 anciens
consommateurs64, Gate A intégrale non exécutée, Gates B (AMOS Runtime),
C (vrai Compiler), D (Amiga physique) et preuve DMA réelle non exécutées.

Binaire `dist/AMOSPro_AGA.Lib` **0.15.0-alpha.14**, LAST_GOOD,
`tests/current/`, `tests/passed/`, ASC/ABK et archives inchangés.

**Suite :** réaliser d'abord une liaison source-backed et
Compiler-compatible pour **l'Open public (fonction / group145) → P5s
(groupe source128) → P5tb/P5z (groupe294)**. Réutiliser la routine
transactionnelle ci-dessus, sans dupliquer de moteur ni supprimer
les protections ; ensuite unifier P1e/P2d/B8 et les autres
consommateurs64 avant tout binaire installable.
