# G6 alpha.25 - mesure memoire corrigee V2, endurance suspendue

**Statut au 13/12/2026 : Runtime V2 PASS sous WinUAE** selon le journal fourni : deux modes, six Swaps, `RESULT 1 ERR 0 CLEAN_ERR 0`, `MEM TOTAL_DELTA CHIP 0 FAST 0` et `MEM AGA_WINDOW_DELTA CHIP 0 FAST 0`. Aucune baisse persistante detectee sur cette execution. **L'auteur ne demande PAS un Compiler V2 ni l'endurance.** V1 B/C historiques restent PASS. La Lib alpha.25 est inchangee.

## Pourquoi corriger le V1

Le V1 mesurait la Fast avant l'ouverture du fichier de diagnostic `RAM:` et apres la destruction des ecrans mais **avant la fermeture du fichier**. En Runtime, le journal contient de nombreux releves de listes Copper (environ 85 Ko de texte normalise), contre environ 4,5 Ko en Compiler. Fast libre V1 : Runtime 134850936 -> 134760232 (-90704 octets), Compiler 140424800 -> 140419352 (-5448). Ces nombres ne prouvent pas une fuite; ils comprennent la RAM prise par le journal et les buffers.

Le V1 valide B/C, ses logs et son ASC exact sont figes dans le commit [d281c8d](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d281c8d5da41870752109589ad6252dbc54cc17d/tests/current/G6_TRANSVERSAL.asc). Le V2 conserve les operations RGB24/Sprite/Bob/Swap/Close du test.

## Banc V2 : captures et interpretation

- Cible : `dist/AMOSPro_AGA.Lib`, 0.15.0-alpha.25, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`.
- ASC : `tests/current/G6_TRANSVERSAL.asc`, `SOURCE_TAG G6_ALPHA25_RGB24_V2`.
- Journal **sur volume persistant** par defaut `SYS:G6_A25M_RUNTIME.TXT` ou `SYS:G6_A25M_COMPILED.TXT`. `SYS:` doit etre accessible en ecriture et ne pas resoudre vers un disque RAM; adapter `_LOGROOT$` si necessaire. Le banc n'utilise plus `RAM:` pour ses journaux.
- **P0 - `MEM PRE_LOG_OPEN`** : apres initialisation et preparation du chemin ABK, avant ouverture du fichier.
- **P1 - `MEM PRE_AGA LOG_OPEN`** : apres ouverture du journal et controles initiaux, juste avant le premier `Aga Screen Open`; validite `MEM AGA_WINDOW_VALID 1`.
- **P2 - `MEM POST_AGA LOG_OPEN`** : nettoyage des deux ecrans et banques acheve, fichier toujours ouvert.
- **P3 - `MEM POST_LOG_CLOSE`** : juste apres le premier `Close`, avant `Append` sur le meme fichier. La capture P3 est ajoutee au journal ensuite, pour ne pas inclure l'ouverture `Append` dans le releve.

Comparer P3-P0 (`MEM TOTAL_DELTA`, avec fichier ferme dans les deux cas) et P2-P1 (`MEM AGA_WINDOW_DELTA`, fichier ouvert dans les deux cas). Les valeurs sont des *variations de memoire libre* : un signe negatif signifie de la RAM en moins. La premiere paire inclut d'eventuelles allocations du systeme de fichiers ou d'AMOS; la seconde peut encore inclure les buffers de journal en croissance. Aucune des deux ne suffit seule a attribuer une fuite a la Lib.

## Sequence d'essai V2 (protocole historique conserve)

1. Installer et verifier le SHA de la Lib alpha.25 reelle. WinUAE AGA PAL 68030, cycle exact, JIT OFF pour reproduire le test precedent. Banques 24 et 29 libres; ABK placee a cote du source et de l'executable.
2. Modifier `_LOGROOT$="SYS:"` uniquement si ce volume n'est pas un disque persistant accessible en ecriture. `Open Out` doit reussir; `Append` et son `Close` doivent reussir egalement. L'erreur `MEM WITNESS LOG FAILED` invalide le temoin post-fermeture, meme si le rendu est PASS.
3. `Project -> Merge ASCII` du V2, lancer **une fois** en Runtime. Conserver le fichier complet `G6_A25M_RUNTIME.TXT` et les messages console.
4. **Ne pas demander de test Compiler V2** : non requis apres le PASS Runtime. Le fichier `G6_A25M_COMPILED.TXT` est reserve a une eventuelle campagne future distincte. Le binaire V1 a deja passe sa propre Gate C historique.
5. Pour chaque mode, verifier `RESULT 1 / ERR 0 / CLEAN_ERR 0`, `OPENED 2 / CLOSED 2 / SWAPS 6 / OFF_REFUSED 2`, les quatre points et les deux deltas. Relever les erreurs disque et la configuration.

**Endurance suspendue par choix de l'auteur** apres le bilan Runtime nul. Aucune fuite detectee dans ce scenario, mais ce resultat n'est pas une preuve d'absence de fuite dans toutes les sequences ou configurations. Toute reprise exige une demande distincte.

La Gate B V2 est documentee, la Gate C V2 n'est pas executee ni requise. Gate D physique non testee. `LAST_GOOD` protegee.
