# G5-P5g — Précontrôle privé des 128 Bobs : géométrie, stride, masque et bornes

**8 décembre 2026 — MC68020/68EC020 minimum. Source et CPU ciblés PASS ; AP20/B7/B8 toujours non raccordés.**

## Reçu GitHub

- [Émetteur natif](../tools/m19_g5_frame_geometry_128_emit.py), [tests CPU et fautes injectées](../tools/test_m19_g5_frame_geometry_128_cpu.py), [workflow CI](../.github/workflows/m19-g5-frame-geometry-128.yml).
- **[CI 48104367785 : SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48104367785)**. 406 scénarios MC68020 PASS sous Unicorn avec services AmigaOS/AMOS modélisés, sur deux implantations et profondeurs 1/4/8 ; P5f 208 contrôles PASS ; audit historique des blocages publics conforme.
- Unité native privée **6 752 octets**, SHA256 **589d065af52e1bfd2f3eab7d990cbe68443aeb5023c46a5be2aec080efb7937e** ; suffixe de 286 instructions MC68020 décodées par Capstone. Préfixe P5f byte-exact **5 692 octets**, SHA256 **80eb7b140576b590c6f08df436ad5d210a0fc06dc84fe3c14de4796c9f6508ba**.
- Aucune nouvelle bibliothèque installable, aucun changement des tokens AP20, aucun véritable Runtime AMOS ou Compiler exécuté.

## ABI et garanties exactes

La nouvelle entrée privée **frame_geometry_128_entry** reçoit A5 = propriétaire, retourne D2=0 / D3=1 (les 128 objets cohérents) ou 0 (refus global), et restaure les autres registres AMOS et la pile.

1. Appelle le précontrôle global P5f (validité de toutes les banques et présence des images) avant la géométrie, puis revalide l'îlot externe P5d-a (owner, identité de pointeur, TypeOfMem).
2. Valide la structure d'écran à A5+$1C8, les dimensions strictement positives et la profondeur **1 à 8 plans** correspondant à la voie Bob AGBO planar indexée ; n'impose ni 320×256, ni que l'image entière tienne dans l'écran.
3. Parcourt les **128 slots × 24 octets** ; sur chaque actif, rappelle P0f **identity_check** (vraie vérification d'identité via Bnk.GetAdr de la banque d'origine, génération, liste et taille).
4. Recherche l'ID d'image dans l'AGBO v1 (header 32 octets, entrée 40 octets, compteur UWORD 1..4096), vérifie la fin de répertoire et TypeOfMem.
5. Contrôle les champs image UWORD width, height, depth, stride, les tailles exactes **stride = 2×ceil(width/16)**, **plane_bytes = stride×height** (produit 32 bits), **pixel_bytes = plane_bytes×depth** (addition contrôlée contre débordement LONG), et la cohérence avec la profondeur d'écran.
6. Contrôle les flags masque 0/1 et les LONG réservés de l'entrée ; offset pixel après le répertoire, longueur exacte, non-débordement, bornes de la banque et **TypeOfMem au premier/dernier octet**.
7. Si masque : longueur = plane_bytes, offset = pixel_offset + pixel_bytes, aucune superposition et TypeOfMem aux deux extrémités. Sinon, offset et longueur masque doivent rester nuls.
8. Ne modifie jamais la banque, les objets, les stamps ni les pixels ; aucun Blitter, Chip staging, Swap, Close/End.

Aucune ancienne limite arbitraire de largeur 4096 ou stride 512 n'est réintroduite : **une image AGBO synthétique de largeur 4097, profondeur 1 et stride 514 est acceptée et testée**. La profondeur 1..8 est une capacité de la voie Bob planar ; elle **ne s'applique pas aux fonctions FICON/FICHIP** qui relèvent d'autres contrats.

## Cas CPU effectivement exécutés

Deux emplacements de code, profondeurs 1, 4 et 8 ; banques 10 et 11 indépendantes ; Bobs actifs 1, 64, 65, 127, 128 ; image avec et sans masque. Refus attendus lors de corruption : largeur/hauteur/depth à 0, depth 9 ou différente de l'écran, stride incorrect, flags illégaux, pixels avant répertoire, offset LONG débordant, longueur pixels erronée, masque superposé ou hors banque, longueur masque fausse, champs réservés non nuls, image sans masque dont les champs sont forgés, écran absent ou dimensions erronées, génération bancaire obsolète, owner étranger.

La CI finale ajoute **TypeOfMem refusé au début et à la fin des données planaires et du masque**, puis restauration du cas PASS. Canaris, registres, pile, banques et stamps conservés ; aucune écriture vidéo.

### Incident corrigé

Les premières CI P5g **48103754218** et **48103916880** ont mis en évidence un défaut au Bob 64 : la routine TypeOfMem chargeait ExecBase dans **A6**, écrasant le pointeur des signatures de banque qui y était également stocké. Le correctif [57e619bd](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/57e619bd817a27c0cd6a2d7be4ed786b88b82cce) déplace ce curseur dans **A3**, préservé pendant les appels OS et P0f. La qualification effective est la **CI finale 48104367785**, après ce correctif et les injections de refus mémoire supplémentaires.

## Ce qui reste à qualifier avant la Lib 0.15

- Ce module **ne vérifie pas tous les slots inutilisés du répertoire, leur tri et leur contiguïté globale, ni les bits de padding des données pixels et des masques**. Il ne lit aucun octet pixel : la validation complète du répertoire et du padding doit être reportée depuis P0c dans la chaîne du futur renderer.
- Aucun clipping, Blitter, accès DMA/Chip, rendu B7, restauration de fond B8, synchro Swap, ou Close/End public n'est testé.
- **Dix consommateurs historiques P0h/P0i/P0j/P1e/P2d/B7/B8/Close utilisent encore 64 slots** (audit source-pin conforme, statut attendu **BLOCKED_PUBLIC_128**). Les nouvelles entrées privées ne sont liées à aucun token AP20.
- La candidate G5-P4b et la Lib alpha.14 sont inchangées ; aucune recomposition de CORE145, aucun contrôle PC16/AP20 global sur P5g. Gate A **ciblée** CPU PASS ; Gate A globale, Gate B Runtime, Gate C vrai Compiler et Gate D physique **non exécutées**.

**Suite P5h :** compléter la validation globale du répertoire AGBO et du padding, relier les véritables parcours B7/P0h/P0i/P0j aux 128 objets avant la première opération graphique ; ensuite P1e/P2d/B8 sur deux fonds et Close/End après quiescence. Composer une seule candidate en RAM, sans installer ni promouvoir de Lib avant qualification et autorisation.

**Protégés inchangés :** dist/AMOSPro_AGA.Lib alpha.14, dist/AMOSPro_AGA_LAST_GOOD.Lib, tests/current/SPRITE_PUBLIC.asc, ABK, tests passed et archives.
