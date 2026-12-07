# G5-P3 — AGACBLK, géométrie variable

## Qualification du 7 décembre 2026

**Gate A CPU ciblée : PASS sur main**, commit [86775b20](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/86775b20f9d926a7eb4804b91ce186fd448e66a7). [CI native 47936759217](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47936759217) : **SUCCESS**, job [147039361315](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47936759217/job/147039361315). [Politique CPU/livraison 47936758445](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47936758445) : **SUCCESS**.

| Identité | Résultat |
| --- | --- |
| Parent exact G5-P2 | 194956 octets, SHA256 d17fd3ef5ec4b6a28ff6c4119b528436f7b69285b3d923cf21162edffe01851d |
| Candidate G5-P3 en RAM | **194956 octets**, SHA256 **ce66eac9a0e3be62b678260a59408aa178663668a6b967d5ba0a65d454c3399e** |
| Delta | **18 comparaisons de géométrie**, **36 octets** différents |
| Groupes modifiés | **CORE 145 uniquement** |
| API/AP20 | **257 entrées, 118 noms, 119 signatures**, tokens, titre, longueurs, offsets et PC16 conservés |
| Distribution | Lib active alpha.14, LAST_GOOD, ASC/ABK et archives inchangés |

## Provenance et correction

Les commandes publiques **Aga C Block Capture**, **Aga C Block Draw** et **Aga C Block Restore** embarquent chacune un wrapper et leur propre copie du noyau CBlock. La correction traite les deux niveaux des **trois commandes**.

[L'adaptateur G5-P3](../tools/m19_g5_cblock_geometry_source.py) part des deux émetteurs de production M18/R68, épinglés par empreinte de blob Git : m18_cblock_bank_emit.py (7f0c5103…) et m18_cblock_copy_emit.py (9029ce57…). Il reconstruit les trois anciens et nouveaux corps, authentifie leurs anciens octets dans le groupe 145 de la candidate G5-P2 et exige que chaque nouveau corps ne diffère que par **six comparaisons CMPI.L de 4096 à 32767**. Source héritée, étiquettes et longueurs conservées ; aucune génération à partir d'un désassemblage de Lib. Le nouveau développement cible **MC68020/68EC020 minimum**.

## Contrat géométrique

- **Écran logique, coordonnées et dimensions :** la limite arbitraire 4096 devient **32767**. Le rectangle doit toujours tenir entièrement dans l'écran ; **pas de clipping automatique**.
- **Méthodes :** 0 = copie CPU8, alignement horizontal 8 pixels ; 1 = copie CPU16, alignement 16 pixels ; 2 = graphics.library Blitter, alignement 8 pixels. L'alignement concerne X et largeur.
- **Banque :** format **AGACBLK1** et DATA bank propriétaire Chip inchangés ; budget maximal de **1 Mio**, calculs de longueur et gardes d'overflow conservés. Une grande dimension n'implique pas que toute aire soit admissible.
- **Plans/BitMap :** profondeur **1 à 8**, correspondance de profondeur, BytesPerRow et Rows réels, pointeurs de plans, Safe du back buffer inactif et WaitBlit vérifiés.
- **Mémoire :** refus avant copie et nettoyage des allocations selon les chemins historiques. Le Blitter est appelé via graphics.library, sans prise de contrôle DMA brute.

## Preuves CI

Le banc [test_m19_g5_cblock_geometry_cpu.py](../tools/test_m19_g5_cblock_geometry_cpu.py) exécute les **octets natifs P3 réémis**, transplantés dans le harnais AP20 M18 historique avec deux placements indépendants. Les noms de placements interpreted/compiled désignent seulement des montages mémoire ; ils **ne sont pas AMOS Runtime ni le vrai Compiler**. AMOS Main, Exec, graphics.library et le Blitter sont modélisés.

**24 scénarios étendus PASS :** trois méthodes × deux placements × Capture/Draw/Restore/refus d'alignement. Rectangle de **4112×1** à X=16/Y=4, Draw à Y=7, Restore à Y=4, écran logique **4144×17**, quatre plans, BytesPerRow physique **526** (518 octets utiles + 8 de padding de fixture). Capture octet-exacte, pixels Draw/Restore comparés à un oracle indépendant, canaris/banques/ressources vérifiés. Les régressions historiques de la même CI passent : **69 tests de copie + 19 refus**, ainsi que **48 scénarios R68**.

La CI reconstruit le parent G5-P2 exact avant la modification et confirme l'invariance de dist/, tests/current/ et tests/passed/.

**Portée limitée :** les 24 scénarios exécutent les corps natifs P3 dans un banc historique, **pas** un programme AMOS appelant les tokens de la candidate complète. Les **1813 régressions G5-P2** ne sont pas toutes rejouées sur P3 dans cette CI. Gate A intégrale, B Runtime, C vrai Compiler, D matériel/DMA restent **NON QUALIFIÉES**. Aucun binaire installé, aucune promotion ni release.

## Suite

Poursuivre les autres capacités/budgets du lot G5 puis regrouper la qualification des familles restantes. Préparer une seule campagne AMOS transversale Runtime et Compiler après stabilisation, sans relancer les essais Sprite annulés.
