# G5-P5aj — huitième route AMOS « Aga Bob Update » vers P5ld 128

**09/12/2026 — cible MC68020/68EC020 minimum. RAM ONLY, NON INSTALLABLE.**

## Parent et portée exacte

Parent source reconstruit G5-P5ai : **273 924 octets / 317 sections AP20**, SHA256 `e4fc3b60165a3344275f386b0e7728cbcb3f7009f17e52c7f01053f5d8e518d1`. Émetteur natif P5ld préexistant authentifié au blob Git `da9b814bcdaa43f7864bc591ca0c9208233e7fa3`. Aucun désassemblage de `.Lib` n'est utilisé comme source de production.

La routine source `p5ld_p2d_update_back_128_entry` vérifie les **128 objets** et leurs identités AGBO, capture/restaure le fond de la page physique BACK par B8, peint via P5k/B7, et ne déclenche **aucun Swap implicite**. Après écriture partielle et échec, elle verrouille le chemin par B5 DIRTY. Son essai CPU utilise des services OS/Blitter modélisés et ne certifie pas le DMA réel.

## Raccordement RAM effectué

Le builder insère un relais RBSR **AP20 316** pour le jeton fonction numérique sans paramètre `Aga Bob Update` (signature `0`), puis déplace la racine native P5ai **groupe 316 vers 317**, **sans changer un octet du code natif**. Le nouveau relais cible l'entrée native P5ld source authentifiée.

**Neuf références anciennes vers la racine** sont rebasées : six routes publiques Bob/Off/Draw/Auto Update/Swap/Close, deux relais privés P5aa/P5ah, et le relais public Clear P5ai (index315). Avec la nouvelle Update, huit routes publiques sont préparées sur la même racine. Les **119 signatures AMOS restent identiques** ; l'ancien `Aga Screen Open` public fonction12/groupe145/offset62656 est inchangé.

- [Builder RAM AP20](../tools/build_m19_g5_p5aj_update_128_route_in_memory.py)
- [Banc de test HUNK/dispatch MC68020](../tools/test_m19_g5_p5aj_update_128_route_cpu_ap20.py)
- [Source native P5ld](../tools/m19_g5_p5ld_back_update_128_emit.py)
- [Banc CPU natif P5ld](../tools/test_m19_g5_p5ld_back_update_128_cpu.py)
- [Workflow ciblé P5aj](../.github/workflows/m19-g5-p5aj-update-128-route.yml)
- [Jalon précédent P5ai](G5_P5AI_CLEAR_128_ROUTE_2026-12-09.md) (workflow précédent conservé en mode manuel)

## Preuves CI du 09/12/2026

**[CI G5-P5aj 48378327579 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48378327579)**, commit `4c248d6e65fecaa8e201ce7f1d16e5ff1d776a67` :

- **556 vérifications HUNK/AP20/MC68020 PASS**, dont **quatre modèles de dispatcher** : deux Update et deux Clear.
- **104 vérifications CPU du vrai code source P5ld PASS**, en deux dispositions mémoire, avec OS/Blitter modélisés, alternance des deux buffers physiques et absence de Swap implicite.
- **544 vérifications G5-P5ai PASS** pour la régression exacte du relais Clear.
- **119 signatures AMOS préservées**, neuf liens privés/publics rebasés et routage du vrai Open conservé.
- **Dix familles historiques 64 objets toujours BLOCKED_PUBLIC_128**, résultat attendu du contrôle négatif, et fichiers protégés inchangés.
- Image HUNK **RAM seulement** : **273 928 octets / 318 sections AP20**, SHA256 `6833d3c3a9edfae1aca6e2fce1b478a3898a641b1df7dd6e4b2892a0c64d5efd`.

[CI politique CPU/chemins 48378327823 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48378327823). Le test Python de syntaxe et les contrôles d'intégrité des ressources S3a.2 sont réussis. Aucun fichier `dist/`, `tests/current/`, `tests/passed/` ou archive n'a été changé.

## Limites / suite

**NON INSTALLABLE.** Le raccordement n'active pas l'API sous WinUAE : vrai Open/End 128 encore non unifiés, le témoin Rjsr P5ah non qualifié sous AMOS Runtime/Compiler, et les dix consommateurs historiques 64 objets non remplacés. Aucune preuve de sérialisation OS ni de quiescence physique DMA.

**Gate A intégrale, Gate B AMOS Runtime, Gate C véritable AMOS Compiler, Gate D matériel Amiga : NON EXÉCUTÉES.** Les tests MC68020 autonomes et les modèles de dispatcher ne remplacent pas ces Gates. `dist/AMOSPro_AGA.Lib` alpha.14 et `dist/AMOSPro_AGA_LAST_GOOD.Lib` demeurent inchangées ; aucun ASC/ABK nouveau, aucune reprise de la campagne Sprite, aucune promotion.

Suite : unifier Open/End et les autres familles publiques 64 sur l'unique propriétaire P5k/B8, puis qualifier une candidate installable lors du jalon autorisé.
