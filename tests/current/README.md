# Alpha.15 — M19 S3a.3 — campagne de TEST active

Candidate activée sur main avec autorisation auteur « GO », 05/12/2026. [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47542253861) sur la source exacte `ceb10eb4df15079e39fcce9c43a0ffcaa4178cd6` ; [reçu de livraison PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47544516058/job/145750003455), 181 blocs recomposés, SHA256 et blobs vérifiés. [Contrat](../../docs/M19_S3A3_EXCLUSIVE_INTEGRATION_CONTRACT.md) · [campagne complète](../../docs/M19_S3A3_ALPHA15_NATIVE_CAMPAIGN.md). B/C/visuel alpha.14 historiques, aucune Gate B/C/D alpha.15 obtenue.

- [Lib active](../../dist/AMOSPro_AGA.Lib) : 244288 octets, SHA256 `c7f0bd6ebaa159a9e051cb600bbf32be981f8dba937696c233a368c265fbe6eb`, blob `97f58878f6531250d540e4e6927e86e30796a8a0`.
- [SPRITE_PUBLIC.asc](SPRITE_PUBLIC.asc) : unique ASC actif corrigé, 31418 octets, SHA256 `6d0ed6148ea0a656c80070f6c174c2fac2b8159a57d6daeafc803f7c520a1b37`, blob `cd10cd285ad857bae5b9bd2bc74169213b510c4b`.
- [AGSP_HOTSPOT_TEST.ABK](AGSP_HOTSPOT_TEST.ABK) : **inchangée et obligatoire**, 8308 octets (charge 8288), SHA256 `b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0`, blob `5ad12021ff9dda32dd23b1ffe15695dc1abd43b6`.

**Correctif ASC du 05/12/2026 :** erreur de syntaxe AMOS constatée ligne 1185, deux instructions Print jointes par un `\n` littéral. Un seul séparateur remplacé par LF ; générateur et garde preflight corrigés. Lib/ABK/LAST_GOOD identiques. Ancien reçu ASC cc368a5c3fb1f64a6a1e17bfc7fd0a7b4507472e conservé comme preuve historique, non utilisable. B/C à reprendre avec l'ASC corrigé.

Installer uniquement cette Lib, vérifier le SHA, relancer AMOS et réimporter le nouvel ASC par **Merge ASCII** ; ABK dans le même dossier. Banques 24 et 29 libres, une banque scratch 100..255. WinUAE AGA PAL 68030/JIT ON, 320x256x256 ; lancer Runtime (PRG_STATE 1), puis **recompiler** et lancer le vrai exécutable Compiler (PRG_STATE -1). Noter CPU/JIT et version graphics.library. Le mode strict interprété (0) et D physique sont distincts.

La campagne classique reste celle de l'alpha.14 : CHANNEL_OK 216, PTR_OK 3, PTR_SKIP 0, PTR_REF 9, PTR_MIX_OK 3, PTR_MIX_SKIP 0, SS_OK 64, SB_OK 28, REFUSE_OK 19, BYTE_OK 8288, VIS_OK 35. Les refus POINTER_CONTEXT_REFUSED ne valent pas PASS du septième canal.

Phase exclusive, largeurs 16/32/64 : huit simples (neuvième refusé), animation/Flip/DB/Bobs/Swap, réarmement après Off des deux bas, focus AMOS pendant 150 VBL sans appel AGA puis retour, quatre attachés (cinquième refusé), fermeture avec objets actifs et restitution du pointeur. Compteurs supplémentaires EX8 3 EX4 3 EX_DB 12 EX_REARM 3 EX_FOCUS 3 EX_CLOSE 3 EX_VIS 12. Attendus RESULT 1 ERR 0 CLEAN_ERR 0 CLOSE_RETURNED 1 et confirmation visuelle ; noter le premier stage/code d'échec. Pas de retry aveugle après état incertain -211.

Conserver RAM:M19_S3A3_RUNTIME.TXT et RAM:M19_S3A3_COMPILED.TXT, ainsi que captures visuelles. Focus passif, timing DMA, benchmark 68020 et D physique restent à qualifier. LAST_GOOD P2d-L2b protégée, aucune promotion automatique. CI post-activation à constater.
