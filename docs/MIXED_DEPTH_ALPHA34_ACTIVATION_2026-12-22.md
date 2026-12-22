# Activation TEST alpha.34 — 22/12/2026

**Suivi :** [clôture B/C alpha.34](MIXED_DEPTH_ALPHA34_BC_2026-12-22.md) avec banc corrigé exact. Les détails ci-dessous décrivent l’activation initiale.

Autorisation explicite auteur : activer la nouvelle version et le banc sur main, ne pas toucher LAST_GOOD. MC68020 minimum. Aucun sous-agent, aucune publication publique ou promotion.

- Test Lib : 216304 octets, SHA256 `9b0f23e649cc1d49fe6945137142440d2419dabe41e6e407691ae83996b74007`, blob `44b3f2810b09d47f885c55fde88a009cb09a294b`. 121 noms / 122 signatures / 270 AP20.
- Source candidate testée CPU : SHA256 `c61b05f3dbc47987aea7fdd6b1c13dfb673a78e095aed9607447e848154fffcf`. Seul le titre AP20 passe d'alpha.30 à alpha.34 ; les tokens et les unités sont byte-exact. Reconstruction deux fois : PASS.
- Builder : `tools/build_mixed_depth_release.py` (parent alpha.28 protégé, reconstruction alpha.30 via VASM MC68020, puis stages mixtes AGAPIC / AGBO). Historique alpha.30 figé à `75aed51fd756032131ae024ec723d8642b30916f`.
- Gate A ciblée : 2242 appels AGAPIC, 1080 scénarios privés AGBO, parcours intégrés 64 Bobs Draw/Update et Blit sur deux placements. Refus source > destination, clipping, masques, plans supplémentaires. Tests CPU/modèle ; pas de preuve WinUAE.
- Banc unique `tests/current/MIXED_DEPTH_ALPHA34.asc` SHA256 `93c91ee5622ced52c0d1d26c812bd98bd69412ff542400a8a17095adcc5de910`, blob `b674e132bbc284ac2a8a7bfae923c0e661197978`. Préflight AMOS strict, blocs et contrat journal : PASS. Six écrans, 18 captures exactes attendues. Aucune ABK externe.
- LAST_GOOD alpha.28, 203680 octets, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`, blob `99d6dd029f828e66bc14088e746a89d5f2405015` : inchangé.
- Ancien banc LQ_ALPHA30.asc exact dans l'historique main, non classé PASS.
- B Runtime / C Compiler / D matériel : NON TESTÉES. Prochaine action : auteur exécute le même ASC en interprété puis compilé, transmet les journaux RAM: (voir tests/current/README.md).
