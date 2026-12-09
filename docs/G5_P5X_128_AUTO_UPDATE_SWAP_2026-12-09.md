# G5-P5x — Auto Update 128 et Aga Swap source B7/B8 (RAM only)

**09/12/2026 — MC68020/68EC020 minimum. Aucune Lib installable.**

- [Source native P5x](../tools/m19_g5_p5x_auto_update_swap_128_emit.py)
- [Builder RAM AP20](../tools/build_m19_g5_p5x_auto_update_swap_128_in_memory.py)
- [Tests CPU natifs](../tools/test_m19_g5_p5x_auto_update_swap_128_cpu.py)
- [Contrôles AP20/PC16](../tools/test_m19_g5_p5x_auto_update_swap_128_ap20_link.py)
- [Workflow CI](../.github/workflows/m19-g5-p5x-auto-update-swap-128.yml)
- **[CI 48333323330 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48333323330)**

## Construction et liaison exactes

Le parent est **G5-P5u**, RAM SHA256
`94b55af2897cd25b7045ffef59a75e8a0ac1cec68e332de653b4401e72b512eb`
(233840 octets/298 sections). Le groupe natif original P5t-b est le
**groupe 294** après déplacement des cinq sections P5p. La routine
G5-P5x est strictement **append-only** et ne modifie aucun octet
du préfixe P5t-b.

- Source P5t-b : **4294 octets**.
- Source G5-P5x : **5306 octets**, +1012 octets.
- SHA256 native :
  `1b02335a9b16dab892047835339bf286a177a9b49e66b71d9c8a7af89f96c36b`.
- Image AP20 RAM candidate : **234916 octets**, **301 sections**.
- SHA256 HUNK RAM :
  `7745901a1843e8b4ccf43bb618a171cbb5e13f53b9c26fc158591df7082f132e`.
- **119 signatures AMOS conservées**, PC16 maximal **32416**, inférieur à 32766.
- Deux nouveaux relais RAM : `Aga Bob Auto Update` fonction
  signature `00`, index **241 -> 299** ; `Aga Swap` fonction
  signature `0`, index **227 -> 300** ; `GETP` avant la première.
- Les trois routes Bob/Off/Draw expérimentales P5u sont maintenues.
  **Aucun nouveau token**, ni changement du contrat des 119 signatures.
- **4 modèles d'exécution CPU** des deux nouveaux dispatchers
  (interpréteur BSR.W / Compiler détaché modélisés).

## Comportement natif G5-P5x

`Aga Bob Auto Update(0/1)` conserve le mode 0/1 dans un root privé lié
à l'owner et à l'epoch P5lb/B8, **sans nouvelle table de Bobs**.
Mode 0 : Swap original B7 sécurisé, sans rafraîchissement Bob.
Mode 1 : chaîne réelle **P5lj -> P5ld -> B8 deux pages ->
P5k/P5i/P5h (128 Bobs) -> Blitter B7 -> Swap original B7**.

La source B7 `program_end_arm_entry` refusait le callback End P5t-b
comme étranger. Correction source P5x : après authentification complète
des End slots, passage temporaire contrôlé à l'End AGA d'origine pour
le vrai peintre P0c/B7. À l'issue de l'appel, l'owner/epoch, le contexte,
la source B7/P0c et les deux End slots sont revérifiés avant de remettre
le vrai callback P5t-b. Une paire étrangère n'est jamais écrasée.

**Autre intégration vérifiée :** le Swap B7 historique remet son seul
`B5.status` à zéro tout en conservant cinq champs pré-Swap. Le contexte
P5t-b exige légitimement un IDLE entièrement nul. P5x ne nettoie
ces cinq champs **qu'après réussite du véritable Swap**, vérification
du basculement physique `DB.front` et égalité exacte des cinq identités
pré-Swap. Jamais après échec ni sur DIRTY/READY/BUSY ou owner inconnu.

## Résultats réellement exécutés (CI 48333323330)

- **143 contrôles MC68020 P5x PASS**, deux placements simulant les chemins
  interprété et compilé ; mode 0/1, deux pages B8, owner, callback End,
  epoch périmé, garde DIRTY/READY, retour après End, récupération.
- **Injection au deuxième Blitter après un premier Bob peint :**
  première écriture dans BACK, refus SafePort du deuxième,
  **aucun Swap**, **B5 reste DIRTY**, la paire End P5t-b est restaurée,
  puis End/retirement source fonctionne. Un refus *avant tout dessin*
  peut légitimement laisser IDLE ; ce cas ne constitue pas un DIRTY
  obligatoire.
- **60 contrôles de régression P5lj PASS**.
- **36 contrôles AP20/HUNK/PC16 PASS**, quatre exécutions CPU
  des nouveaux relais, 119 signatures conservées et 10 anciens
  consommateurs 64 toujours détectés par l'audit P5e.
- Politique native MC68020, références alpha.14 et fichiers protégés
  contrôlés inchangés.

**Limites impératives :** le lien des fonctions publiques est
exclusivement **expérimental et en mémoire**. Les dix chemins historiques
64 (P0h/P0i/P0j/B7/B8/P1e/P2d/Close) ne sont pas tous unifiés ;
Open/Close/End publics restent non raccordés. Donc **NON INSTALLABLE**.
Gate A intégrale, Runtime AMOS **B**, véritable AMOS Compiler **C**,
Amiga physique **D** et DMA réel **NON EXÉCUTÉS**.

`dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`,
`tests/current/`, `tests/passed/` et archives inchangés.
Suite : finaliser Open/Close/End et les dix consommateurs historiques
dans une candidate groupée RAM, effectuer Gate A intégrale, puis
une unique campagne transverse B/C autorisée ; pas de nouveaux essais
manuels Sprite/Copper.
