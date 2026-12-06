# M19 S3a.3 — P18 : vrai lien AP20 v15 du proprietaire Copper OS (prive)

**06/12/2026 — P18 CI PASS, IMAGE AP20 SOURCE-LINKED NON INSTALLABLE.**

## Objectif et modification reelle

Inscrire le moteur dual-UCopList dans la vraie chaine AP20 v15 a partir du checkpoint source v14 authentifie, sans greffer un binaire desassemble ni ecraser la Lib. Builder : [`tools/build_m19_s3a3_p18_os_owner_ap20_in_memory.py`](../tools/build_m19_s3a3_p18_os_owner_ap20_in_memory.py).

- ROOT/REG/CHECK v15 produits par les emetteurs source existants. ROOT nomme 2136 octets, tag `$000f0858`, slot proprietaire reserve +2076.
- Les trois variantes backend 16/32/64 sont reconstruites depuis les originaux authentifies, avec le seul overlay de garde 84 octets pour UCL A12 + B12 + contexte P2 60. Une B/P2 vivante empeche le retrait de A.
- L'OWNER est lie depuis la source d'origine authentifiee, avec sa verification de tag **v15** corrigee localement dans le variant opt-in. Les actions 3 (UCL B), 4 (demande Intuition) et 5 (controle CPU LOF fusionnee) et les vrais P4/P2 sont inclus dans la meme LIFE.
- Une entree **CORE privee** `s3x_p18_private_os_owner_entry` pointe sur `AGSP_S3A3_OWNER` par RBSR AP20. Aucun token ni commande AMOS publique ne la reference. Les anciennes cibles RBSR rebasees restent les seules modifications autorisees dans le CORE prefixe.
- `P2_RETIRE` reste a **0** ; aucune nouvelle permission de liberation DMA, aucun RC1 public ni publication validee.

## Resultat execute

[**CI P18 47667384670 PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47667384670) sur `main` avec VASM source epingle `8b85ef6eb7d257bf29a56ddc63cf2be20a317256` et CPU minimum MC68020 :

| Verification | Valeur |
| --- | --- |
| Checkpoint v14 source exact | SHA256 `5386a0d04968343b57ef32dfcfe92d9cf989185d6397cc3ed29626f0b7de4ce5` |
| P14 parent v15 AP20 | SHA256 `dc2f051857bfc1b8814e51b68ca6f2f9d67e4d1dd06eedea11a34852ab610993` |
| Image P18 v15 AP20 | **221428 octets**, SHA256 `223ec3538da0b1af7bdb7d49e43e257ade5dc6a2d61462f684daaee516945c9c` |
| Unites alterees depuis v14 | 142, 143, 194 (ROOT schema + LIFE + Sprite v15) |
| Table / tokens publics | 249 entrees, byte-identiques aux parents testes |
| CORE libre | 42 octets |
| LIFE libre | 24028 octets |
| Maximum de deplacement PC16 | 3658 |
| Trampoline prive CORE | offset 65484 |
| Proprietaire OS dans LIFE | offset 36854 |
| API publique / DMA | Non raccordees / non prouve |
| `installable` / `gate_A_complete` | `false` / `false` |

La premiere tentative [CI 47666881118](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47666881118) a compile et audite l'image AP20 mais echoue sur la comparaison CORE octet a octet apres relocalisation des cibles RBSR. Le test a ete corrige pour neutraliser exclusivement les mots destinations de ces RBSR authentifies, et la CI ci-dessus est PASS.

Les suites precedentes 26/26 CPU MC68020 de la LOF, 38/38 de garde de retraite sont des tests du module opt-in independant : **elles ne constituent pas une Gate A integrale du binaire P18**, ni Gate B WinUAE Runtime, Gate C AMOS Compiler ou Gate D Amiga physique.

## Protections et prochaine modification

`dist/AMOSPro_AGA.Lib` alpha.17 reste a 245660 octets, SHA256 `5469476eee75b7b36a6104de333beb2392b74dcf3cf1c0638ee736f1085e4d94`, **B FAIL -206**. `dist/AMOSPro_AGA_LAST_GOOD.Lib` protegee, ASC actif, ABK et tests passes non modifies. Seule branche `main`, aucune release, aucun binaire active.

**Suite :** relier la mutation publique et `AGSP_S3A3_FRAME` aux actions 3/4/5, avec preuve de selection LOF et commit coherent de front/generation/READY/reçus, sans FreeMem ni ecrasement d'un buffer DMA potentiellement lu. Une demande Intuition positive ne suffit pas a accorder le RC1 public. Ensuite seulement qualifier une candidate AP20 exacte (Gate A), puis Runtime WinUAE (Gate B).
