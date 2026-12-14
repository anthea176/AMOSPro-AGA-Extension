# G5/AGBO — audit source et régressions alpha.26 (14/12/2026)

## Conclusion

**GATE A ciblée : PASS sur le binaire alpha.26 exact et ses sources MC68020 ; aucun défaut géométrique supplémentaire confirmé sur les chemins examinés.** Deux défauts d'outillage introduits par le changement de parent actif alpha.25 → alpha.26 ont été corrigés. **Aucune modification de code natif ni du binaire de test.**

Important : le jalon historique **G5-P4b** du dépôt désigne déjà la capacité du format **BOB1 Batch** (Count jusqu'à 65535 ; [rapport](G5_BATCH_WORD_CAPACITY_2026-12-08.md)). Le présent lot « AGBO après alpha.26 » est un **complément distinct** : ne pas confondre Batch BOB1 et images/banques AGBO.

- [**CI source + CPU 49353322149 — SUCCESS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49353322149), modèle MC68020 et services AMOS/Exec/Graphics/Blitter simulés. [Politique de livraison/CPU 49353322120 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49353322120).
- [Banc de régression](../tools/test_m19_g5_p4b_agbo_alpha26.py), [workflow](../.github/workflows/m19-g5-p4b-agbo-alpha26.yml). Le workflow reconstruit uniquement en mémoire et utilise une arborescence **R88 historique temporaire** pour rejouer l'émulateur ; il ne substitue jamais le binaire dans `dist/`.
- **Identités figées :** `dist/AMOSPro_AGA.Lib` alpha.26 = **201184 octets**, SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be` ; source P2e avec titre historique = 201184 octets, SHA256 `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe`. Les fichiers sont comparés **octet pour octet après remplacement contrôlé des deux chaînes de version** ; les tokens et 260 groupes AP20 sont inchangés.
- **BOBS groupe 248 : 65310 / 65534 octets**, reste **224 octets**. Source native P2d réémise de 55858 octets ; **13 composants / 37 fenêtres / 117 octets G5** authentifiés, **16 octets G4 Get AGA Bob**, 19 stubs publics recalés, 120 signatures publiques. Aucun projet de 128 Bobs.

## Défauts réels corrigés : outillage, pas moteur graphique

| Source corrigée | Problème après la bascule alpha.26 | Correction | Portée |
| --- | --- | --- | --- |
| [`m19_g5_aba_p2e_source_link.py`](../tools/m19_g5_aba_p2e_source_link.py) ([commit](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/65ea1c35bee957138f473f804cc31043e513c9fb)) | Le builder recréait l'alpha.25 historique mais comparait ensuite ses octets à `dist/AMOSPro_AGA.Lib` devenue alpha.26 : faux échec garanti. | Mémoriser **séparément la Lib canonique** et la **base historique source**, puis vérifier chacune à son propre SHA. | 0 octet natif ; protections `dist/` et `LAST_GOOD` maintenues. |
| [`test_m19_g5_aba_p2e_ap20_candidate_cpu.py`](../tools/test_m19_g5_aba_p2e_ap20_candidate_cpu.py) ([commit](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/68c4d99289f18382e47fa31f19565333b18409c7)) | Le calcul des 19 stubs RBSR modifiés prenait l'alpha.26 comme *ancien* parent. | Relire l'alpha.25 SHA-épinglée dans l'historique Git pour le seul différentiel, conserver l'alpha.26 comme canonique. | 0 octet natif, ABI/AP20 inchangée. |

Le **premier** [essai CI 49352954387](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49352954387) a réussi les contrôles hôte et de reconstruction native, mais a échoué ensuite parce que le builder **historique R88** exige une ancienne Lib dans son arborescence de fixtures. Le [correctif du workflow](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/eb7f0913b0e6da74c099245fe62b415a0769363f) prépare ce parent **dans `$RUNNER_TEMP` seulement**, sans toucher à la candidate alpha.26. **Nouveau run 49353322149 entièrement SUCCESS**, y compris les tests CPU et la protection des artefacts.

## Matrice AGBO hôte (nouveau banc)

| Famille | Observations validées |
| --- | --- |
| Géométrie, profondeurs | **80 couples cas : 10 géométries × 8 profondeurs (1..8)**. Largeurs 1, 15, 16, 17, 255, 4095, 4096, 4097, 32767 ; hauteur jusqu'à 32767 (cas vertical), images avec masque indépendant et relecture intégrale. |
| Planar / stride compact | `stride = 2*ceil(W/16)` ; bords, passages 15/16/17, 4096/4097, padding non nul refusé. Maximum **4096 octets/ligne pour W=32767**. |
| Pixels / limites de format | Axes **1..32767**, profondeur **1..8**, aire **≤4194304 pixels**, dernier ID **4096**. Format 4096×1024×1 valide exactement à 4Mi pixels ; axes 32768, profondeur 0/9, aire excédentaire, ID 4097 refusés. |
| Mutations malformées | **5 cas négatifs supplémentaires** : padding image, padding masque, ID 4097, taille déclarée fausse et offset image non canonique — refus, original préservé. Génération `$FFFFFFFF` refuse l'édition ; le modèle reste transactionnel. |
| Budget payload | Plafond **16 777 216 octets par banque** conservé. Le banc historique des limites, relancé dans le même workflow, valide le format hôte à **16 Mio exact** et le dépassement ; **cela ne prouve pas une allocation réelle de 16 Mio en Chip**. |

Ces tests vérifient le modèle Python `tools/m19_p0a_multi_bob_abk.py`, **pas l'exécution native AMOS** pour chaque combinaison. Son `HOST_MAX_SIDE=32767` reflète les sources installées ; `MAX_SIDE=4096` reste volontairement exporté pour les anciens émetteurs et **ne doit pas être « corrigé » par remplacement global**.

## Régressions source/AP20 et CPU

1. **Réassemblage source exact** avec vasm Motorola MC68020 épinglé `8b85ef6e…` : la candidate P2e reconstituée correspond exactement, en la retitrant, à tous les octets de la seule Lib installable alpha.26. **G5 13/37/117** et **G4 16** confirmés. Le parcours de refus de la **257e banque AGBO** est toujours présent dans la source reliée ; ce test vérifie l'identité de son bloc, pas un Erase/Load 257 réellement exécuté.
2. **P2e : 80 contrôles CPU MC68020** en deux implantations de l'environnement modèle, avec refus d'allocation et blocage de Swap si Dirty.
3. **P2f : 64 Bobs exacts**, caches Chip sur deux banques, échange ABA du même pointeur, oracles de pixels, plans et masques, priorité, collisions rectangulaires et masquées, Flip, Update, refus préflight, retour Close/End. Le banc rapporte aussi ses sous-groupes : 98 vérifications de base, 16 priorité, 144 plans, 66 collisions, 36 Flip, 28 Update, 50 cohabitation G6 dans la machine simulée ; ces compteurs sont des catégories du banc, **pas de nouveaux tests WinUAE**.
4. **Artefacts protégés inchangés** : `dist/AMOSPro_AGA.Lib`, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/G5_G6_ALPHA26.asc`, banques ABK, `tests/passed/`, `docs/evidence/` et `src/native/`.

La [qualification alpha.26 B/C](M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md) obtenue le 14/12/2026 reste valide pour **son binaire inchangé** : Runtime `PRG_STATE=1` et véritable Compiler `PRG_STATE=-1`, deux résolutions **320×256×8 et 352×288×8**, `RESULT 1 ERR 0`, retour propre, delta mémoire Chip/Fast 0 et rendu OK déclaré par l'auteur. La matrice hôte 1..8 plans n'étend pas rétroactivement ces preuves B/C à des modes non testés.

## Risques à traiter ensuite

1. **Notifications AMOS / ABA réel** : vérifier `Bnk.Change`, ordre `PLOAD`, `BANK SHRINK` non notifié, ancienne banque Chip non retenue, refus avant `Update/Swap`, renouvellement et propriété du registre 256 ; le CPU mocké ne valide pas les événements réels de la bibliothèque AMOS. Les mutations tierces silencieuses de même adresse/taille restent hors garantie démontrée. [Audit existant](G5_AGBO_ABA_AMOS_NOTIFICATION_AUDIT_2026-12-13.md).
2. **Contraintes de ressources effectives** : une banque valide au format 16 Mio n'implique pas que la Chip disponible permette son stage. Garder les refus sécurisés `AllocVec` et `WaitBlit`, les **2 Mio B8 par page** et les gardes de stride destination pair **≤28670** fondés sur le chemin graphics/Blitter V40. [G5 mémoire](G5_AGBO_PAYLOAD_MEMORY_BOUNDS_2026-12-13.md) · [G5 Bob géométrie](G5_BOB_GEOMETRY_2026-12-07.md).
3. **Couverture future de la version 0.15** : ajouter les tests natifs source/CPU sur d'autres profondeurs et formats avant de constituer **une seule** nouvelle candidate groupée. Éviter les essais manuels isolés ; la Gate D Amiga physique reste séparée.

**Coût de ce lot : 0 octet de Lib, 0 mémoire native ajoutée, aucun changement de token ou d'ABI.** La marge BOBS actuellement de **224 octets** rendrait risquée toute nouvelle routine native intégrée sans étude préalable d'emplacement et de relocation. Toute nouvelle capacité, architecture, bascule de Lib ou promotion de `LAST_GOOD` requiert une décision explicite distincte. Ne pas relancer S3c ni le test interdit `OS_COPPER_REBUILD`.
