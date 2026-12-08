# G5-P5l-b — B8 deux pages physiques et proprietaire partage pour 128 Bobs

**08/12/2026 — MC68020/68EC020 minimum. Tests CPU/AP20 cibles PASS. Aucun token public ou binaire installe modifie.**

## Sources et image exacte en RAM

- [Pont natif P5l-b](../tools/m19_g5_p5lb_two_page_bridge_emit.py) : reprend P5k/P5l-a sources exactes et incorpore le veritable [gestionnaire B8 Safe/WaitBlit](../tools/m19_b8_safe_lifecycle_emit.py) en suffixe, sans deuxieme table 128 Bobs.
- [Builder RAM AP20](../tools/build_m19_g5_p5lb_ap20_128_private_in_memory.py), [tests CPU](../tools/test_m19_g5_p5lb_two_page_cpu.py), [tests de liaison](../tools/test_m19_g5_p5lb_ap20_private_link.py), [workflow](../.github/workflows/m19-g5-p5lb-two-page-128.yml).
- Parent P5k exact : **205104 octets**, SHA256 **a1e27deda4d852eb475de7c1a97be67a57948f3cc30a8ee9f524220fe1e7d61a**.
- Candidate G5-P5l-b produite uniquement en RAM : **216212 octets**, SHA256 **44e8ad176f7497a9a72c9a79a9c7daaa11d4efed321ed02dd6cf5f27fd857565** ; **268 sections AP20**, groupe natif **263 = 20534 octets** dont 20500 octets source ; **PC16 maximal = 20560**. Les sections 0..262 sont BYTE EXACT ; le groupe 263 conserve le prefixe P5k. Stubs prives **264..267** (bind, capture, restore, retire_after_close). 118 noms/119 signatures et stubs publics conserves.

## Preuves CI

**[CI G5-P5l-b 48132591466 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48132591466)** sur le code exact [4896f687](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/4896f687b14afca3710ac0ed9242d1f847e07e3d) :

- **106 controles CPU MC68020 PASS**, deux placements (interpreted / compiled MODELISES), executant les vrais octets P5k/P5l-a/B8. Le Bob numero **128** est lie a la meme allocation P5d/P0f que P5k ; aucune seconde table d'objets. Les deux BitMaps sont captures/restaures pixel-exact, sans ecraser le front et sans Swap implicite. Cas de profondeur 8 et profondeur 4, 32 lignes, BPR 10 verifies. Taille par page determinee uniquement par **BytesPerRow × Rows × Depth**.
- Refus attendus PASS : proprietaire A5 etranger, double Bind, epoch ou pointeur de BitMap perime, B5 DIRTY/READY, Close alors que Screen est encore ouvert, absence de Safe, echec du deuxieme AllocMem (rollback du premier), double nettoyage. **Deux FreeMem B8 + un FreeMem P5d** apres vraie routine B7 Close et fin OS MODELEE.
- **58 tests historiques B8 page manager PASS** ; **36 tests historiques B8 Safe/WaitBlit/postclose PASS**.
- **21 controles de liaison AP20 PASS** sur les 216212 octets precis : HUNK/V2, 4 stubs RBSR prives, groupe 263 prefixe P5k, taille, PC16, table de tokens et signatures.
- **[Controle CPU/chemins 48132591657 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48132591657)**. L'audit des 10 consommateurs historiques 64-only confirme volontairement BLOCKED_PUBLIC_128.
- Correction du banc seulement : le fixture n'avait que 45 lignes alors que le premier oracle en supposait 256 ; le banc utilise maintenant les champs du veritable BitMap. La deuxieme allocation de simulation a ete eloignee du write-guard du fixture. Aucune modification du moteur B8 historique ni de garde geometrie native.

## Portee de la qualification et suite

Cycle prive : apres P5k boot et B5 IDLE, B8 alloue transactionnellement deux snapshots CPU MEMF_PUBLIC|MEMF_CLEAR, enregistre owner, Screen/DB, BitMap0/1 et epoch. Capture/Restore emploient SafePort et WaitBlit sources avant copie de la page physique non affichee. Apres **Close/End original reussi seulement**, le service postclose verifie Screen ferme, libere exactement les deux snapshots, puis P5d et P5l-a des-enregistrent l'unique proprietaire. Les epreuves OS, graphics.library et Blitter sont **MODELISEES** ; ni les timings DMA Amiga reel ni la fermeture publique ne sont certifies.

**Limites fermes :** P1e Bank Edit, P2d Auto Update, B8 Atomic Update/Clear et Close/End publics restent sur les chemins historiques 64 ou non relies. Le test du B7 Close natif avec fin OS MODELEE n'est PAS une Gate B, C ou D. **Gate A globale, Gate B AMOS Runtime, Gate C veritable AMOS Compiler et Gate D physique : NON EXECUTEES** pour cette candidate.

**Suite G5-P5l-c :** rebrancher P1e/P2d et Update/Clear sur les 128 enregistrements communs, lier les deux fonds B8 et le nettoyage public Close/End avec quiescence DMA prouvee, puis seulement presenter une candidate RAM groupant toutes les familles pour Gate A integrale et B/C.

**Inchanges :** Lib alpha.14 canonique, LAST_GOOD, ASC unique SPRITE_PUBLIC.asc, ABK, tests/passed et archives. Aucune campagne manuelle demandee.
