# M21 G5B3c2 — alpha.59G5B3C2 source

Contrat [audit](M21_G5B3C2_BOB_AUTO_UPDATE_AUDIT_2027-01-01.md) approuvé explicitement par l'auteur le 01/01/2027. Base main 3d55d6005bbccab72f654d304edf37db9216f132, alpha.58G5B3C1 active 271948 o, SHA256 ba19b344ad0b7af4e2207c14d8380c6cb735cd13e978c2674d461f7f2495c319. MC68020, 126 noms / 127 signatures / 283 AP20.

- [Source](../src/native/m21/M21_G5B3C2_AUTO_UPDATE_MC68020.s) : mode owner-local à +8324 et masque de fraîcheur par page à +8328. Initialisation implicite MEMF_CLEAR ; retraite propriétaire inchangée. Setter uniquement PF1 DB Safe CLEAN, modes 0/1. Auto Swap réutilise une image READY préparée le tour courant ; READY ancien appelle Update. CLEAN sans slot actif ne compose pas. Echec préparation : aucune publication. Effacer le bit consommé si parité bascule, y compris retour 0 tardif ; conserver sur refus inchangé. Mode 0 ne suit pas la fraîcheur, le setter remet le masque à zéro : préserver le chemin historique. Mode 1 PF2 sélectionné refusé avant mutation ; PF2 initial dirty présenté par Swap historique. Aucune nouvelle allocation spécifique au mode, aucun DMA direct.
- [Builder](../tools/build_m21_g5b3c2_in_memory.py) : parent alpha.58 exact, 5 routes + 2 immédiats owner (8324 -> 8332), append groupe 280, préfixe 54052 o strict, autres groupes/tokens intacts, PC16 et taille MAX_UNIT_BYTES vérifiés à la construction, Lib_Empty finaux et mapping Compiler Yes/No statiques. Candidate construite en mémoire uniquement ; taille/SHA à relever en CI.
- [Oracle CPU](../tools/test_m21_g5b3c2_cpu.py) : 12 paires layout/depth, pixels PF1 des deux pages, modes invalides, PF2, 8 déplacements, Flip/planes, absence de double Update, restauration Off, décor, échec snapshot/poison, refus Safe et retour tardif après parité (injections synthétiques au point d'appel Swap, distinctes d'une preuve OS réelle). Régressions collision, Flip, Planes, ordre/clip, render, Bobs, Bank Free, Mask, Scroll et Open/Close. La CI seule exécutera VASM et les modèles CPU, indisponibles localement.
- [ASC prototype](../tests/proto/m21_g5b3c2/M21_G5B3C2_AUTO_UPDATE.asc) : 4 cas, 4 slots, 24 refus, 32 swaps d'animation, 8 pixels fond rétabli, 64 swaps totaux, 4 closes ; alternance deux fonds, PF2 statique, Draw/Update explicite, Clear/décor/Swap, Off. Test visuel indispensable pendant le déplacement. Journaux RAM:M21_G5B3C2_RUNTIME.TXT et RAM:M21_G5B3C2_COMPILED.TXT (Compiler **sans Include Error Messages**). Ne pas installer sur alpha.58, ni remplacer le banc actif.

## Statut initial

Préflight ASC strict PASS, syntaxe Python et 9 self-tests CPU-policy PASS localement. [Workflow Gate A](../.github/workflows/m21-g5b3c2-source.yml) à exécuter sur main, aucun SHA candidat ni PASS native avant preuve. B/C/D non exécutées. LAST_GOOD, Lib active, banc actuel, Mixed Depth et archives protégés ; activation distincte seulement après CI et nouvel accord auteur.

## Gate A ciblée — PASS

[CI native source 53126596808](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53126596808), commit source `8ddb8083d211f5e8bf44881389b73369ac9cccff`. Deux constructions MC68020 bit-identiques, parent alpha.58 reconstruite byte-exact. Candidate **0.15.0-alpha.59G5B3C2**, **272340 octets** (+392), SHA256 `fd0775cf134623001756c5fbd77d53d940d3c3e7d7b71323a6fb109b4f935481`. Groupe 280 : 54442 octets (+390), réserve brute 11092. 126 noms / 127 signatures / 283 AP20 ; cinq destinations nouvelles (offsets décimaux) : Swap 54270, Draw 54106, Clear 54116, Update 54126, Auto Update 54052. Préfixe et deux immédiats owner validés, PC16/mapping Compiler/politique CPU PASS.

G5B3c2 : 12 paires layout/depth PASS ; collision 12, Flip 12, Planes 32, ordre/clip 8, rendu 8, objets 8, Bank Free 8, masques 32. Scroll 208 trames IRQ, 32 Open/Close, 8 cycles AP20 et 400 fields/200 swaps PASS. Refus Safe et retour tardif testés par injection synthétique ; pas de preuve native réelle de ces deux scénarios ni timing cycle-exact. CI source globale 22/23 PASS, seul workflow documentaire en échec (taille roadmap), puis correction documentaire indépendante : [CI 53126838341](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53126838341) PASS après condensation roadmap (limite 9000 caractères).

B/C/D NON TESTÉES. La candidate n'est pas activée et aucun second binaire n'est versionné. Lib active alpha.58, LAST_GOOD, banc courant et archives intacts. NEXT : accord auteur distinct avant bascule TEST et reconstruction/reçu exact ; aucune promotion.

ASC prototype SHA256 `15a9d3c4faf30bb58bd52d05f82bb55cdebce4739479c31e083b19771641c7d9`.

## Activation TEST — accord auteur 01/01/2027

**01/01/2027 — alpha.59G5B3C2 TEST active (accord auteur).** Gate A source [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53126596808), reçu exact [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53127460998) ; 272340 o, SHA256 `fd0775cf134623001756c5fbd77d53d940d3c3e7d7b71323a6fb109b4f935481`, blob `c802c470c79d9ee226c0545357d4e8d641953388`, 126 noms / 127 signatures / 283 AP20. G5B3c1 validé archivé byte-exact. LAST_GOOD alpha.28, Mixed Depth et archives existantes intacts. ASC unique `M21_G5B3C2_AUTO_UPDATE.asc` ; Runtime et Compiler sans Include Error Messages, B/C/visuel/D à établir. CI post-bascule 27/27 PASS ([commit 68a0dfe8fb5826ba2fe463bcb4f4faa3959372ce](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/68a0dfe8fb5826ba2fe463bcb4f4faa3959372ce), [G5B3c2 CPU](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/53127846219)). [Preuves](M21_G5B3C2_BOB_AUTO_UPDATE_2027-01-01.md).


## Clôture B/C fonctionnelle — 01/01/2027

Auteur : « ras », accord d'enregistrer les résultats et auditer le reste G5.
Deux journaux bruts CRLF, même SOURCE_TAG M21_G5B3C2_V1 et VERSION
0.15.0-alpha.59G5B3C2 ; CPU_ATTNFLAGS 32823 ; Runtime Prg State 1 et
Compiler Prg State -1 (protocole sans Include Error Messages, option
effective non lisible dans le journal).

- [Runtime](evidence/M21_G5B3C2_RUNTIME_2027-01-01.TXT), 268 octets SHA256
  `f53b67ce5a804ab2a7594d121fa278b05a83d2eb04c991b0c68807625e51e673`.
- [Compiler](evidence/M21_G5B3C2_COMPILED_2027-01-01.TXT), 269 octets SHA256
  `843afca482bd267e7d1f0c23b9f07af49f26a62f468e0570ecf4a2aed9af6f26`.

| Critère | Runtime | Compiler |
|---|---:|---:|
| RESULT / ERR / STAGE / PASS | 1 / 0 / 50 / 5 | 1 / 0 / 50 / 5 |
| CASES / SLOTS / REFUSALS | 4 / 4 / 24 | 4 / 4 / 24 |
| AUTO / PIXELS / SWAPS | 32 / 8 / 64 | 32 / 8 / 64 |
| CLOSE_RETURNED | 4 | 4 |
| CHIP_DELTA / FAST_DELTA | 0 / 0 | 0 / 0 |
| VERDICT | PASS | PASS |

Vidéo auteur 15,4 s, inspection d'images échantillonnées ~1 s :
Bob jaune, fonds alternés, PF2 bleu pendant les phases de rendu et
retour Workbench. Aucune corruption observée sur ces images ; RAS
auteur. Ce n'est pas une analyse image par image. Vidéo non versionnée.
D physique, strict0, configuration exacte CPU/fréquence/JIT, SHA en
RAM, endurance, timing et qualification de tous les modes hors banc
non établis. Gate A post-bascule 27/27 PASS ; B/C et visuel PASS.
G5B3c2 clos fonctionnellement, Lib active reste TEST. LAST_GOOD,
banc courant et archives intacts. [Audit G5 restant](M21_G5_REMAINING_ROUTES_AUDIT_2027-01-01.md).
