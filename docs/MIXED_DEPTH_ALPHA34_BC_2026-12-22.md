# Mixed Depth alpha.34 — clôture fonctionnelle B/C, 22/12/2026

Autorisation auteur : clôturer sur main, ne modifier ni la Lib active ni LAST_GOOD. Aucun changement natif, aucune promotion. MC68020 minimum.

## Identité et preuve

- Lib active alpha.34 : 216304 octets, SHA256 `9b0f23e649cc1d49fe6945137142440d2419dabe41e6e407691ae83996b74007`, blob `44b3f2810b09d47f885c55fde88a009cb09a294b`. [Activation Gate A](MIXED_DEPTH_ALPHA34_ACTIVATION_2026-12-22.md).
- LAST_GOOD alpha.28 : blob `99d6dd029f828e66bc14088e746a89d5f2405015`, inchangé.
- ASC fourni `MIXED_DEPTH_ALPHA34b.asc`, 7630 octets, SHA256 `78b4250cf1f7e2667d35dbc518905b317c3197bd9b1131270dba69e591945d6a`, blob `889d895df8ae4c1da392f6e9d3ec702e123cc1d9`. Octets exacts conservés sous [le nom canonique](../tests/current/MIXED_DEPTH_ALPHA34.asc), y compris espaces de fin de ligne et SOURCE_TAG d'origine. Le banc initial reste dans Git au commit `77ee90dee634593f1758c71f1264bbc9555dd126`.
- Diff : label CHECKPIXEL et 18 GOSUB renommés _CHECKPIXEL, casse Aga/and et espaces AMOS (dont If sans espace avant parenthèse). Après normalisation de ces différences, mêmes instructions, mêmes 18 sondes et mêmes critères PASS. Le préflight initial n'a pas détecté le label fautif ; régression ciblée ajoutée.

| Mode | Prg State | RESULT | ERR | STAGE | PIXELS | OPENED/CLOSED | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| [Runtime](evidence/MIXED_A34_RUNTIME_2026-12-22.TXT) | 1 | 1 | 0 | 2 | 18 | 6/6 | PASS |
| [Compiler](evidence/MIXED_A34_COMPILED_2026-12-22.TXT) | -1 | 1 | 0 | 2 | 18 | 6/6 | PASS |

Journaux originaux CRLF : Runtime 169 octets SHA256 `3ba456f30835d930e8190d2dcb20121aa79e7a8d620bfe5310c225cff8f9aa01` ; Compiler 170 octets SHA256 `feaa969622379a733c6f85fa13aa0a7a39794954849fad060e5a01e5a57bbab7`. Les deux terminent par GOT 14 / WANT 14.

## Portée

Gate A CPU ciblée PASS (2242 appels AGAPIC, 1080 scénarios privés AGBO, parcours intégrés 64 Bobs). B/C fonctionnelles PASS selon le test et les journaux fournis par l'auteur : AGAPIC 4 vers 8 plans opaque/masqué, Image Region et Draw, refus 8 vers 4 plans, Bobs Blit, Draw, Update, sélection de plans et préservation de destination lors des refus. Six fermetures explicites par mode. Aucun nouveau test WinUAE exécuté par l'assistant ; les logs ne qualifient ni performances, ni endurance, ni rendu visuel indépendant, ni matériel réel (D non testée). L'empreinte du binaire installé dans WinUAE n'est pas inscrite dans les logs ; association à alpha.34 selon le contexte de test auteur.

Les gardes du couple actif et les preuves historiques alpha.26 acceptent seulement l'alpha.34 exacte ; l'ancienne preuve alpha.26 demeure vérifiée sur ses octets historiques. Le chantier Mixed Depth est clos fonctionnellement, sans promotion LAST_GOOD.
