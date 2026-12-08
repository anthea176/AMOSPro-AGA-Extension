# G5-P5l-c2c4 — fermeture B7 source puis retrait B8/P5d/P5k (prive)

**08/12/2026 — MC68020/68EC020 minimum. Aucune commande publique 128 raccordee, aucune Lib creee ou installee.**

## Perimetre

La tranche c2c4 ajoute la fermeture gardee privee [P5lk](../tools/m19_g5_p5lk_close_retire_128_emit.py), [ses tests MC68020](../tools/test_m19_g5_p5lk_close_retire_128_cpu.py), [le builder AP20 uniquement RAM](../tools/build_m19_g5_p5lk_ap20_128_private_in_memory.py) et [ses tests HUNK/PC16/ABI](../tools/test_m19_g5_p5lk_ap20_private_link.py). [CI source/CPU/AP20](../.github/workflows/m19-g5-p5lh-chip-retire.yml).

P5lk appende un seul wrapper au **prefixe P5lj exact** (blob Git `6271173f9e0116b9f6d3b36a892ccbc88fd08109`), sans toucher aux routes publiques historiques 64.

1. Avant toute fermeture, comparer l'owner AMOS A5 avec la registration P5k, la racine P5lb et le service B8 ; imposer un **epoch B8 identique non nul**. Les refus n'appellent pas Close et ne liberent aucun snapshot ou Bob.
2. Retrouver **l'entree originale `guarded_close_entry` B7** par delta de symboles source depuis le callback P5k, verifier TypeOfMem aux deux extremites et son prologue MC68020 source, puis l'invoquer. Aucun patch de routine OS ou remplacement du Screen Close original.
3. Appeler seulement apres le retour de B7 le **`p5lb_b8_retire_after_close_entry` original**, qui verifie d'abord que le `Screen*` original vaut NULL. Puis ce code source retire les **deux snapshots B8**, l'unique table P5d 128 et la registration P5k. Un Close refuse ou non effectif **ne peut pas etre considere comme un succes** : le postclose refuse et les ressources sont conservees. L'interface P5lk retourne D3=1 uniquement pour une fermeture suivie d'un retrait complet.
4. Le nouvel entrypoint est **prive** et lie seulement dans la candidate AP20 en RAM. La construction de reference P5lj 223908o SHA256 `2459e9d7b065f8063303f329b0a64413c8d27134ca093de0ce2bb1bb9f734a1e` reste intacte ; la candidate P5lk doit prolonger le groupe natif 263, creer **le stub prive 278**, garder **les 119 signatures AMOS identiques** et verifier HUNK/V2/PC16 sur deux placements modelises.

## Premiere preuve CPU deja obtenue

[CI 48171752233 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48171752233) sur `fe0729c8` : **56 tests natifs P5lk MC68020 PASS**, deux placements simules, owner/epoch/retire et vraie frame READY/DIRTY, ainsi que **60 P5lj CPU PASS** et les regressions B7/P5li/P5lh/P5ld/P5lb/... du workflow. Le lien RAM AP20 P5lk est execute dans la CI distincte c2c4 : son SHA et son statut ne sont **pas** deduits des seuls essais CPU.

**AP20 c2c4 vérifié après cette rédaction :** [CI 48171774831 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48171774831), **12 AP20 P5lk PASS** (en plus de **56 CPU PASS**). Candidate privée RAM **224172 octets**, SHA256 `27e05ddf0d11d172cf90c1e2ba4e8d310dc2ab3e9e92d0e5f6ec0b9b00bf9094`, **279 sections**, groupe263 **28372 octets**, PC16 max **28486**, stub privé278 et 119 signatures AMOS intactes. Aucun Runtime/Compiler réel ni matériel physique testé.

## Tests attendus et limites

Le banc CPU controle l'absence de fermeture avant boot ou bind, le refus des autres proprietaires et epochs, une fermeture effective avec deux snapshots et table P5d retires **une fois**, le refus d'une repetition et la fermeture sur vraie frame B7 READY ou DIRTY. Les anciens tests P5lj Update/Swap, P5li edit/retire, P5lh cache, P5ld/P5lb, P5k etc. restent obligatoires.

**Limites structurelles** : la serialisation par la tache AMOS sur une vraie ouverture/fermeture n'est pas encore raccordee ; aucun hook public Open ou End, aucun rebinding de 119 signatures, toujours **dix consommateurs historiques 64 bloquants**. Le retour de Screen Close et TypeOfMem ne sont pas a eux seuls une preuve d'absence de DMA materiel (Safe/WaitBlit et l'OS sont modelises dans les tests). Gate A **integrale** de publication, Gates B Runtime, C vrai AMOS Compiler, D Amiga physique, DMA physique : **non executees**.

Le binaire installe `dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/SPRITE_PUBLIC.asc`, `tests/current/AGSP_HOTSPOT_TEST.ABK`, les tests passes et archives sont intouchables.
