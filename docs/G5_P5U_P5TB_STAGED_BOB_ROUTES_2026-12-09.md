# G5-P5u - P5t-b et trois routes Bob 128 dans une image RAM

**09/12/2026 - MC68020/68EC020 minimum. Non installable.**

Base exacte : G5-P5t-b (233828 octets, SHA256
`36dca779f7db0dee537ec20137ff5ab0639bf6e8fe12bf9b85bdcdad3592084b`).
Le constructeur P5u réutilise la preuve de routage P5p source-épinglée
et la reconstruction P5t-b. Aucune nouvelle commande ni signature AMOS.

- [Source et test en RAM](../tools/m19_g5_p5u_p5tb_staged_bob_routes.py)
- [CI PASS 48325290683](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48325290683)
- [Workflow](../.github/workflows/m19-g5-p5u-p5tb-staged-bob-128.yml)

## Résultat exact

Le workflow a exécuté le constructeur avec la toolchain VASM épinglée
`8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, cible `-m68020`,
les contrôles de politique CPU, intégrité alpha.14 et compilation syntaxique Python.
Rapport produit par le test :

- `G5_P5U_P5TB_STAGED_BOB_ROUTING_RAM_PASS`
- **233840 octets** ; SHA256
  `94b55af2897cd25b7045ffef59a75e8a0ac1cec68e332de653b4401e72b512eb`
- **298 sections AP20**, source native d'origine 263/287/289 translatée
  vers 268/292/294. Les sections natives restent octet-exactes.
- `Aga Bob` : index public expérimental **220 -> 264** ;
  `Aga Bob Off` **222 -> 266** ;
  `Aga Bob Draw` **229 -> 267**.
- **257 stubs publics initiaux inchangés** ; tous relais privés RBSR
  rebases pour les indices de groupes >=263 ; 119 signatures AMOS
  conservées ; contrôle AP20 HUNK roundtrip déterministe, rôles tokens,
  indices, PC16 global max **32416**, inférieur à 32766.
- Audit source : **10 bloqueurs historiques 64**, statut
  `BLOCKED_PUBLIC_128` confirmé.
- Contrôles de non-modification : `dist/`, `tests/current/`,
  `tests/passed/` et `archive/` PASS.

**Portée du PASS :** reconstruction et vérifications structurelles
AP20/HUNK/PC16 en mémoire seulement. Le test ne remplace ni les
tests d'exécution CPU des trois routes sur cette image exacte,
ni Gate A intégrale, ni Runtime AMOS Gate B, ni véritable Compiler Gate C,
ni matériel physique Gate D. DMA/OS réels non éprouvés.
Le fichier `dist/AMOSPro_AGA.Lib` alpha.14 (180636 octets) et
`dist/AMOSPro_AGA_LAST_GOOD.Lib` (136708 octets) ne changent pas.
ASC/ABK inchangés. **Ne pas installer la candidate RAM.**

## Prochaine tranche

Éliminer les dix anciens consommateurs 64 par leurs chemins source natifs
validés 128, puis seulement relier les routes publiques Open/Close/End,
P1e/P2d/B8 et Bob/Off/Draw dans une image groupée cohérente. Garder la
géométrie/profondeur/stride génériques. Avant toute Lib installable,
obtenir la Gate A intégrale et l'autorisation distincte de l'auteur.
La qualification manuelle B/C sera groupée, aucun nouveau test Sprite ou
Copper refusé.
