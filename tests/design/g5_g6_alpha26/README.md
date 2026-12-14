# G5/G6 alpha.26 : banc transversal de preparation (NON ACTIF)

**14/12/2026 : document historique de préparation (NON ACTIF).** Le [banc de campagne actif alpha.26](../../current/G5_G6_ALPHA26.asc) et [son README](../../current/README.md) remplacent ce brouillon. La Lib alpha.26 a été activée après autorisation expresse ; ce dossier conserve la préparation, les attendus et les limites, sans deuxième ASC de test actif ni Lib alternative. **Gates B/C/D alpha.26 NON EXÉCUTÉES.**

## Origine et identites

- Source AMOS : derivee de `tests/current/G6_TRANSVERSAL.asc` alpha.25 V2 (16929 octets, SHA256 `bad72da5dc8ac53c69c13e6b594bf41df4505d9e73554816ae77d867d89b2f7f`), en preservant sa logique deja testee d'ecran, Sprite, RGB24, Swap, nettoyage et journal persistant.
- Diagnostiques `D25` d'introspection de champs internes SUPPRIMES : leurs offsets alpha.25 ne sont **pas** une preuve pour alpha.26. Aucun nouvel offset OS/AMOS n'est suppose. Les observables restent les fonctions publiques, les journaux et la verification visuelle.
- Cible exacte, **non installee** : preview nommee `0.15.0-alpha.26`, 201184 octets, SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be`. Parent source AP20 P2e SHA256 `0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe`.
- Banque Sprite preexistante `tests/current/AGSP_HOTSPOT_TEST.ABK`, 8308 octets SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`. Aucun remplacement de l'ABK.

## Scenario unique B / C prepare

WinUAE PAL AGA 68030, cycle exact, JIT OFF. Au moment d'une **future activation explicitement autorisee**, placer une copie de l'ABK dans le repertoire de travail AMOS et verifier les banques **24 et 29 libres**. Aucun autre asset impose. L'ASC vise un volume **SYS: persistant et accessible en ecriture**, pas une assignation RAM: ; adapter seulement `_LOGROOT$` si besoin.

Pour **320x256x256** puis **352x288x256** : ouvrir l'ecran prive et Double Buffer ; dessiner/capturer un Bob 16x16 dans AGBO 24, charger la banque Sprite 29, etablir Copper RGB24 avec ligne locale 256 sur le second mode, activer les Sprites 17/18, obtenir le refus attendu de Copper Off avec Sprites actifs, creer 64 Bobs persistants (1..64), les deplacer pendant trois frames en controlant `Aga X Bob` et `Aga I Bob`, `Aga Bob Update`, `Aga Swap` (retry borne), Sprite Off puis Copper Off, Bob Off, Sprite Bank Free, Close, retour a AMOS. Les deux pages sont exposees a la suite des six Swaps ; aucun Swap ne suit un Update refuse.

**Compteurs attendus par lancement entier (si aucune erreur)** : `MODE_OK 2`, `OPENED 2`, `CLOSED 2`, `CLOSE_RETURNED 2`, `SWAPS 6`, `OFF_REFUSED 2`, `BOBS_CREATED 128`, `BOB_MOVES 384`, `UPDATES 6`, `RESULT 1`, `ERR 0`, `CLEAN_ERR 0`, `VERDICT PASS`. Ce sont des **attendus de logique source**, pas des mesures obtenues sur Amiga. La validation des pixels, du clipping, des palettes et du jitter exige des observations/captures independantes.

Le banc ne provoque **pas** de remplacment ABA de banque en Runtime : c'est une sequence destructive sensible a construire avec un contrat de reprise/Dirty explicitement verifie. Son absence interdit de qualifier le chemin ABA reel par ce seul ASC. Le refus du Bob 65 n'est pas formule comme une condition AMOS tant que l'API **instruction sans valeur retour** ne fournit pas un oracle fiable ; il reste teste par la Gate A MC68020.

## Gate B / Gate C, uniquement apres accord de bascule

1. Verifier **hors programme** le SHA de la `dist/AMOSPro_AGA.Lib` cible *et de la copie effectivement installee*, le reimport ASCII et l'ABK. La chaine `EXPECTED LIB SHA256` dans le programme n'est pas une mesure de la Lib.
2. Runtime sous WinUAE / AMOS Professional : journal `SYS:G5G6_A26_RUNTIME.TXT`, `PRG_STATE=1`, captures des deux modes, derniere etape si FAIL.
3. Construire un **nouvel executable** avec AMOS Compiler sur le meme ASC et la meme Lib, puis le lancer : journal `SYS:G5G6_A26_COMPILED.TXT`, `PRG_STATE=-1`. Une preuve Runtime n'est pas une Gate C.
4. Si `SYS:` n'est pas un volume persistant, modifier `_LOGROOT$` avant import/compilation et consigner le chemin ; conserver les logs et captures avant tout reset.

Le mode strict `PRG_STATE=0` aurait `G5G6_A26_INTERPRETED.TXT`, distinct des deux autres mais **n'est pas exige par cette campagne**. Mesures Chip/Fast P0/P1/P2/P3 issues du banc G6 V2, utiles seulement dans ce contexte ; aucune conclusion de fuite en un passage.

**Protections :** ne pas modifier `dist/AMOSPro_AGA.Lib` alpha.25 ni `LAST_GOOD`, `tests/current/G6_TRANSVERSAL.asc`, `tests/passed/` ou l'ABK lors de la preparation. La [fiche de qualification](../../../docs/G5_G6_ALPHA26_GATE_BC_PREPARATION_2026-12-13.md) et les [regles sources](../../../EXTENSION_SOURCE_RULES.md) font autorite. CI preflight statique ne remplace jamais WinUAE/Compiler.
