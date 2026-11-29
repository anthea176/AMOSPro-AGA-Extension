# Reprise actuelle — AMOSPro AGA Extension

**29/11/2026 — S2k P3 Gate A complète PASS ; préparation de la candidate de TEST alpha.9 autorisée (« ok finis va y »).** [CI 46308002437](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46308002437), 18 suites + agrégateur, commit `b7be8b64cba10c2eb1741a8d5551ec5d02fda554`, identité commune 175200o SHA256 `4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b`, blob `3cad03fe397d4ee3be7cdd6c386d847a03dee18c`. 2244 Sprite/Sprite + 2016 Sprite/Bob par layout, bridge Bob réel 26 PASS, régressions héritées 14 PASS. Modèles CPU, pas de B/C/D. [Campagne prototype](../tests/proto/sprite_s2k_collision/README.md) : même ABK AGSP exacte ; Bob créé en RAM, contrôle des deux modes, limites et Erase. Préflight et reçu de livraison en qualification ; le blob Lib qualifié n'est pas encore présent sur GitHub, aucune bascule avant récupération/vérification des octets. Alpha.8 / ASC / ABK / LAST_GOOD inchangés.

**29/11/2026 — S2k-P3 : qualification intégrale CPU préparée, sans bascule.** La CI P2c corrigée [46307838048](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46307838048) est en cours au relevé. La nouvelle CI enchaîne automatiquement 14 régressions héritées de S2j uniquement après les 4 jobs P2c PASS sur le même commit : lien double build, Bob réel, Sprite/Sprite et mixte sur deux modèles, puis ergonomie/playfield/priorité, legacy, AGAPIC, Pattern, SafePort, BOBS, capture, chaîne IFF/DB/Swap, édition et géométrie. Adaptation explicite des indices capture 158/160 et BOBS 239 dans les bancs ; les chemins historiques gardent leurs valeurs par défaut. Agrégateur de 18 reçus JSON épinglés à l'image exacte 175200o SHA256 `4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b`, blob `3cad03fe397d4ee3be7cdd6c386d847a03dee18c`, et aux quatre empreintes Lib active/ASC/ABK/LAST_GOOD. La phase P3 est bloquée si P2c échoue ; aucun PASS anticipé. ASC/ABK alpha.8 servent uniquement de témoins de protection, pas de nouvelle campagne collision. Les callbacks du modèle mixte public restent simulés séparément du bridge Bob réel ; pas de preuve B/C/D. Aucun nouveau binaire ni ASC de distribution, ni promotion.

**29/11/2026 — S2k-P2c première qualification : link PASS, mixte FAIL sur les bancs.** [CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46302202731) : double reconstruction alpha.9 source-only 175200o SHA256 `4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b`, blob `3cad03fe397d4ee3be7cdd6c386d847a03dee18c` ; 118 noms/119 signatures/248 AP20, UNIT142 65062o, Sprite UNIT193 28208o, BOBS UNIT239 63322o, marge 2212o, PC16 max 3658, Rbsr interne 310o et 16694o avec réserve 16 Kio. Sprite/Sprite 2244 PASS par layout ; intégrité, politique CPU et docs PASS. Bob réel FAIL au premier resolve : fixture historique 65x45 contre 320x256 exigé par le contrat mixte. Correction limitée au banc : géométrie State 320x256 uniquement pendant la lecture, restauration systématique et refus explicite 65x45. Les deux modèles publics ont franchi les comparaisons d'orientations, masques et limites puis FAIL sur callback MODE lors d'un ID inactif : le modèle exigeait 17 au lieu de vérifier l'ID demandé et retourner mode 0 hors slot actif, comme P2b. Correction du modèle sans retirer le refus d'identité. Aucun changement aux sources natives ou au builder ; empreinte attendue identique. Nouveau run à relever avant de conclure P2c. Alpha.8 / ASC / ABK / LAST_GOOD intacts.

**29/11/2026 — S2k-P2b PASS, P2c source-only engagé après accord auteur « va y c est finis ».** [CI Bob corrigée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46301388457) : 240 résolutions, 1440 collisions mixtes, 108 refus, code privé 2200o SHA256 `3f7ce85ab2654318fb9b7d5e46aac5b34a5ffe98e97f1ebe4311366220364447`. [Liaison AP20 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46300701177). [Source P2c](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/2ee2ec5650358914f7b1a87b80146ec9658a7150) : wrapper Sprite/Bob sous emprunt v10, bridge BOBS avec callbacks résolus au runtime depuis les sources exactes, déplacement intégral de l'île Sprite devant BOBS, remappage des tokens/GetP/stubs et Rbsr de queue, objectif 118 noms/119 signatures/248 AP20 et réserve Sprite 16 Kio. [Builder](../tools/build_m19_s2k_mixed_in_memory.py) et [CI ciblée](../.github/workflows/m19-s2k-mixed-gate-a.yml) : lien double build, bridge Bob réel sur fixture P2d, API mixte sur modèle Sprite avec callbacks Bob modélisés et régression Sprite/Sprite. La qualification P2c et la régression intégrale P3 sur l'image exacte restent à établir. Adaptation rétrocompatible du banc Sprite aux indices AP20 remappés. MC68020+ ; alpha.8, test actif, ABK, LAST_GOOD et archives intacts. Pas d'activation, ni Gate B/C/D alpha.9.

**29/11/2026 — S2k-P2b : liaison AP20 PASS, banc Bob privé en correction.** [CI liaison](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46300701177) : `S2K_MIXED_LINK_PROBE_PASS 16 RELAYS 8`, offset Bob 60974o, réserve Sprite 16384o, PC16 stubs max 3658. [CI Bob](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46300231794) FAIL : premier accès d'écriture du descripteur à `0x901000` rejeté par le garde des plans graphiques hérité (`test_m5_generic.py:72`). Assemblage et paire active exacts PASS avant cet échec. Correction limitée au banc : scratch disjoint sous la zone des plans et garde dédié des 56 octets de sortie, sans désactiver le garde hérité ni modifier le résolveur natif. Nouveau run à relever ; ce diagnostic ne vaut pas PASS fonctionnel. P2c autorisé par l'auteur mais reste bloqué jusqu'à qualification du résolveur privé. Alpha.8, ASC/ABK, LAST_GOOD et archives inchangés ; aucune bascule.

**29/11/2026 — S2k-P2a intégrale PASS, P2b liaison privée en qualification.** [P2a Gate A](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46299687365) : link + Runtime CPU 2244 + Compiler CPU 2244 PASS, image source 172580o SHA256 `cd6f6281fa7bceef202b1bc892447317e51a472750e30945cf354974e7234de8`, Sprite 27950o, UNIT142 65062o, réserve 16 Kio vérifiée. Résolveur Bob privé `4cb2ac6`, [CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46300231794) à relever. Audit direct AMOS365 `3e8f53196b80cbb2e01342a89a3545d080bf0de4` : GRouB (+B.s 2600–2614) résout Rbsr sur 4o, LRouB (+APComp.s 2195–2206) conserve 4o, LRou4/LRou5 (2020–2093) ajoute si nécessaire un JMP absolu distant après les routines copiées. Pas d'expansion en JSR dans le code natif. Alpha.8 AP20 exact : BOBS UNIT202 61008o, Sprite UNIT235 26234o ; aucun FE31 interne aligné dans ses groupes. Nouveau [banc de liaison](../tools/test_m19_s2k_mixed_link_gate_a.py) : déplacement de l'île Sprite entière devant BOBS, remappage tokens/stubs/GetP, appel Rbsr de queue, offset Bob unsigned >32K, modèle CPU direct et relais sur 2 bases et réserve 16 Kio ; témoin Bob synthétique uniquement, résultats CI à relever. Le raccord mixte réel et Gate A complète restent à faire. Aucun changement Lib/ASC/ABK ni LAST_GOOD.

**29/11/2026 — S2k-P2b résolveur Bob privé engagé.** P2a Sprite/Sprite source-only sur `2132a8f`, [CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46299687365) à relever. Nouveau résolveur d'un Bob par P0f identité, P0j image Chip explicite et P2a hotspot source, puis relecture exacte du record, de l'image, du contexte P1c/P1d et du mode P2b. Masque AGBO original, bornes logiques, aucun variant ni allocation, publication atomique du descripteur P1 après contrôles. Banc privé MC68020 : véritables callbacks P0f/P0j/hotspot, contexte/flip modélisés, deux relocations, limites, masques/opaque, échecs, comparaison Sprite/Bob au noyau P1 et oracle ; CI à relever. **Raccordement public mixte inter-unités non réalisé** : résoudre la liaison AP20 sans adresse persistante, vérifier capacité BOBS et réserve Sprite, puis tests publics. Parent alpha.8 et LAST_GOOD intacts ; pas de Lib alpha.9 installable.

**29/11/2026 — S2k-P1 PASS, P2a Sprite/Sprite engagé.** [CI P1](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46297813561) : 2499 couples oracle, 576 comparaisons au raster S2j, 9996 tests CPU et 98 refus par adresse (2 relocations), noyau 1028o SHA256 `9b94a520a584b0b7bf2488a88e58cb58d03394425a3d2735a091cb75377c7019`. Parent alpha.8 exact reconstruit, correction garde source editable [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46297813582). P2a : adaptateur du reçu Sprite courant v10 sous emprunt unique, `Aga Sprite Col` dans un banc AP20 source-only (pas la candidate complète alpha.9). Clés dx/dy et masques publiés, origine signée et cache original ; aucune lecture DMA, stage, limite désirée, ni allocation. CI link/CPU Runtime/Compiler à relever. P2b Sprite/Bob reste à intégrer. Roadmap condensée selon garde 9000 caractères (échec documentaire précédent 46297813563). Aucun changement de Lib/ASC/ABK ni LAST_GOOD. [Détail](M19_S2K_COLLISIONS_0_15_0.md).

**29/11/2026 — S2k-P1, 0.15.0-alpha.9 : contrat public approuvé par l'auteur (« c est bon »).** `Aga Sprite Col(A,B,Mode)` et `Aga Sprite Bob Col(S,B,Mode)`, modes 0 rectangle / 1 pixel, 1/0/-1, Sprite publié et Bob logique selon P2a/P2b. Parent alpha.8 exact 170824o SHA256 `6182b96a09aa0d3018c4f0c5e024a36d859f32383396d780dc77088838c34760`, A/B/C et visuel PASS. P1 : oracle hôte, noyau privé MC68020 à descripteurs en lecture seule, comparaison par groupes jusqu'à 8 pixels, aucune allocation ni variante raster complète, qualification CPU et deux relocations à relever. Pas de raccord public, pas de binaire installable, alpha.8/ASC/ABK/LAST_GOOD protégés. CI post-bascule alpha.8 : [source editable FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46296571367) au contrôle final de transition Git (ancienne empreinte remplacée deux fois par la nouvelle dans le YAML), pas à l'assemblage. Correction strictement limitée à la paire alpha.7→alpha.8 exacte et au README seul sur alpha.8 inchangée ; rerun nécessaire. Dernier relevé : 35 PASS, 1 FAIL, 11 en cours, 6 en file, 1 skipped. [Détail](M19_S2K_COLLISIONS_0_15_0.md).

**29/11/2026 — S2j 0.15.0-alpha.8 : Gate A intégrale, B Runtime (PRG_STATE=1), C Compiler réel (PRG_STATE=-1) et rendu visuel PASS.** Deux journaux originaux concordants, RESULT=1 ERR=0 CLEAN_ERR=0, tous compteurs attendus, CLOSE_RETURNED=1. L'auteur confirme le rendu (« oui » à la question sur les retournements et le clipping). Chip stable dans chaque mode ; Fast -1264o dans les deux modes avec journal RAM ouvert, fichiers 717/724o, reliquat 547/540o non isolé : aucune fuite démontrée. PRG_STATE=0, Gate D physique, SHA installé, versions CPU/graphics.library non journalisés ou non testés. [Rapport](M19_S2J_NATIVE_BC_2026-11-29.md). Les CI post-bascule sont encore partielles : 25 PASS, 15 en cours, 12 en file, 1 skipped, aucun échec à ce relevé. Alpha.8 et ASC/ABK actifs préservés, LAST_GOOD P2d-L2b intacte. S2j clôturé fonctionnellement, S2k collisions : [contrat proposé](M19_S2K_COLLISIONS_0_15_0.md), validation explicite des signatures requise avant codage ; aucune activation ni promotion autorisée.

Les relevés antérieurs restent historiques.

**29/11/2026 — S2j 0.15.0-alpha.8 : candidate de TEST active sur main (accord auteur « next next », puis « ci finis »).** [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46291086505) : 15 suites + agrégateur, 16 jobs verts, même identité Lib/ASC/ABK, double reconstruction, 204 contrôles géométrie par layout CPU. Source qualifiée `862935e43a7a6bae0bde19acf9f764aa043dc298`. Lib 170824o SHA256 `6182b96a09aa0d3018c4f0c5e024a36d859f32383396d780dc77088838c34760` blob `8f13225decc9db06d4788453b5f6c9799549a12a` ; ASC 12562o SHA256 `fee3d370473258caebeab10101cec650904664971f0acd0530f565d92a8a1d8a` blob `d7cbbb6e76bb02f3da92ae676b659740e87febf9` ; ABK 6836o SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a` inchangée. 126 blocs CI recomposés et trois SHA256 recalculés, blobs Git exacts. MC68020+, 116 noms / 117 signatures / 244 AP20, UNIT142 65062o, UNIT235 26234o, PC16 max 3658 réserve 16384o, registre v10 800o/records 228o. Nouvelle campagne unique : Flip H/V/HV et limites, ancre fixe, clipping des bords et intérieur, Erase/cache, réaffichage et Bank Free/Close. B Runtime, C vrai Compiler, D physique et rendu réel **NON TESTÉS**. CI post-bascule à relever. Alpha.7 A/B/C et visuel PASS conservée en historique. LAST_GOOD P2d-L2b intacte, aucune promotion ni release.

Les relevés antérieurs restent historiques.

**29/11/2026 — S2j-P2b ciblée PASS ; Gate A intégrale engagée (« go »).** [CI P2b](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46290328901) : link double reconstruction PASS, Runtime CPU 204 PASS, Compiler CPU 204 PASS, politique CPU PASS. Candidate source-only 0.15.0-alpha.8 **170824o** (+3516o), SHA256 `6182b96a09aa0d3018c4f0c5e024a36d859f32383396d780dc77088838c34760`, blob `8f13225decc9db06d4788453b5f6c9799549a12a`, source `e6cdfeaa5f447ed7be5e27b54cb1b583bbe4df6f`. 116 noms / 117 signatures / 244 AP20, Sprite UNIT235 26234o (39300 libres), UNIT142 65062o (472 libres), PC16 max 3658 avec réserve 16384o, registre v10 800o/228o par record. Suite intégrale : 13 héritées + 2 S2j, agrégateur des empreintes communes, préflight du prototype ASC/ABK. Le banc S2h restaure désormais le vrai marqueur de registre selon métadonnées (même test v8/v9 historique ; v9 refusé en v10). [Campagne prototype](../tests/proto/sprite_s2j_geometry/README.md) : aucun test actif modifié. Qualification intégrale à relever, B/C/D non acquises. Alpha.7 et LAST_GOOD inchangées ; pas de bascule ni promotion.

**29/11/2026 — S2j-P2b source-only engagé (« ok go »), cible 0.15.0-alpha.8.** [P2a CPU PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46289429298) : 720 rendus, 135 refus, V39/V40 modélisées ; banc 4808o SHA256 `e1b87ede760d6bb23b250268cab15965f930eb000c6f6301d273ea6f83468ea9`. Parent alpha.7 exact 167308o SHA256 `118e1217a2b6880d5c22f796a8ce207b3d01899fac5ffa4e47123c447955e0e5` reconstruite. P2b code source des deux fonctions, registre v10 proposé 800o/records 228o, limites globales liées à l'écran, clés current/stage, revalidation exacte du cache de frame, builder et CI ciblée link/Runtime CPU/Compiler CPU préparés. Objectif 116 noms/117 signatures/244 AP20, UNIT142 et réserve PC16 à contrôler. **Qualification intégrée NON acquise**, pas de binaire installé ni d'ASC actif modifié. Gate A intégrale et B/C/D à faire. LAST_GOOD et archives protégées. [Détail](M19_S2J_GEOMETRY_0_15_0.md).

**29/11/2026 — S2j-P2a : contrat public approuvé par l'auteur (« va y »).** [P1 CPU PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46287073361) : noyau MC68020 1370o, 3888 contrôles géométrie, 1144 plans, 42 refus. Alpha.7 exacte reconstruite. P2a : raccord source-only du raster S2j au cache original S2f et au convertisseur ExtSprite détaché ; tests CPU/ABI V39/V40, échecs d'allocation, masques et banque effacée préparés, qualification CI à relever. Aucun nouveau token, registre v10 ni gestion des limites persistantes encore intégrés ; P2b reste à faire. Alpha.7, ASC/ABK et LAST_GOOD inchangés ; pas de bascule autorisée. Correctif documentaire S2i [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46287073368). [Détail](M19_S2J_GEOMETRY_0_15_0.md).

**29/11/2026 — S2j P1 source-only engagé (« continue »), cible 0.15.0-alpha.8.** Parent exact S2i alpha.7 : A/B/C et rendu PASS, 167308o SHA256 `118e1217a2b6880d5c22f796a8ce207b3d01899fac5ffa4e47123c447955e0e5`, blob `968d219b2e8ca732780d6cebaa33b2533e8b00f8`, builder `tools/build_m19_s2i_in_memory.py` blob `97340fdfbc47fac78d3126a33cc4aaca8c8144ed`. Noyau privé MC68020 et oracle hôte pour orientation H/V/HV, hotspot signé calculé sur 32 bits, intersection écran/limites, raster par octets et masques. Oracle exécuté localement sur les deux sources exactes (4 tests, 1152 comparaisons indépendantes de pixels à l'écran + 324 placements avec hotspots extrêmes, contrôles des refus PASS). Natif écrit mais CI d'assemblage/CPU à relever. Contrats publics proposés, intégration AP20/registre/transactions NON réalisée. Alpha.7, ASC/ABK, LAST_GOOD et archives inchangés ; aucune promotion. Correction documentaire log S2i par exception SHA exacte uniquement, aucun changement ASC. Fast : 8388/8395o de fichiers RAM pour delta 9480o, aucun blocage. Les Gate B/C/D de S2j ne sont pas acquises. [Contrat et qualification P1](M19_S2J_GEOMETRY_0_15_0.md).

Les relevés antérieurs sont historiques.

**29/11/2026 — S2i alpha.7 : Gate A intégrale PASS, B Runtime (PRG_STATE=1), C Compiler réel (PRG_STATE=-1) et rendu confirmés PASS (« rendu ok »).** Deux journaux conformes, deux ABK sauvegardées strictement identiques (7188o SHA256 `795babf8048fe8dd1162262407af1bc57a7ef9bf6a2df653985c6cb89ae3a18a`). Les 24 images originales sont préservées octet pour octet (reconstruction de l'enveloppe initiale SHA256 identique) et les 1024 pixels du nouveau Sprite ID4096 sont conformes. RESULT=1 ERR=0 CLEAN_ERR=0 dans chaque mode ; Chip stable, Fast -9480o avec log et ABK RAM conservés. Les tailles des fichiers expliquent 8388o en Runtime (7188+1200) et 8395o en Compiler (7188+1207), soit un écart résiduel de 1092/1085o compatible avec les allocations RAM Disk et buffers, non mesuré séparément. L'auteur rappelle « la tailel de labank et du log.... continue » ; aucune fuite démontrée, pas de blocage S2i. Version graphics.library et CPU non journalisés, PRG_STATE=0 et Gate D non testés. SHA installé non journalisé. Alpha.7 et campagne active inchangées, LAST_GOOD protégée. CI post-activation en cours ; échec documentaire identifié sur nom de log INTERPRETED abrégé (`M19_S2I_INT.TXT`), pas de retouche de l'ASC qualifié. Prochain jalon S2j : contrat Flip H/V/HV et limites de clipping, implémentation non commencée. [Rapport de qualification et preuves](M19_S2I_NATIVE_BC_2026-11-29.md).

Les statuts antérieurs ci-dessous sont historiques.

**29/11/2026 — S2i 0.15.0-alpha.7 : candidate de TEST active sur `main` (accord auteur « va y.. », puis « ci finis »).** [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46281378025) : 13 suites + agrégateur, double reconstruction, identités communes Lib/ASC/ABK, 630 contrôles S2i dans chacun des deux layouts CPU. Source `1369e1a0ccabd01b4b7be093f8d7218ce0d031ec`. Lib 167308o SHA256 `118e1217a2b6880d5c22f796a8ce207b3d01899fac5ffa4e47123c447955e0e5`, blob `968d219b2e8ca732780d6cebaa33b2533e8b00f8` ; ASC 12591o SHA256 `fcd7ed338c1c53dc3e473784a2b02f123ae9b7b52b99f957ed528a4808d0c0c2`, blob `57c3dd562bdd18b76949fe9dde4af367c8651ef1` ; ABK 6836o SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a` inchangée. Les 123 blocs du reçu ont été recomposés, trois SHA256 recalculés et filiation AP20 vérifiée (préfixe natif identique, remappage de 6 entrées). MC68020+, 114 noms / 115 signatures / 240 AP20, UNIT142 65062o inchangée, UNIT231 22808o, PC16 max 3658 avec réserve 16384o, registre v9 696o. Alpha.6 A/B/C PASS historique. Nouvelle campagne unique : insertion/suppression/palette/capture, Save/Load AMOS réel, deux comparaisons de 7168o, rendu. B/C/D alpha.7 NON TESTÉES, CI post-activation à relever. [Échec P2d historique](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46281378099) : clone superficiel (fetch-depth 2) incapable de relire le parent alpha.5 ; audits assembleur passés, correction fetch-depth 0 et garde de transition exacte. LAST_GOOD L2b, archives, banques inchangées, aucune promotion ni release.

Les relevés antérieurs sont historiques ; la candidate active est celle indiquée ci-dessus.

**S2i P1 : qualification ciblée PASS — campagne intégrale engagée après accord auteur « go ».** [CI 46249695601](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46249695601) : link (double build), 630 contrôles Runtime CPU et 630 Compiler CPU, même Lib exacte 167308 octets SHA256 `118e1217a2b6880d5c22f796a8ce207b3d01899fac5ffa4e47123c447955e0e5`, blob `968d219b2e8ca732780d6cebaa33b2533e8b00f8`, 114 noms / 115 signatures / 240 AP20, MC68020+, registre v9 696o, UNIT142 65062o inchangée, UNIT231 22808o, PC16 max 3658 et réserve 16384o. Les 11 suites héritées + 2 suites d'édition utiliseront la même identité et les mêmes ASC/ABK. Nouveau prototype non actif `tests/proto/sprite_s2i_agsp_edit/SPRITE_PUBLIC.asc`, 12591o, blob `57c3dd562bdd18b76949fe9dde4af367c8651ef1`, ABK identique à alpha.6. Préflight et qualification intégrale à constater. Aucune livraison alpha.7, B/C/D non testées. Alpha.6 et LAST_GOOD protégées. CI historique P2d planifiée en échec 46254762655 : six audits UNIT142 lisaient le LAST_GOOD mobile comme s'il était P2d historique 136020o ; remplacement de cette résolution par `frozen_p2d` (reconstruction source et vérification de filiation), assertions exactes conservées ; rerun à relever.

**29/11/2026 — S2i P1 source-only engagé après accord auteur « ok go ».** Oracle hôte P0 [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46249116877). Noyau natif MC68020 append-only dans l'îlot Sprite v9, trois fonctions candidates Del Sprite, Ins Sprite, Sprite Palette ; builder alpha.7 et banc CPU ciblé en deux layouts. Parent alpha.6 exact (164988 octets, SHA256 `c7004a2f9b59b8c6ee4fab612ca900857447f564b0d33f9b1c4eba17e9a83c87`). Objectifs 114 noms / 115 signatures / 240 AP20 ; UNIT142 et code natif hérité byte-identiques exigés, registre v9 inchangé. Nouvelle CI ciblée à relever ; aucun binaire alpha.7 livré, Gates A complète/B/C/D non acquises. Alpha.6 active, ASC/ABK, LAST_GOOD et archives inchangés. [Contrat S2i](M19_S2I_AGSP_EDIT_0_15_0.md).

**29/11/2026 — S2h alpha.6 : A/B/C PASS sur graphics.library V40.24 et rendu confirmé par l'auteur (« super, rendu ok, on continue »).** 4 modes, 16 relevés Copper, 624 Move + 8 contrôles supplémentaires, 48 lectures, 8 éditions hotspot, 12 refus, 12 Off/getters, RESULT 1 ERR 0 CLEAN_ERR 0 dans chaque mode ; Chip stable, Fast -7280o par essai avec journal RAM ouvert, fuite non démontrée. La Lib et l'ASC exacts livrés au commit `71ecf602746add5900cae99ac87594de33011bca` restent actifs, LAST_GOOD intacte. V39 réelle, PRG_STATE=0 et D non testés ; SHA du fichier installé non imprimé. Les CI post-activation historiques ont échoué sur des allowlists, contrats de pair et nombres AP20 ; corrections préparées dans le même chantier, reruns à vérifier. S2i engagé par son contrat et oracle hôte ; aucune nouvelle Lib ni commande native disponible. [Rapport et journaux](M19_S2H_NATIVE_BC_2026-11-29.md).

Les états de livraison antérieurs ci-dessous sont historiques.

**29/11/2026 — S2h 0.15.0-alpha.6 : candidate de TEST active sur `main`, bascule autorisée « CI finis next ».** [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46244806974) : 11 suites + contrôle final, double reconstruction et identité commune. Source `739da59e73bd561398162e12a773b95ed16fcbf2`. Lib 164988o SHA256 `c7004a2f9b59b8c6ee4fab612ca900857447f564b0d33f9b1c4eba17e9a83c87`, blob `b4cb6dae279ba3fafa361484f8d4f5802eeaba4e` ; ASC 19800o SHA256 `719318ea100a028afdc6a2c689d61854e19a8e08dd05c9af2b49594d0c9dbcef`, blob `398573c75a9d4577e41d1d5998ace430640594d1` ; ABK 6836o SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a` inchangée. Les 126 blocs de reçu ont été recomposés et leurs trois SHA256 recalculés. MC68020+, 111 noms / 112 signatures / 234 AP20, UNIT142 65062o, UNIT225 20616o, PC16 max 3658 avec réserve 16384o, registre v9 696o/records 196o. 5 fonctions : X/Y/I Sprite, Sprite Layer, Sprite Hotspot. Alpha.5 A/B/C PASS historique, [audit historique PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46245257348). Nouvelle campagne unique : réimport ASCII, Runtime puis Compiler réel, confirmation visuelle. B/C/D alpha.6 NON TESTÉES ; CI post-activation à relever. LAST_GOOD L2b, archives et banques inchangées, aucune promotion ni release.

Les relevés précédents sont historiques ; la candidate active est celle indiquée ci-dessus.

**29/11/2026 — S2h qualification intégrale préparée.** 11 suites CPU et régressions héritées, double reconstruction, reçu SHA256/blob commun obligatoire, contrôle ASC/ABK, ancre (0,0) avec ancienne signature et génération saturée. Les jobs ciblés précédents étaient encore en file ; pas de PASS anticipé. Alpha.5 active inchangée ; les nouvelles CI historiques sont partiellement rétablies. [Contrat S2h](M19_S2H_ERGONOMICS_0_15_0.md).

**29/11/2026 — S2h source-only engagé (« let s go »).** [Contrat et qualification](M19_S2H_ERGONOMICS_0_15_0.md) : conserver les ancres logiques dans un registre v9 (696o / records 196o), getters X/Y/image/rang, édition du hotspot AGSP avant tout Sprite actif, MC68020. CI native ciblée à relever, puis qualification intégrale avant toute bascule alpha.6. Alpha.5 et LAST_GOOD inchangées. Corriger les 8 CI historiques post-activation encore en échec (2 allowlists P2i/P2k, export strict, chemin Bob P2d) sans changer les octets validés.

**29/11/2026 — Roadmap Sprite approuvée par l'auteur.** Accord sur la parité fonctionnelle utile avec les Bobs et sur l'étude des canaux 0/1 (« ca me va et pour les canal 0/1 qui est reservé à la souris », puis « ok pour ces roodmap a inscrire la ou il faut »). Prochaine cible : S2h / 0.15.0-alpha.6. Aucun développement ni changement de Lib autorisé par ce seul accord documentaire. La 0.15.0-alpha.5 reste la référence active A/B/C sur V40.24 ; V39 réelle et D non testées. Les nouvelles commandes ci-dessous sont des objectifs d'API, signatures et contrats à qualifier, pas des fonctions disponibles.

**Prochaine priorité : S2h / 0.15.0-alpha.6 (roadmap approuvée le 29/11/2026).** Terminer S2h–S2k, puis S3a.1–3 pour optimiser l'occupation des canaux, sans rendre le mode exclusif obligatoire. Stabiliser et qualifier le moteur Sprite classique pour 0.15.0 ; multiplexage S3b ultérieur. S3c : mesures et qualification, avec socle classique mesuré avant publication et mesures complémentaires après multiplexage. Aucun changement de l'ordre M21/M20 déjà décidé. [Plan détaillé](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md#plan-approuvé--ergonomie-canaux-et-stabilisation).

| Jalon | Objectif approuvé |
| --- | --- |
| S2h / alpha.6 | Getters X/Y/image, hotspot éditable, lecture du rang matériel. |
| S2i | Édition transactionnelle AGSP : Del/Ins Sprite, lecture palette, sécurité des objets actifs. |
| S2j | Flip H/V/HV, hotspot cohérent, limites de clipping globales et individuelles. |
| S2k | Collisions Sprite/Sprite et Sprite/Bob, rectangle puis pixel. |
| S3a.1 | Canaux 2–7 indépendants : jusqu'à 6 simples ou 3 attachés, sous réserve de qualification. |
| S3a.2 | Canal 1 avec pointeur OS protégé : objectif jusqu'à 7 simples. |
| S3a.3 | Mode exclusif facultatif sans pointeur OS : objectif jusqu'à 8 simples ou 4 attachés, avec restitution sûre à Intuition. |
| S3b | Multiplexage vertical, à traiter après stabilisation des Sprites classiques, dans une version ultérieure à 0.15.0. |
| S3c | Benchmarks Bob/Sprite, animation groupée et qualification finale ; AMAL facultatif ensuite. |

**Reprise :** conserver l'alpha.5 validée et son ASC/ABK, contrôler les CI post-activation avant la prochaine implémentation. Les getters et l'édition de hotspot sont le premier chantier. Les capacités 6/7/8 simples ou 3/4 attachés sont des objectifs théoriques, pas des preuves. Aucune modification de LAST_GOOD. [Roadmap générale](ROADMAP.md).

**29/11/2026 — S2g-P2 alpha.5 : A/B/C PASS, rendu confirmé par l'auteur.** [Gate A intégrale](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46202813799) : 11 suites + contrôle final PASS ; [100 contrôles ciblés](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46203326440). Runtime PRG_STATE=1 et Compiler PRG_STATE=-1 sur graphics.library V40.24 : 4 modes, 16 instantanés Copper concordants, 4 Open/Close, 4 Swap, 12 Show/Off, 624 Move, 0 erreur, 0 erreur de nettoyage. L'auteur confirme « rendu parfait ». Chip stable, Fast -7280o par essai avec journal RAM ouvert ; fuite non démontrée. V39 réelle, D et PRG_STATE=0 non testés. Lib et ASC testés inchangés, LAST_GOOD non promue. CI historiques post-activation en remise en conformité, résultats distincts de Gate A. Aucun nouveau test utilisateur requis. [Rapport et journaux](M19_S2G_PLAYFIELD_NATIVE_BC_2026-11-29.md).

Les états de livraison antérieurs ci-dessous sont historiques.

**29/11/2026 — S2g-P2 0.15.0-alpha.5 : candidate de TEST active sur main, Gate A composée PASS.** Autorisation auteur « ok continu j usqu a la lib now ». [Gate A ciblée PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46203326440) : 100 contrôles natifs (50 par layout AP20), MC68020, V39/V40 modélisées. Qualification composée : [Gate A intégrale du parent alpha.4](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46173679354), 221 entrées natives et leurs liens inchangés vérifiés, [CI alpha.5](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46202813799) 7/11 suites PASS ; reruns legacy-compiled, compiled, legacy-runtime, runtime encore en cours au relevé. Ce n'est pas un PASS du rerun intégral alpha.5. Source adb43fa7737721e9c848974285535730f1bedba6. Lib 164252o SHA256 `8b80ee88ec0221097972191571fab73cc80e6f2429c707cfd6c9d69e0e2544e1`, blob `a93cf9576e5ac0a233afcf60ebc2eccefd55c98d` ; ASC 17282o SHA256 `8d2d03c08a9aa729a76cf795d513f5f58cac156fc782ff287449d6db0949f9ee`, blob `5029092184db59e9c37ea2f547f072d8c4d38d96` ; ABK 6836o SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a`, blob `fcc7f978aa73ae755d8028905f8e4a84c001214e` inchangée. Reçu CI des trois fichiers, tailles, SHA256 recalculés et blobs Git vérifiés. 106 noms / 107 signatures / 224 AP20 ; UNIT142 65062o, UNIT215 20074o, nouvelle UNIT223 1776o, entrée 222 ; 221 unités/entrées antérieures identiques, PC16 max 3658 avec réserve 16384. API `_OK=Aga Sprite Playfield(_MODE)`, 0..3 paires devant le décor, défaut 3 ; avant DB/Show, garde stricte, vérification GET + LOF, MakeScreen/RethinkDisplay et rollback conditionnel, retour 1/0/-211. P1 V40.24 sur alpha.4 validé séparément ; alpha.5 B/C/D réelles non testées. Une seule campagne active, ABK dans le même dossier, Dir$ résolu avant RAM:, réimport ASC. LAST_GOOD L2b inchangée ; aucune promotion, archive modifiée, branche ou release. CI post-activation à relever. [Contrat et livraison](M19_S2G_PLAYFIELD_NATIVE_0_15_0.md).

Les relevés antérieurs sont historiques ; l'état ci-dessus prévaut.

**29/11/2026 — S2g-P2 P1 V40.24 : preuve OS et rendu PASS sur alpha.4.** Auteur « enfin ca marche, c est pas trop tot... » ; capture Mode 2 : sprites 1 et 2 visibles devant bande opaque, 3 masqué. [Journal original](evidence/M19_PLAYFIELD_RUNTIME.TXT), 8986o CRLF SHA256 `2bf2f805b83df5290877d3f20d39e184124299893ed5535efdd00acbec839803` blob `9d8713af56012819dee56ea6d85249981b0d590d`, SOURCE_TAG M19_PLAYFIELD_VISUAL_V2, PRG_STATE=1. LOAD_ERRTRAP=0, Length(29)=6816. 4 SET RC=0 MUST_REMAKE=1 : GET change VP_PRI, LOF BPLCON2 reste $0224 jusqu'à MakeScreen/RethinkDisplay (RC 0/0), puis $020C/$0214/$021C/$0224, stables après DB+Swap et Show. COP_OK=1, 1 VP masquée ($E000), aucune autre VP visible, fin Copper confirmée ; 4 Open/Close, 12 Show/Off, 624 Move, 4 Swap, BANK_OWN=0, RESULT=1 ERR=0 CLEAN_ERR=0. Chip stable ; Fast -8320o avec journal 8986o ouvert : aucune fuite démontrée, pas de mesure après suppression. Capture fournie dans le chat (84295o, SHA256 `83450116bee9f969e30176a2c61b78f8c390b164f25c0921dd66ff08bdac3959`), seul mode 2 photographié, confirmation auteur globale ; ne pas inventer preuve pixel des autres modes. Source ASC exact 18393o blob `635b43e55054f09c3b5828afc35f2ec7f43fac94`, ABK locale byte-exact blob `fcc7f978aa73ae755d8028905f8e4a84c001214e`, [préflight final PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46202284430), [CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46202284683). **P1 V40 validé dans ce périmètre** ; V39 réelle, rollback sur erreurs, changements avec DB/sprites actifs, swaps répétés et Compiler non validés. Suite : préparer P2/P3 native MC68020 source-only, avec garde stricte avant DB/Show, vérifier V39 dans la qualification suivante sans relancer les anciennes sondes. Pas de déclaration de compatibilité V39 réelle avant preuve. Gate A obligatoire avant activation alpha.5 ; aucune modification Lib/ASC actif/ABK actif/LAST_GOOD, aucune promotion.

**29/11/2026 — V1 visuelle rejetée par l'auteur.** Erreur de syntaxe `For _ORDER` / `Next _L`, puis ERR22 au chargement ABK après correction manuelle. V2 : correction `Next _ORDER`, `Dir$` relevé avant ouverture du journal RAM:, chemin ABK complet, Errtrap et taille explicites. ABK existante conservée à côté du programme. Préflight renforcé par appariement For/Next et tests de régression. Aucune modification de la Lib, de l'ASC actif, de l'ABK ni de LAST_GOOD. Validation statique V2 à relever ; Runtime non testé.

**29/11/2026 — S2g-P2 : campagne visuelle consolidée, alpha.4.** À la demande de l'auteur, plus de relances des sondes V1/V2/V3 isolées. [PLAYFIELD_PROBE.asc](../tests/proto/sprite_s2g_playfield/PLAYFIELD_PROBE.asc), 18088o, SHA256 `e244c0cb0912a84de71d439c5457cbd1353b4482f308f7774a998cb67824ed69`, blob `20c2457c74f067ca8ceccff652c1c8714d7822f0`. Quatre écrans privés neufs, PF2=1..4 avant DB/sprites ; reconstruction Intuition si requise, DB et un Swap pour le décor, contrôle GET/LOF avant/après, 12 Show/Off, 624 Move, bande opaque, recouvrement de trois couches, Close/reopen. [Préflight PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46201389687), garde `_CN=0` revue avant boucle (avertissement statique), [CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46201389696). Lib alpha.4, ASC/ABK actifs, LAST_GOOD intacts. V2 écart Fast expliqué par auteur (journal RAM:). **Runtime/visuel non testés sur cette campagne.** Pas de nouvelle API ni alpha.5 avant preuve OS/rendu et Gate A. V39, Compiler, matériel restent distincts. Résultat attendu `VISUAL_CONFIRMATION_REQUIRED`, journal `RAM:M19_PLAYFIELD_RUNTIME.TXT`. Les anciennes sondes sont historiques et leurs résultats restent conservés.

**29/11/2026 — P1 V40.24 V2 : SET/GET logiciel confirmé, chemin immédiat insuffisant ; V3 reconstruction Intuition préparée.** [Journal original V2](evidence/M19_S2GPF_V2_V40_RUNTIME.TXT) 10754o SHA256 `bf4bab779f1006a5a4f57af80807ec088ab1a518fe938eb8f906a4b932be482b` : 8 SET RC=0, 8 MUST_REMAKE=1, 8 restaurations logicielles, 8 Open/Close, ERR=0 RESULT=0 OBSERVATION_PARTIAL_COPPER. PF1=bits 0..2, PF2=bits 3..5 de SpritePriorities ; PF2 pertinent en non-dual, conserver PF1=4. COP_WHY=5, prochain CopLStart hors LOF active (masquage à vérifier). Chip stable, Fast -10400o avec log RAM: 10754o ouvert, fuite non démontrée. [V3](../tests/proto/sprite_s2g_playfield/README.md) même alpha.4, un écran privé sans DB/sprite/IFF/Copper utilisateur ; PF2 1..4, MakeScreen/RethinkDisplay documentés, vérification GET/LOF et restauration, ViewPorts VP_HIDE exclus. [préflight statique PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200919901), 12210o SHA256 `1ace69c7b47807872eecd811ee3ebe112a318a13c4a8db1f34ff15399c27521d`, blob `2dc544fc51397ea71ab433845cbb447efb3f4408` ; [CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200919958) ; [P0 intégrité PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46199244826). V3 NON TESTÉE Runtime, V39 et visuel non testés. P2-P6 restent soumis à la preuve OS puis Gate A ; aucune modification Lib/ASC actif/ABK/LAST_GOOD.

**29/11/2026 — P1 VideoControl : premier Runtime V40.24 V1 INCOMPLETE (ERR9), V2 préparée.** [Journal original](evidence/M19_S2GPF_V1_V40_RUNTIME.TXT) 459o SHA256 `47e2cc78278f00e1db4f1d59817909ffbd9a3803c355c7287a44035737dd76f8` ; PF1/PF2=4/4, VP_PRI=$24, capability $001CEBE0, COP_OK=0, TRIALS=0, Close retourné, aucune perte Chip/Fast. BPLCON2=$FFFF est la sentinelle d'échec et non une lecture. Aucun SET. [V2](../tests/proto/sprite_s2g_playfield/README.md) sur alpha.4 inchangée, 11098o SHA256 `fe8d135f629af732ba1ef4b92407ff58aaeab82f546d185d9bc9646bdea38e5c`, blob `748178abdd6ecce39321190950e278cc146f1270`, [préflight PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200570530), avertissement ZERO_COUNT_LOOP revu (garde _CN=0 avant parcours), [CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200570559). Huit écrans indépendants, diagnostic Copper borné et COP_WHY, observation logicielle/LOF séparée ; résultat partiel ne lève pas le verrou. Relancer V40 d'abord, puis V39. V2 non exécutée, P2-P6 bloqués par la preuve OS. Lib/ASC actif/ABK/LAST_GOOD SHA vérifiées, aucun nouveau binaire.

**29/11/2026 — S2g-P2, P0→P6 autorisés par l'auteur (« OK Va y de p0 a p6 », « go go »).** P0 : exporteur historique AP20 aligné sur le parseur canonique ($FE/$FF, conservation octets, refus monolithe conservé), commits [af76437](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/af764378ee7057387c9f5a210a34b96f306bf751) et [a2c038d](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/a2c038dedcf22cb903a13dcd325cd7a3b0b74d22). [CI intégrité](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46199244826) : étape export natif strict PASS, CI d'intégrité globale encore en cours. P1 : [diagnostic VideoControl](../tests/proto/sprite_s2g_playfield/README.md) non distribué sur alpha.4, [préflight statique PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200159548), avertissement ZERO_COUNT_LOOP revu (garde _LIMIT<1 avant boucle), [CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46200159599). ASC 9316o SHA256 `056a668d7a1e25a6de6cec6ea2febeeb304a4db8c8efc3d62895584d32307490`. Le préflight confirme aussi les quatre empreintes Lib/LAST_GOOD/ASC/ABK inchangées. P1 réel V39/V40 à effectuer : Runtime uniquement, SET indépendants PF1/PF2 avec IMMEDIATE, GET, VP.SpritePriorities, échantillon BPLCON2 LOF, restauration avant chaque nouvel essai. Pas de Sprite actif ni DB. Aucun nouveau code natif ni API ; P2-P5 bloqués tant que mapping, immédiateté et restauration ne sont pas prouvés. P6 réel non testé. Aucun transfert du PASS fonctionnel P1b au rendu. Seul ASC actif `tests/current/SPRITE_PUBLIC.asc` inchangé, LAST_GOOD protégée, aucune promotion/archive/branche.

**28/11/2026 — S2g-P1b 0.15.0-alpha.4 : Gate B Runtime fonctionnelle PASS ; contrôle visuel encore à confirmer.** Journal `M19_S2G_RUNTIME.TXT`, SOURCE_TAG M19_S2G_PRIORITY_V1, PRG_STATE=1, RESULT=1 ERR=0 CLEAN_ERR=0, `PASS_S2G_PRIORITY`. 27 Show et 27 Move explicites, 18 rangs invalides, 9 palettes incompatibles, 27 migrations et 27 occupations refusées ; 9 Open/Close, 36 Show, 324 Move et 324 Change, 216 clips, 108 sorties, 27 restaurations, 54 changements clippés, 9 Show clippés, 9 Move après Erase. 9 overflow -128, 9 saturations et 9 conflits largeur -206 ; 18 AGAPIC, 18 AGSP, 9 refus capture ; ownership final nul. Chip/Fast pertes de cycle/écran et pertes nettes nulles, 6840 octets Fast temporaires récupérés. Rerun [Gate A intégrale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46173679354) : 11 suites et contrôle final, même triplet exact. Post-activation [CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46175974602), [documentation PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46175974557) ; [intégrité](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46175974774) et [vérification canonique](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46175974665) en cours au relevé. SHA installé non imprimé, relance indépendante et FPS non attestés. Le journal ne démontre pas à lui seul l'ordre de recouvrement des pixels ; confirmer couches 1/2/3, absence d'artefacts et restitution du curseur. C réelle, PRG_STATE=0 et D non testées. Suite : confirmation visuelle, puis verrou OS de S2g-P2 ; la nouvelle surcharge justifie aussi un essai Compiler réel distinct. Aucune modification Lib/ASC/ABK/LAST_GOOD, aucune promotion ni archive. [Rapport et journal](M19_S2G_RUNTIME_2026-11-28.md).

Le relevé de bascule ci-dessous est historique ; le statut ci-dessus l'actualise.

**28/11/2026 — S2g-P1b 0.15.0-alpha.4 candidate de TEST active sur `main`**, bascule conjointe Lib/ASC autorisée par l'auteur (« go jsuqu a la lib », puis « go » et « next »). Gate A composée PASS : les dix suites fonctionnelles de la [CI initiale](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46171737275) sont PASS sur la même identité publique (1662 contrôles de priorité et 426 cas clipping + 90 refus par layout Runtime/Compiler, capture, AGAPIC, Pattern, SafePort, Bob, chaînage). Le job link initial avait échoué sur le choix de la fixture historique, pas sur les octets de la Lib ; le [link corrigé et contrôle final](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46173679331) sont PASS, double reconstruction, préflight strict et vérification exacte Lib/ASC/ABK. Le rerun intégré [46173679354](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46173679354) reste complémentaire, pas déclaré complet. Lib **162432o**, SHA256 `7c68fb4ba1f903fe11a0c079b37d4f8d54a5a8dcc8bce96b6de4c791b5be9e1d`, blob `e657167548082be034834130fdb188c42f37f595` ; ASC **25332o**, SHA256 `2a79bf1a996eafd25b3a3b027c2eb1aac7830a339681b8597fdfa687ce8be5aa`, blob `47db0fa032e487e525d40bfd3f584a8e879bb7b4` ; AGSP_HOTSPOT_TEST.ABK 6836o SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a` inchangée. Les 128 blocs de reçu ont été recomposés et leurs trois SHA256 recalculés ; Git a retourné les deux blobs attendus. MC68020+, 105 noms / 106 signatures / 221 AP20 ; UNIT142=65062o (472 libres), UNIT215=20074o (45460 libres bruts), PC16 max 3658 avec réserve 16384o ; registre v8 672o/188o. Surcharge 4/5 arguments, couche 0 auto, 1/2/3 paires 2/3, 4/5, 6/7 ; -210 rang invalide, -206 indisponible/incompatible/migration. Aucun changement de priorité playfield (P2 hors périmètre). **Re-Merge ASCII obligatoire : offsets de tokens modifiés. B/C/D réelles non testées**, contrôle visuel et journal S2g à obtenir ; Compiler réel à qualifier séparément. S2f B Runtime/visuel PASS reste historique. LAST_GOOD L2b, banque, tests passés et archives protégés ; aucune promotion ni release, aucune autre branche. CI post-activation à relever. [Preuves détaillées](M19_S2G_P1B_GATE_A_2026-11-28.md).

Les relevés antérieurs ci-dessous sont historiques ; la candidate active est celle indiquée ci-dessus.

**S2g-P1b — reçu exact corrigé PASS, activation encore bloquée par qualification complète.** [Préparation link corrigée PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46173679331/job/141067493745) : double reconstruction, contrôle inverse P1a, préflight strict ASC, SHA256 et blobs des trois fichiers vérifiés ; les 128 lignes S2G_PAYLOAD sont disponibles dans ce journal (106 Lib, 17 ASC, 5 ABK). Lib **162432o** SHA256 `7c68fb4ba1f903fe11a0c079b37d4f8d54a5a8dcc8bce96b6de4c791b5be9e1d`, blob `e657167548082be034834130fdb188c42f37f595` ; ASC **25332o** SHA256 `2a79bf1a996eafd25b3a3b027c2eb1aac7830a339681b8597fdfa687ce8be5aa`, blob `47db0fa032e487e525d40bfd3f584a8e879bb7b4` ; ABK 6836o `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a`, blob `fcc7f978aa73ae755d8028905f8e4a84c001214e` identique. CI origine PASS qualify (runtime), qualify (capture), qualify (agapic), qualify (pattern), qualify (chain), qualify (safeport), qualify (bob) ; en cours qualify (legacy-compiled), qualify (legacy-runtime), qualify (compiled) ; FAIL historique qualify (link). Contrôle final préparation queued. [Qualification intégrée relancée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46173679354). Raccord de l'identité et des récupérations historiques préparé dans `d7c23d70` et `1a84baf8` (aucun changement natif/AP20/ASC/ABK ; CI de ces raccords non entièrement relevées). Politique CPU/chemins PASS sur `8246f22c` et `d7c23d70`. Pour la bascule autorisée : vérifier les 10 suites fonctionnelles et le link corrigé sur le SHA public exact, le contrôle final, récupérer les blocs du journal et contrôler les blobs/empreintes, puis commit atomique Lib/ASC + READMEs/INSTALL/roadmap/architecture/règles, relecture main. Re-Merge ASCII impératif, offsets des tokens modifiés ; P2 Playfield hors périmètre. Alpha.3 et LAST_GOOD protégées jusqu'à Gate A complète. Aucun nouveau test WinUAE livré.

**S2g-P1b — correction de préparation de livraison, code natif et binaire strictement inchangés.** [CI publique 46171737275](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46171737275) : runtime (1662 cas), capture, AGAPIC, Pattern, SafePort, Bob, chaînage PASS sur SHA256 `7c68fb4ba1f903fe11a0c079b37d4f8d54a5a8dcc8bce96b6de4c791b5be9e1d` (162432o, blob `e657167548082be034834130fdb188c42f37f595`). Compiled et deux suites legacy encore en cours au relevé. [Job link](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46171737275/job/141061458732) : préflight strict ASC PASS (25332o SHA256 `2a79bf1a996eafd25b3a3b027c2eb1aac7830a339681b8597fdfa687ce8be5aa`, blob `47db0fa032e487e525d40bfd3f584a8e879bb7b4`) puis double reconstruction terminée ; FAIL lors de `prepare(before[2],before[3])` car `protected()[3]` protège AGSP_S1P1E_FINAL.ABK et non AGSP_HOTSPOT_TEST.ABK. Correction uniquement du chemin de fixture et du vérificateur de livraison (préservation du tuple historique), vérification des identités exactes avant reçu, CI dédiée link [préparation](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2g-prepare-campaign.yml). Qualification composée : conserver les preuves des dix suites fonctionnelles de la CI d'origine sur le SHA exact, compléter par link corrigé PASS et contrôle final après vérification que le diff ne touche aucun chemin fonctionnel ; CI intégrale relancée également. Aucune dérogation sur les cas testés. Alpha.3/ASC/ABK/LAST_GOOD restent actifs et inchangés jusqu'à la réception complète.

**S2g-P1b — préparation de la vérification de livraison, sans bascule.** [Link privé P1a PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46171361096/job/141060284882) : double reconstruction exacte, 162424o SHA256 `e45e5cc3ba951f2216d50c3a752a6bc9d0a6d4fec9e13ee5cec59b3df1a37de0`, 221 AP20, UNIT142=65062, îlot Sprite=20074o, PC16=3658 avec réserve 16384o. Les échecs de tests de refus P1a restent conservés. [Qualification publique P1b](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46171737275) en cours, aucune Gate A complète au relevé. [Vérificateur préparatoire](../tools/verify_m19_s2g_delivery.py) : contrôle exact via reconstruction inverse de P1a, comparaison des tokens sur le parent S2f figé, et ASC dérivé du parent + ABK vérifiée. Aucun hash public inventé ; le SHA256 et le blob publics doivent provenir de la CI P1b. L'activation reste conditionnée aux onze suites et contrôle final PASS sur les mêmes octets, au préflight ASC et au raccord des vérifications de livraison historiques. Aucun changement Lib/ASC/ABK/LAST_GOOD.

**28/11/2026 — S2g-P1b source-only, autorisation auteur « go jsuqu a la lib » : bascule de la candidate P1 autorisée exclusivement après Gate A complète et préparation exacte Lib/ASC.** P1a [premier essai compiled modèle FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46171361096/job/141060284826) après reconstruction 162424o SHA256 `e45e5cc3ba951f2216d50c3a752a6bc9d0a6d4fec9e13ee5cec59b3df1a37de0`, assertion de refus -206 ; le wrapper P1a lisait D3 non signé, contrairement au chemin historique. Correction ciblée du banc (conversion signée), preuve à obtenir ; ASM et builder P1a inchangés, hash P1a exigé. Grammaire surcharge confirmée par [Compact officiel](https://github.com/AOZ-Studio/AMOS-Professional-Official/blob/master/extensions/%2BCompact.s), [Intuition itokens.s](https://github.com/AOZ-Studio/AMOS-Professional-Official/blob/master/extensions/Intuition-41.95/Intuition/src/itokens.s) et [VerC4 de +Verif.s](https://github.com/AOZ-Studio/AMOS-Professional-Official/blob/master/%2BVerif.s) : `!aga sprite` + FE, suite sans nom $80 + FF, mêmes types entiers, 4/5 arguments. Parser AP20 étendu avec contrôle de chaîne, modèle historique sélectionne la première signature. [Builder public](../tools/build_m19_s2g_public_in_memory.py), [préparation ASC](../tools/prepare_m19_s2g_campaign.py), [CI intégrée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2g-public-gate-a.yml) 11 suites, double reconstruction et préflight strict. 105 noms/106 signatures, 221 AP20 prévus ; offsets des tokens suivants modifiés : re-Merge ASCII obligatoire. P1 uniquement (P2 Playfield différé). B/C/D réelles non testées, C à décider pour nouvelle ABI. Alpha.3 active jusqu'à preuve complète ; LAST_GOOD, ASC, ABK protégés. Aucune activation anticipée.

**28/11/2026 — S2g-P1a source-only engagé après accord auteur « ok go » sur les deux signatures et P1 en premier.** Entrée native MC68020 cinq entiers (D3=layer, A3=image/Y/X/ID), frame privée +4o, rang 0 automatique, 1/2/3 filtre exact de paire, refus -210 rang invalide et -206 paire indisponible ou migration. Quatre arguments conservés ; registre v8, cache, largeur, palettes et retraite S2f inchangés. Builder privé reconstruit S2f exacte puis overlay P1a, ajoute GetP/Rbsr avant îlot Sprite (indices AP20 décalés, noms/signatures publics inchangés). Titre de développement 0.15.0-alpha.4.p1a, NON installable ; aucun token surchargé déclaré avant preuve de grammaire AMOS. [Source](../src/native/m19_s2/M19_S2G_PRIORITY_MC68020.s), [builder](../tools/build_m19_s2g_in_memory.py), [banc CPU](../tools/test_m19_s2g_priority_gate_a.py), [CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2g-priority-gate-a.yml) à relever. B/C/D non testées. Alpha.3/ASC/ABK/LAST_GOOD intactes, aucun nouveau test AMOS actif, aucune bascule ni promotion.

**28/11/2026 — S2g : audit matériel/API réalisé, proposition à approuver.** [Contrat S2g](M19_S2G_PRIORITY_0_15_0.md). P1 choix explicite d'une paire à la création sans migration ; P2 seuil global du playfield, verrou VideoControl V39/V40 à lever (PF1/PF2, IMMEDIATE, références, rollback). Le code actuel impose PF1=4 ; priorités matérielles distinctes des Bobs. Accord auteur « ok » pour audit seulement. Alpha.3 active et LAST_GOOD intactes, aucun token/ASM/ASC/builder/binaire modifié ; aucune Gate S2g exécutée.

**28/11/2026 — S2f 0.15.0-alpha.3 : Gate B Runtime fonctionnelle et visuelle PASS.** Journal `M19_S2F_RUNTIME.TXT`, PRG_STATE=1, RESULT=1 ERR=0 CLEAN_ERR=0, `PASS_S2F_CLIPPING`. 9 Open/Close, 36 Show, 324 Change et 324 Move, 216 clips, 108 sorties complètes, 27 restaurations, 54 changements de frame clippée, 9 Show clippés et 9 Move après Erase. 9 overflow -128, 9 saturations et 9 conflits de largeur -206, 18 AGAPIC, 18 AGSP, 9 refus ; ownership final nul. Chip/Fast pertes nettes et dérives nulles ; 6840 octets Fast temporaires récupérés. Contrôle visuel S2f confirmé par l'auteur (« non tous va bien », en réponse à la question sur les artefacts aux bords, traînées et réapparition) ; SHA installé, relance indépendante et FPS non attestés. C réelle différée, PRG_STATE=0 et D non testées. Gate A préalable complète PASS (11 suites + contrôle final) ; CI post-activation CPU/chemins, documentation et préparation campagne PASS au relevé, intégrité et régression S2f non terminées. Active et LAST_GOOD inchangées. Suite prévue : étude des priorités Sprite/bitplanes, ergonomie et benchmarks, sans autorisation implicite de nouvelle API ou bascule. [Rapport et journal](M19_S2F_RUNTIME_2026-11-28.md).

Le relevé de bascule suivant est historique ; le résultat Runtime ci-dessus actualise son statut B.

**28/11/2026 — S2f 0.15.0-alpha.3 candidate de TEST active sur `main`, bascule autorisée par l'auteur « go » / « ok go ».** [Gate A P2b complète PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46163164542), 11 suites et contrôle final : 426 cas publics et 90 refus par layout, 576 Move et 576 Change à hotspot nul, 87 refus et 51 cycles par layout, captures AGSP, AGAPIC, Pattern, SafePort, Bobs et chaînage. Dernière suite [zero-runtime PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46163164542/job/141034782528) à 16:33:57 UTC. Préflight strict PASS. Bascule conjointe Lib/ASC, ABK identique ; CI post-activation à relever. [Préparation binaire PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46163387336) : Lib 162288 octets SHA256 `6efdc6f17897de69fb7f292e131cbb31bd55626dea0566d77555f1d7f7073e66`, blob `d58c985692d88b08df2d55b690b43ed47b087b13` ; ASC 22943 octets SHA256 `96c9c526f3e37d5e11d023b7ee8681e6114dc0e22f5aff1c8aaf6ff05590bb48`, blob `ece785049b2c82ad00e44455f84d7f7cbfb639af` ; AGSP_HOTSPOT_TEST.ABK 6836 octets SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a`, blob `fcc7f978aa73ae755d8028905f8e4a84c001214e` inchangé. MC68020+, 105 commandes/219 AP20, UNIT142 65062 (472 libres), UNIT213 19964 (45570 libres), PC16 3658 avec réserve 16384. Registre privé v8 672o/records 188o. Les sources natives qualifiées restent inchangées. S2e Runtime et visuel PASS, historique exact au commit `65f0cce933d7bcf471378231a2a29d5e81580388`. B/C/D réelles S2f non testées, C réelle différée. LAST_GOOD L2b protégée, aucune archive, autre branche, promotion, tag ni release.

Les relevés précédents ci-dessous sont historiques.

**28/11/2026 — reconstruction alpha.3 et préflight de la campagne établis ; préparation des octets, PAS de qualification globale ni d'activation.** [Préflight exact](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46163164517) PASS, ASC 22943o SHA256 `96c9c526f3e37d5e11d023b7ee8681e6114dc0e22f5aff1c8aaf6ff05590bb48`, blob `ece785049b2c82ad00e44455f84d7f7cbfb639af` ; ABK identique à S2e (6836o, blob `fcc7f978aa73ae755d8028905f8e4a84c001214e`). [CI P2b](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46163164542) : AGAPIC (196 par layout), SafePort (172), Pattern (184) PASS au relevé, Lib reconstruite dans ces suites 162288o SHA256 `6efdc6f17897de69fb7f292e131cbb31bd55626dea0566d77555f1d7f7073e66`, blob `d58c985692d88b08df2d55b690b43ed47b087b13`, 105 commandes/219 AP20, UNIT142 65062 (472 libres), UNIT213 19964 (45570 libres), PC16 3658 avec réserve 16384. [CPU/chemins](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46163164590) et [documentation](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46163164577) PASS. Les suites Sprite, link double et autres régressions ne sont pas encore toutes terminées au relevé. Workflow de préparation enrichi du VASM épinglé, reconstruction double, contrôle de taille/SHA256/blob des trois fichiers avant export Base64 en lecture seule. Les octets préparés ne sont pas installables tant que la totalité des Gates A pertinentes sur ce SHA et l'autorisation de bascule n'ont pas été vérifiées. Tout changement des octets exige une nouvelle qualification et de nouvelles identités. Aucun changement de source natif, de Lib active, ASC/ABK courants, LAST_GOOD, archive ou branche. B/C/D S2f non testées, C différée.

**28/11/2026 — P2b premier Gate A bloqué à l'assemblage ; correction source et campagne future préparée.** [CI initiale](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46162758428) : erreur VASM 2029, `bra.s s2f_pub_render` cible l'instruction suivante (déplacement court nul interdit). Supprimer ce branchement, laisser la chute naturelle. [Documentation fast](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46162758446) : roadmap trop longue ; preuves datées conservées dans le présent dossier, roadmap condensée. P2a et politique CPU/chemins PASS. Le log `S2B_UNIT142 ... free=10` concerne un maillon historique, pas la taille finale S2f : ne pas conclure avant le link exact. Campagne S2f préparée en mémoire par dérivation de l'ASC S2e exact et ABK strictement identique, sortie temporaire, préflight à relever. Aucun binaire activé ; alpha.2, ASC/ABK actifs et LAST_GOOD intacts. La qualification des deux layouts et les régressions doivent passer avant toute bascule. [Contrat](M19_S2F_CLIPPING_0_15_0.md).

**28/11/2026 — S2f P2a Gate A PASS ; P2b source intégrée, CI à relever.** [P2a](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46161774812) : 378 rendus cache, 186 refus, 3024o SHA256 `2ba16764b183f45332e93ee79e1b1e76d685efc8da1f9ff4a7d69e1507702526`, V39/V40 et reconstruction exacte S2e PASS. P2b overlay source MC68020 sur S2e, candidat 0.15.0-alpha.3 : registre v8 672o/records 188o, cache original courant + cache distinct de stage si changement d'image ; clé de rendu dx/dy signée ou $80000000 (extérieur transparent). Même image/clé : Move sans nouvelle allocation ni échange ; autre clé : génération privée et échange gardé, deux WaitTOF hérités ; alternance de frames et clés chaudes réutilise les deux représentations et originaux. Off/Bank Free/Close/End libèrent les caches après retraite/reclaim prouvés, refus v7 et alias. Overflow reste -128 ; bords et hors écran deviennent représentables. Coût cache maximal théorique 6*8276=49656o + 672o registre + 8192o scratch temporaire, hors allocations DMA et overhead Exec ; aucune mesure de performances à ce stade. Builder opt-in reconstruit S2e exacte puis S2f, exige tokens identiques 105/219, root fixe, seules unités 142/213, réserve PC16 16384. [CI P2b](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2f-public-gate-a.yml) : link double, deux layouts, clipping/erreurs, régressions S2d adaptées uniquement aux bords désormais autorisés, AGAPIC/AGSP/Bob/Pattern/SafePort/DB/IFF/Swap. Aucun binaire alpha.3 activé ou livré, qualification intégrée non encore acquise ; S2e et ASC/ABK actifs, LAST_GOOD L2b inchangés. C réelle différée, B/C/D S2f non testées. [Contrat](M19_S2F_CLIPPING_0_15_0.md).

**28/11/2026 — S2f P1 PASS ; P2a cache immutable / préparation détachée en qualification source-only.** [P1 MC68020](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46159620556) : 31152 géométries, 847 plans, 83 refus, 476 octets SHA256 `d5a94b605ff59098b312853c8f76f3e88e56c035c53c856ceac4f636e7237750` ; reconstruction exacte S2e PASS, [politique CPU/chemins](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46159620543) PASS. [Régressions S2e après activation](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46157669967) PASS. P2a copie un seul AGSP canonique validé vers cache privé AllocVec/FreeVec (84o métadonnées + plans, max 8276o), aucune référence persistante au bank. Conversion détachée réutilise la fin du source S2d InitBitMap/AllocSpriteDataA et correction V39, jamais un faux AGSP clippé non canonique ; indices/palette inchangés. Rendu entier sans tampon de translation, partiel dans tampon temporaire, mode extérieur proposé par image entièrement transparente de mêmes dimensions (canaux réservés, pas d'état DMA caché persistant à ajouter). Aucun accès à descripteur actif ni registre public dans P2a. CI P2a PASS au relevé suivant ; P2b ensuite intégrée source-only (ownership en registre, stage, échange, retour, Close/End). Active S2e 0.15.0-alpha.2 et ASC/ABK, LAST_GOOD L2b inchangées. Pas de Lib alpha.3, pas de Gate B/C/D S2f, pas de promotion, branche ni release. [Contrat](M19_S2F_CLIPPING_0_15_0.md).

**28/11/2026 — S2e 0.15.0-alpha.2 Gate B Runtime PASS, contrôle visuel confirmé par l'auteur (« oui »).** Journal `M19_S2E_RUNTIME.TXT`, PRG_STATE=1, RESULT=1 ERR=0 CLEAN_ERR=0, PASS_S2E_HOTSPOT. 9 Open/Close, 36 Show, 324 Change et 324 Move, 9 Off, 27 retraits auto, 18 refus géométriques -128, 9 conflits de largeur -206, 9 saturations -206, 18 AGAPIC et 18 AGSP, 9 refus de 16 opaques. Chip/Fast pertes et dérives nulles, 6840 octets Fast temporaires récupérés. C réelle différée, D et PRG_STATE=0 non testées. SHA installé, relance indépendante et mesures FPS non attestés. CI post-activation : [intégrité](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46157670125), [CPU/chemins](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46157670278), [reconstruction/campagne](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46157669956), [hotspots natifs](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46157670245) PASS ; [régressions historiques S2e](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46157669967) post-activation PASS (relevé du 28/11/2026). Active et LAST_GOOD inchangées. [Rapport](M19_S2E_RUNTIME_2026-11-28.md).

**S2f P1 — chantier source-only autorisé par continuation « oui », cible de développement 0.15.0-alpha.3.** Noyau MC68020 indépendant : ancre signée, intersection écran 320x256, placement borné, translation des pixels dans une image de taille inchangée, remplissage transparent. Tests CPU/ABI, sentinelles et oracle bitplane, reconstruction exacte du parent S2e. Aucun raccord API/AP20, changement de la Lib/ASC/ABK courants, promotion, archive ni release. Gate A P1 à établir par CI ; P2 doit prouver cache immutable, staging et retraite des données DMA, retour depuis hors écran, refus sans corruption, Off/Close/End et mémoire. B/C/D S2f non testées. [Plan P1/P2](M19_S2F_CLIPPING_0_15_0.md).

**28/11/2026 — 0.15.0-alpha.2 S2e candidate de TEST active, autorisation auteur « ggo go », reprise « ok next ».** [Gate A native PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46134733533) et [régressions exactes PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46135040114) : 2840 géométries, 186 cas publics par layout, 576 Change et 576 Move à hotspot zéro par layout, 93 négatifs et 51 cycles par layout, 232 captures larges, AGAPIC 392, Pattern 184, SafePort 172, Bob 10 suites, DB/IFF/Swap. [Double reconstruction et livraison exacte PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46157121705), [politique CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46157121717). Lib 160352 octets SHA256 `3135ba3973b138ec44a07ade3e190baba12a9425746252aaf88853b00d4ae7d3`, blob `6206d425dc787d9a1460bf0e7f85d2e7579c9037` ; ASC 17604 octets SHA256 `b11f05a88a311cce82da5eb10962133e0c703fcd18fef20fcb592ddfa294be84`, blob `38b69e5fdab38e8abde89b0d9ec9fa43dd1aba8e` ; ABK AGSP_HOTSPOT_TEST.ABK 6836 octets SHA256 `df3b9af963c65ada0d294708761f9990e240aa771e58b53bf8840d8c98d15d8a`, blob `fcc7f978aa73ae755d8028905f8e4a84c001214e`. MC68020+, 105 commandes/219 AP20, UNIT142 65062 (472 libres), UNIT213 18028 (47506 libres), PC16 3658 avec réserve 16384. Source native qualifiée inchangée ; seul raccord de provenance/livraison adapté. AGSP v1 inchangé, coordonnées logiques X/Y moins hotspot signé par image, registre v7 624o/records 172o, rejet des rectangles partiels et des débordements ; aucun token ni setter public. S2d historique préservée dans Git `fc16c5a49546aeffddb0d342842743d15e58cd38`, ancienne ABK et LAST_GOOD L2b strictement inchangées. À la bascule, B/C/D réelles S2e non testées ; voir résultat daté ci-dessus (historique). Aucune promotion, archive, autre branche, tag ni release.

Les relevés antérieurs ci-dessous sont historiques lorsqu'ils décrivent une ancienne candidate.

**28/11/2026 — S2e hotspot signé, première candidate source-only (version de développement proposée 0.15.0-alpha.2).** Base exacte S2d-P3e 160148o SHA256 `a216a0e9f19233cb867e4a22cb6e7af5342e9863538baad5268c95010247ebef`, Gate A + B fonctionnelle PASS, rendu OK. C réelle différée par auteur. Le format AGSP v1 accepte déjà deux WORD signés à +28/+30 ; seul le Show public S2d imposait zéro. S2e résout X/Y logiques en origine X-HotX/Y-HotY avec calcul LONG signé et refus d'overflow/hors écran, écran 320x256 inchangé. Aucun token supplémentaire, capture conserve hotspot 0, fixture hôte via set_hotspot existant. Registre v7 624o/records 172o, +168 cache signé de l'image courante, même namespace et refus v6 ; retrait/Close/End partagés. Frame différente : validation géométrique avant stage/alloc, reveal directement à la nouvelle origine après les deux fences, cache mis à jour après succès ; même frame : cache conservé après Erase de la banque. Source S2d originale intacte, overlay exact dans les copies temporaires du builder et reconstruction obligatoire du parent avant variante ; seuls UNIT142 et UNIT213 doivent varier, 105 commandes/219 AP20. Tests arithmétiques MC68020, link double, Runtime/Compiler modélisés avec hotspots opposés, extrêmes signés, bords, stage 3, pair indépendant, mémoire. [CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2e-hotspot-gate-a.yml) à relever. Pas de Gate A complète revendiquée avant preuves, pas de Lib/ASC/ABK modifiée ni promotion. Clipping et setter public non inclus.

**28/11/2026 — 0.15.0-alpha.1 S2d-P3e : Gate B Runtime PASS fonctionnel et rendu OK confirmé par l'auteur.** PRG_STATE=1, RESULT=1 ERR=0 CLEAN_ERR=0, PASS_S2D_WIDE. 9 Open/Close, 36 Show, 324 Change et Move chacun, 9 Off, 27 retraits auto, 9 saturations et 9 conflits largeur -206, 18 AGAPIC et 18 captures AGSP, 9 refus de 16 opaques. Chip/Fast pertes nettes et dérives par cycle/écran nulles ; 6840 octets Fast temporaires intégralement récupérés. C réelle différée par décision auteur « pas le temp de faire le compile on continu , rendu ok » ; D et Prg State=0 non testées. SHA de la copie installée et relance indépendante non attestés. Lib active inchangée, LAST_GOOD protégée. Prochaine tranche S2e : coordonnées logiques/hotspot AGSP v1, puis clipping/priorité et ergonomie. Développement source-only, aucun token ajouté ni bascule implicite. [Preuves](M19_S2D_RUNTIME_2026-11-28.md).

**28/11/2026 — 0.15.0-alpha.1 (M19 S2d-P3e) candidate de TEST active sur main, autorisation auteur « ok go go ».** [Gate A intégrée PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46131159222) : 576 Change + 576 Move, 93 négatifs et 51 cycles de vie dans chacun des deux modèles AP20 ; 116 captures larges par modèle, chaîne DB/IFF/Swap/Capture et double reconstruction PASS. [Régressions historiques PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46131265679) : AGAPIC 392, Pattern 184, SafePort 172, Bob 10. [Préparation exacte et preflight strict PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46131720387). Lib 160148 octets SHA256 `a216a0e9f19233cb867e4a22cb6e7af5342e9863538baad5268c95010247ebef`, blob `5f3c72b68c3b6b424d173a989eecf757f13f1c01` ; ASC 16576 octets SHA256 `520c1a8a4c964b288fc76a337b5a6389e33d28340a98a8b21b342abaddaa1a29`, blob `994f74916ec774b43b69688dce5401d26dd647d1` ; ABK 6836 octets SHA256 `f8816b944102c5826f9819b84747acd61fd4468423bf815c25e128a9dcfe4e64`, blob `0f3decda5863337c5a1f95fe1844a95df4d34823`. MC68020+, 105 commandes/219 AP20, UNIT142 65062 (472 libres), UNIT213 17822 (47712 libres), PC16 3658 avec réserve 16384. Code natif identique à e0c5a75, seul raccord de provenance/livraison adapté. S2c-E1 conservée dans Git `caf0b6ba768328f78d3a148f54dfecc760ea1d8c` ; LAST_GOOD L2b et anciennes ABK inchangées. Gates B/C/D réelles NON TESTÉES ; graphics.library V39/40 modélisées, largeur commune 16/32/64 par contexte actif, trois paires. Aucun tag, release, promotion, autre branche ou dépôt. CI post-activation à relever. [Rapport](M19_S2D_WIDE_SPRITES_0_15_0.md).

Les relevés ci-dessous sont historiques.

**28/11/2026 — P3e exact reconstruit, régressions historiques PASS, livraison préparée sans activation.** Candidate 0.15.0-alpha.1 : 160148 octets SHA256 `a216a0e9f19233cb867e4a22cb6e7af5342e9863538baad5268c95010247ebef`, blob `5f3c72b68c3b6b424d173a989eecf757f13f1c01`, source native/link `e0c5a7520fafbbe3b1e2ffa7598ac2080f747458`, 105 commandes/219 AP20, UNIT142 65062 (472 libres), UNIT213 17822 (47712 libres), PC16 max 3658 avec réserve 16384. [CI intégrée 46131159222](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46131159222) : double reconstruction et chaîne DB/IFF/Swap/Capture PASS sur ce hash ; capture étendue et modèles publics Runtime/Compiler encore en exécution au relevé, aucune Gate A complète revendiquée. [CI historiques 46131265679](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46131265679) intégralement PASS : AGAPIC 392, Pattern 184, SafePort 172, Bob 10, toutes sur le même hash. [Préparation exacte 46131720387](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46131720387/job/140938127411) PASS, extraction future des trois payloads depuis journaux CI en lecture seule : LIB 105 chunks, ASC 11, ABK 5 ; tailles reconstruites 160148/16576/6836. ASC SHA256 `520c1a8a4c964b288fc76a337b5a6389e33d28340a98a8b21b342abaddaa1a29`, blob `994f74916ec774b43b69688dce5401d26dd647d1`, ABK SHA256 `f8816b944102c5826f9819b84747acd61fd4468423bf815c25e128a9dcfe4e64`, blob `0f3decda5863337c5a1f95fe1844a95df4d34823`. Preflight strict PASS. L'option `--vasm` du préparateur impose le SHA exact P3, le checkout complet permet la reconstruction historique. Le premier commit de préparation avait omis `fetch-depth: 0`, correction `5f69983`. Aucune modification du code natif depuis le correctif P3e. Relever les trois suites restantes ; si PASS sur ce hash, préparer la bascule atomique du couple Lib/ASC et nouvelle ABK uniquement avec autorisation de l'auteur, en adaptant les consommateurs historiques de provenance. Si FAIL, corriger et requalifier, ne pas utiliser les payloads anciens. Le HEAD conserve exactement les blobs S2c-E1, LAST_GOOD L2b, ASC actif et ABK S2c. B/C/D réelles non testées ; OS V39/40 modélisés, DMA réel, curseur et pixels à vérifier sur Amiga/WinUAE. Aucun autre dépôt, branche, promotion, release ni archive.

**28/11/2026 — P3e/correction de fermeture, campagne visuelle prête hors activation.** [P3d 46130675748](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46130675748) : link double reconstruction PASS, Lib source-only 160140o SHA256 `dfa173bf447f4b1a510da289eee7643edc203e8cb00a5ca8afd01f89e72ed31c`, UNIT142 65062/65534 (472 libres), 105 commandes/219 AP20, PC16 3658 avec réserve 16384. Chaîne DB/IFF/Swap/Capture PASS des deux layouts. Public Runtime et Compiler modèles FAIL sur racine vide après premier Close (préclose v6 vide le registre, le postclose historique ignorait le cas compteur zéro). Correction cff540a : inversion condition uniquement dans builder P3, pré-Get incertain état4 sans canaux, tests références étrangères et résiduelles ; premier run de correction 46131062867 FAIL sur ancre textuelle déjà relaxée, ajustée par e0c5a75. [Requalification P3e 46131159222](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46131159222) à relever, nouveau SHA requis. Ajouter les quatre régressions exactes P3 (AGAPIC, Pattern 184, SafePort 172, Bob 10) via `test_m19_s2d_legacy_gate_a.py`. [Campagne future 46130959446](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46130959446) double génération + preflight strict PASS : ASC 16576o SHA256 `520c1a8a4c964b288fc76a337b5a6389e33d28340a98a8b21b342abaddaa1a29`, ABK 6836o SHA256 `f8816b944102c5826f9819b84747acd61fd4468423bf815c25e128a9dcfe4e64`, 9 écrans, 324 Change/Move chacun, 18 captures et 24 images contrastées. P3 reste source-only ; aucune bascule avant preuve complète et autorisation explicite, LAST_GOOD protégée. B/C/D réelles non testées.

**28/11/2026 — P3c premier link FAIL, P3d requalification intégrée.** [CI initiale 46130520637](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46130520637) : UNIT142 franchit les assertions de placement, puis label hérité p2i_leave_only manquant dans UNIT213. Correction label, garde compte attaché >=4, contrôle ViewPort head/tail borné et pré-Get des allocations/slots/références, garde drop stage. Nouveau banc AP20 public (Runtime/Compiler modèles) : 3 largeurs, 2 versions OS modélisées, 8 mélanges simple/attaché, 3 paires, transitions, troisième frame, refus de largeur/genre/géométrie, OOM, acquisition partielle, échec Change, CloseScreen false/retry. Capture et chaîne P1 rejouées sur P3 exact. CI en attente de preuves ; aucune Lib active ni LAST_GOOD modifiée.

**28/11/2026 — P3b PASS, P3c intégration source-only.** [P3b CI 46129459290](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46129459290) PASS 505 scénarios sur chacun des trois chemins, slice compact 1732o SHA256 `19bdc48e0a8a6572813e80be4fb4a32b9b4194d662d42421e9f02d5df9c117f7`, gain 522o, marge brute UNIT142 472o. P3c assemble la future candidate depuis P1 exact et S2c-E1 exact via observers facultatifs. Nouveau registre v6 même nom, 612o, 3 slots 168o (reçu P2d 96o + métadonnées RGB et IDs). Préclose retire ET reclaim avant CloseScreen, refuse toute ambiguïté, garde header de lifetime jusqu'au BOOL de fermeture. Aucun code persistant ni nouveau token. Routes publiques Show/Move/Exchange/Off/Bank Free, stage retenu pour alternance, drop gardé pour troisième frame ; width commune, génération/hauteur/kind/palette identiques, hotspot zéro, 3 paires. UNIT142 réutilise fenêtre historique et slice compact append après root fixe; UNIT213 remplace routes v5, préfixe capture P1 strictement inchangé. CI de link/reconstruction à relever, tests publics CPU à compléter : aucune revendication de Gate A intégrée ni installable. Aucun changement Lib/ASC/ABK/LAST_GOOD. Auteur « aller avance arrete de tarreter puatin ».

**28/11/2026 — P3a PASS, P3b compactage source-only.** [CI P3a 46129309895](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46129309895) PASS 325 scénarios sur le slice à adresse indépendante, code complet 4882o, slice 2254o dont shim 20o, SHA256 `a7e9e26b038694d4bff727985fc3a21b6c7cd6a85e0df7c9db91688848376d29`. Retire/Reclaim net 2234o excède de 50o la marge brute UNIT142 (2184o), avant raccord registre. P3b ajoute variante `--compact` : remplacer uniquement les trois blocs exacts d'alloc/alias, références et FreeSpriteData déroulés par boucles bornées sur offsets 4/8/52/56/72/76, même ordre, même hauteur blank/frame, 15 comparaisons d'alias, consommation des pointeurs avant OS. Source P2d intacte, slice exact maintenu, 180 nouveaux scénarios d'alias descripteur/stream à hauteur1, avant retraite ou reclaim privé, sur toutes largeurs. Rejouer les trois variantes ; taille et résultat à relever. Même si la taille brute passe, placement effectif Close/End/AP20 et registre restent à qualifier. Aucun changement livré dans la Lib/ASC/ABK/LAST_GOOD.

**28/11/2026 — P2d PASS, P3a étude de placement source-only.** [CI P2d 46129155350](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46129155350) PASS préparation 165, acquisition 341, affichage 298, Move/Change 684 chacun, 272 négatifs, retraite 325. SHA256 retraite P2d `48e52ed1c95b58dd2df7cf68204a986751394241c5ca9c9c111f643a8e2416a2`. [Policy 46129155352](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46129155352) PASS. P3a : `emit_m19_s2d_ext_close_slice.py` extrait les fonctions exactes Retire/Reclaim et leurs trois dépendances (span, no, unreferenced), sans code d'affichage et sans nouveau code de libération. Le modèle prépare avec le composant complet puis appelle le slice à une adresse indépendante ; répète tous les scénarios de retraite/reclaim. Taille assemblée et CI à relever. UNIT142 actif 63350/65534 octets : 2184 octets bruts libres, mais aucune insertion supposée possible sans contrôle de la fenêtre Close/End, du registre et des relocations. Garder un seul registre versionné et aucun pointeur de code persistant ; si duplication source limitée ne tient pas, qualifier séparément une solution AP20 interne. P3 registre et API non encore intégrés. Aucun binaire/ASC/ABK/LAST_GOOD touché.

**28/11/2026 — P2c3 PASS, P2d V39 attaché source-only.** [CI P2c3 46128783824](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46128783824) PASS 316 scénarios, SHA256 `346099f46594adcac2fe3d6d2f02254838df2954859b588d2dd170d7ff53defc`. P2d applique le correctif documenté AllocSpriteDataA V39 sur l'odd strictement détaché : bit7 octet3 et, pour 32/64, octet5/9. Garde taille/alignement/hauteur/TypeOfMem endpoints, aucun champ OS ou DMA écrit ; en cas de refus rollback des deux allocations encore privées. V40+ sans retouche. Acquisition séparée R1, Show/Move/Exchange/Retire modèles étendus V39/40 ; pas de preuve réelle du ROM V39 ni du DMA. CI P2d à relever. P3 : intégration publique/registre durable/Close/End reste à faire. Lib/ASC/ABK/LAST_GOOD inchangés.

**28/11/2026 — P2c2 PASS, P2c3 retrait/reclaim source-only.** [CI P2c2 46128561794](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46128561794) PASS 648 Move, 648 Change, 272 négatifs, SHA256 `c192adfe84ce0611db62022977567547aa246cd37be263f4c30ef1b0fdb9706a`. P1 : capture/chain/mixed-runtime PASS [run initial](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46127045983) ; mixed-compiled initial annulé par timeout, [seconde exécution exacte PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46127317655/job/140924680792), même SHA256 P1 `7741b1945206bf2176ccf1dfed4f8ec8d65c5e64eccd09ae50e5804c53d6da76`. Les quatre suites P1 sont donc PASS par preuves combinées sur le même binaire, pas un run initial intégralement vert. P2c3 inclut P2c2 et ajoute +12 Retire, +16 Reclaim. Reçu 96o ; +84 journal sticky bit31 et masque initial confirmé. État4/5/7/15/31, restitution odd/even uniquement sur reçus certains ; consommer chaque reçu avant appel FreeSprite, corroborer réservations/slots/neutralité, garder toutes allocations si ambiguïté. Vérification huit slots et étendues Chip, deux WaitTOF et snapshots LOF/SHF stables ; peut observer le View courant distinct de l'ancien VP, caller doit garantir chaîne OS sûre. Reclaim état0 privé ou20 retiré, revérification des références, appel FreeSpriteData sur chaque allocation unique avec effacement du pointeur, état32 terminal. Quarantaine sans déduction d'ownership. Source-only ; les preuves sont celles du modèle OS, pas DMA réel, Close/End public ni WinUAE. [CI composants](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2d-ext-prepare-gate-a.yml) à relever. Aucune Lib/ASC/ABK/LAST_GOOD modifiée.

**28/11/2026 — P2c1 PASS, P2c2 déplacement et échange de frame source-only.** [CI P2c1 46128012202](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46128012202) PASS 244 cas SHA256 `41803e181c660a423ca34f372079d45ee7f1c3b87a221be3b6708b7b21ebd2fb`, P2a 150 et P2b-R1 307 reconfirmés ; P1 mixed-runtime 288 changements PASS. P2c2 inclut le source exact P2c1 sans le modifier. Entrées privées +0 Show, +4 Move, +8 Exchange ; record 96o (72o précédents, +72/+76 stage, +80 phase 0 absent/1 privé/2 potentiellement exposé/3 ancienne frame sans références échantillonnées après fences, +84 zéro, +88/+92 LOF/SHF). Même largeur/profondeur/hauteur/palette et provenance à charge du caller. Move valide les deux refs, coordonnées, contexte, listes. Exchange valide les nouvelles allocations disjointes, masque la paire, vérifie deux WaitTOF cachés, remplace odd/even cachés, révèle, contrôle les huit slots Copper/table sans suivre les listes dynamiques, échange les pointeurs. État15 sticky en cas d'incertitude, garde les deux ensembles. Phase3 permet échange inverse ; ne prouve pas libération DMA universelle. Aucun FreeSpriteData ou écriture OS directe. [CI composants](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2d-ext-prepare-gate-a.yml) à relever. Retraite/Close/End et intégration publique restent à établir. Lib, ASC, ABK et LAST_GOOD protégés. Autorisation auteur « continu contonu ».

**28/11/2026 — P2b-R1 PASS, P2c1 première publication source-only.** [CI 46127825060](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46127825060), 150 préparations et 307 reçus avec garde largeur, SHA256 P2b-R1 `e638265435685a5d7295c74c4a17a6403351aaaa8e6e41e287c5b6053dc5bc63`, [policy PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46127825059). P2c1 ajoute `M19_S2D_EXT_HIDDEN_SHOW_MC68020.s` et `test_m19_s2d_ext_hidden_show_cpu.py`. Reçu privé étendu 72o, source V40 archivée (cf. audit R1), géométrie 320x256, caller garantit palette et allocations épinglées. Vérifications de hauteur/alignement/CHIP/ATTACH, mode, VP, table et CopInit. Move odd puis even à x0/y257 (initialisation coordonnées des blanks), ChangeExtSpriteA odd puis even cachés pour attaché, even seul pour simple ; corroboration des slots et positions à chaque appel, Move even final (propagation odd selon source V40), état31 seulement sur succès, état15 sticky après tentative incertaine, aucun Free ni modification directe des structures OS. Ne constitue pas preuve d'atomicité réelle, ne couvre pas encore Move répété, Change Frame ou retraite/Close/End. [CI composants](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2d-ext-prepare-gate-a.yml) à relever. Aucun changement Lib/ASC/ABK/LAST_GOOD.

**28/11/2026 — Correction P2b-R1 issue de l'audit du source OS V40.** Le fichier [simplesprites.asm, révision 39.41](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/simplesprites.asm), blob `9795ab23dfb810f04511002fc05d20df48203027`, est contradictoire avec l'Autodoc : ce snapshot rejette encore GSTAG_ATTACHED. Toujours deux GetExtSpriteA explicites, y compris V40 attaché, sans supposer que la ROM correspond exactement au snapshot. Le source confirme aussi que Get réserve et renseigne ss_num mais ne publie pas SimpleSprites ; MoveSprite installe le descripteur, et ChangeExtSpriteA reprend ss_x/y de l'ancien descripteur. AllocSpriteDataA n'initialise pas ces coordonnées dans ce snapshot : future publication doit d'abord positionner les blanks via MoveSprite hors VP, puis vérifier table et neutralité. Le [gfxbase.i 39.33](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/gfxbase.i), blob `d1ed75e43322452282589b884a4a2c83fd3e63c1`, donne offsets 166 SpriteReserved, 237 MemType, 444 SpriteWidth (mots), 448 SoftSprites (LIB_SIZE=34, IS_SIZE=22, LH_SIZE=14). Lecture seule V39/V40 avec lib_PosSize>=450 ; refus autres versions dans cette voie privée jusqu'à validation de leur layout (pas décision d'abandon OS ultérieur). Préflight matériel : 32px si MemType!=0, 64px si MemType=3 ; largeur existante ou négociation seulement si réservations soft uniquement et aucun objet de largeur différente. Contrôle paire libre avant Get, reçu even/odd + largeur réelle + bit de réservation après Get, conflit odd apparu entre appels => état5, incohérence => quarantaine. Le code OS de négociation peut masquer temporairement les soft sprites ; restauration réelle du curseur à vérifier. Aucun Move/Change/Free/écriture FMODE. Requalification source-only à relever.

**Gates composants précédents :** [P2a/P2b CI 46127548256](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46127548256) PASS 150/187 cas (ancienne version P2b à tag, pas preuve R1) ; P2a SHA256 `ad36c7013356151c8561891ca339fc430ba527f07d904960d1f2496cdef3f95f`, P2b `be0e018f2aa8f2b7dfd14e137570cd531b1acb4ced0534f231851c1d0ac17019` ; [CPU et delivery](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46127548274) PASS. [P1 capture](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46127045983/job/140923838488) PASS 57 régressions 16px + 116 cas larges pour chacun des deux modèles AP20 ; chain PASS ; mixed à relever. P1 in-memory SHA inchangé. S2c-E1 reste active, LAST_GOOD/ASC/ABK intacts.

**28/11/2026 — S2d-P2b, source-only : préparation de deux blanks ExtSprite et reçus d'acquisition.** Deux descripteurs transparents de même largeur, hauteur 1, 2 plans pour simple (odd garde transparent) ou 4 plans pour attaché V40+. GetExtSpriteA par canal explicite 2/4/6 et odd ; tag GSTAG_ATTACHED pour V40+ attaché. État sticky avant le premier Get ; retour exact et ss_num public corroborés, échec second Get conserve reçu even, retour incohérent => quarantaine. Aucun FreeSprite/FreeSpriteData de mémoire potentiellement exposée, aucun Move/Change, aucun accès FMODE. Reçu privé 36 octets, largeur de contexte déclarée par caller sous emprunt registre (pas lecture du mode matériel). [CI P2a/P2b](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2d-ext-prepare-gate-a.yml) à relever ; aucune revendication de validation réelle, de paire atomique ou de détachement DMA. Le prochain composant devra établir neutralité et retraite, puis intégrer publication/changement, contexte et Close/End. P1 chain PASS, autres shards à relever. Aucune modification Lib/ASC/ABK/LAST_GOOD.

**28/11/2026 — P2a premier run FAIL dans le dernier groupe négatif, correction du seul oracle de test.** [CI 46127317618](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46127317618) : assemblage MC68020, contrôles CPU/chemins et identité canonique PASS ; le banc arrive aux corruptions AGSP finales après les cas d'allocation. Le test inversait un bit du compteur de génération, produisant une génération non nulle toujours valide. Désormais cas positif génération non nulle modifiée, cas négatif génération nulle explicite, vérification de chaque mutation via le parseur indépendant avant refus attendu. Aucune modification native ; requalification complète à relever. Le premier run reste FAIL.

**28/11/2026 — S2d-P2a : préparation ExtSprite détachée source-only engagée en parallèle de la qualification P1, autorisation auteur « continu ne tarrete pas ».** [CI P1 46127045983](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46127045983) : shard chain PASS sur les deux modèles AP20, build P1 observé 161096 octets SHA256 `7741b1945206bf2176ccf1dfed4f8ec8d65c5e64eccd09ae50e5804c53d6da76`, blob `3c6faa1ef3b4d833cf357146d05743d3647510c5`, 105 commandes/219 AP20, UNIT213 20498, marge WORD 45036, PC16 max 3658 avec réserve 16384. Autres shards P1 à relever. P2a : validation AGSP v1 complète, InitBitMap, AllocSpriteDataA (A2=bitmap, A1=tags), FreeSpriteData (A2) sur échec seconde allocation. Sprite simple V39+, attaché V40+ seulement pour ce composant : V39 a deux défauts documentés (ATTACH dans les données et GSTAG_ATTACHED), aucun contournement non qualifié ni décision d'abandon de V39. [CI P2a](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2d-ext-prepare-gate-a.yml) à relever. Aucune acquisition de canal ni publication DMA, aucune écriture ExtSprite/FMODE, aucune activation. S2c-E1/ASC/ABK/LAST_GOOD inchangés.

**28/11/2026 — S2d-P1 intégration capture source-only engagée, autorisation auteur « ok on continu ».** [P0 CI 46125716891](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46125716891) PASS : six groupes CPU, fixture 24 images 6836 octets SHA256 `f8816b944102c5826f9819b84747acd61fd4468423bf815c25e128a9dcfe4e64`, régressions S1/S2c et contrôle du couple actif PASS. [Requalification intégrale S2c-E1](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46124380826) PASS. P1 relie le Get AGA Sprite existant aux kernels larges via le pont ScreenBuffer Safe/WaitBlit et la transaction AGSP inchangée : largeur inclusive 16/32/64, workspace 4120+128*W (6168/8216/12312), staging oldlen+96+(W/2)*H, largeur explicite dans les requêtes privées. Builder en mémoire depuis le source exact S2c-E1, vérification du parent SHA et AP20, ancien mode sans option inchangé. [CI P1](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2d-public-capture-gate-a.yml) à relever : aucune validation intégrée revendiquée avant les résultats. Aucune modification DMA, token, bibliothèque, ASC, ABK, LAST_GOOD ni archive. Prochaine étape après qualification P1 : ExtSprite V39+ (P2).

**28/11/2026 — S2d-P0, sources de capture/repack 16/32/64 engagées pour 0.15.0-alpha.1 (pas de Lib intégrée).** Deux kernels MC68020 isolés, dérivés de S2c sans modification de ses sources : descripteur capture +62.W largeur explicite, repack +36.W largeur et +38.W réservé zéro ; stride=W/8, 4*stride*H maximal 8192 octets. AGSP v1 sur disque inchangé ; aucune modification DMA/OS/AP20. Générateur de 24 images contrastées (3 largeurs × 4 familles × 2 frames, sous-palettes RGB24 cohérentes) et banc CPU avec oracle AGSP indépendant, canaris, conservation des entrées, tous les comptes de couleurs, hauteur 1/256, bords, transparence, 16 opaques et refus, remplacements entre largeurs/profondeurs. [CI P0](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m19-s2d-wide-capture-gate-a.yml) à relever ; aucun PASS CPU revendiqué avant résultat. La suite intégrera la capture dans les commandes existantes, puis la voie ExtSprite V39 qualifiée séparément. S2c-E1 reste active, B/C fonctionnelles PASS. Aucun changement du couple actif, archives ni LAST_GOOD.

**28/11/2026 — S2c-P1e Gates B Runtime et C Compiler fonctionnelles PASS** (PRG_STATE=1/-1, RESULT=1 ERR=0 CLEAN_ERR=0, PASS_S2C_MIXED). Chaque mode : 3 Open/Close, 12 Show, 450 Change, 450 Move, 3 Off, 9 retraits auto, 3 saturations -206, AGAPIC 6/6, AGSP 4 plans 6/6 et 3 refus. Chip/Fast sans perte nette ; Fast temporaire 1464 octets récupérée. Attribution à la Lib active par contexte, SHA installé, visuel complet, relance indépendante et D non attestés. L'auteur demande de renforcer le contraste des prochaines campagnes. S2c-E1 reste active (160896 octets, SHA256 `7a4060cb3df1b40cad223af4640ee4be3e19ebb6add9dc0d4ab44aaf2ae1f310`), aucune promotion de LAST_GOOD. [Preuves](M19_S2C_P1E_RUNTIME_COMPILER_2026-11-28.md).

**Chantier suivant : 0.15.0-alpha.1 (M19 S2d)** : capture/repack puis affichage Sprite 16/32/64px ; largeur commune par contexte, API existante, couleur franche et motifs asymétriques. Source-only jusqu'à preuve Gate A et bascule explicitement autorisée. Cible publique 0.15.0 ; objectif final 1.0.0. Ne pas renommer les binaires historiques. [Plan](M19_S2D_WIDE_SPRITES_0_15_0.md).

Les états précédents ci-dessous sont historiques.

**28/11/2026 — S2c-P1e (titre interne S2c-E1) active sur main, autorisation auteur « ben go... ».** Gate A complète par preuves combinées sur le même binaire exact : [premier run](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46123061368), 8 suites historiques PASS, 288 changements + 11 injections P1d + 15 scénarios ViewPort réussis dans chaque layout avant assertion erronée du dernier scénario ; [requalification](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46124380826), jobs ciblés [fences-compiled](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46124380826/job/140915600110) et [fences-runtime](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46124380826/job/140915600178) PASS avec retour -104595462, aucune staging/publication et retraite des deux canaux, peer intact. Correction du seul test `817f26311e231730768f2711cd5dbb37320939d5`, aucune modification native depuis `25cf6e9d7d625b60599eef1749814f1aed472da8`. La CI initiale reste FAIL et le second passage intégral est en cours à ce relevé ; ne pas les annoncer comme runs intégralement verts. CPU/chemins et documentation PASS. Double reconstruction et préflight ASC strict PASS. Lib 160896 octets SHA256 `7a4060cb3df1b40cad223af4640ee4be3e19ebb6add9dc0d4ab44aaf2ae1f310`, blob `9110fe94f0d937207038d77d6df250b99392c54c`. MC68020+, 105 commandes/219 AP20 ; UNIT213 seule modifiée par rapport à P1d (20298 octets, marge 45236), PC16 max 3658 avec réserve 16384. ASC 15459 octets et ABK 1460 octets byte-exacts. P1d historique B FAIL check 5 (`8e17d6f524f320832f7c7489cf27fe4f92b084df`). P1e B/C/D réelles NON TESTÉES ; CI post-activation à relever. LAST_GOOD L2b protégée ; aucune promotion, branche, archive ni release. [Rapport](M19_S2C_P1E_VIEWPORT_CHAIN_2026-11-28.md).

**Prochaine action :** remplacer uniquement la Lib installée, redémarrer complètement WinUAE AGA PAL/68030/JIT ON, relancer le même ASC/ABK en Runtime ; récupérer `RAM:M19_S2C_RUNTIME.TXT` même en FAIL. Ne pas lancer le Compiler avant réussite et clarification Runtime.

**28/11/2026 — P1e, premier Gate A :** [CI 46123061368](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46123061368), 8 suites PASS, les deux mixed FAIL à la dernière assertion de mutation après WaitTOF ; les 288 Change et les 11 injections P1d passent dans chaque layout. Binaire exact 160896 octets SHA256 `7a4060cb3df1b40cad223af4640ee4be3e19ebb6add9dc0d4ab44aaf2ae1f310`, blob `9110fe94f0d937207038d77d6df250b99392c54c`, UNIT213 20298, marge 45236, PC16 max 3658 avec réserve 16384, double reconstruction et préflight strict PASS. L'assertion initiale attendait à tort stage7/check5 et conservation de la frame. Le source s2c_f_refs appelle s2c_l_context immédiatement après le premier WaitTOF, avant le contrôle palette stage7 ; le contrat hérité marque état15 et déclenche la retraite commune (raison6, code public stage6/check60/detail6). Le test corrigé exige ce retour exact, aucune écriture de staging, aucune publication ou déplacement après mutation, FreeSprite impair/pair, au moins deux fences de retraite, mémoire libérée et peer simple intact. Aucun garde ni source native modifié, SHA binaire doit rester identique. Requalification complète plus deux jobs ciblés. CI CPU/chemins initiale PASS ; documentation roadmap trop longue condensée en déplaçant les relevés vers le rapport et NEXT_SESSION existants. Autorisation auteur « ben go... » : bascule P1e uniquement après Gate A complète, LAST_GOOD/ASC/ABK inchangés.

**28/11/2026 — P1d Gate B Runtime FAIL, diagnostic discriminant réussi :** `SPRITE_RC=-17104896` = `-$01050000`, stage 1/check 5/detail 0 : `ViewPort.Next` non nul avant acquisition. `ERR=10`, `CLEAN_ERR=0`, mêmes compteurs que P1c ; Chip 1791328 et Fast 138086880 identiques avant/après. P1d active (S2c-D1, 160812 octets, SHA256 `a1fefebd81763ac9b484d2fbc376e896d6ab5e0b19054bd023f4d0b280c5d026`), B FAIL, C/D non testées. Auteur « pook go » : correction P1e source-only engagée avec diagnostic conservé, parcours borné et read-only des successeurs ; pas de bascule avant Gate A PASS. ASC/ABK/LAST_GOOD inchangés. [Rapport](M19_S2C_P1E_VIEWPORT_CHAIN_2026-11-28.md).

Les statuts précédents ci-dessous sont historiques.

**28/11/2026 — S2c-P1d (titre interne S2c-D1) active sur main, autorisation auteur « go ».** [Gate A intégrée PASS 11/11](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46083896471), source `adcfa65d0f2e8ca402263eb3f0daee90d3471265` : 288 changements + 11 injections de défauts par modèle Runtime/Compiler, capture et régressions historiques PASS ; double reconstruction et préflight ASC strict PASS. Lib 160812 octets SHA256 `a1fefebd81763ac9b484d2fbc376e896d6ab5e0b19054bd023f4d0b280c5d026`, blob `551674f3598c8b0c10a581d9ac7a1f7cf1155659`. MC68020+, 105 commandes/219 AP20 ; UNIT213 seule modifiée (20216 octets, marge 45318), PC16 max 3658 avec réserve 16384. ASC 15459 octets et ABK 1460 octets strictement inchangés. P1c Runtime FAIL -153 conservée dans Git `8f490c4ee9f3609abd763e8ba2f03e4d97de49de`. P1d est un diagnostic, pas un correctif fonctionnel ; B/C/D P1d NON TESTÉES, CI post-activation à relever. LAST_GOOD L2b protégée, aucune promotion, nouvelle branche, archive ni release. [Rapport](M19_S2C_P1D_DIAGNOSTIC_2026-11-28.md).

**Prochaine action :** remplacer uniquement la Lib installée, redémarrer WinUAE AGA PAL/68030/JIT ON, relancer le même ASC/ABK en Runtime ; récupérer `RAM:M19_S2C_RUNTIME.TXT` même en FAIL. Ne pas lancer le Compiler avant le diagnostic Runtime.

**Construction P1d exacte observée dans la CI, pas d'activation :** source `adcfa65d0f2e8ca402263eb3f0daee90d3471265` ; 160812 octets SHA256 `a1fefebd81763ac9b484d2fbc376e896d6ab5e0b19054bd023f4d0b280c5d026`, blob `551674f3598c8b0c10a581d9ac7a1f7cf1155659`, 105 commandes/219 AP20, UNIT213 20216 (45318 libres), PC16 max 3658 y compris réserve 16384, UNIT142 et autres entrées byte-exactes. [CI intégrée P1d](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46083896471), [AGAPIC 392 PASS et identité](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46083896471/job/140788903118). [CPU et chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46083896500). Relevé : 3 jobs réussis, 0 échecs, 7 en attente/exécution ; Gate A complète à établir, B/C/D P1d non testées. P1c demeure seule Lib active, FAIL B.

**28/11/2026 — S2c-P1c Gate B Runtime FAIL** (`PRG_STATE=1`, ERR10, SPRITE_RC=-153, CLEAN_ERR=0). Écran 1 simple complet ; 150 Change/Move ; écran 2 premier attaché ID42/image9 refusé après le premier simple ; écran 3 non atteint. AGAPIC 4/4, capture AGSP 4 plans 4/4, refus 2/2, 2 Close, mémoire finale identique. S2c-P1c reste active (SHA256 `00cdcc0de1f9f79aa1d7aac14b920875b5ed822521f7c30c223ea83f88f6a8bb`), C/D non testées, LAST_GOOD protégée. Auteur « vaa y fait moi tous le diag » : P1d instrumentée source-only, Gate A et reconstruction à relever avant activation. Ne pas lancer le Compiler P1c. [Diagnostic et journal](M19_S2C_P1D_DIAGNOSTIC_2026-11-28.md).

**28/11/2026 — S2c-P1c, candidate de test active sur main, autorisation auteur « va y », puis « ok continu des que c bon ».** [Gate A intégrée PASS 11/11](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46072322336), source `5efc907baadd7c736345a97464023e2695e15c6b` : deux modèles mixtes 288 changements chacun, 392 contrôles AGAPIC et régressions capture, Pattern, SafePort, Bob, DB/IFF/Swap PASS. [Campagne exacte et préflight strict PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46072461473). Lib 159844 octets SHA256 `00cdcc0de1f9f79aa1d7aac14b920875b5ed822521f7c30c223ea83f88f6a8bb` blob `7e8b5320c4098db053afb2bf8ce9f16bf611ff39` ; ASC 15459 octets SHA256 `48b9d1e47d63dd401482cfb0ecc8db0646aba68f173154c26ef2b5051f0496ec` ; nouvelle ABK AGSP_S2C_MIXED.ABK 1460 octets SHA256 `6f9a65305ca2a3ff7a65d8fc3af02afd75bc45810c94392733141bea434bc246`. 105 commandes / 219 AP20, MC68020+, UNIT142 63350, îlot Sprite 213 19246 octets, marge WORD 46288, réserve 16384 vérifiée. Titre binaire exact S2c-P2 (aucune retouche cosmétique). S2r préservée dans Git `31735f84f0da50ea4ba324f9bc63bec9313cd47a`. Gates B/C/D réelles S2c NON TESTÉES. CI post-activation à relever. LAST_GOOD L2b et anciennes ABK inchangées ; aucune promotion, branche, archive ni release. [Rapport](M19_S2C_P1C_PUBLIC_MIXED_2026-11-27.md).

Prochaine action : campagne WinUAE Runtime puis véritable Compiler avec la Lib et les deux ressources canoniques ; conserver les journaux distincts, observation visuelle, mémoire et relance sans reset.

**27/11/2026 — S2c-P1b registre mixte v5 engagé source-only.** 324 octets, 3 slots 72, unique état/reçu, type2/4 et snapshots attachés, retire commun et drain ciblé/collectif. P0c/P0d adaptés aux offsets v5 en source temporaire, aucune Lib modifiée. [Rapport](M19_S2C_P1B_MIXED_REGISTRY_2026-11-27.md). Gate A composant à relever ; P1a capture correctif hauteur 1 en CI.

**27/11/2026 — S2c-P1a intégration capture publique engagée.** Reconstruction S2r exacte, bridge/commit P1i préservés, scratch +1024, noyaux 2/4 plans, offsets AP20 recalculés et réserve obligatoire. Candidate en mémoire uniquement ; Gate A intégrée capture/régressions à relever. Aga Sprite attaché pas encore raccordé. [Rapport](M19_S2C_P1A_PUBLIC_CAPTURE_2026-11-27.md).

**27/11/2026 — S2c-P0d Gate A composant PASS**, [330 changements + 138 cas, régressions 420 + 114](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46069964921), CPU/chemins PASS. Staging de la paire inactive, double WaitTOF avec ancienne frame visible, bascule cachée et ATTACH/Move, ID après confirmation. Services OS modélisés, DMA réel non validé, coût 2 WaitTOF par appel. S2r Lib/ASC/ABK/LAST_GOOD protégées, CI historique en cours au relevé. Suite : intégration transactionnelle capture/commit, registry et Close/End, budget AP20. [Rapport](M19_S2C_P0D_ATTACHED_FRAME_2026-11-27.md).

**27/11/2026 — S2c-P0d frame attachée engagé source-only.** Deux slots E/O, 2 WaitTOF avec ancienne paire visible, staging exact puis publication cachée et ATTACH/Move, ID commit après corroboration ; refus scratch sans mutation active, incertitude état15. Gate A composant à relever. Lib/ASC/ABK/LAST_GOOD S2r inchangées. [Rapport](M19_S2C_P0D_ATTACHED_FRAME_2026-11-27.md).

**27/11/2026 — S2c-P0c Gate A composant PASS**, [420 contrôles MC68020 + 114 retraits S2b](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46069523242), politique CPU/chemins PASS. Affichage initial caché, ATTACH, déplacement pair et retraite à reçus testés sur modèle OS V40. Pas de DMA réel ni d'intégration publique. S2r intégrité corrective PASS, Lib/ASC/ABK/LAST_GOOD inchangées. Suite : changement de frame pair, intégration capture transactionnelle et registry versionné. [Rapport](M19_S2C_P0C_ATTACHED_LIFECYCLE_2026-11-27.md).

**27/11/2026 — S2c-P0c engagé source-only.** CI corrective S2r intégrité/canonique/régressions/docs PASS. Nouveau cycle de vie paire attachée avec reçus, palette odd 17..31, publication initiale cachée puis ATTACH/Move, retrait borné ; Gate A composant à relever. Pas de changement de Lib ni de qualification DMA réelle. [Rapport](M19_S2C_P0C_ATTACHED_LIFECYCLE_2026-11-27.md).

**27/11/2026 — S2c-P0b Gate A PASS**, [46062479398](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46062479398), 74 cas allocation/packing pair Chip détachée, 6 groupes capture/repack S2c et 53 tests historiques. Aucune publication DMA, aucun nouveau token ou binaire actif. Prochain lot : attachement OS et palette, intégration transactionnelle 2/4 plans ; CI globale S2r à relever. [Rapport](M19_S2C_P0_CAPTURE_REPACK_2026-11-27.md).

**27/11/2026 — S2c-P0 capture/repack Gate A PASS**, [46062228480](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46062228480), 6 groupes S2c + 53 tests historiques. P0b flux Chip pairs détachés engagé source-only, Gate A à relever ; aucun affichage ni changement de Lib. [Rapport](M19_S2C_P0_CAPTURE_REPACK_2026-11-27.md).

**27/11/2026 — S2c-P0 engagé, composant isolé source-only.** Accord auteur « ok go ». Capture/repack AGSP v1 16px, 0..3 opaques=2 plans, 4..15=4 plans, refus 16+, oracle MC68020 et régressions S1. Gate A composant à relever ; CI S2r finale encore à relever avant intégration ; Lib S2r active A/B/C fonctionnelles, LAST_GOOD protégée. [Rapport](M19_S2C_P0_CAPTURE_REPACK_2026-11-27.md).

**27/11/2026 — S2r-P1 A/B/C fonctionnelles PASS dans le périmètre du banc.** B Runtime 1/1 (`PRG_STATE=1`, Fast transitoire 128 octets récupérés), C vrai Compiler 1/1 (`-1`, aucun écart cycle), 4/4 Capture/Meta/Negative/Draw, 300 changements/déplacements, 2/2 Open/Close, ERR=CLEAN_ERR=0, pertes nettes Chip/Fast nulles. Capture WinUAE fournie : trois rectangles rouges et trois Sprites distincts simultanés. Pas de preuve de seconde relance indépendante, de SHA installé ou Gate D physique. CI post-activation en échec sur l'accès Git superficiel au prédécesseur S2b ; [correction 21 workflows fetch-depth: 0](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/5c20ee6fca24b5248a7510c29d6586dfac3bfc0f) livrée, résultat final à relever. S2r active inchangée ; LAST_GOOD L2b protégée. Autorisation auteur « oui va y » pour corriger CI et consigner les preuves ; S2c après requalification CI, pas de promotion ni nouvelle Lib. [Résultats et journaux](M19_S2R_RUNTIME_COMPILER_2026-11-27.md).

**27/11/2026 — S2r-P1 candidate active sur main, autorisation auteur « ok va y ».** [Gate A complète PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46059388877) : 8 jobs, 1200 changements Sprite, 600 cycles Show/Off, 20 fermetures et négatifs, 392 contrôles AGAPIC déplacés, DB/IFF/Swap/capture, 184 Pattern, 172 SafePort, 10 suites Bob. [Double construction et préflight ASC strict PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46059623366). Lib 154352 octets SHA256 `7e1dbfc26f9ae455b7cd8eca01a272c1ea1c7b83ad5a0739f631fd766959553a` blob `61d8211e449ffd9cb41e3fb2b6ec9efdf352c88c` ; ASC 11806 octets SHA256 `d06f3c296d45a8766acdf678b03675c99ee702baf776a2f2f50e2da5aa8939e3` blob `f1985251d4d37e978c4ec61b5e06f81fb3559ee4` ; même AGSP_S2B_MULTI.ABK 1012 octets blob `c122c79976bce5afad051f487d77af8cc296f2cc`. UNIT142 63350 (2184 libres), UNIT207 13756 (18978 libres PC16), nouvel îlot 214=3640, PC16 max 13786, 105 commandes / 219 AP20, MC68020+. Gates B/C/D réelles de S2r NON TESTÉES. S2b A/B/C historique dans Git ; LAST_GOOD L2b et toutes ABK protégées. Aucune promotion, autre branche, archive ou release. [Rapport](M19_S2R_REPARTITION_2026-11-27.md).

**27/11/2026 — S2r-P1 engagé en sources, qualification à relever.** Déplacement source des deux fonctions AGAPIC vers un îlot V2 ; réemploi de l'espace pour Close/End sans déplacer les tables Bobs. S2b-P1 reste seule Lib active A/B/C, LAST_GOOD protégée. Aucune bascule. [Rapport](M19_S2R_REPARTITION_2026-11-27.md).

**27/11/2026 — S2b-P1 : Gates A/B/C PASS pour le banc multi-Sprites.** B Runtime (`PRG_STATE=1`) 1/1 et C vrai Compiler (`-1`) 1/1, 300 changements et 300 déplacements chacun, 2/2 ouvertures/fermetures, 6 retraits automatiques, saturation -206 conforme, ERR/CLEAN_ERR=0, pertes Chip/Fast par cycle et écran nulles. CI post-activation `502739d` : 42 succès, 1 skipped, 0 échec. D physique non testée ; observation visuelle, relance Runtime indépendante sans reset et SHA installé non attestés par les logs. Lib/ASC/ABK et LAST_GOOD L2b inchangées. Auteur « ok allons y » : consigner preuves puis audit/répartition source-only sans nouvelle API, préserver ABI et requalifier avant S2c ; aucune promotion ni bascule de nouvelle Lib autorisée par ce relevé. [Résultats et journaux](M19_S2B_RUNTIME_COMPILER_2026-11-27.md).

**27/11/2026 — S2b-P1 candidate active, autorisation auteur « ok go ».** [Gate A intégrée PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46041721740), source `f49a027ce466b4968c60db0dab901b53751aecd2` : 1200 changements d'image, 600 cycles Show/Off, 20 fermetures collectives et négatifs dans deux modèles AP20 ; chain DB/IFF/Swap/capture, 184 Pattern, 172 SafePort, 10 suites Bob ; 7 jobs PASS. [Reconstruction et préflight ASC strict PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46042040810). Lib 152876 octets SHA256 `b44edbbcf4b3c02cb6527ea0f002bee863c992dd4b670636e7431a1b69e1a2fa` blob `6a9493b69c5fa64a0cb167722423cfee7f18bbb3` ; ASC 8954 octets SHA256 `2cda351432ba495589c4848ef8c2d640426e18c6e71287d643a506e2e21acde0` blob `2d1737f64cff84a24ff7551386abd672dc59b738` ; nouvelle ABK 1012 octets SHA256 `eb0060bce79d15785d5d6f6caf31f8819adfd518b0e179dca5feb025b80b2c78` blob `c122c79976bce5afad051f487d77af8cc296f2cc`. UNIT142 65524 (10 libres), UNIT207 13756 (18978 libres PC16), PC16 max 13786, 105 commandes/214 AP20, MC68020+. B/C/D réelles non testées. Anciennes ABK et LAST_GOOD L2b inchangées. S2a A/B/C validée dans Git ; aucun changement de release ou branche. [Rapport](M19_S2B_MULTI_SPRITE_2026-11-27.md).

**27/11/2026 — S2b-P1 reconstruction exacte PASS, 152876 octets, UNIT142=65524 (10 libres), UNIT207=13756.** [CI build](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46039878902). Tests publics multi-sprites et régressions 2D intégrées ajoutés ; Gate A publique à relever. [Rapport](M19_S2B_MULTI_SPRITE_2026-11-27.md). Aucune activation ; S2a validée et LAST_GOOD conservées.

**27/11/2026 — S2b-P1 composants PASS 2179 cas ([CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46038863865)), raccordement public et Close/End en sources.** Premier UNIT142 à 65732 (+198 sur limite) refusé ; compaction locale source appliquée, nouvelle construction intégrée à relever. [Rapport](M19_S2B_MULTI_SPRITE_2026-11-27.md). Aucune nouvelle Lib ni ASC ; S2a reste active. La Gate A publique complète reste requise.

**27/11/2026 — S2b-P1 composants sources :** registre v4 inline (240 octets), allocation de paires/palette et retrait collectif/ID/banque écrits. [Contrat et CI](M19_S2B_MULTI_SPRITE_2026-11-27.md). Gate composant à relever ; aucun raccordement AP20/Close legacy ni nouvelle Lib. S2a et LAST_GOOD intactes.

**27/11/2026 — S2b-P0 retrait par paire : [114 cas MC68020 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46037779887).** Source `b7e7b2e71c3393cfd81cad080f3ecc25422f7b3e`, politique CPU/delivery et paire active S2a vérifiées avant/après. Retrait indépendant des paires 2/3, 4/5, 6/7, six ordres de retrait des trois paires actives, reçus partiels, références tardives et retry. Seulement composant CPU + OS modélisé ; intégration registry/Close/End, Gate A intégrée et B/C/D S2b encore à faire. S2a validée A/B/C reste active, LAST_GOOD inchangée.

**27/11/2026 — S2a-P1 clôturée fonctionnellement.** Gate A complète PASS, CI post-activation 39 PASS / 1 skipped / 0 échec, B Runtime 2/2 et C vrai Compiler 1/1 PASS stricts, 300 changements, 300 déplacements, six fermetures, zéro perte nette ou temporaire mesurée ; animation confirmée par l'auteur (« oui lanimation est ok on peux continuer »). D non testée. S2b engagé, S2a reste active et LAST_GOOD L2b protégée. [Résultats et journaux](M19_S2A_RUNTIME_COMPILER_2026-11-27.md). [S2b](M19_S2B_MULTI_SPRITE_2026-11-27.md).

**27/11/2026 — S2a-P1 active sur main, autorisation auteur « ol continu jusqua la lib ».** [Gate A complète PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45907171922), commit source `91a4acf89f511420ba0a87515ec2a85b6d124277` : 10 jobs réussis, 400 changements d'image et négatifs, 200 cycles/20 fermetures P2m hérités, DB/IFF/Swap/capture, 184 Pattern, 172 SafePort, 10 suites Bob, reconstruction exacte et préflight strict PASS. Lib 151164 octets SHA256 `1d13ff815aa3b448e420f6783dbac967c03efca2fbb65932e783ec72502e58d2` blob `190504fd46494224c6c32e20f17dcc3d6a027684`; ASC 7265 octets SHA256 `d191282714b43d38b07585fa1054895885f8b2d1be403abcfd9f5f76d993ebdb` blob `ac74e8773a86914a00f3a153487afe61a9803efc`; nouvelle banque de campagne AGSP_S2A_ANIMATION.ABK 372 octets SHA256 `4b13eb9ac278ad56a73c043327a11d48a3d79d65807563409d94e64aa16d50aa` blob `210179c9328e1ff032070b2dd40ffa8849e8294a`. 105 commandes / 214 AP20, MC68020+, UNIT142 65424 (110 libres) inchangée, UNIT207 12142, PC16 max 12172, marge 20592. Uniquement UNIT207 et titre changés depuis P2m. Aucun changement LAST_GOOD L2b, ancien ABK ou archive, aucun autre dépôt, branche, promotion ou release. B/C/D S2a non testées. L'ancien P2m reste dans Git. [Rapport](M19_S2A_PUBLIC_FRAME_CHANGE_2026-11-26.md).

**26/11/2026 — S2a-P1 construit, 400 changements publics et négatifs PASS ; Gate A 30 min annulée pendant la suite héritée.** Requalification parallèle à SHA exact `1d13ff815aa3b448e420f6783dbac967c03efca2fbb65932e783ec72502e58d2`, ASC et ABK futurs préparés en CI lecture seule. Autorisation auteur « ol continu jusqua la lib » ; livrer uniquement après PASS complet.

**26/11/2026 — S2a-P1 intégré en sources.** [Contrat, builder, Gate A publique](M19_S2A_PUBLIC_FRAME_CHANGE_2026-11-26.md). P2m active et protégée ; CI S2a à relever, aucune nouvelle Lib ni ASC.

**26/11/2026 — S2a engagé, premier composant source seul.** [S2a — staging et contrat](M19_S2A_FRAME_STAGE_2026-11-26.md). P2m reste active ; pas de nouveau token, Lib, ASC ou promotion. CI composant [PASS 148 cas MC68020](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45896382931) ; intégration/publication DMA et Gates B/C/D S2a non acquises.

**26/11/2026 — clôture fonctionnelle P2m, accord auteur « oui passons a la suite du chantier sprite » puis « ok go ».** Gate B Runtime fonctionnelle validée (trois derniers PASS stricts), Gate C Compiler fonctionnelle 2/2 (PASS strict 1/2 ; ERR14 sur écart Fast temporaire 128 octets). Aucun écart net de Chip/Fast par exécution. D physique non testée. Auteur accepte la clôture fonctionnelle avec réserve ; aucune promotion LAST_GOOD. Les fichiers RAM conservés expliquent les différences entre lancements selon l'auteur ; leur coût exact n'a pas été isolé. La Lib et l'ASC exacts restent actifs, LAST_GOOD L2b protégée. Prochaine étape S2a : changement d'image à chaud, source-only avant Gate A, sans nouveau token. [Résultats et journaux originaux](M19_S1_P2M_RUNTIME_COMPILER_2026-11-26.md).

**26/11/2026 — S1-P2m active sur main, Gate A complète PASS.** Lib 149400 octets, SHA256 `5ee0c4bf7ec526085a97287ca04ded97778bd60761a3247f969c9c045440b0be`, blob `a29e86a6414021e19b87615681dcc08fe406518c`, 105 commandes / 214 AP20, MC68020+. [Gate A](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45891037257) (source ee70cdf84e4ec1896eb657b07e2a2876d2244932) : 100 cycles et 10 fermetures par modèle AP20, cas négatifs, 184 Pattern, 172 SafePort, 10 suites Bob, DB/IFF/Swap/capture ; reconstruction identique et préflight strict PASS. [Reconstruction indépendante](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45891360197). UNIT142 65424 (110 libres), UNIT207 10380 (22354 libres PC16), PC16 max 10410. ASC 6700 octets SHA256 `84d2dfddc753e2c05d8a05ff991fe8b4f3e6d36daa20110cc447add547aaa684`, blob `ddd9b676b9a3d4c0f4cccf08ca058cade61df9aa`. À la livraison : B/C/D non testées (voir actualisation ci-dessus). LAST_GOOD L2b et ABK inchangées. Autorisation auteur « continu livre moi cette lib ». P2l-c historique rejetée en relance fonctionnelle.

[Rapport et protocole fonctionnel](M19_S1_P2M_FUNCTIONAL_LIFECYCLE_2026-11-26.md).

## Historique S1-P2l-c — Gate A PASS, relance Runtime FAIL

**S1-P2l-c ancienne candidate (26/11/2026).** Autorisation auteur « va y ct inplicite! » après Gate A PASS. Lib 150056 octets, SHA256 `148b4d06702f84dd6de3eacd069a55c4759164bb4dd3c74f319f81e6f077f3f5`, blob `86d9497e3a2d5446001b9b41fc25d2e6a878ae50`, 105 commandes / 214 AP20, MC68020+. [Gate A complète PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45877952385) : 532 contrôles (496 hérités + 36 détail idle). [Reconstruction exacte et préflight strict PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45880559895). UNIT142 65276, marge 258 ; UNIT207 11178, PC16 max 11208, marge 21556 ; helper natif 114 octets, patch 8 octets à 10978. ASC unique 6425 octets SHA256 `25a50fd84962dcdd0a52a45d496ad3413676d37aa4b3df4c2d74391d18c4a89e`, blob `fad7c3f78a20907f25a0e8072508c5c2c9e9b409`. ABK inchangée (532 octets) et LAST_GOOD L2b protégée. B/C/D NON TESTÉES sur P2l-c ; CI post-activation à relever. Aucune libération ni réemploi DMA.

**Test maintenant :** [Lib](../dist/AMOSPro_AGA.Lib), [ASC](../tests/current/SPRITE_PUBLIC.asc), [ABK](../tests/current/AGSP_S1P1E_FINAL.ABK). Reset WinUAE complet sans restauration de Save State, AGA PAL 68030/JIT ON, AMOS Runtime. Phase 1 : Sprite=1, 100 mouvements, DIAG_START=-131, DIAG_ACTIVE=-180. Enregistrer RAM:M19_P2LC_P1_RUNTIME.TXT ; si RESULT=1 et DIAG_ROUTE_OK=1, phase 2 sans reset, Sprite=-123 attendu, 0 déplacement, RAM:M19_P2LC_P2_RUNTIME.TXT. Relever les quatre retours : -256-MASK détail (1 View, 2 LOF, 4 SHF, 8 WAIT, 16 copinit non vérifiable, 32 copinit changé), -185 si indéterminé, -190 seulement observation compatible, jamais preuve DMA. Ne pas relancer phase 1 sans reset ; ERR10 est attendu en quarantaine. [Protocole](../tests/current/README.md) · [Rapport](M19_S1_P2L_C_IDLE_DETAIL_2026-11-26.md). Compiler reporté ; aucune promotion.

## Historique S1-P2l-b — résultats Runtime

**26/11/2026 — Gate B Runtime P2l-b PASS 2/2, réemploi DMA NON VALIDÉ.** [FAIL initial](evidence/M19_S1P2LB_PHASE1_INITIAL_FAIL_RUNTIME_2026-11-26.TXT) : ERR10, DIAG_START=-185, Sprite=-123, 0 mouvement, nettoyage et mémoire stables. Après reprise à froid, [phase 1](evidence/M19_S1P2LB_PHASE1_RUNTIME_2026-11-26.TXT) et [phase 2](evidence/M19_S1P2LB_PHASE2_RUNTIME_2026-11-26.TXT) : PRG_STATE=1, CPU_ATTNFLAGS=32823, RESULT=1, ERR/CLEAN_ERR=0, DIAG_ROUTE_OK=1. Phase 1 : -131/-180/-185/-185, Sprite=1, 100 mouvements ; Chip -200, Fast -168. Phase 2 : -185 aux quatre points, Sprite=-123 attendu, 0 mouvement, mémoire stable pendant l'essai ; entre phases Fast -648 d'origine indéterminée, Chip stable. OBS_PENDING et DMA_FREE_PROVEN=0 dans les deux phases. SHA installé attribué par contexte, pas mesuré dans WinUAE. CI post-activation 33/33 PASS sur 0b92f04. Une nouvelle phase 1 sans reset reproduit ERR10 selon l'auteur, conformément à la quarantaine. Aucun réaffichage validé. C reportée par décision auteur (« ok va y » après proposition de poursuivre P2l-c), D non testée.

[Chantier P2l-c](M19_S1_P2L_C_IDLE_DETAIL_2026-11-26.md) : masque de refus idle sur le même diagnostic, aucun changement de politique DMA. Gate A et préflight strict PASS ; voir la candidate active ci-dessus. Parent P2l-b conservé dans Git et LAST_GOOD protégée.

## S1-P2l-b — identité historique et protocole exécuté

Auteur « oui va y » : bascule canonique conjointe autorisée, sans promotion. [Rapport](M19_S1_P2L_B_DIAG_ROUTE_2026-11-26.md). [Lib](../dist/AMOSPro_AGA.Lib) 149940 octets, SHA256 `d9b690287c82c52a766d5ab4b015bb29d25057cbe55a630c0e30d88d46bd4ab1`, blob `17136bee1d0ac8ae1e5d9431c51fd1bdf24129f2`, 105 commandes / 214 AP20, MC68020+. [Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45867701424), source native exacte f38c257f1767a6f609f742238adf6e892cc38155 ; 496 contrôles (54 Sprite, 12 transaction, 42 observations, 2 réserve, 20 route, 184 Pattern, 172 SafePort, 10 suites Bob), deux layouts. UNIT142 65276 inchangée, UNIT207 11064, PC16 max 11094, marge 21670. [Reconstruction exacte PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45874276747) après correction du contrôle de titre multiple, preuve du parent P2k et deux mutations rejetées. [ASC](../tests/current/SPRITE_PUBLIC.asc) 5998 octets, SHA256 `a4ab96585d9e95c65dfaf42b76d9ba8b764c4e50e5cbd2d97d56a1947712d239`, blob `ec46d8c6267b97d96c0e051a3c178c6f09772f2d`. ABK et LAST_GOOD L2b inchangées. CI de provenance adaptée ; CI post-activation 33/33 PASS. B Runtime PASS 2/2 ; C reportée, D non testée. Parent P2k r4 A/B/C et son ASC exact conservés dans Git au commit dc73ab6a055e6e02d991568b134ee5975b1c0a11 et journaux originaux inchangés.

**Protocole exécuté (ne pas relancer) :** installer Lib, reset initial WinUAE AGA PAL 68030/JIT ON, charger le seul ASC et la même ABK. Runtime phase 1 : Sprite=1, 100 déplacements, fermeture OK, DIAG_START=-131, DIAG_ACTIVE=-180, relever DIAG_CLOSE et DIAG_FRONT. Si RESULT=1 et DIAG_ROUTE_OK=1, relancer le même ASC sans reset ni réinstallation, phase 2 : Sprite=-123 attendu, 0 déplacement, Off/Close OK ; relever quatre observations. RAM:M19_S1P2LB_PHASE1.TXT et RAM:M19_S1P2LB_PHASE2.TXT. Aucun debugger. -190 = deux observations compatibles uniquement, pas preuve DMA. DMA_FREE_PROVEN=0 et Bank Free(29)=0 restent impératifs. En cas de FAIL, Guru, DIAG_ROUTE_FAIL ou refus de restitution -189, arrêter et conserver le journal. [Protocole exact](../tests/current/README.md). Compiler seulement après diagnostic Runtime ; pas de réemploi, réaffichage ni libération.

## S1-P2l-a — Gate A PASS, capacité UNIT207 et observation DMA, source-only

Auteur « ok allons y ». [Rapport et contrat](M19_S1_P2L_A_CAPACITY_DMA_OBSERVE_2026-11-26.md). Au jalon P2l-a, P2k r4 A/B/C était active et protégée ; LAST_GOOD L2b et ASC/ABK étaient inchangés. UNIT142 figée 65276/65534, 258 octets libres ; UNIT207 10208, marge PC16 calculée 22526 avant append. Builder source-only ajoute un observateur privé après le préfixe P2k exact, sans token ni appel public ; teste frontière de taille et +16384 octets en mémoire. Observe reçu Close, flags=4, Gfx indépendante, deux snapshots Copper/table et WaitTOF, restitue le verrou. **[Gate A complète P2l-a PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45865653811)** sur d467a131d7628842d14c1368995db725f615a195, job 140067676803, 149892 octets, SHA256 `c94a75424c03c236c33a3b4e6356978878dd04ae769ea3d25e8ec114fd9e6060`, blob `f44083d21ba84f403dfee8e84a9653a45373a3d6`, 105 commandes / 214 entrées AP20. UNIT142 65276 (258 octets libres) inchangée, UNIT207 11020 (10986 natifs + 34 dispatcher), observation 812 octets, PC16 max 11050, marge PC16 restante 21714 ; réserve +16384 testée (PC16 27434) dans les deux modèles. 54 Sprite, 12 transactions, 42 observations, 2 croissance, 184 Pattern, 172 SafePort, 10 suites Bob = 476 contrôles, et chaîne DB/IFF/Swap/capture deux layouts. MC68020, OS simulé, B/C/D non testées. Aucune preuve DMA ni nouvelle Lib installable. Bob Auto Update PASS 45865653766 ; export strict PASS dans Artifact integrity 45865653804, qui échoue ensuite sur l'ancien audit input-state (208 vs 214 entrées). Audit corrigé par restauration des quatre spans Close/End, comparaison stricte L2b et maintien des sept LEA/huit négatifs ; nouvelle CI à relever. B/C/D P2l-a non testées. Pas de bascule.

## S1-P2k r4 — historique, Gates A/B/C PASS (campagne deux phases)

Auteur « va y » (26/11/2026) : bascule autorisée uniquement de la Lib de travail et de l'ASC actif, sur main. Lib 149080 octets, SHA256 `ecfee351e9afbff95dfbfd16ab805b896e8c4889147f70136dd5b1c8dcbdee41`, blob `0841bdc692006e7eb18ae5cc2b1df4a9fc4135f8`, 105 commandes / 214 AP20, MC68020+. [Gate A exacte PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45705955562) sur 0629798c86089a4fb78079b3e0f5adfe09dc8cf1, 54 Sprite, 12 transactionnels, 184 Pattern, 172 SafePort, 10 suites Bob, DB/IFF/Swap/capture deux layouts. UNIT142 65276/65534, groupe Sprite 10174, PC16 max 10238. [Reconstruction et préflight strict ASC PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45786061729). ASC [SPRITE_PUBLIC.asc](../tests/current/SPRITE_PUBLIC.asc), 4630 octets, SHA256 `987d45cd1f14aa62df944c7af35eda6884b0a44a70d3b7f0415e0ff2dd8a2c1e`, blob `497fc8733ca3cc4a285db6e413da43a2b5f3ebdb`. ABK inchangée. LAST_GOOD L2b protégée, 136708 octets, blob 2809b4b409eea9e234df1b96bf2b08bd393d8c85. B Runtime et C Compiler deux phases PASS (26/11/2026), D non testée ; CI post-activation 27/29 PASS, deux contrôles historiques FAIL (voir rapport). P2j précédente conservée dans Git, PASS Runtime limité après reset. [Rapport](M19_S1_P2K_TRANSACTION_2026-11-25.md).

**Résultats auteur du 26/11/2026 :** [phase 1](evidence/M19_S1P2K_PHASE1_RUNTIME_2026-11-26.TXT) · [phase 2](evidence/M19_S1P2K_PHASE2_RUNTIME_2026-11-26.TXT). SOURCE_TAG M19_S1P2K_R4_TRANSACTION_V1, PRG_STATE 1, CPU_ATTNFLAGS 32823. Phase 1 Sprite=1, Move=1, 100 moves, Off/Close=1, Chip -200, Fast -168 ; phase 2 Sprite=-123 attendu, 0 moves, Off/Close=1, Chip/Fast stables dans l'essai, ERR/CLEAN_ERR=0 et RESULT=1 dans les deux phases. Entre les phases, Fast Free -544 octets d'origine indéterminée. DMA_FREE_PROVEN=0 : aucune preuve de libération DMA ni de réaffichage. La relance normale atteint la quarantaine, pas le refus -132. L'arrêt forcé pendant instruction native reste hors validation. **Gate C :** [phase 1 compilée](evidence/M19_S1P2K_PHASE1_COMPILED_2026-11-26.TXT) · [phase 2 compilée](evidence/M19_S1P2K_PHASE2_COMPILED_2026-11-26.TXT). PRG_STATE -1, RUN_MODE COMPILED, CPU_ATTNFLAGS 32823. Phase 1 : Sprite/Move=1, 100 mouvements, Off/Close=1, Chip -200, Fast -168. Phase 2 : Sprite=-123 attendu, 0 mouvement, Off/Close=1, Chip/Fast stables pendant l'essai. ERR/CLEAN_ERR=0, RESULT=1, DMA_FREE_PROVEN=0 dans les deux phases. Entre phases compilées : Chip -8, Fast -608, origine indéterminée. Gates B et C PASS limitées à ce scénario, pas de preuve DMA ni de réaffichage. Prochaine étape proposée : plan de capacité UNIT142 (258 octets disponibles), puis récupération ou réemploi DMA prouvé sur une candidate source-only, avant essais répétés de réaffichage. Deux échecs CI historiques restent à traiter. Aucune modification de code, bascule, promotion ou nouvel essai demandé par ce constat.

## S1-P2j — historique, Gate A PASS / Gate B limitée PASS après reset

S1-P2j : 148296 octets, SHA256 `47d554866f1c04a63f9111dafd8bc64c9b937fc8e2ea9706ab6f20d12777b05a`, blob `29d9863a846179f43ac540d85afd7666f6405af0`, 105 commandes / 214 AP20, MC68020+. [Gate A exacte PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45690711843) sur 51bf3bdc176feb5eccdf4ec6b700e5533c20656e : 54 scénarios Sprite, 184 Pattern, 172 SafePort, 10 suites Bob et chaîne DB/IFF/Swap/capture dans les deux modèles AP20. UNIT142 64560 octets, groupe Sprite natif 10104 octets. B limitée PASS après reset (journal auteur) ; C/D non testées. Un seul ensemble exposé conservé (192 octets Chip, 152 octets registre/record pour l'image 3, hors overhead). Aucune preuve DMA free ; aucun réaffichage après Off, reset avant nouvel essai. LAST_GOOD L2b inchangée, blob 2809b4b409eea9e234df1b96bf2b08bd393d8c85.

[Audit et correctif](M19_S1_P2J_RUNTIME_REPAIR_2026-11-25.md). P2i Runtime FAIL ERR10, 0 mouvements, Chip -170744 ; [journal original](evidence/M19_S1_PUBLIC_RUNTIME_2026-11-25.TXT). Refus natif exact P2i inconnu. Nouvelle ASC active [SPRITE_PUBLIC.asc](../tests/current/SPRITE_PUBLIC.asc), ABK inchangée. Reset WinUAE, installer Lib P2j, lancer une seule fois Runtime et transmettre RAM:M19_S1P2J_RUNTIME.TXT. [Protocole](../tests/current/README.md). Aucune promotion ; contrôles CI après activation à relever.

## S1-P2i — historique, Runtime rejetée ERR10

S1-P2i livrée sur main dans dist/AMOSPro_AGA.Lib : 149384 octets, SHA256 `89b7a9ead30152d2088ca761e81f7016a47bab451024c637009426d7ba777b96`, blob `fde85e98c3209e8affc6044532d68bfa8bba4006`, 105 commandes / 214 AP20, MC68020+. [Gate A intégrée PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45682158541) sur 7bf4504f845892b9cab7d0fca40569bfde49ea2e : 34 scénarios Sprite (17 dans chaque modèle AP20), 184 Pattern, 172 SafePort, 10 suites Bob, chaîne DB/IFF/Swap/capture dans les deux modèles. UNIT142 65194 octets, groupe Sprite natif 10558 octets. B/C/D réelles non testées ; aucune preuve DMA matérielle nouvelle. LAST_GOOD L2b inchangée (blob 2809b4b409eea9e234df1b96bf2b08bd393d8c85). Test actif : tests/current/SPRITE_PUBLIC.asc et AGSP_S1P1E_FINAL.ABK ; T06 conservé dans tests/proto/t06_pattern.

[Rapport](M19_S1_P2I_INTEGRATED_SPRITE_2026-11-25.md) · [Protocole Runtime](../tests/current/README.md) · [builder](../tools/build_m19_s1p2i_in_memory.py). Prochaine action : Runtime seul, sans debugger. Journal RAM:M19_S1_PUBLIC_RUNTIME.TXT. CI après activation à relever.

## S1-P2h — registre persistant, étape CPU PASS

[Rapport](M19_S1_P2H_PERSISTENT_ROOT_2026-11-25.md) · [source](../src/native/m19_s1/M19_S1P2H_PERSIST_ROOT_MC68020.s) · [tests CPU](../tools/test_m19_s1p2h_persist_root_cpu.py). P2g r2 [30 cas CPU PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45679517861), UNIT142 65030, marge 504 octets. P2h : sémaphore Exec nommé privé, allocation 112 octets, root P2f/P2g 16 octets, nom embarqué, emprunt non bloquant, double lookup anti-course, suppression/free lorsque root complètement vide. Pending retrouvé après rechargement sans pointeur code ; aucun vol de lock mort. CI composant à relever, pas encore raccordé à UNIT142, vérifier plafond AP20 avant intégration. Aucune preuve DMA nouvelle. P1i et LAST_GOOD intactes, pas de test manuel.

**Qualification P2g r2 : [CI PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45679517861)** (commit a9ea7a74d12dc40b88f7debffcf7da90e3d480a8, OS simulé). Journal CI : 15 scénarios Close + 15 End = 30 PASS ; P2f 40 PASS ; vérification des deux Libs PASS. Candidate source-only 144664 octets, SHA256 `317acc86895ae37b69307c31e6facd7894b12fd863c7e5ce62ba6f630274bba4`, UNIT142 65030 octets, root +65014, cibles 63334/63368/64434/64462, 102 commandes/208 AP20. Marge sous plafond 65534 = 504 octets. Aucun binaire installé, Gates B/C/D non testées, DMA réel non démontré.

**P2h : étape de test CPU réussie** dans [CI 45680011267](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45680011267), job 139437735624 sur commit 13591cc6086bce05806abf54c2443f0730cb75ea : `Assemble and execute persistent root (mocked Exec)` completed/success. Le job complet poursuit P2f/P2g au moment du relevé ; ne pas anticiper sa conclusion. Documentation et politique CPU/livraison PASS. P2g mesurée 65030 octets pour UNIT142 : seulement 504 octets libres. Le prochain raccordement doit garder la gestion persistante hors de cette unité ou réorganiser le source avec vérification AP20 complète ; pas de duplication non bornée. P2h reste composant isolé ; pas de preuve réelle Exec ni DMA.

## S1-P2g r2 — correction du builder, CI à relever

[Rapport](M19_S1_P2G_RECLAIM_2026-11-25.md) · [source](../src/native/m19_s1/M19_S1P2G_RECLAIM_MC68020.s) · [banc CPU](../tools/test_m19_s1p2g_reclaim_cpu.py). P2f [40 scénarios MC68020 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45675885915), candidate SHA256 fe054ed9a55804ea5427a6b10f749f5d1329b1910520c5aaff722b0f23037279, UNIT142 64450. Builder P2f option reclaim=True ; deux wrappers CloseScreen réels, reçu BOOL, refus si fermeture échoue. Après succès : condition stricte ActiView=0 / LOF-SHF attente / Sprite neutre, P2e et relecture, FreeVec privé seulement si garde réussie ; sinon pending. Pas de preuve DMA universelle, pas de producteur public, persistance hors code en cas d'unload encore à réaliser. CI r1 FAIL sur longueur de signature du builder ($128), P2a/e/f PASS ; r2 compare chaque span sur len(expected), critères inchangés. CI r2 à relever, aucun test WinUAE demandé, P1i/LAST_GOOD inchangées.

## S1-P2f — Close/End guard intégré en source, CI à relever

[Rapport](M19_S1_P2F_CLOSE_END_GUARD_2026-11-25.md) · [builder](../tools/build_m19_s1p2f_close_guard_in_memory.py) · [banc CPU](../tools/test_m19_s1p2f_close_guard_cpu.py). P2e Gate A composant [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45674243613), politique CPU/livraison PASS. P2f reconstitution source de UNIT142 sur P1i exacte, deux BRA.L/NOP dans les spans $9D4/$9DC, signatures Close/End et autres unités conservées ; garde propriétaire Sprite avant teardown VP, pas de changement callbacks Bob. Racine sans producteur public, refus si canaux encore détenus, conservation du record et de la Chip exposée. Pas de FreeVec, réclamation et producteur encore bloquants. P2f CI à relever, B/C/D non testées. Lib P1i et LAST_GOOD intactes ; aucun test WinUAE demandé. Roadmap condensée pour corriger son garde de longueur.

## S1-P2e — retrait natif logique source-only

[Rapport et contrat](M19_S1_P2E_NATIVE_RETIRE_2026-11-25.md) · [routine MC68020](../src/native/m19_s1/M19_S1P2E_RETIRE_MC68020.s) · [banc CPU](../tools/test_m19_s1p2e_retire_cpu.py). ChangeSprite blank, deux WaitTOF, FreeSprite 3/2 selon reçus, deux WaitTOF, contrôle copinit et SimpleSprites. État propriétaire conservé en cas de refus, retrait idempotent, aucun FreeVec sur allocation exposée. Tests CPU avec OS simulé en CI à relever, pas de test manuel. Close/End : contrat établi, hooks non modifiés ; intégration et réclamation sûre restent à faire. P1i et LAST_GOOD intactes, aucun nouveau token/binaire.

## S1-P2d r2 — séquence Runtime et références OS échantillonnées PASS

[Rapport](M19_S1_P2D_OS_AUDIT_2026-11-25.md). P2d r2 a terminé. Pas de relance à l'identique. DMA_FREE_PROVEN 0 ; prochaine étape contrat de retrait et intégration source-only, sans debugger.

## 25/11/2026 — P2d r2 : références OS retirées, contrôle positif réévalué hors ligne

[Journal original inchangé](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/evidence/M19_S1P2D2_OS_RUNTIME_2026-11-25.TXT), 6187 octets, 237 lignes CRLF, SHA256 `da6cd4c53f58bce0ad339166d478d426ce198b631295d370ec12087cfa0e6dfc`, blob `d0798ca32775043dbc455911b6c4c7a75d599d3e`. ASC exact [r2](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/2cfc8365bc144fd726f21dfe59fb21bdaaa0aa71/tests/proto/sprite_s1_os_audit/SPRITE_OS_PROBE.asc), blob 4b74f84874ce0f417d0abab17ef73f8314336a28. Runtime PRG_STATE 1, RESULT 1 ERR 0, 100 mouvements, palette OK, source effacée, blank 150 VBL, FREES 2, CLOSE_RETURNED 1, SAMPLES 6 AUDIT_BAD 0, POST_WAITTOF 60. Lib P1i attribuée par contexte, SHA installé non relevé. Journal brut conserve ACTIVE_POSITIVE 0, BLANK_POSITIVE 1, FREE_REFS 0 CLOSE_REFS 0 FINAL_REFS 0 et VERDICT INCONCLUSIVE_OS_REFS. Ne jamais le réécrire.

| Phase | Réservation (hex) | COP2 | DESC2 | DESC3 | Références copinit + table |
| --- | --- | --- | --- | --- | --- |
| 0 initiale | 01 | 00000518 | 00000000 | 00000000 | 0 |
| 1 active | 0D | 0001E4EC | 0001E4BC | 00000000 | 2 |
| 2 blank | 0D | 0001E534 | 0001E4BC | 00000000 | 2 |
| 3 FreeSprite | 01 | 00000518 | 00000000 | 00000000 | 0 |
| 4 fermeture + 3 WaitTOF | 01 | 00000518 | 00000000 | 00000000 | 0 |
| 5 +60 WaitTOF | 01 | 00000518 | 00000000 | 00000000 | 0 |

Le test actif demandait en plus _SP(3)=_PAIR. Or 3 est réservé par GetSprite mais n'est jamais publié par ChangeSprite ; DESC3 reste nul sur les six relevés, alors que son bit de réservation est présent pendant l'affichage. Ce critère est une erreur de la sonde, pas un défaut d'affichage. Contrôle positif indépendant : bloc 124092 = $1E4BC, image +48 = $1E4EC, blank +120 = $1E534 ; les deux pointeurs Copper correspondent exactement, DESC2 correspond au bloc, masques 0D puis 01 et les huit slots sont lus sans erreur. **Conclusion hors ligne : PASS des références OS échantillonnées** (copinit.sprstrtup + SimpleSprites uniquement), et PASS de la séquence Runtime ; le verdict automatique original reste INCONCLUSIVE. Le canal 2 retourne au même pointeur neutre $518 que les autres canaux inutilisés. Les adresses LOF/SHF retournent toutes deux à $50C et ActiView à zéro après fermeture. Aucune lecture du contenu des listes LOF/SHF dynamiques et aucune observation effective des lectures DMA. Chip -248, allocation 244 conservée ; Fast -6464 (journal plus volumineux, pas de conclusion sur les fuites). DMA_FREE_PROVEN reste 0, pas de FreeVec qualifié ; C/D non testées. **Ne pas rejouer le test pour faire changer un compteur.** Le scénario P2d r2 et le journal restent intacts.

Suite : exploiter cette preuve pour spécifier le retrait natif via graphics.library et la synchronisation de fin de trame, sans imposer un nouveau diagnostic manuel. Il faut justifier le contrat de réutilisation/libération en auditant les chemins de fermeture/End, les listes actives et la synchronisation OS ; ne pas transformer le retour de FreeSprite seul ni le PASS des snapshots en garantie universelle de sécurité DMA. Pas de bascule de Lib ni de promotion.


## S1-P2c — séquence Runtime PASS, observation DMA INCONCLUSIVE

[P2c : protocole et deux fichiers](../tests/proto/sprite_s1_dma/README.md), [rapport](M19_S1_P2C_DMA_OBSERVATION_2026-11-25.md). P1i inchangée. Préflight strict local PASS sur l'ASC exact. Reprendre le test unique P2c avec JIT OFF, 68030/AGA PAL, snapshot, marqueurs 01 actif / 02 fermé / 03 après 300 WaitTOF. Contrôle positif sur les lectures Sprite DMA, puis surveillance de la même plage de 248 octets après fermeture. Journal et preuves debugger obligatoires ; pas de FreeVec après exposition, DMA_FREE_PROVEN 0. Aucune Gate B/C/D sur P2c, aucun changement de Lib ni promotion. L'ASC P2b validé est conservé intégralement.

**25/11/2026 — S1-P2c Runtime : séquence PASS, observation DMA INCONCLUSIVE.** [Journal original](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/evidence/M19_S1P2C_DMA_RUNTIME_2026-11-25.TXT), 679 octets, 24 lignes CRLF, SHA256 `f5884b7ff08003809a6accab57f99c0c8d1a0707a70e7be3093f2646ca3ed578`, blob `f2284479f11e7bbcdc6097c17f0169ab966aabb6`. Source tag M19_S1P2C_DMA_V1, PRG_STATE 1, CPU_ATTNFLAGS 32823, RESULT 1, ERR 0, MOVES 100, SOURCE_ERASED 1, PALETTE_OK 1, BLANK_SET 1, BLANK_VBL 150, FREES 2, CLOSE_RETURNED 1, MARKERS 3, POST_WAITTOF 300, CHIP_HELD 248, DMA_FREE_PROVEN 0. Chip 1834680 -> 1834424 (-256), Fast 138242168 -> 138240904 (-1264) ; la différence Chip est compatible avec les 248 octets retenus et les frais/alignements, sans preuve d'absence de fuite. Aucune transcription ou capture debugger fournie ; aucun contrôle positif DMA ni fenêtre surveillée attestés. L'auteur a refusé le débogage manuel. Ne pas demander de rejouer P2c à l'identique ; ne pas interpréter le verdict PASS_DMA_OBSERVATION_SEQUENCE_ONLY comme un PASS du détachement. SHA Lib installée et configuration WinUAE exacte non consignés, attribution à P1i par contexte. C/D non testées.

**Suite proposée sans manipulation du debugger :** audit en lecture seule des structures OS de réservation Sprite et des listes Copper de démarrage/courantes (NDK V39/V40, `GfxBase.SpriteReserved`, `SimpleSprites`, `copinit`, `LOFlist/SHFlist`), comparaisons avant publication, après blank/FreeSprite et après fermeture. Vérifier les offsets et limites de lecture sur le NDK exact et confirmer par contrôle positif que le banc retrouve effectivement la référence à IMAGE lorsqu'elle est active. Ce contrôle ne couvre pas automatiquement les pointeurs matériels ni toutes les listes inactives ; ne pas libérer de Chip exposée tant que le contrat de retrait n'est pas établi. Référence OS : https://wiki.amigaos.net/wiki/Hardware_Sprites ; l'exemple officiel rend le canal, ferme l'écran et termine le processus (données Chip statiques), sans protocole explicite de preuve DMA. Ne pas utiliser OFF_SPRITE global, qui affecte aussi le pointeur Intuition. Aucun nouveau code, aucune promotion, aucun nouveau test à lancer pour ce checkpoint.

## S1-P2b — affichage AGSP Runtime PASS / S1-P2c à qualifier

**Sonde palette Runtime PASS (25/11/2026).** Journal original [1105 octets CRLF](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/evidence/M19_S1P2_PALETTE_RUNTIME_2026-11-25.TXT), SHA256 `dc332e6c6a17e05c9960bd65d3e3b75f07a7c5dc4483bb1da63876402b7b1b50`, blob `362878799bcaae3b1a70fe84ea34b0d81904de2d`. PRG_STATE 1, RESULT 1, ERR 0, SAMPLES 4, CLOSE_RETURNED 1. V40, VP Modes $5000, bases EVEN/ODD 16, résolution demandée 255, défaut 1, PF1_PRI 4. Les quatre états mesurés sont identiques. Attribution à P1i par contexte ; pas de SHA installé dans le log. Aucun transfert de PASS vers l'affichage ou le retrait DMA.

[Rapport P2b](M19_S1_P2B_AGSP_DISPLAY_PROBE_2026-11-25.md) et [protocole test unique](../tests/proto/sprite_s1_display/README.md). Préflight strict local PASS ; Runtime P2b PASS pour la séquence visuelle. Conserver P1i. Charger FINAL.ABK d'origine, image 3, copie Chip indépendante, Erase 29 avant affichage, paire 2/3 acquise par OS, 100 déplacements, blank, fermeture. **244 octets volontairement retenus après acquisition ; snapshot obligatoire et restauration après sauvegarde du log/captures.** Aucune preuve de libération DMA. Pas de nouvelle Lib ni de promotion.

**25/11/2026 — Gate B Runtime P2b PASS, scénario d'affichage/retrait visuel uniquement.** [Journal original](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/evidence/M19_S1P2B_AGSP_RUNTIME_2026-11-25.TXT) : 379 octets, 14 CRLF, SHA256 `ed3d5be70927342eabf6cca6915eda8fe153cd5648296d21d1915d0f24028d5d`, blob `bda744907449d40819ba6f02dc44258a2c3712d0`. PRG_STATE 1, RESULT 1, ERR 0, SOURCE_ERASED 1, PALETTE_OK 1, MOVES 100, BLANK_SET 1, BLANK_VBL 150, FREES 2, CLOSE_RETURNED 1, CHIP_HELD 244, DMA_FREE_PROVEN 0. L'auteur confirme oralement dans la conversation (réponse « oui ») le déplacement visible à droite, la disparition et le retour AMOS ; aucune capture fournie. Lib P1i attribuée par le contexte, SHA installé non mesuré. Aucun transfert de PASS au détachement DMA, au natif P2a, au Compiler ou au matériel. ASC P2b blob `8927457a659d16a25d4f63138eeefe75dece1a84` conservé. P2c autorisée par « go! » : audit DMA et Copper, aucune nouvelle Lib ni promotion.

## S1-P2a — préparation Chip source-only

[Rapport et contrat](M19_S1_P2A_CHIP_PREPARATION_2026-11-24.md) : nouvelle routine MC68020 indépendante, validation AGSP P1i, allocation Chip privée, image entrelacée et blank, aucun pointeur source conservé. Banc CPU utilisant les ABK Runtime d'origine : [44 scénarios PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45497634775), [CPU/delivery PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45497634909). [Sonde palette GET](../tests/proto/sprite_s1_palette/README.md) Runtime PASS ; voir P2b ci-dessus. Aucun canal activé, aucune Lib remplacée. Verrou S0 de retrait DMA et palette réel avant API d'affichage. P1i capture PASS et LAST_GOOD L2b inchangées.

## S1-P1i — Runtime capture AGSP PASS / préparation S1-P2

S1-P1i livrée, 142968 octets, SHA256 `2f3cb4adf56121f62aeccf9916d680ba3e2857c9bdbe0fda777d1d7eaed7ffc3`, blob `c7e13993bc32e17cb96c8e8ee68e8b5a1dffeb1b`, 102 commandes / 208 AP20, MC68020+. [Gate A complète PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45492646401) : 38 scénarios Sprite, chaîne native L2b Double Buffer/IFF/Swap/capture dans deux modèles AP20, 184 Pattern, 172 writers, 10 suites Bob. Seule unité 207 changée par rapport à P1h ; tokens et 207 premières unités byte-exacts. Gate B Runtime capture AGSP PASS (journal auteur du 24/11/2026, PRG_STATE 1, RESULT 1, ERR 0) ; attribution à P1i par contexte, empreinte de la Lib installée non consignée. C reportée, D non testée ; aucune DMA. LAST_GOOD L2b intacte.

Auteur : « continue jusqu a me fournir la lib corrigé... ». [Audit et preuves](M19_S1_P1I_CONTRACT_AUDIT_2026-11-24.md). Le binaire a été reconstruit avec les octets natifs exacts validés en CI et vérifié SHA256 + blob avant livraison. **Ne plus relancer P1h (ERR 9), ni P1g (ERR 7).** [Preuves Runtime et ABK byte-exacts](M19_S1_P1I_RUNTIME_PASS_2026-11-24.md). Auteur « ok va y » : figer ces preuves et préparer S1-P2 ; ne pas relancer la capture validée sans nécessité. Requalification CI historique et contrôle après installation séparés ; ne pas annoncer PASS général avant achèvement.

## 24 novembre 2026 — S1-P1h publisher AGSP

Runtime P1g ERR 7 ; syntaxe, écran, IFF et palette passés, aucune capture. **Historique S1-P1h livrée (Runtime rejeté ERR 9)**, 142720 octets, SHA256 `900646cc208cc99095c81c209276579a28dbcbbcbd43dd10c4e93be35d2e05eb`, blob `ee7b6bb6ecec3207d193c1e95641b1d9abe8cb62`, 102 commandes / 208 AP20, MC68020+. [Gate A](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45481353847) exacte PASS. Gate A native MC68020 PASS (184 Pattern, 172 writers, 10 suites Bob). Les deux CI AGSP annexes corrigées sont PASS (45484855000 et 45484854747). L'audit Input State corrigé dans dfb178f est PASS (étape du run 45484855065) ; le run Artifact integrity complet et la requalification CI historique sur la nouvelle livraison ne sont pas déclarés PASS. [Rapport](M19_S1_P1H_CUR_BANKS_FIX_2026-11-24.md). Protocole historique : [GET_AGA_SPRITE.asc et IFF](../tests/proto/agsp_capture/README.md) inchangés, banque 29 libre, Runtime WinUAE 68030/JIT ON/AGA PAL, redémarrer AMOS. P1g non relançable. B P1h FAIL ERR 9 ; C/D non testées ; LAST_GOOD L2b intacte.

## 24 novembre 2026 — S1-P1g correctif syntaxe AP20

S1-P1f : Syntax error rapportée sous AMOS, Get Aga Sprite déclaré instruction avec signature numérique. [Correctif S1-P1g](M19_S1_P1G_AP20_SYNTAX_FIX_2026-11-24.md), signature I0,0,0,0,0,0 ; 3 octets changés dont 2 de titre, 208 unités natives inchangées. SHA256 cible `29788993d299c47d923ddce45ae2c9ae2cc3c98e510989a6975db3a3d10c6f66`, blob `b45ea91d9d2133ed90704305a8da34cbee339507`. [Gate A AP20 ciblée PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45470002173), Lib de travail livrée. Code identique au parent ; [requalification native complète](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45470002362) séparée. ASC et LAST_GOOD L2b inchangés. Réimporter GET_AGA_SPRITE.asc dans un programme vierge après installation et redémarrage AMOS. B/C/D non testées sur P1g.

## 24 novembre 2026 — S1-P1f Gate A PASS, candidate livrée

**24 novembre 2026 — S1-P1f active**, 142684 octets, SHA256 `dffe70c5550a4387b99901a2431892a2a7d6fe67328ab7cff8f69afd7ad91931`, blob `3aa3fff1d5715d671e55abf2795c65b9345a1527`, 102 commandes / 208 AP20, MC68020+. [Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45466155974) : source L2b exacte, S1-P1e historique exacte, deux stubs Sprite, 184 Pattern, 172 writers, 10 suites Bob. B/C/D S1-P1f non testées. LAST_GOOD L2b protégée, 136708 octets, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, blob `2809b4b409eea9e234df1b96bf2b08bd393d8c85`. [Jalon](M19_S1_P1F_L2B_REBASE_2026-11-24.md). Prochain essai : [GET_AGA_SPRITE.asc](../tests/proto/agsp_capture/GET_AGA_SPRITE.asc) original P1e, fixture générée localement, banque 29 libre, Runtime WinUAE 68030/JIT ON/AGA PAL. Log et 2 ABK P1E à fournir avec identité de la nouvelle Lib. Ne pas rejouer T06 pour ce test. Aucun Sprite DMA. L0 post-bascule : anciennes gardes SHA adaptées, CI générale à requalifier ; Gate A spécifique acquise. 0.14.1 doit être publiée depuis le socle protégé, pas la candidate Sprite.

## 24 novembre 2026 — reprise M19 Sprite S1-P1f

Accord auteur « on peux y aller » après promotion L2b. [Jalon S1-P1f](M19_S1_P1F_L2B_REBASE_2026-11-24.md) : reprendre le source S1-P1e exact, ajouter uniquement ses deux tokens/entrées sur les 203 entrées inchangées de L2b. Gate A en mémoire avant toute bascule. Les CI de promotion ont révélé des gardes historiques P0a/R83 et deux workflows encore épinglés à P2d ; corrections ciblées, requalification nécessaire. Lib active et LAST_GOOD identiques L2b, ASC T06 inchangé. 0.14.1 reste non publiée ; 0.15.0 est le jalon Sprite. B/C/D de S1-P1f non testées.

## 24 novembre 2026 — promotion LAST_GOOD L2b

**24 novembre 2026 — promotion L2b autorisée par l'auteur.** « attend avant ca il faudrait promoubvoir la courrante » : promotion interne de P2d-L2b, 136708 octets, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, blob `2809b4b409eea9e234df1b96bf2b08bd393d8c85`. Les deux Lib de dist/ sont identiques. P2d historique (136020 octets, SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`, blob `8a849b89aae57c2cda0b4db8771034a0978d3e78`) reste reconstructible depuis ses sources et conservée dans Git. Gate A et Runtime documentés sur L2b ; Compiler reporté, D physique non testée. Requalification CI après promotion et disposition des risques résiduels avant publication. Aucune publication, aucun tag ni reprise Sprite automatique.

[Rapport de promotion](M19_P2DL2B_LAST_GOOD_PROMOTION_2026-11-24.md) · [Qualification](releases/0.14.1_QUALIFICATION.md). Chantier Sprite suspendu par demande auteur le temps de figer le socle ; la prochaine étape technique envisagée est S1-P1e réintégrée sur L2b, sans bascule de Lib ni nouvelle commande à ce stade.

## 24 novembre 2026 — Préparation de clôture 0.14.1

[Qualification et dispositions résiduelles proposées](releases/0.14.1_QUALIFICATION.md). Identité L2b figée et notes/notice/INSTALL/README/exemples alignés ; aucune nouvelle modification de Lib. CI L0 ciblées et master ASM direct PASS, seul Artifact integrity global encore en cours lors de la lecture ; voir [rapport](AGA_L0_PROVENANCE_CI_2026-11-24.md). C reportée, D non testée. Aucun test WinUAE supplémentaire demandé ; pas de promotion/publication ni de report résiduel accepté par défaut. Le vrai LHA reste à fabriquer et extraire après accord.

## 24 novembre 2026 — L4 Runtime PASS transmis, CI restantes

L4 P2 ALL IN ONE Runtime : journal transmis par l'auteur à la suite de la demande de régression L2b, RESULT1 ERR0 PHASE_LAST4 PRG_STATE1, VALID_SAMPLES240 SWAPS252, PIX0/1=29/29, COL_CHECKS8, FLIP_PIX0/1=8/12, PLANES_PIX0/1=5/5, AUTO_ENABLE/DISABLE=1/1, 121 refus récupérés sur 121 en une VBL chacun, CLOSE_RETURNED1, VERDICT PASS. Source gelée c48d334fd4508d402d28399bffdfec08d4cb4acb. Le fichier fourni est strictement identique au journal P2d du 21/11 : 1632 octets, 97 CRLF, SHA256 864f6b17652033b99f06ec34df3ce85f3a1579bbb52c033d67d62e178852c627, blob 4bf3931fbaf487f7cee92b0768c22e925f981fe2. La nouvelle exécution est associée à L2b par le protocole et le contexte de transmission ; le journal ne porte pas le SHA de la Lib et ne permet pas d'attester seul une exécution distincte. Ne pas dupliquer les octets historiques, ni transférer le PASS Compiler P2d à L2b. [Journal identique](evidence/M19_P2_ALL_IN_ONE_RUNTIME_PASS_2026-11-21.TXT).

Sur 897b9d2, politique CPU, P1a getters et P2.4 static PASS ; Artifact integrity atteint export strict (ancien garde de provenance), R87 native, P1b/P1c/P1d, OPT020 historique et R88 source échouent sur identités actives/protégées obsolètes. Corrections ciblées : ajout du SHA L2b exact aux branches multi-unit et appels verify_active, maintien du refus d'export monolithique, pin P1c reconstruit, R87 conserve les cas natifs et protège LAST_GOOD P1e/P2d. Aucun oracle supprimé, ni source de production modifiée. Requalification CI requise ; pas de PASS global présumé. L3 chemins normaux PASS ; BankFont/ABA et injections (release, timeout/owner/IDCMP/Copper OS) restent à qualifier ou à reporter explicitement avec décision auteur. Aucun nouveau test Runtime demandé à ce stade ; C reportée, D non testée. Préparation 0.14.1, pas de promotion/publication automatique.


## 24 novembre 2026 — T14C PASS, régression L4 proposée

T14C Runtime L2b : RUN1 ERR0, PREP/FONT/BOB/C2P/COPPER_OK=2, CLOSE_OK=1, END_READY=1, RESULT=0 volontaire, READY_FOR_END. RUN2 RESULT1 ERR0, POST_END_OK=1, PREP/FONT/BOB/C2P/COPPER/CLOSE_OK=1, CLOSED_MOUSE_X=-1, zéro reprise Swap. Banques 12/24 de 81920/328 octets retrouvées avec marqueurs valides, puis Erase et réouverture réussis. Les journaux sont cohérents avec deux lancements consécutifs sans redémarrage (protocole demandé ; absence de redémarrage non instrumentée). Dans RUN2, Chip/Fast après End puis Close témoin sont exactement 1791304/138086736. RUN1 Close témoin : 1791304/138087336 ; delta inter-run Fast 600 octets, cause non mesurée (journal RAM et environnement Runtime), pas de fuite démontrée. T14C PASS du scénario, aucun correctif natif requis. Font système par retours, pas de pixel font/BankFont ; Copper sans oracle visuel ; pas de faute OS injectée, ABA ni inventaire Alloc/Free exhaustif.

[BEFORE](../docs/evidence/T14_END_BEFORE_RUNTIME_L2B_2026-11-24.TXT) : 465 octets, 26 CRLF, SHA256 `4fc7b2a8c1b59df17e4ad6ea04a4ded3b9167fe03985803dcaa8fbb99762043c`, blob `e661eb7bf89d63daf2ae3edd38cd469d5fcfd806` ; [AFTER](../docs/evidence/T14_END_AFTER_RUNTIME_L2B_2026-11-24.TXT) : 476 octets, 26 CRLF, SHA256 `1abd067b1a9eb545eeea6471f863b726b0364e9dda56f59de9a2db1b9c54ce5c`, blob `38fef4ad93b53e3fc75e0504119c7bb744bdd4b2`.

Prochaine régression L4 proposée : M19_P2_ALL_IN_ONE.asc gelé, Runtime sur L2b, mêmes octets (blob c48d334fd4508d402d28399bffdfec08d4cb4acb), banques 24/27/28 libres, aucune ressource externe, journal RAM:M19_P2_FULL_RUNTIME.TXT. 240 samples, 252 swaps, COL_CHECKS 8, FLIP_PIX0/1 8/12, PLANES_PIX0/1 5/5, AUTO_ENABLE/DISABLE 1/1, refus tous récupérés. Aucun Compiler demandé. L3 normal validé ; dispositions BankFont/ABA, refus release, timeout/owner/IDCMP/Copper OS restent à établir en Gate A ou décision auteur avant clôture globale. L0 CI reste ouvert. Documentation/CPU [PASS 45459287383](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45459287383) et [45459287319](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45459287319) sur c808072. Artifact integrity [45459287325](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45459287325) FAIL sur identité L2b non reconnue dans test_compiler_bridge_v2_probe.py. Lib et ASC courant inchangés.


## 24 novembre 2026 — L3 groupé PASS, T14C End/Font préparé

Banc groupé T10B/T14B/T16A Runtime PASS sur L2b : 4/4 cycles, FAST_REFUSED=AGPC_OK=4, PIXELS_OK=24, CACHE_CHIP_MIN=384, C2P_OK=C2P_EXPLICIT=C2P_AUTO=4, COPPER_ON=4, COPPER_OFF=COPPER_AUTO=2, 4 Swaps/Close, aucun retry Capture/Swap, banques préservées 4/4, Mouse X=-1. Chip Free=1791304, Fast Free=138087696 aux quatre mesures après Erase ; CHIP_LOSS=FAST_LOSS=DIFF_CYCLES=0, MEM_STABLE=1, RESULT 1 ERR 0. Chemins normaux qualifiés ; aucun contrôle visuel de raster Copper ni injection OS, aucun Erase/Load ABA, aucun callback End testé. [Journal](evidence/L3_FINAL_RUNTIME_PASS_L2B_2026-11-24.TXT). Journal original 682 octets, 36 CRLF, SHA256 `51d7d18e495dd56cbf9e66bf166fe8ac469e541d974c98a18f6bb64d47ad84b4`, blob `2e2f8af9259ae61846c9480d4853a24e2f1109c6`. [T14C](../tests/proto/l3_end/README.md) préflight PASS, même programme deux lancements 1 puis 2, pas de redémarrage ; dépendances C2P et Topaz 9, banques 12/24 libres au début. Gate B à établir. L0 : roadmap condensée et contrôle build L2/L2b distingué ; CI à requalifier. Autres cas injectés/ABA/BankFont à disposer explicitement avant L4. Aucun changement de Lib ou ASC actif.


## 24 novembre 2026 — T10A PASS, banc L3 groupé préparé

T10A Runtime PASS sur L2b : 5/5 cycles, 5 refus READY sans mutation, 5 Free CLEAN, 5 Free répétés sans effet, 5 réactivations, 5 conservations DATA octet pour octet, 30 pixels, 25 Update/30 Swap, 1 VBL de reprise, 0 retry Capture/Fill. FREE_CHIP_GAIN_MIN=264, 5 Close B8 actifs, Mouse X=-1. Chip Free=1791304, Fast Free=138105688 aux 5 mesures après Erase ; CHIP_LOSS=FAST_LOSS=DIFF_CYCLES=0, MEM_STABLE=1. RESULT 1 ERR 0. Pas de preuve de refus interne release forcé, DIRTY forcé ni ABA. AGA-014 reste à qualifier en injection native ; aucune modification native requise sur le chemin normal. [Journal](evidence/T10_BANK_RUNTIME_PASS_L2B_2026-11-24.TXT). Journal original 729 octets CRLF, SHA256 `d96e0c2e648b04026dfe63b827a12eaea679f52484a7c803285032c7b9b66a16`, blob `4bb7d04e7fde648c718b7b0de393c1f084641a3f`. [T10B/T14B/T16A](../tests/proto/l3_integrated/L3_CACHE_COPPER_C2P.asc) préflight PASS, Runtime à exécuter, 4 cycles, AGPC Fast/Chip + C2P + Copper, banques 11/12/13/27 libres, LIBS:c2p.library requise, fixture intégrée. L2b inchangée. Aucun nouveau Compiler. End, Font, ABA et injections natives restent à traiter selon les risques, L0 CI ouvert.


## 24 novembre 2026 — T11A PASS, T10A préparé

T11A Runtime PASS sur L2b : 7/7 cycles (échauffement + 6), 14 Stage, 35/35 pixels, 7 refus slots non préparés, tailles des banques conservées après Close 7/7, pixels initial/avant Stage/après Stage/CPU/non prêt=165/165/90/90/17. CACHE_CHIP_MIN 1192 octets, 7 swaps/Close, zéro retry Fill/Swap, Mouse X=-1. Les sept mesures après Erase sont Chip Free=1791304 et Fast Free=138106392, aucune dérive après échauffement. RESULT 1 ERR 0 MEM_STABLE 1. T14A retransmis, journal strictement identique au blob déjà archivé f99ee10423c1c5f0c9a8e88e2bca4b91d0c9aded : ne pas dupliquer ni présumer un second lancement indépendant. [Journal](evidence/T11_CACHE_RUNTIME_PASS_L2B_2026-11-24.TXT). Journal original 769 octets CRLF, SHA256 `2e65357c9583fff197ca31cf2954e81674b0849d35174fd343bd8ff8518eb293`, blob `2ddcbf1012df85906dff36ea42d43e16bfa3460c`. [T10A](../tests/proto/l3_banks/T10_BANK_MEMORY.asc) préflight PASS, Runtime à exécuter, 5 cycles, Free READY/CLEAN/répété, AGBO byte-identiques, réactivation, pixels et Close avec B8. Banques 24/25/27 libres. Lib inchangée. T10 AGPC/ABA, injections, compléments T14 End/C2P/timeout, T16 Copper et L0 restent ouverts. Pas de nouveau Compiler demandé.


## 24 novembre 2026 — T14A PASS, T11A préparé

T14A Runtime PASS sur L2b : 26/26 Open/Close, 13 simple + 13 DB, 104 opérations curseur, 13 Swaps, zéro refus/retry Fill, CLOSED_MOUSE_X -1. Les 13 mesures après paires (référence après échauffement) donnent Chip Free=1791304 et Fast Free=138107904, CHIP_LOSS=FAST_LOSS=DIFF_PAIRS=0, MEM_STABLE=1. Pas de fuite cumulative observée pour ce scénario ; pas de preuve sur fuite unique avant référence, End, B8/C2P/Copper ou refus OS injectés. [Journal](evidence/T14_CLOSE_RUNTIME_PASS_L2B_2026-11-24.TXT). Journal original 999 octets CRLF, SHA256 `dc54b5dfd65f460688b43c50083323738457785b2893cf0c4535c6898d246fb4`, blob `f99ee10423c1c5f0c9a8e88e2bca4b91d0c9aded`. [T11A](../tests/proto/l3_cache/T11_CACHE_MEMORY.asc) préflight PASS, Runtime à exécuter, 7 cycles, 14 Stage, 35 contrôles pixel, banques libres 11/12/13/27. Aucun nouvel essai T14A requis sur ces octets. T10 AGBO/AGPC, compléments T11, T14 End/B8/C2P/timeout, T16 Copper et CI L0 restent ouverts.


## 24 novembre 2026 — T06 terminé en Runtime ; L3/T14A préparé

T06B Runtime PASS sur L2b : 12/12 cycles, 12 Pattern immédiatement après Swap réussi sans VBL préalable, BACK_OK=FRONT_OK=12, 36 swaps, 0 refus Swap, 12 reprises Fill et 12 Capture abouties, ERR 0, CLOSE_RETURNED 1, CLOSED_MOUSE_X -1. T06A et T06B qualifiés en Runtime ; fenêtre post-Swap exercée sans observation directe du drapeau interne Safe. Refus Safe absent/allocateur injectés couverts par Gate A, pas par WinUAE. Compiler reporté, D non testée. [Journal](evidence/T06B_SAFE_RUNTIME_PASS_L2B_2026-11-24.TXT). L3 : commencer par T14A, mesure mémoire Open/DB/Close avec curseur ; T10/T11 banques et caches, T14 autres variantes (B8/End/C2P et timeout), T16 Copper restent ouverts. [Sonde T14A](../tests/proto/l3_resources/T14_CLOSE_MEMORY.asc) préflight PASS, Runtime non testé. Aucune nouvelle compilation ni promotion. L0 CI générales reste ouvert.


## 24 novembre 2026 — T06A PASS, T06B préparé

T06A Runtime PASS sur L2b : TARGET BACK, PROBE_COMPLETE 1, back 64/128/192, ancien front 239/239/239, ERR 0, 3 swaps sans refus, CAP_RETRIES 0, FILL_RETRIES 1, CLOSE_RETURNED 1, CLOSED_MOUSE_X -1. Défaut FRONT AGA-011 corrigé dans le scénario stabilisé. T06B sans pré-VBL reste à exécuter ; Gates C/D non testées sur L2b. Le banc T06A et les deux Lib restent inchangés. [Journal](evidence/T06_PATTERN_RUNTIME_PASS_L2B_2026-11-24.TXT). [T06B](../tests/proto/t06_pattern_safe/T06_PATTERN_SAFE.asc) : préflight PASS, Runtime à exécuter, 12 cycles / 36 swaps / pas de VBL avant Pattern / aucune ressource. Puis L3. Les statuts précédents sont historiques.


> **24/11/2026 — Bascule L2b :** P2d-L2b active, 136 708 octets, SHA256 `a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc`, blob `2809b4b409eea9e234df1b96bf2b08bd393d8c85`. [Gate A 45449139352](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45449139352) PASS (184 Pattern, 172 writers, 10 suites Bob), seconde reconstruction [45449077283](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45449077283) même SHA256. Gate B T06A à établir, C reportée, D non testée. LAST_GOOD P2d intacte. [Test actif](../tests/current/README.md). Le statut ci-dessous est historique.

## Objectif auteur : publication 0.14.1

**0.14.1 = fiabilisation 2D**, après L0 CI, T06 Pattern, L3 ressources et régression finale selon les preuves. L2b active, T06A/T06B Runtime PASS ; L3 à qualifier. Pas de compilation manuelle supplémentaire demandée, pas de reprise Sprite, pas de promotion ni publication automatique. [Notes GitHub](releases/0.14.1_GITHUB_RELEASE.md) · [Aminet](releases/0.14.1/AMOSProAGA.readme) · [Checklist](releases/0.14.1_RELEASE_CHECKLIST.md). [Complément L0](AGA_L0_PROVENANCE_CI_2026-11-24.md).

## 24 novembre 2026 — L2b source-only autorisée, Gate A à établir

Auteur « ok go » après T06A FRONT FAIL. [L2b source, builder et Gate A](AGA_L2B_PATTERN_SOURCE_GATE_A_2026-11-24.md) : correction ciblée de Pattern en double buffer, simple buffer inchangé, RastPort privé, garde Safe et reprise bornée. L2b en mémoire uniquement, aucun binaire installé ou promotion. Rejouer le même T06A après Gate A PASS et bascule autorisée ; T06B reste à préparer. L3 après qualification.

## 24 novembre 2026 — T06A FAIL / AGA-011 confirmé

T06A Runtime FAIL sur P2d-L2 : PROBE_COMPLETE=1, TARGET FRONT, ERR 50, back 17/17/17 inchangé, ancien front 64/128/192. Trois Swaps sans refus, fermeture correcte. Écriture de la page présentée confirmée, pas une simple modification de palette. Défaut bloquant 0.14.1 ; aucune preuve d'écriture du back sous Safe pending (non testé). [Journal](evidence/T06_PATTERN_RUNTIME_FAIL_L2_2026-11-24.TXT) · [Protocole et suite](../tests/proto/t06_pattern/README.md). Correction native proposée, à autoriser : conserver l'instruction sans argument et le mode simple buffer ; en double buffer, sélectionner explicitement le back et utiliser son RastPort de dessin vérifié, acquérir Safe avant toute écriture de pixels ou palette, reprise bornée comme Back Fill, refus sans mutation si délai épuisé, ne pas permuter implicitement. Conserver ABI, registres, état de dessin, L1/L2 et archives. Gate A native MC68020 : simple buffer, deux parités DB, Safe absent/disponible/acquitté, refus sans mutation, intégrité des pixels et état. Rejouer T06A à l'identique, puis T06B Safe sur candidate corrigée, avant L3. Aucun patch ni changement de Lib dans ce lot.

## 24 novembre 2026 — T06A prêt pour Runtime (historique)

[ASC T06_PATTERN_TARGET.asc](../tests/proto/t06_pattern/T06_PATTERN_TARGET.asc) et [protocole](../tests/proto/t06_pattern/README.md) : PREFLIGHT PASS, Gate B NON TESTEE. L2 exacte inchangée ; cible de Pattern après Swap stabilisé, pixels des deux pages (17/239 puis mire 64/128/192), banque 27 libre. Journal RAM:T06_PATTERN_RUNTIME.TXT. Pas de Pattern sous Safe pending dans cette première sonde. Aucun Compiler, aucune ressource externe. EDGE sans pré-VBL acquis, ne pas le rejouer. L3 ensuite.

## 24 novembre 2026 — L2 : résultats Runtime positifs, poursuite sans nouvelle compilation

**Résultats du 24/11/2026 :** SafePort IFF / Back Fill / premier Bind B8 B/C PASS rapportés, P2 ALL IN ONE Runtime PASS rapporté (240/240, 252 swaps, 120 refus récupérés), EDGE SAFE 20x18 Runtime PASS (240/240, 0 refus), RPG V9 Runtime PASS (250 frames, 2 retries). Identité L2 confirmée par l'auteur. Les autres Gates C sont reportées par choix auteur ; D non testée. EDGE sans pré-VBL Runtime PASS (240/240, 241 swaps, 120 refus tous récupérés, 128 pixels de bord valides, ERR 0). T06 et L3 restent ouverts. LAST_GOOD intacte. Sprite gelé. [Rapport et trois journaux bruts](AGA_L2_WINUAE_RESULTS_2026-11-24.md). Les indications « non testées » ci-dessous décrivent les checkpoints historiques ; ce résultat fait foi pour l'état courant.


## 24 novembre 2026 — P2d-L2 active, essais WinUAE attendus

Auteur « allons y » autorise la bascule L2. `dist/AMOSPro_AGA.Lib` P2d-L2 : **136 332 octets**, SHA256 `b2811e56c12be23697f0bb3c60dbf67f01bdecae0cfb23a787e2d349070f44a1`, blob `d9bc3d015c4f396b2f2d674315fff4918fa0610e`, 100 commandes/203 AP20 ; [Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45402935866) 172 cas writers + 10 suites Bob, [reconstruction et réexécution PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45428031730). ASC actif unique [M19_P2D_L2_SAFEPORT_BC.asc](../tests/current/M19_P2D_L2_SAFEPORT_BC.asc), SHA256 `720348897fd0f939dc413687ccc69ed524fd7edff863dcc89f320a1f68e0f974`, blob `024a69d90ac09af71c8fd55c306fefe2d99a9c84`. IFF existant [AGA_DEMO_320x256_256c.iff](../tests/current/AGA_DEMO_320x256_256c.iff) à copier dans RAM:. [Protocole et résultats attendus](AGA_L2_WINUAE_CAMPAIGN_2026-11-24.md). **Gate B/C/D NON TESTÉES.** LAST_GOOD P2d protégée et archives inchangées. S1-P1e historique, Sprite gelé. L0 Artifact integrity et OPT020 PASS avant bascule, nouvelles CI de distribution à lire. Les anciens paragraphes ci-dessous sont historiques. Ne pas modifier l'ASC, promouvoir, ni reprendre Sprite avant décision. Ensuite T07/EDGE sur les sources historiques identiques, T06 Pattern et L3 ressources.


## 24 novembre 2026 — L2 combinée Gate A PASS ; préparation WinUAE

[Rapport L2](AGA_L2_FIRST_BIND_SOURCE_GATE_A_2026-11-24.md) : **PASS 172 cas writers + 10 suites Bob** (CI 45402935866, a6065ac). Candidate P2d-L2 en mémoire : 136332 octets, SHA256 `b2811e56c12be23697f0bb3c60dbf67f01bdecae0cfb23a787e2d349070f44a1`, 100 commandes/203 AP20, BOBS +80 octets, PC16 max 854 inchangé. Artifact integrity 45402936026 PASS ; dernier workflow OPT020 historique corrigé pour sa cible SHA, résultat à relever. [Campagne WinUAE préparée](AGA_L2_WINUAE_CAMPAIGN_2026-11-24.md) : sonde non distribuée sous tests/proto/p2d_l2_safeport, préflight statique PASS, 6703 octets, SHA256 720348897fd0f939dc413687ccc69ed524fd7edff863dcc89f320a1f68e0f974. T02/T04/T19/T17 partiels puis T07 et EDGE exacts. **B/C/D NON TESTÉES.** Attendre autorisation explicite de bascule L2 de l'unique dist/AMOSPro_AGA.Lib et mise en campagne ; adapter à cette identité les contrôles actifs sans changer LAST_GOOD P2d. S1-P1e, tests/current et archives restent intacts. Sprite gelé, T06 Pattern et L3 ressources non résolus.


## 24 novembre 2026 — L2 premier Bind B8, en qualification source-only

Auteur « oui » à l'intégration du correctif B8 avant préparation de la prochaine Lib. [Rapport L2](AGA_L2_FIRST_BIND_SOURCE_GATE_A_2026-11-24.md). Candidate en mémoire P2d-L1+L2, L1 exact SHA f3adabb4c7f0f8d103586ee8eeb6b1db6a3e3cde5fe86ca16788eceb7b65cbcb. Une branche BNE.W du sélecteur B8 est redirigée vers un helper append-only MC68020, uniquement si Safe pending ET root absent. Port validé, GetMsg non bloquant, bit0 seul effacé après réception, aucun changement de READY/DIRTY ni du Swap historique. Tests : témoin P2d qui refuse même message prêt, progression L2, port absent/invalidé, retry, Update explicite et régression L1. **CI en cours : ne pas annoncer PASS avant preuve.** Screen Pattern AGA-011 reste VM (cible OS réelle), L3 non engagé. Les deux Lib et le banc intégré historique restent inchangés. Sprite gelé, bascule dist à autoriser séparément.


## 24 novembre 2026 — L1 SafePort source-only : Gate A PASS

Autorisation auteur « ok go » après L0. [Rapport L1](AGA_L1_SAFEPORT_SOURCE_GATE_A_2026-11-24.md). AGA-001 IFF Load et AGA-010 Back Fill : overlay natif MC68020 `src/native/m19_p2d_l1/`, builder in-memory `tools/build_m19_p2d_l1_safeport_in_memory.py`, Gate A dédiée. Le master historique P2d et les deux Lib sont conservés. Deux relais de six octets, helper ajouté en fin de UNIT142, contrôle de taille, octets, AP20 et PC16. **IFF retourne 0 sans écriture si Safe indisponible ; Back Fill instruction sans retour, 3 WaitTOF maximum, puis aucune écriture si refus.** Screen Pattern reste VM ; L2 B8 non modifié. **Gate A PASS 172 cas** ([CI 45399337278](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45399337278), commit 072907c) : candidate P2d-L1 en mémoire 136 248 octets, SHA256 `f3adabb4c7f0f8d103586ee8eeb6b1db6a3e3cde5fe86ca16788eceb7b65cbcb`, 100 commandes/203 AP20, UNIT142 +220 octets et PC16 max 854 inchangé. B/C/D NON TESTÉES. L0 : ASM/Bobs/docs/R88 PASS, Artifact integrity encore à confirmer. Suite : T06 et L2 source-only, préparation de campagne B/C ; nouvelle autorisation nécessaire pour basculer dist. **Aucune bascule dist ni promotion autorisée.**


## 24 novembre 2026 — L0 corrections CI / provenance (source-only)

Après les 21 passages d'audit, l'auteur répond « super allons y » à la proposition de phase de correction. **L0 : corrections des outils et CI uniquement**, aucun remplacement de bibliothèque, aucune promotion, aucun test WinUAE nouveau. [Rapport L0](AGA_L0_PROVENANCE_CI_2026-11-24.md). Les contrôles historiques P2d ciblent maintenant LAST_GOOD SHA P2d ; les contrôles courants S1-P1e conservent sa SHA et vérifient le préfixe AP20 P2d. Les archives et l'ASC actif restent intacts. **Gate A de cette modification à confirmer par CI ; L1 SafePort natif non commencé.** Les résultats de CI doivent être lus avant la prochaine étape. Sprite gelé.


## 23 novembre 2026 — PRIORITÉ ABSOLUE : AUDIT TRANSVERSAL 2D, SPRITE GELÉ

**Décision auteur :** interrompre toute correction native et suspendre le chantier `Get AGA Sprite` S1-P1e jusqu'à l'audit et à la correction du socle P2d. **`main` uniquement ; aucune autre branche ; ne modifier ni sources, ni tests, ni binaires, ni LAST_GOOD, ni journaux existants sans autorisation distincte.** L'enregistrement ci-dessous concerne exclusivement la documentation de l'audit.

- [Rapport technique transversal du 23/11/2026](AUDIT_TRANSVERSAL_AGA_2026-11-23.md) — anomalie de garde Safe IFF (P0 risque), amorçage B8 et Swap (P1), snapshots et décor (P1), cycle Close/End à auditer, CI historique SHA S1-P1e rejeté ; sources précises, preuves et incertitudes.
- [Matrice **102 commandes sur 102**](AUDIT_AGA_MATRICE_COMMANDES_2026-11-23.md) — mémoire, page, mécanisme de sécurité à auditer, statut individuel **non validé par simple inventaire**.
- [Cahier de **19 scénarios de non-régression**](AUDIT_AGA_MATRICE_TESTS_2026-11-23.md) — ajout T19 pour le Back Fill legacy après Swap ; critères PASS/FAIL et Gates A/B/C ; **aucun test nouvellement exécuté**, S1 suspendu.
- [Audit **AP20 des 100 commandes natives P2d** (24/11/2026)](AUDIT_AGA_AP20_LIAISONS_P2D_2026-11-24.md) — index, groupe, offset réel ; **Aga Back Fill = AGA-010 P0 statique déjà connu dès R27**, IFF Load = AGA-001 P0 statique ; aucun changement au moteur.
- **AGA-003 reclassée VALIDATION MANQUANTE**, pas bug P1 confirmé : [contrat P2d](M19_P2D_BOB_AUTO_UPDATE_MODEL.md) = **Clear → décor → Swap** ; transaction B8 `cleared` vérifiée ; T03 réécrit avec contrôle positif contractuel et témoin hors contrat. Aucun test lancé.
- **AGA-002 : chaîne NATIVE conditionnelle fermée (passage 5)** : `Aga Swap` P2d peut refuser le premier Bind B8 lorsque Safe est pending sans consommation de `GetMsg` ; `Aga Wait Vbl` seul ne vide pas le port. [Rapport détaillé](AUDIT_TRANSVERSAL_AGA_2026-11-23.md#9-passage-5--24-novembre-2026--fermeture-de-la-chaîne-native-aga-002-sans-gate-b). T02 affiné en 5 variantes, **aucune Gate B/C nouvelle**. Pas un freeze CPU démontré.
- **Passage 6 / 24 novembre :** [audit des chemins P2d CBlock, C2P, Copper, polices et Close](AUDIT_AGA_LIFECYCLE_COPPER_CBLOCK_C2P_2026-11-24.md). Gardes Safe CBlock/C2P confirmées localement ; Copper active flag avant OS = **fail-safe voulu R18** ; `Screen Close` sans root B8 atteint le Close historique ; polices/Close/End restent VM. [T09/T13/T14/T16](AUDIT_AGA_MATRICE_TESTS_2026-11-23.md) précisés, aucun test lancé.
- **Passage 7 / 24 novembre :** [audit Safe après Swap, IFF, Back Fill, B8, ColorMap/AGBO](AUDIT_AGA_SWAP_IFF_BACKFILL_B8_PALETTES_2026-11-24.md). **`Aga Back Fill = SetRast(-234)`** (et non RectFill) ; Swap réussi pose DB+20=3 puis IFF/Back Fill peuvent écrire sans acquitter Safe (P0 statiques) ; IFF deux passes sans divergence démontrée ; premier Bind B8 P1 conditionnelle ; **palette seule n'invalide pas les plans de snapshot B8**. T04/T09/T10/T12/T17/T19 affinés. Documentation uniquement, aucune Gate ni correctif.
- **Passage 8 / 24 novembre :** [graphe des dépendances caches, écrans, banques et C2P](AUDIT_AGA_DEPENDANCES_CACHE_C2P_2026-11-24.md). **AGA-011 Screen Pattern** écrit directement `Screen.RastPort` avec `RectFill(-306)`, sans GetMsg ni choix du back explicite : page réelle à confirmer T06 (P1 suspect, **pas P0 observé**). FICON modifié → FICHIP **Stage manuel obligatoire** ; Chip RAM **effective** pour DMA, flags ABK insuffisants ; C2P Blit/Zoom chunky avant Convert Safe ; incident historique **7 LEA input-state** R74/R75 à conserver dans T14. Aucun test ni correction.
- **Passage 9 / 24 novembre :** [preuves P2d originales, échecs RPG et règles de clôture](AUDIT_AGA_PREUVES_ET_CLOTURE_2026-11-24.md). Deux TXT originaux P2d **B et C PASS** pour un ASC exact seulement, **121 refus/121 reprises** ; FAIL P2e.1 `ERR15` préservé ; EDGE `ERR15` = quatre retries épuisés **dans l'ASC**, ne distingue pas Safe et DIRTY. Logs RPG **non archivés** ; [tests/current/README.md](../tests/current/README.md) porte une phrase d'identité active obsolète, consignée AGA-012 sans toucher au répertoire gelé. **19 scénarios actuels non exécutés.**
- **Passage 10 / 24 novembre :** [Close/End, files de messages et oracle de ressources](AUDIT_AGA_CLOSE_END_RESSOURCES_2026-11-24.md). **AGA-013 P2 confirmé dans l'ASC : `CLOSE_RETURNED=1` signifie retour de contrôle, pas preuve de libération**. R83 SafeWait borné ; drain IDCMP sans plafond fixe, test d'injection attendu ; C2P/End/B8 ownership complet encore VM. [T14](AUDIT_AGA_MATRICE_TESTS_2026-11-23.md) précisé, aucun test lancé.
- **Passage 11 / 24 novembre :** [premier Double Buffer / Swap puis Bind B8](AUDIT_AGA_AMORCAGE_DOUBLE_BUFFER_B8_2026-11-24.md). Double Buffer neuf `AllocVec(-684)` 48 octets MEMF_CLEAR → `DB+20 bit0=0` ; **premier Swap sans Bob réussi** arme `DB+20=3` ; **premier Bind avec Bob ultérieur** refuse le Safe pending sans `GetMsg`. AGA-002 = séquence structurelle conditionnelle atteignable, **pas « premier Swap après Open plante »**. T01/T02/T05/T17 précisés, aucun test/patch.
- **Passage 12 / 24 novembre :** [Mouse Cursor/State source](AUDIT_AGA_INPUT_MOUSE_CURSOR_P2D_2026-11-24.md). `Aga Mouse Pressed` et `Released` P2d utilisent **`State+12070`** (offset corrigé R76) ; `Mouse Cursor` possède un helper propriétaire de cleanup **lié à Screen Close**. Les autres sites LEA, double Close/End, propriétaire Window restent VM. [T14](AUDIT_AGA_MATRICE_TESTS_2026-11-23.md) affiné, aucun test.
- **Passage 13 / 24 novembre :** [écrivains et SafePort](AUDIT_AGA_SAFEPORT_WRITERS_2026-11-24.md) — Blit Fill possède déjà un chemin plein bitmap **SetRast sécurisé**, plus RectFill ; acquisition Safe seule, Disp préservé. Back Fill/IFF restent P0 statiques, Pattern P1 à qualifier ; stratégie de garde proposée, aucun correctif ni essai.
- **Passage 14 / 24 novembre :** [Close/End, C2P et timeout](AUDIT_AGA_CLOSE_END_C2P_TIMEOUT_2026-11-24.md) — deux chemins natifs reliés au même helper C2P avant SafeWait. En cas de timeout, écran/DB peuvent subsister avec C2P déjà détruit ; B7 reset préalable historique voulu. T14 : reprise, réarmement, absence de double destruction et refus OS à qualifier. AGA-004 VM, aucun test.
- **Passage 15 / 24 novembre :** [sept LEA input et saturation](AUDIT_AGA_INPUT_STATE_7_LEA_2026-11-24.md) — 7/7 opérandes source P2d pointent vers State+$2F26=$030E8, bloc 144 octets. File clavier de 16 entrées peut suspendre le pump souris/focus si non dépilée ; latence à qualifier T14. Aucun rebuild ni Gate, AGA-005 reste ouverte.
- **Passages 16–21 / 24 novembre : lecture planifiée terminée.** [16 — banques](AUDIT_AGA_BANQUES_INTEGRITE_2026-11-24.md) : contrôles AGBO/AGPC/FICHIP, ABA conditionnel VM ; AGA-014 P2, Bank Free modifie les slots avant le retour du release, déclenchement normal non démontré. [17 — Chip/Fast](AUDIT_AGA_CHIP_FAST_ALLOCATIONS_2026-11-24.md) : paires alloc/free et deux fonds B8 PUBLIC/CLEAR (pas Fast garantie), pression mémoire/fragmentation VM. [18 — Bobs](AUDIT_AGA_BOBS_COLLISIONS_CLIPPING_2026-11-24.md) : géométrie/masques/Flip/clip/planes et priorité retracés ; cas limites VM, aucun nouveau bug de collision confirmé. [19 — B8](AUDIT_AGA_B8_TRANSACTIONS_RECUPERATION_2026-11-24.md) : gardes READY/DIRTY et cleared/valid par page, reprise bornée ; AGA-002 maintenue, AGA-003 VM contrat. [20 — ABI/CI](AUDIT_AGA_COMPILER_ABI_CI_2026-11-24.md) : contradiction SHA P2d sur les deux Lib dans le workflow ASM ; AGA-005 confirmé statiquement, aucune CI native lancée. [21 — bilan et plan proposé](AUDIT_AGA_BILAN_PLAN_CORRECTION_2026-11-24.md) : périmètre de lecture planifié clos ; AGA-001/010 P0, AGA-002 P1 ; validation et correction ouvertes, gel maintenu. **19 scénarios, zéro nouvel essai, T15 gelé.**
- **Lib candidate S1-P1e conservée** : `dist/AMOSPro_AGA.Lib` (142 000 octets, SHA256 `1491ad72712bdee3761f0eb74818220db5daa8aaa5be0a526dc4d0888f252106`). **LAST_GOOD P2d protégée** : `dist/AMOSPro_AGA_LAST_GOOD.Lib` (136 020 octets, SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`).
- **État courant : lecture statique planifiée close, validation et corrections OUVERTES.** Reprendre sur le [plan de correction proposé](AUDIT_AGA_BILAN_PLAN_CORRECTION_2026-11-24.md), L0 reproductibilité puis L1 P0 SafePort. Ne pas modifier CI, moteur, ASC ou binaires sans accord nouveau.

## 23 novembre 2026 — S1-P1e Get AGA Sprite : candidate de test autorisée dans dist

**Autorisation expresse de l'auteur (« va y ») pour livrer S1-P1e dans `dist/AMOSPro_AGA.Lib`**, `main` uniquement, sans toucher à `LAST_GOOD`. Candidate source MC68020, 142 000 octets, SHA256 `1491ad72712bdee3761f0eb74818220db5daa8aaa5be0a526dc4d0888f252106` ; **102 commandes, 208 entrées AP20**. Builder `tools/build_m19_s1p1e_get_sprite_ap20.py`, à partir de P2d exacte. **Gate A PASS** : [CI MC68020 et AP20](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45267315257), 11 tests capture CPU et 5 AP20/HUNK, services système simulés. La bibliothèque historique P2d **LAST_GOOD protégée**, 136 020 octets, SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`, 100 commandes/203 entrées AP20, conserve ses Gates B/C antérieures sans les transférer à S1-P1e.

**Nouvelles Gates :** B Runtime WinUAE/AMOS **à réaliser**, C Compiler réel **non testée**, D matériel **non testée**. Les prototypes restent dans [`tests/proto/agsp_capture/`](../tests/proto/agsp_capture/README.md), et l'unique ASC `tests/current/M19_P2_ALL_IN_ONE.asc` est conservé pour la régression P2. L'image de test ILBM est générable par `tools/m19_s1p1e_make_fixture.py`. La candidate `dist/` est le seul binaire à installer : **ne plus utiliser les artefacts temporaires GitHub Actions**. Pas d'activation DMA Sprites, pas de promotion, pas de release.


## 23 novembre 2026 — AGSP S1-P1b banque DATA : Gate B Runtime PASS ; Compiler SAUTÉ

**Sonde exacte :** [`tests/proto/agsp_bank/AGSP_BANK_SAVELOAD.asc`](../tests/proto/agsp_bank/AGSP_BANK_SAVELOAD.asc), `SOURCE_TAG M19_S1P1B_DATA_ABK_V1`. **WinUAE/AMOS Runtime B PASS** avec journal original [`M19_S1P1B_AGSP_RUNTIME_2026-11-23.TXT`](evidence/M19_S1P1B_AGSP_RUNTIME_2026-11-23.TXT) : `PRG_STATE 1`, `RESULT 1`, `ERR 0`, 2 chargements, 1 sauvegarde, 2 effacements, 2 vérifications, `PASS_DATA_BANK_ONLY`. La banque renvoyée par l'auteur [`AGSP_S1P1B_RESAVED_2026-11-23.ABK`](evidence/AGSP_S1P1B_RESAVED_2026-11-23.ABK), 212 octets, est **strictement identique octet pour octet** à la fixture AGSP et possède son SHA256 `0e6dcaa50d32ff957c2eb5e22394f870230c7d759642cfe1bf1db2cfc28a64bb`. Log original 195 octets, SHA256 `8874d8676b8639e124936688d67e9288f4320f040909a194ca9c27d2e19ea46f`. [Rapport et protocole](M19_S1_P1B_AGSP_DATA_AMOS_SAVELOAD_2026-11-22.md).

**Décision explicite auteur : « on saute le Compiler ».** Pour cette **sonde DATA**, **Gate C = volontairement NON TESTÉE** ; ne pas la redemander, ne pas conditionner S1-P1c à son exécution et ne jamais la marquer PASS. Le PASS B prouve l'aller-retour DATA du fichier de référence, **pas** la capture native depuis l'écran AGA ni l'export AP20. **Développement suivant S1-P1c :** wrapper MC68020, vérification mémoire/ColorMap/ScreenBuffer, transaction AMOS DATA d'une image capturée AGSP multi-images, puis essai Runtime B de cette **nouvelle fonctionnalité**. Ne pas confondre absence de Gate C et validation Compiler. P2d/LAST_GOOD inchangés.


## 23 novembre 2026 — Répertoires de prototypes corrigés et AGTM testé sous WinUAE

**Instruction permanente : `examples/` sert exclusivement à la distribution des exemples avec la Lib.** Les trois anciens dossiers `sprite_s0_viewport/`, `agsp_bank/` et `agtm_prototype/` sont maintenant sous [`tests/proto/`](../tests/proto/README.md), sans changement des sources `.asc` ni de la banque AGSP `.ABK`. La CI autorise les prototypes non actifs dans `tests/proto/` et interdit leur réintroduction dans `examples/`. Un seul ASC actif reste sous `tests/current/`.

**AGTM : preuves WinUAE du 23/11/2026** consignées dans [AGTM_WINUAE_PROTOTYPES_2026-11-23.md](AGTM_WINUAE_PROTOTYPES_2026-11-23.md) avec **journaux d'origine CRLF et ABK exact**. Banque DATA AGTM : Runtime B PASS (`SAVE_ERROR=0`, `LOAD_ERROR=0`, `BYTE_MISMATCH=0` ; fichier `AmBk` de 436 octets, payload 416, 352 cellules conformes). Benchmark FULL/SCROLL de 16px : **Runtime B et Compiler C PASS**, `PIXELS_OK=81920`, `PIXEL_BAD=0`, `CLOSE_RETURNED=1` et Chip/Fast stables après nettoyage. Ticks Runtime FULL/SCROLL `177/33` (×5,36), Compiler `140/31` (×4,52) ; mesures d'un prototype basé sur la Lib existante, **pas de code AGTM natif M20**. Gate C de la banque et Gate D physique NON TESTÉES. `LIBRARY_EXPECTED M19_P2D` ne garantit pas la SHA de la Lib réellement installée.

**Lib P2d, LAST_GOOD, Bob `tests/current/M19_P2_ALL_IN_ONE.asc` et `tests/passed/` restent inchangés.** Ordre de développement M21 Dual Playfield → M20 AGTM conservé.



## 22 novembre 2026 — Cloture d'inventaire des quatre unites natives P2d

**268 modules ASM MC68020** : BOBS 80 + UNIT142 166 + UNIT153 16 + UNIT156 6.
Les quatre groupes AP20 totalisent **131 734 octets**, dont
**122 602 octets en instructions Motorola (93,07 %)** et **9 132
octets de donnees, ABI, structures et suffixe R80 preserve**.
**Aucun octet non classifie.** [Bilan transversal](M19_P2D_NATIVE_SOURCE_CLASSIFICATION_2026-11-22.md).

- UNIT153 : **5 490 / 5 558 octets en source ASM**, 68 octets d'ABI,
  16 mutations isolees, [Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45062152446).
- UNIT156 : **2 330 / 2 508 octets en source ASM**, 80 octets de DOS/LUT/GetP
  et **98 octets de la boucle R80 remplacee par R81** : provenance exacte,
  contenu historique conserve, surtout pas du padding libre.
  [Audit source et Gate A](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45062506007).
- UNIT142 : 58 166 / 62 740 octets en ASM, 4 574 octets de donnees/ABI,
  deja clos par [Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45061168489).
- BOBS : 60 928 octets, code, dispatcher, structures et 200 donnees
  source-prouvees.

**Compilation directe sans regenerateurs Python** depuis
`src/native/m19_p2d/M19_P2D_LINKED_EDITABLE.s` :
`vasmm68k_mot -Fbin -m68020 -no-opt -quiet`.
Resultat byte-identique a P2d (136 020 octets, SHA256
`ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`).
La bibliotheque officielle, LAST_GOOD et l'ASC sont inchanges.
**Gate A source uniquement pour ces migrations**, aucune nouvelle Gate B/C/D.
La suite ne doit pas transformer le reliquat R80 en code vivant
ou reutiliser l'espace sans preuve d'accessibilite et qualification.


## 22 novembre 2026 — UNIT142 lots 174–202 : source MC68020 intégralement classifiée

**266 modules ASM**, dont **166 UNIT142**. **58 166 / 62 740 octets
(92,71 %)** du groupe sont désormais en instructions MC68020 éditables.
Les **4 574 octets restants** sont **100 % non exécutables, source-prouvés** :
4 052 octets d'états, tables et noms (dont blocs de cache à 8 octets),
270 octets de pseudo-appels AMOS Main (45 x 6), 220 octets
de marqueurs GetP (55 x 4) et 32 octets de signatures.
**Zéro octet non classifié.**

Depuis le jalon 172–173 : +1 854 octets de code, +29 modules UNIT142.
Lots R83 : 174–179 Close/End (480 octets), 180–187 Close targets (668),
188–192 routine $02364, helper, callbacks (620), 193–200 six MOVE.L
et deux BRA.W (44), 201–202 NOP originaux (42).
Les 21 NOP Motorola restent des instructions source-pinnées :
**aucun droit de réutiliser leur stockage comme padding**.

[Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45061168489) : vasm MC68020 direct, reconstruction byte-identique
P2d 136 020 octets SHA256
`ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`,
**166 mutations isolées UNIT142** sans dérive AP20.
`dist/AMOSPro_AGA.Lib`, LAST_GOOD, l'ASC actif et les tests
passés restent inchangés. Aucune nouvelle Gate B WinUAE,
C Compiler ou D matériel pour la migration ASM.
[Audit détaillé](M19_P2D_UNIT142_RAW_REMAINDER_AUDIT_2026-11-22.md) ·
[Sources natives](../src/native/m19_p2d/README.md).

## 22 novembre 2026 — UNIT142 lots 174–179 : R83 Close/End source-only

**243 modules ASM MC68020**, dont **143 UNIT142** :
**56 792 / 62 740 octets (90,52 %) de code source**.
Six modules R83 Close/End ajoutent **480 octets** : 8 Entry,
34 Guard, 240 Cleanup, 4 BSR.W symbolique vers $0660A,
14 Postcall et 180 SafeWait. Les 40 octets d'etat AGA,
4 octets GetP, 56 octets non qualifies et le BRA.W de
4 octets vers $009DC restent dans le wrapper, sans supposer
qu'il s'agit de padding. Le constructeur historique R83
reste la provenance verifiee. La Gate A valide l'assemblage vasm
P2d byte-exact et **143 mutations UNIT142 isolees** :
[CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45058090743) ; les Lib officielles P2d et LAST_GOOD
restent identiques et protegees.

**5 948 octets bruts** : 4 190 non executables source-prouves,
1 758 non classifies. Aucune nouvelle Gate B/C/D pour cette
migration ASM. [Audit](M19_P2D_UNIT142_RAW_REMAINDER_AUDIT_2026-11-22.md).

## 22 novembre 2026 — UNIT142 lots 172-173 : Screen Open R83 Gate A PASS

**237 modules ASM MC68020**, dont **137 UNIT142** :
**56 312 / 62 740 octets (89,76 %)** en source executable.
La routine Screen Open historique R83 (756 octets) est reproduite
par l'emetteur original et appelee par P1c. Deux modules ASM
contiennent **716 octets d'instructions**, y compris le NOP original ;
36 octets de noms de bibliotheques et 4 octets `GetP` restent des donnees.

[Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45055315521) :
reconstruction P2d 136 020 octets et SHA256 exact,
assemblage direct vasm et **137 mutations isolees**.
[Migration 172-173](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/d93220538c8ddd5955b941478a58724e110b5821).

**6 428 octets bruts UNIT142** : **4 186 octets source-prouves
non executables** (3 692 tables, etat et noms, 270 Rjsr,
192 GetP, 32 signatures) et **2 242 octets encore non classifies**.
[Audit source PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45055315521).
[Inventaire](M19_P2D_UNIT142_RAW_REMAINDER_AUDIT_2026-11-22.md).
L'audit R83 de fermeture `$0005A..$002A2` reste exploratoire.

Lib P2d et LAST_GOOD SHA256
`ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`,
ASC actuel intacts. Pas de branche distincte ni de nouvelle
Gate B WinUAE, C Compiler ou D materiel.

## 22 novembre 2026 — UNIT142 lots 170-171 : P1c/P1d Gate A PASS

**235 modules ASM MC68020**, dont **135 UNIT142** : **55 596 /
62 740 octets (88,61 %)** de code. Les 38 octets P1c et 50 octets
P1d sont des instructions source-verifiees ; leurs 8 et 1 040 octets
de contexte et de table restent donnees. Le JSR PC-relatif long impose
la syntaxe MC68020 32 bits, pas une approximation d'offset.

[Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45053448900) :
reconstruction P2d SHA256 byte-exact, vasm direct et 135 mutations
confinees. [Migration](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/c7aea5035bd175b0001b0b154c718d8b4bcb3f6f),
[correctif JSR](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/985972f04377ab9ab9c5fb4f6daaa7157e2edb9e).

**7 144 octets bruts** conserves : **4 146 octets prouvables non
executables** (3 656 tables/etat, 270 Rjsr, 188 GetP et 32 signatures),
**2 998 octets non classes**, [audit Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45054203673).
L'audit R83 de la routine historique Screen Open est exploratoire,
pas un nouveau lot de code acquis. [Rapport](M19_P2D_UNIT142_RAW_REMAINDER_AUDIT_2026-11-22.md).

P2d, LAST_GOOD, l'ASC de regression restent identiques ; pas de
promotion binaire ni de nouvelle Gate WinUAE B / Compiler C / hardware D.

## 22 novembre 2026 — UNIT142 lots 168-169 P0f BSR.W : Gate A PASS

Les deux branches MC68020 `BSR.W` a destination des entrees P0e
Put/Read sont restaurees en ASM source, selon les deplacements emetteurs
`F1DE` et `F2BC`. Les corrections de commentaires ont retabli le
controle strict source-vers-fichier sans modifier les opcodes.

**233 modules ASM MC68020**, dont **133 UNIT142** :
**55 508 / 62 740 octets UNIT142 (88,47 %)**, **7 232 octets**
encore bruts. La [Gate A source](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45051866506)
est **PASS**, avec assemblage vasm direct, reconstruction P2d
SHA256 exacte et **133 modifications isolees**.

[Correctif BSR.W](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/64deeffc92de2fd35ef927bba025e5082aa291e0).
**Chantier suivant** : preuve de la fin de UNIT142 via les builders
historiques P1c/P1d, [sonde lecture seule](../tools/m19_p2d_unit142_p1cd_open_probe.py)
en CI. Aucune migration P1c/P1d acquise tant que vasm n'a pas confirme
le code. P2d, LAST_GOOD et l'ASC actif inchanges ; aucune Gate B/C/D
nouvelle.

## 22 novembre 2026 — UNIT142 lot 162 P0e Object Table : Gate A PASS

**Etat source actuel : 226 modules ASM MC68020**, dont **126 UNIT142**,
14 UNIT153, 6 UNIT156 et 80 BOBS. **53 846 / 62 740 octets de
UNIT142 convertis (85,82 %)** ; **8 894 octets** non convertis.

[Commit lot 162](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/24434c3e267daad93d9eae91d4f9f946184d456d)
et [Gate A definitive apres correction du test d'inventaire](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45048818538) :
la reconstruction P2d et l'assemblage direct vasm MC68020 sont
octet-identiques, avec **126 edits isoles UNIT142**. Le code des
quatre entrees P0e Put/Off/Read/Reset compte **788 octets**,
les **1 544 octets** de table d'objets restent des donnees `dcb.b`.
Le test d'inventaire [corrige](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/134d19f070f3082845311484cdf552da51366c68)
reconnait le module 126.

La [cartographie du reliquat](M19_P2D_UNIT142_RAW_REMAINDER_AUDIT_2026-11-22.md)
separe pont AGA P0e (470 octets), noyau P0f et tables persistantes.
La provenance source de ces blocs est etablie ; les nouveaux
tests vasm restent a distinguer d'une migration source validee.
**P2d / LAST_GOOD / ASC actifs intacts**. Aucune nouvelle qualification
WinUAE B, AMOS Compiler C ou materiel D.

## 22 novembre 2026 — UNIT142 lots 159 a 161 : CBlock MC68020 Gate A PASS

**Migration source-only sur main : 225 modules ASM MC68020**, dont
**125 UNIT142**, 14 UNIT153, 6 UNIT156 et 80 BOBS.
UNIT142 : **53 058 / 62 740 octets convertis (84,57 %)** ; il reste
**9 682 octets en directives brutes non entierement classes**.

Trois noyaux CBlock M18 source-verifies de **872 octets** ont ete extraits
aux offsets \`$0ABCE\`, \`$0B592\`, \`$0BF5A\` dans trois modules autonomes,
avec etiquettes independantes et une mutation source isolee par noyau.
Les signatures \`AGACBLK \` (8 octets) et delimitateurs \`GetP\` (4 octets)
restent du \`dc.b\`, jamais des instructions Motorola.

**Preuve :** [commit lots 159-161](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/b2a3186a85e62fbe4431607343800616e95708f3)
et [Gate A MC68020 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45047314451).
CI : reconstruction P2d SHA256 exact, assemblage direct vasm
\`-Fbin -m68020 -no-opt\`, **125 mutations UNIT142 confinees**,
controle des autres groupes AP20 et integrite des livraisons.
**Aucune nouvelle Gate B WinUAE / C Compiler / D physique**.

**Suite :** [audit source des 9 682 octets bruts](M19_P2D_UNIT142_RAW_REMAINDER_AUDIT_2026-11-22.md),
notamment la zone \`$0DCFC..$0F514\` (6 168 octets ; signature AGAPIC,
code, donnees et stockage non qualifies) et l'entree publique
\`$0F4E2\`. Ne pas les forcer en mnemoniques sans provenance
constructeur et reconstruction octet-identique.
Les deux Lib officielles P2d (136 020 octets) et l'ASC de regression
restent proteges. Aucune branche creee ni promotion binaire.

## 22 novembre 2026 — UNIT142 lots 74 a 158 : mnemoniques audites convertis

**Migration source-only sur main : 222 modules ASM MC68020**, soit
80 BOBS, 14 UNIT153, 6 UNIT156 et **122 UNIT142**.
UNIT142 couvre desormais **50 442 / 62 740 octets (80,40 %)** en source
editable : les **14 628 octets de mnemoniques** qui restaient apres
le lot 73 sont tous extraits dans 85 nouveaux modules, avec une
mutation source isolee prevue par module.

**Restant : 12 298 octets en directives brutes** (121 plages d'audit).
Ce reliquat n'est PAS classifie globalement comme de la donnee :
certaines plages contiennent des marqueurs GetP, appels AMOS Main,
code natif non isole et zones initialisees/zero.
Trois plages AGACBLK de 884 octets sont byte-identiques, mais leurs
roles ne peuvent pas etre supposes equivalentes sans source.
[Audit du reliquat](M19_P2D_UNIT142_RAW_REMAINDER_AUDIT_2026-11-22.md).

**Commits migration :**
[74–80](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/3c882ae4ce88cc152206bcf74c417012a5f6278d),
[81–100](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/b5363d340b871d44b32a6a06d7ea1df2ce7e0ce9)
avec [en-tetes corriges](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/ce89ed31fe601e93515f2459cd5d426d853c93cc),
[101–125](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/9b0b851187cafe8410b0628b5f52a9b2bbc58771),
[126–147](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/a7de6443a871edcb4f7af2cf922b532f427b635f),
[148–151](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/b5bf4253489e1fa93c7ee50f0e6952f910656989)
et [152–158](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/4f2190fbf47727d74fce885bc2bdecb3ca56a33d).

**Gates :** source Gate A PASS [74–80](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45043772392),
[81–100 corrige](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45044640297),
[101–125](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45044782220),
[126–147](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45044909638).
Les lots [148–151](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45045067107)
et [152–158](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45045272699)
ont maintenant **Gate A source MC68020 PASS**.
La Gate A interdit toute derive P2d et exige l'assemblage direct
vasm -m68020, les edits isoles, la topologie AP20 et l'integrite du
binaire. Aucun nouveau test WinUAE Runtime B, AMOS Compiler C ou
Amiga physique D pour ces editions sources.

**Protections inchangees :** les deux Lib sous dist/ ont le meme Git
blob `8a849b89aae57c2cda0b4db8771034a0978d3e78` (136 020 octets,
SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`).
Un seul ASC actif `tests/current/M19_P2_ALL_IN_ONE.asc`, blob
`c48d334fd4508d402d28399bffdfec08d4cb4acb`.
Aucun autre depot ni branche, aucune promotion, aucun nouveau binaire.

**Suite autorisee par le chantier :** audit source-verifie des 12 298
octets bruts, sans les forcer en opcodes; distinguer les banques,
marqueurs, padding et routines non decodables. Tout nouveau module doit
conserver l'identite officielle P2d en Gate A.

## 22 novembre 2026 — UNIT142 lots 37 a 73 : 137 modules ASM

**Etape source-only sur `main` : 137 modules MC68020** (80 BOBS,
14 UNIT153, 6 UNIT156, **37 UNIT142**). UNIT142 a maintenant
**35 814 octets sur 62 740** (57,08 %) en source editable, 37 modules et
37 tests de mutation isolee ; les 26 926 octets restants sont conserves
dans le wrapper natif audit-restaure, avec leurs donnees, marqueurs GetP,
pseudo-appels AMOS Main et zones non classifiees.

**Commits majeurs :** lots [37–40](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/649c9cb7299a0c4c835fdaf788623bc3fa40ede9),
[41–44](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/24cd8d50449c80c2e10d9b1f19be5acd3f94f19e),
[45–48](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/c1fc777ed4a18b72ee704cd0fac73f835d25e4df),
[49–52](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/b03b3d6b243b9e652aaeee86294cb4def79e4a80),
[53–58](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/9f0bfc0041f57aa14c8192092177251e5f911fd2),
[59–64](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/63f9b2b9693b09099fd76ff4b7f5b651f8aa9af2)
et [65–73](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/177449991d39f78d4fe1a51e7417c5a0fd33f233).

**Gates A lots 37–73 : PASS, y compris reconstruction P2d byte-exacte,
assemblage direct vasm MC68020, 37 mutations UNIT142 confinees
et controle de la Lib/LAST_GOOD.**
Preuves par lots :
[37–40](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45038967714),
[41–44](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45039227925),
[45–48](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45039353714),
[49–52](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45039486703),
[53–58](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45039666020),
[59–64](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45040075951),
[65–73](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45040310566).
[Integrite generale PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45038868367).
Le test UNIT142 impose la reconstruction P2d officielle par builder source
(136 020 octets, SHA256
`ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`)
et le groupe entier UNIT142 (62 740 octets, SHA256
`8627166cde406a11d4fd1c81bb03f301bb6efd91532b8796436ae8ec2543dee7`).
Direct vasm -m68020 et edition des constantes en binaire prive
**Gate A uniquement** ; aucune nouvelle preuve WinUAE B, Compiler C
ou Amiga physique D.

**Protections :** dist/AMOSPro_AGA.Lib et
dist/AMOSPro_AGA_LAST_GOOD.Lib conservent exactement le meme blob Git
`8a849b89aae57c2cda0b4db8771034a0978d3e78` ;
tests/current/M19_P2_ALL_IN_ONE.asc conserve le blob
`c48d334fd4508d402d28399bffdfec08d4cb4acb`.
Ne jamais promouvoir une Lib lors de cette migration, ne jamais
remplacer l'ASC actif.

## 22 novembre 2026 — UNIT142 lots 37–58, 122 modules source ASM

**Dernier commit de migration :**
[9f0bfc00](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/9f0bfc0041f57aa14c8192092177251e5f911fd2),
sur `main` uniquement. **122 modules ASM MC68020 : 80 BOBS,
14 UNIT153, 6 UNIT156 et 22 UNIT142**. UNIT142 atteint
**17 786 / 62 740 octets** source-verifies, sans classification forcee
des pseudo-appels AMOS Main, marqueurs GetP ou blocs bruts voisins.

**Preuve de provenance :** `tools/m19_p2d_unit142_source.py` exige
l'integralite de UNIT142 (SHA256
`8627166cde406a11d4fd1c81bb03f301bb6efd91532b8796436ae8ec2543dee7`)
contre la reconstruction P2d de 136 020 octets
(SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`).
Les 22 modules natifs sont dans `src/native/m19_p2d/`. Le wrapper
compact est reconstitue octet pour octet depuis l'audit, sans modification
de la version d'audit ; le vasm direct et 22 mutations d'un octet
doivent conserver tokens, titre, groupes AP20 et longueur P2d.

**CI Gate A :** lots 37–40 [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45038967714),
41–44 [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45039227925),
45–48 [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45039353714).
Les lots 49–52 [en cours](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45039486703)
et 53–58 [en cours](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45039666020)
ne sont **pas encore declares PASS** a la date de ce checkpoint.

**Artefacts proteges :** les deux Lib `dist/AMOSPro_AGA.Lib` et
`dist/AMOSPro_AGA_LAST_GOOD.Lib` restent identiques (Git blob
`8a849b89aae57c2cda0b4db8771034a0978d3e78`).
L'unique ASC `tests/current/M19_P2_ALL_IN_ONE.asc` reste intact.
Aucune nouvelle Gate B Runtime, C vrai Compiler ou D physique :
les preuves B/C historiques de P2d ne qualifient pas les futures edits.

**Prochaine passe :** continuer UNIT142 par plages de code prouvees,
suivant la CI, et conserver les donnees et les zones non classifiees.

## 22 novembre 2026 — migration source MC68020 P2d : lots 23 a 36

**100 modules ASM edites sur `main`** : 80 BOBS, 14 UNIT153 et 6 UNIT156.
Pour UNIT153, **5 414 / 5 558 octets** sont maintenant du source Motorola
reproductible ; les **144 octets restants** comprennent les
pseudo-appels AMOS Main, les marqueurs GetP, des donnees et deux plages
brutes non classees. UNIT156 atteint **2 330 / 2 508 octets**
en 6 modules, avec 178 octets de donnees/marqueurs et brut non classe.

**Commits de travail :**
[23–24](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/92e9406c207e7a4d8052beb4aabfe01fb270f235),
[25–26](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/2696ec3c65e6c42cf37407922674095ff6b1f48f),
[27–28](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/c36aec7c9a1d399383d743563c55da25ebf78e5b),
[29–30](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/7414277e454855784284d17a13e441483508f808),
[31–34](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/f6ff5463fd876fa493e529e1242d21d9ff76037f)
et [35–36](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/f0fa14158631e494aeacc6f61814d0471a85f151).
Les dispatchers AP20 de 34 octets passent dans deux modules a valeur par
defaut strictement identique et test d'edition isole de chaque octet.

**Preuves :** Gates A ASM des lots 23–36 **PASS**, y compris la
reconstruction byte-exacte, l'assemblage direct vasm MC68020 et les tests
d'edition isoles ([CI du 36e lot, 45035211969](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45035211969)). Les modifications sont des sources
source-only, pas de nouvelle qualification WinUAE Runtime B, vrai
AMOS Compiler C ni materiel D.

**Integrite historique :** les tests OPT020 anciens acceptaient encore une
LAST_GOOD R84 figée ; la promotion autorisee P2d rendait leurs assertions
obsoletes. Corrections de la reconnaissance P2d et des controles de SHA
R71/R72 sur `main`, sans neutraliser leurs tests de branchements
historiques. **Gate A ciblee R69/R71/R72 PASS**
([CI 45035764957](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45035764957)),
avec verification du SHA P2d/LAST_GOOD. La
[CI d'integrite generale](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45035403982)
reste distincte et en cours au point de controle.

**Binaires proteges, non modifies :** `dist/AMOSPro_AGA.Lib` et
`dist/AMOSPro_AGA_LAST_GOOD.Lib` blob commun
`8a849b89aae57c2cda0b4db8771034a0978d3e78`, 136 020 octets,
SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`.
L'unique `tests/current/M19_P2_ALL_IN_ONE.asc` reste inchange
(blob `c48d334fd4508d402d28399bffdfec08d4cb4acb`).

**Suite de migration :** controler d'abord les CI, puis identifier une
plage de production source-verifiee de UNIT142. Ne jamais forcer les
zones brutes UNIT153/UNIT156 comme opcodes, ni remplacer la Lib installee
a l'occasion d'une migration source.

## 22 novembre 2026 — S1-P1b : pont AGA + repacking AGSP Gate A CPU PASS

**Gate A CPU MC68020 partielle [CI 45011441994 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45011441994)** : code vasm execute en Unicorn, **6 tests du pont ScreenBuffer/GetRGB32 + 8 tests du repacking banque multi-images**, tous PASS. Les services OS et la memoire AGA sont simules, pas un appel AP20. [Pont MC68020](../src/native/m19_s1/M19_S1P1B_SCREEN_RGB24_MC68020.s) ; [repack AGSP](../src/native/m19_s1/M19_S1P1B_AGSP_REPACK_MC68020.s). Les images deja presentes sont conservees ; les erreurs d'entree/capacite refusent la publication.

**Sonde de compatibilite DATA AMOS prete pour WinUAE :** [ASC](../tests/proto/agsp_bank/AGSP_BANK_SAVELOAD.asc) et [ABK 212 octets](../tests/proto/agsp_bank/AGSP_1IMG_16X16.ABK), [generation deterministe](../tools/m19_s1p1b_agsp_fixture.py), SHA256 ABK `0e6dcaa50d32ff957c2eb5e22394f870230c7d759642cfe1bf1db2cfc28a64bb`. Preflight source et bytes de l'ABK PASS en CI. Source ASC sous `examples/` avec nom sans version (regles de livraison), **tests/current/M19_P2_ALL_IN_ONE.asc est conserve identique**. Le banc charge, controle, sauvegarde, efface et recharge une banque DATA, mais les vraies Gates Runtime B / Compiler C ne sont **PAS TESTEES**. [Mode operatoire](M19_S1_P1B_AGSP_DATA_AMOS_SAVELOAD_2026-11-22.md).

**Suite native S1-P1c non realisee :** wrapper AMOS/AP20, validation des allocations et plages memoire, transaction de banque `Lst.Cree / Bnk.Change / Lst.Del` apres repacking; puis test de vrai Save/Load. La securite DMA/palette demeure hors jalon. Aucun changement P2d/LAST_GOOD.


## 22 novembre 2026 — S1-P1 CAPTURE NATIVE MC68020 : Gate A noyau PASS, integration AP20 a venir

**Source EXACTE:** [`src/native/m19_s1/M19_S1P1_AGSP_CAPTURE_MC68020.s`](../src/native/m19_s1/M19_S1P1_AGSP_CAPTURE_MC68020.s), Git blob `0aeadf892e4e7732ccfb58a96450fb253e4c217a`. **CI [45009120270 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/45009120270)** : assemblage reel vasm Motorola **-m68020** et execution du binaire sur **Unicorn MC68020**, 8/8 tests PASS (pixels planaires/RGB24 exacts contre l'oracle Python AGSP v1, X=13 Y=5, source 4/8 plans, index transparent non nul, noir opaque, fusion deux indices de meme RGB, rejet d'une 4e couleur sans ecriture, hauteur 256, geometrie invalide, registres et canaries). Les defauts de compilation `lsr.l #16` et de stride (`move.w` au lieu de `move.l` sur le champ long) ont ete corriges **avant** la CI verte. [Rapport d'integration a jour](M19_S1_P1_NATIVE_CAPTURE_MC68020_2026-11-22.md).

**Ce PASS ne porte que sur le noyau isolé**, qui accepte un descripteur prévalidé de vrais plans source et un snapshot RGB24 déjà construit. Il **ne fournit pas** de nouveau token AP20, d'adaptateur Intuition/ScreenBuffer/`GetRGB32`, ni de banque DATA AGSP enregistrable par l'AMOS natif. **Vrai `Save/Load` AMOS non testé ; Gates S1 WinUAE B, Compiler C et Amiga D non testées.** Le chantier suivant **S1-P1b** devra extraire le bon buffer `Safe`, copier RGB32 en RGB24, publier transactionnellement une banque AGSP, et tester `Save/Load` sans DMA Sprite. Le détachement DMA formel reste séparé et bloquant pour `Aga Sprite` en affichage.

**Archives protégées :** `dist/AMOSPro_AGA.Lib` = `dist/AMOSPro_AGA_LAST_GOOD.Lib` (blob `8a849b89aae57c2cda0b4db8771034a0978d3e78`), `tests/current/M19_P2_ALL_IN_ONE.asc` (blob `c48d334fd4508d402d28399bffdfec08d4cb4acb`), `tests/design/sprites_aga/SPRITE_PROBE.asc` (blob `eb4e9d0275edbe3266724705910fa66747c743ea`). Aucun nouveau binaire installe ni promotion.


## 22 novembre 2026 — S1-P1 source natif : capture RGB24 depuis bitplanes AGA

**S1-P1 introduit un noyau source MC68020 autonome** : [capture 16px planaires -> AGSP 2 plans/RGB24](../src/native/m19_s1/M19_S1P1_AGSP_CAPTURE_MC68020.s), [comparaison CPU020 contre l'oracle AGSP](../tools/test_m19_s1p1_native_capture.py), [protocole / limites](M19_S1_P1_NATIVE_CAPTURE_MC68020_2026-11-22.md) et [workflow dédié](../.github/workflows/m19-s1-p1-native-capture.yml). La CI assemble ce source via vasm MC68020 et exécute ses octets sous Unicorn 68020, avec contrôle des registres et canaries. **Ne pas transférer automatiquement un PASS CI vers la validation AP20/AMOS**. Aucune nouvelle entrée AP20 ni Lib produite, ni ASC Bob/S0d modifié.

**Suite S1-P1b :** adaptateur d'écran natif : récupérer la bonne source `ScreenBuffer` Safe de `Aga Iff Load`, remplir le snapshot ColorMap via `GetRGB32`, transaction `Lst.Cree/Bnk.Change/Lst.Del` propriétaire AMOS pour persister dans une banque DATA AGSP et valider un vrai `Save/Load` sous WinUAE. La politique de palette 240..255 est encore hypothétique ; arrêt DMA toujours bloquant pour l'affichage matériel S1 final.


## 22 novembre 2026 — S1-P0 AGSP v1 : contrat approuvé, modèle de banque engagé

**Décision auteur :** conserver **AGSP comme AGBO**, sur le principe d'une banque AMOS DATA multi-images enregistrable via `Save/Load` (enveloppe `AmBk`, identité interne `AGSP`, nom `AGASPRT `). Il ne s'agit pas des Sprite Object OCS. La création repose sur une capture d'une planche IFF/ILBM indexée avec `CMAP` RGB24 depuis l'écran AGA. Chaque image possède **sa palette RGB24 propre** et des indices locaux compacts avec **transparent 0**, sans quantification : 1–3 opaques = Sprite simple 2 plans (S1), 4–15 opaques = Sprite attaché 4 plans (S2 à réaliser), >15 = refus et conseil Bob AGA. Les indices source de couleurs RGB identiques peuvent fusionner ; la valeur RGB exacte ne perd pas de précision. Le prototype n'impose aucun `.abk` de Sprite OCS.

**Première réalisation :** [spec AGSP v1](M19_S1_AGSP_V1_FORMAT_2026-11-22.md), [codec hôte](../tools/m19_s1_agsp_bank.py), [27 tests locaux](../tools/test_m19_s1_agsp_bank.py), [CI dédiée](../.github/workflows/m19-s1-agsp-host.yml). Détails : 32 octets en-tête, entrées de 48 octets, pixels plane-major et 48 octets RGB24/image, hotspots, générations, import index+CMAP, mise à jour transactionnelle et enveloppe `AmBk` à tester en vraie AMOS. **Stage hôte seulement** : pas encore de `Get AGA Sprite` exécutable, d'allocation DMA Sprite ou de nouvel AP20.

**Prochaine tranche** : valider la capture du **bon buffer AGA** et la banque AGSP `Save/Load` dans une source native basée sur P2d/MC68020, puis qualifier palette partagée (plage `240..255` proposée, non garantie), propriété des canaux OS et **détachement DMA avant libération Chip**. Les anciens bancs S0d Gates B/C restent valides, sans transfert de preuve à AGSP. **Ne pas modifier P2d, LAST_GOOD, tests/current Bob ni SPRITE_PROBE.asc S0d** pour ce jalon.


## 22 novembre 2026 — Choix S1 : capture d'IFF indexé avec palette RGB24, sans ABK

**Décision de conception validée par l'auteur :** ne pas imposer `.abk` ni une banque Work brute. Capturer les Sprites depuis le **buffer écran AGA contenant un IFF/ILBM indexé** chargé par `Aga Iff Load`, avec sa **palette CMAP RGB24**. La palette 24 bits donne la précision des couleurs, pas 24 bits/pixel Sprite : **S1 un canal 16px = 3 opaques + transparente**, puis **S2 32/64px et paire attachée = 15 opaques + transparente**. Un vrai IFF 24 plans RGB est distinct et hors MVP.

Réutiliser autant que possible `Aga Iff Load`, `Aga Palette Get/Set` et les mécanismes existants de `Aga Bank Image Capture(...,Version=2)` (AGAPIC v2 RGB24). [Contrat S1 mis à jour](AGA_HARDWARE_SPRITES_S1_API_CONTRACT_DRAFT_2026-11-22.md) : `Aga Sprite Capture/On/Move/Off` **signatures proposées**, aucune Lib modifiée. **Verrous avant code :** bon back buffer, conflit entre pens Sprite et décor, détachement DMA et gestion `Aga Screen Close`, ABI/Compiler de la capture. S0d B/C PASS ne vaut pas preuve S1. `LAST_GOOD` protégé.

## 22 novembre 2026 — S0d ferme en WinUAE B/C ; contrat S1 en attente d'approbation

**S0d Gate B + Gate C PASS avec confirmations visuelles de l'auteur.** Source **identique** dans les deux modes : [`tests/design/sprites_aga/SPRITE_PROBE.asc`](../tests/design/sprites_aga/SPRITE_PROBE.asc), Git blob `eb4e9d0275edbe3266724705910fa66747c743ea`, `SOURCE_TAG M19_S0D_ROB_V1`. [Journal Runtime original](evidence/M19_S0D_ROB_RUNTIME_2026-11-22.TXT), **478 octets ASCII CRLF**, SHA256 `87ae3944c5703cd3b014894caeca5261130e8e521b58b1c7cdf3f9d185faf928` ; [journal AMOS Compiler original](evidence/M19_S0D_ROB_COMPILED_2026-11-22.TXT), **479 octets ASCII CRLF**, SHA256 `818381dfdb46c88e10a5c2dbe4a7b217b0469114d45938ed5897c7956a8fc81a`. Le journal Compiler donne `PRG_STATE -1`, `RUN_MODE COMPILED`, `RESULT 1`, `ERR 0`, `ERR_STAGE 0`, `BAD_CYCLE 0`, `CYCLES_OK 3`, `OPENS/CLOSES 3/3`, `DOUBLE_BUFFER_OK 3`, `GETS/FREES 3/3`, `CHANNEL_1/2/3 1`, `MOVES 108`, `CURSOR_HIDE_OK 2`, `CURSOR_SHOW_OK 7`, `COPPER_ON_OK/OFF_OK 1/1`, `PRE_FREE_VBL_TOTAL 6`, `POST_CLOSE_TOF_TOTAL 9`, `BANK_FREES 3`, `BANK_HELD_ANY 0`, `OWN_REMAINING -1`, `VERDICT PASS_ROBUSTNESS_SEQUENCE_ONLY`. **Comparaison octet pour octet : ces deux logs ne different que par PRG_STATE et RUN_MODE.** L'auteur confirme les trois animations du F et le raster visibles, sans artefact, **en Runtime ET en Compiler**.

**Portee exacte : scenario S0d clos et valide en Gates B/C WinUAE uniquement.** Aucune demonstration d'absence de fuite Chip par mesures independantes, de retrait DMA materiel garanti ni de Gate D Amiga physique. P2d peut etre citee comme cible declaree par le protocole, mais ces logs n'incluent ni SHA de la Lib chargee dans WinUAE ni version du Compiler. Aucun nouveau binaire n'est produit ou promu.

**Suite :** [`docs/AGA_HARDWARE_SPRITES_S1_API_CONTRACT_DRAFT_2026-11-22.md`](AGA_HARDWARE_SPRITES_S1_API_CONTRACT_DRAFT_2026-11-22.md), **proposition S1 non approuvee**. MVP : un Sprite DMA 16x16/2bpp, un canal OS libre, image source Work 64 octets copiee en Chip, trois signatures candidates `Aga Sprite On(bank,x,y)` / `Aga Sprite Move(x,y)` / `Aga Sprite Off`. Aucun de ces tokens n'existe dans la Lib actuelle. **Verrou DMA/fermeture a resoudre avant ecriture native, puis accord explicite de l'auteur sur chacune des API.** Ne pas ajouter un deuxieme ASC dans `tests/design/` ni toucher P2d/`LAST_GOOD`/`tests/current/`.


## 22 novembre 2026 — S0d Gate B Runtime PASS ; Gate C Compiler a executer sans changement de source

**Source EXACTE conservee :** [`tests/design/sprites_aga/SPRITE_PROBE.asc`](../tests/design/sprites_aga/SPRITE_PROBE.asc), Git blob `eb4e9d0275edbe3266724705910fa66747c743ea`, `SOURCE_TAG M19_S0D_ROB_V1`. **Lib P2d et LAST_GOOD restent identiques et protegees :** 136 020 octets, SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`. Ne pas remplacer l'ASC, la Lib ou l'unique banc Bob actif pour cette Gate C.

**S0d Gate B Runtime PASS avec confirmation visuelle de l'auteur** : [journal original](evidence/M19_S0D_ROB_RUNTIME_2026-11-22.TXT), **478 octets, ASCII CRLF**, SHA256 `87ae3944c5703cd3b014894caeca5261130e8e521b58b1c7cdf3f9d185faf928`, `PRG_STATE 1`, `RUN_MODE RUNTIME`, `RESULT 1`, `ERR 0`, `ERR_STAGE 0`, `BAD_CYCLE 0`, `CYCLES_OK 3`, `OPENS/CLOSES 3/3`, `DOUBLE_BUFFER_OK 3`, `GETS/FREES 3/3`, `CHANNEL_1/2/3 1`, `MOVES 108`, `CURSOR_HIDE_OK 2`, `CURSOR_SHOW_OK 7`, `COPPER_ON_OK/OFF_OK 1/1`, `PRE_FREE_VBL_TOTAL 6`, `POST_CLOSE_TOF_TOTAL 9`, `BANK_FREES 3`, `BANK_HELD_ANY 0`, `OWN_REMAINING -1`, `VERDICT PASS_ROBUSTNESS_SEQUENCE_ONLY`. L'utilisateur a confirme l'affichage des sprites et du raster. **Cette preuve ne demontre ni la quiescence DMA, ni l'absence de fuite mesuree, ni la Gate C ou D.**

**Protocole Gate C a executer dans WinUAE (non execute ici) :** 1) snapshot WinUAE et copie de la Lib P2d installee; 2) ouvrir EXACTEMENT ce `SPRITE_PROBE.asc` dans AMOS Professional via `Project -> Merge ASCII` si necessaire, sans edition; 3) depuis la fenetre source, `User -> Compile` du vrai AMOS Pro Compiler (la compilation genere sa propre fenetre); 4) lancer **la fenetre compilee**, pas `Run` de la fenetre source; 5) verifier Sprite F trois fois, les changements de curseur et le raster, puis le retour normal; 6) sauvegarder **avant reset** `RAM:M19_S0D_ROB_COMPILED.TXT` distinct du log Runtime, et capture si possible. **Criteres minimaux :** `SOURCE_TAG M19_S0D_ROB_V1`, `PRG_STATE -1`, `RUN_MODE COMPILED`, `RESULT 1`, `ERR 0`, `ERR_STAGE 0`, `BAD_CYCLE 0`, `CYCLES_OK 3`, `OPENS/CLOSES 3/3`, `GETS/FREES 3/3`, `MOVES 108`, `COPPER_ON_OK/OFF_OK 1/1`, `BANK_FREES 3`, `BANK_HELD_ANY 0`, `OWN_REMAINING -1`, `VERDICT PASS_ROBUSTNESS_SEQUENCE_ONLY`, et rendu confirme. **Sans journal de la version compilee, Gate C reste NON TESTEE ; en cas de freeze/Guru, conserver capture et etape bloquante, restaurer le snapshot, ne pas modifier la Lib au hasard.** Le Compiler utilise reste a identifier dans le compte rendu. [Manuel officiel — Compiler depuis AMOS Pro](https://amospromanual.dev/14-03-installing-the-compiler.html).


## 22 novembre 2026 — S0c Runtime + visuel PASS ; S0d robustesse prepare

**S0c WinUAE Runtime Gate B PASS sur le scenario 16x16** : journal originel [M19_S0C_VIS_RUNTIME.TXT](evidence/M19_S0C_VIS_RUNTIME_2026-11-22.TXT), **565 octets CRLF**, SHA256 `266444494d1ced0fc0e401bfca4c145b5a097ca9bcf066b7c0957e5701d50160`, `SOURCE_TAG M19_S0C_SPR16_VIS_V1`, `PRG_STATE 1`, `RESULT 1`, `ERR 0`, canal 1, `MOVE_FRAMES 100`, `BLANK_SET 1`, `PRE_FREE_VBL 2`, `FREE_SPRITE 1`, `CLOSE_RETURNED 1`, `POST_CLOSE_TOF 3`, `BANK_CLEAN 1`, `BANK_HELD 0`. L'auteur confirme avoir **vu le Sprite F se deplacer sans artefact**. Cela valide la sequence observee en Runtime, **pas la preuve formelle du detachement DMA**, ni le vrai Compiler, ni Amiga physique.

**S0d PREPARE (source uniquement ; Gates B/C/D NON TESTEES)** : meme et unique ASC de travail [`tests/design/sprites_aga/SPRITE_PROBE.asc`](../tests/design/sprites_aga/SPRITE_PROBE.asc), maintenant sonde de robustesse avec **3 cycles** `Aga Screen Open -> GetSprite -> ChangeSprite -> 36 MoveSprite -> ChangeSprite blank -> 2 VBL -> FreeSprite -> Aga Screen Close -> 3 WaitTOF -> Erase Chip`. Chaque cycle reutilise **une banque Chip Work de 156 octets** ; `Aga Double Buffer` avant le test. Scenarios : (1) Sprite/curseur visible ; (2) cacher/retablir/cacher le curseur pendant l'animation ; (3) `Aga Copper Clear/Wait/Move/End/On/Off` avec raster RGB4 `COLOR00` pendant l'animation, puis retrait Copper avant cleanup. Aucun appel direct aux registres DMA/Copper. Garde de cleanup sur tous chemins d'erreur normaux (Guru/abort brutal hors de portee du programme), refus de liberer Chip si la transition d'ecran/ressource n'est pas constatee. **Ce protocole reste experimental : ni 2 VBL ni 3 WaitTOF ne sont une preuve de quiescence DMA materielle.**

**Test utilisateur S0d :** faire un snapshot WinUAE, AMOS Professional chargeant P2d, `Project -> Merge ASCII` avec le nouveau [SPRITE_PROBE.asc](../tests/design/sprites_aga/SPRITE_PROBE.asc), executer en **Runtime** ; observer les **3 passages du F**, le pointeur changeant sur le second et le raster Copper sur le troisieme, puis recuperer `RAM:M19_S0D_ROB_RUNTIME.TXT`. Attendu en absence d'erreur : `CYCLES_OK 3`, `OPENS/CLOSES 3`, `GETS/FREES 3`, `MOVES 108`, `CURSOR_HIDE_OK 2`, `CURSOR_SHOW_OK 7`, `COPPER_ON_OK/OFF_OK 1`, `DOUBLE_BUFFER_OK 3`, `BANK_FREES 3`, `BANK_HELD_ANY 0`, `RESULT 1`, `ERR 0`, `VERDICT PASS_ROBUSTNESS_SEQUENCE_ONLY`. **Sans log/capture de S0d aucune Gate B/C n'est acquise.** P2d, LAST_GOOD et l'unique ASC de Bob inchanges. S0b et S0c restent dans l'historique Git, non dupliques dans `tests/design/`.


## 22 novembre 2026 — S0b canal Sprite valide sur WinUAE ; S0c visible prepare

**S0b Gate B Runtime PASS sur WinUAE** : [journal brut, CRLF conserve](evidence/M19_S0B_SPR_RUNTIME_2026-11-22.TXT) (593 octets, SHA256 `f6473b8a7951d364681f7ea0c8ae839d2fab91949b71f2d7a946e03fcb0f4814`), `SOURCE_TAG M19_S0B_GETSPRITE_V1`, `PRG_STATE 1`, `RESULT 1`, `ERR 0`, `MODES 20480 ($5000)`, canal `1` accorde puis libere avec curseur affiche et masque, `PROBES 2`, `OWN_REMAINING -1`, `CLOSE_RETURNED 1`, `BANK_CLEAN 1`, `VERDICT PASS_CHANNEL_PROBE_ONLY`. **Cela ne prouve ni un rendu, ni un protocole de DMA, ni la disponibilite simultanee de plusieurs canaux.**

**S0c experimental, Gate A source a confirmer** : le [meme fichier de travail `SPRITE_PROBE.asc`](../tests/design/sprites_aga/SPRITE_PROBE.asc) remplace la sonde S0b pour dessiner un **SimpleSprite 16x16 asymetrique en mouvement** pendant 100 images, avec un canal attribue par `GetSprite(-1)`. Une banque temporaire `Reserve As Chip Work` de 156 octets contient 12 octets de structure, 72 d'image et 72 de donnees transparentes. Nettoyage conservateur : `ChangeSprite` vers image vide, 2 VBL, `FreeSprite`, `Aga Screen Close`, retour AMOS, 3 `graphics.library/WaitTOF`, puis seulement `Erase`. `FreeSprite` seul **n'atteste pas** que le DMA a cesse ; le passage de View plus WaitTOF est a verifier sur WinUAE et n'est pas encore une preuve materielle formelle. Aucun `OFF_SPRITE` global, aucune commande publique, aucune Lib modifiee. **S0c Gates B/C/D NON TESTEES**. Premier essai : snapshot WinUAE, AMOS `Project -> Merge ASCII`, Runtime seulement, puis fournir le log `RAM:M19_S0C_VIS_RUNTIME.TXT` **et capture du Sprite visible**. Si freeze/Guru, restaurer snapshot et donner etape exacte. S0b reste accessible dans Git, log preserve tel quel. `tests/current/M19_P2_ALL_IN_ONE.asc`, `dist/AMOSPro_AGA.Lib` et `LAST_GOOD` inchanges.


## 22 novembre 2026 — S0 Runtime documente, sonde S0b de canal preparee

**Preuve WinUAE de S0** : journal original [`M19_S0_VIEWPORT_RUNTIME_2026-11-21.TXT`](evidence/M19_S0_VIEWPORT_RUNTIME_2026-11-21.TXT), 657 octets CRLF, SHA256 `e5a4e5290d644ed315d05bf1d6b99cad81f1683281405cce1a10127c5033aa66`, `SOURCE_TAG M19_S0_VP_AREG_V1`, `PRG_STATE 1`, `RESULT 1`, `ERR 0`, `MODES_OPEN/DB/HIDDEN/VISIBLE/SWAP 20480 = $5000`, `SPRITES_OPEN/DB/SWAP 1`, `VBL_COUNT 90`, `CLOSE_RETURNED 1`, `VERDICT PASS_CONTEXT_ONLY`. **Gate B Runtime PASS du seul contexte ViewPort** ; aucun Sprite DMA, aucune mesure de canal ni Gate C/D. Le journal ne mesure pas le SHA de la Lib chargee dans WinUAE ; attribution P2d fondee sur l'environnement declare.

**Prochaine sonde S0b source-only** : [`tests/design/sprites_aga/SPRITE_PROBE.asc`](../tests/design/sprites_aga/SPRITE_PROBE.asc), unique programme de travail stable dans ce sous-dossier. Appels AMOS documentes `Gfxcall(-408)` (`GetSprite`, `A0=SimpleSprite*`, `D0=-1`) et `Gfxcall(-414)` (`FreeSprite`, seulement si allocation valide), pour comparer le premier canal OS disponible avec curseur affiche/masque. Structures temporairement dans une banque Work AMOS libre (12 octets), initialisation et nettoyage complets ; **aucune image Sprite, aucun DMA active, aucune nouvelle commande AGA ni Lib**. Le resultat `65535` apres masquage 16 bits signifie `-1` (aucun canal attribue), observation valable et non echec du banc. Sauvegarde d'etat WinUAE recommandee. Lire le seul log `RAM:M19_S0B_SPR_RUNTIME.TXT` apres Runtime ; **Gate B/C/D S0b non testees**. Gate A source/CI a confirmer. `tests/current/`, P2d et `LAST_GOOD` intacts.


## 21 novembre 2026 — S0 ViewPort : banc AMOS de mesure prêt

**Étape suivante, sans Lib nouvelle :** exécuter [`tests/proto/sprite_s0_viewport/VIEWPORT_PROBE.asc`](../tests/proto/sprite_s0_viewport/VIEWPORT_PROBE.asc) sur WinUAE/AMOS P2d, **Runtime d'abord** et fournir `RAM:M19_S0_VP_RUNTIME.TXT`, éventuellement la capture du rendu F/L. Le banc utilise `AREG(5)`, `LEEK`, `DEEK` pour lire le contexte P2d (`A5+$1C8`) et le drapeau `ViewPort.Modes SPRITES=$4000` à `Screen+76`, avant/après Double Buffer, curseur et Swap. **Snapshot WinUAE indispensable** : pointeurs internes lus directement, crash possible si ABI diverge. Logs distincts par mode, y compris Compiler. **5 tests statiques locaux PASS**, préflight CI en cours ; **B/C/D NON TESTÉES**. `dist/AMOSPro_AGA.Lib`, `LAST_GOOD` et l'unique ASC P2 ALL IN ONE demeurent inchangés. [Mode opératoire](../tests/proto/sprite_s0_viewport/README.md). **Ne pas ajouter de token/Lib Sprite avant lecture du log, ni altérer `Screen.UserData`/Copper/DMA**.


## 21 novembre 2026 — chantier Sprites AGA S0 commencé : audit NDK + modèle de propriété

**Contexte exact :** `main`, Lib P2d `LAST_GOOD` 136 020 octets SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`, banc P2 ALL IN ONE inchangé. Après clôture Bob, le prochain chantier actif est **Sprites matériels AGA S0**. [Audit d'intégration détaillé](AGA_HARDWARE_SPRITES_S0_INTEGRATION_2026-11-21.md) : source des pointeurs de contexte P2d et R44, Copper `Screen.UserData`, NDK V39 `graphics.library` (`GetSprite/MoveSprite/ChangeSprite/FreeSprite`), format 16×16 72 octets Chip. [Modèle host-only](../tools/aga_sprite_s0_model.py) / [12 tests PASS](../tools/test_aga_sprite_s0_model.py) : propriété `Screen*/ViewPort*`, attribution effective du canal 0..7 par OS, refus -1/OOM, détachement DMA exigé avant libération, libération idempotente, réouverture sans double-free. **Aucun appel OS natif, aucune Gate A CPU native, B WinUAE, C Compiler, D matériel**, aucune API publique `Aga Sprite`, aucune modification `dist/` ou `tests/current/`.

**Verrous S0 avant S1** : vérifier sur l'écran réellement ouvert `Screen.ViewPort.Modes`/sprites, disponibilité des canaux et interaction avec pointeur Intuition, palette/Copper `COLOR16..31`, protocole démontrable de fin de référence DMA et ordre de nettoyage. **S1 visé** : seul Sprite matériel 16×16, canal obtenu via `GetSprite(-1)` si disponible ; aucun accès aux registres DMA directs. En l'absence de preuve de l'état ViewPort, ne pas écrire de nouveaux tokens, handlers ou binaries.


## 21 novembre 2026 — P2d promue LAST_GOOD ; chantier Bob terminé, publication 0.14.0 préparée

**Autorisation utilisateur explicite :** après deux journaux **Runtime B PASS / Compiler C PASS** sur la campagne P2 ALL IN ONE, promouvoir la Lib P2d en `LAST_GOOD` puis préparer **release GitHub et Aminet**. **Bibliothèque promue octet-identique** : `dist/AMOSPro_AGA.Lib` et `dist/AMOSPro_AGA_LAST_GOOD.Lib`, **136 020 octets SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`**, Git blob `8a849b89aae57c2cda0b4db8771034a0978d3e78`. Ancienne P1e (SHA256 `7922f558af378c07ff0ac339e3baeca11861c3e7feb3114d8f0c6c380158cd42`) récupérable dans Git. Gate A native PASS ; **B WinUAE Runtime PASS**, **C vrai Compiler PASS** sur le même test ; **D physique et interprété strict NON TESTÉS**. [Rapport détaillé](M19_P2D_LAST_GOOD_PROMOTION_2026-11-21.md).

**Chantier Bob P0–P2 CLÔTURÉ** : [exemple public FR](../examples/bob_p2_all_in_one/README.fr.md) / [EN](../examples/bob_p2_all_in_one/README.md), [source ASCII](../examples/bob_p2_all_in_one/BOB_ALL_IN_ONE.asc), [test unique actif](../tests/current/M19_P2_ALL_IN_ONE.asc), [test figé](../tests/passed/M19_P2_ALL_IN_ONE.asc), preuves [Runtime](evidence/M19_P2_ALL_IN_ONE_RUNTIME_PASS_2026-11-21.TXT) / [Compiler](evidence/M19_P2_ALL_IN_ONE_COMPILED_PASS_2026-11-21.TXT). **121 premiers refus `Aga Swap` par mode, tous récupérés en 1 VBL** ; ne pas masquer dans les releases.

**Version publique recommandée : 0.14.0**, identifiant interne de la Lib inchangé `$VER: AMOSPro_AGA M19 P2d` ; préparatifs [GitHub](releases/0.14.0_GITHUB_RELEASE.md), [Aminet](releases/AMOSProAGA.readme) et [checklist](releases/0.14.0_RELEASE_CHECKLIST.md). **Tag/release/envoi Aminet NON publiés** ; décision et opérations laissées à l'auteur.

**PROCHAIN CHANTIER : Sprites DMA matériels AGA.** Reprendre la [feuille S0–S3](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md) et l'[audit S0 commencé](AGA_HARDWARE_SPRITES_S0_AUDIT_2026-11-21.md). Lever verrous ABI/NDK, `ViewPort`, canaux Sprite et conflits Intuition/Copper/pointeur avant de coder S1 **un Sprite 16 pixels**. Aucun nouveau token ni Lib Sprite encore produit. **Travail exclusivement sur `main`**, sans toucher à Oracle ni Fer & Flamme.


## 21 novembre 2026 — P2 ALL IN ONE validé B/C et publié dans examples

**Autorisation explicite de l'auteur :** après remise des deux logs PASS, publier le dernier banc P2 complet dans `examples/` et le présenter dans les **README anglais et français des exemples**. Publication réalisée **à octets identiques** : [source publique](../examples/bob_p2_all_in_one/BOB_ALL_IN_ONE.asc), 25 056 octets, Git blob `c48d334fd4508d402d28399bffdfec08d4cb4acb`. [Copie gelée](../tests/passed/M19_P2_ALL_IN_ONE.asc) identique. **Un ASC de régression identique reste [actif sous `tests/current/`](../tests/current/M19_P2_ALL_IN_ONE.asc)** pour respecter les règles CI ; prochaine campagne non définie.

**Preuves fournies :** [Runtime](evidence/M19_P2_ALL_IN_ONE_RUNTIME_PASS_2026-11-21.TXT), **1 632 octets CRLF**, SHA256 `864f6b17652033b99f06ec34df3ce85f3a1579bbb52c033d67d62e178852c627`, `PRG_STATE 1` et [Compiler](evidence/M19_P2_ALL_IN_ONE_COMPILED_PASS_2026-11-21.TXT), **1 633 octets CRLF**, SHA256 `296f562f73a83d91f419d60a4538e35ef05d55f0c159012949fc5482ce88bf41`, `PRG_STATE -1`. Les deux journaux ont `SOURCE_TAG P2_FULL_V1_20261121`, `RESULT 1`, `ERR 0`, `VERDICT PASS`, `PHASE_LAST 4`, `VALID_SAMPLES 240`, `SWAPS 252`, `COL_CHECKS 8`, `FLIP_PIX0/1 8/12`, `PLANES_PIX0/1 5/5`, `AUTO_ENABLE/AUTO_DISABLE 1/1`, `CLOSE_RETURNED 1`. **121 refus initiaux de Swap tous récupérés après un seul VBL** dans chacun des deux modes. **Gates B/C PASS pour ce scénario**, strict interprété et matériel D non testés.

**Index à jour :** [examples/README.fr.md](../examples/README.fr.md) · [examples/README.md](../examples/README.md) et [notices détaillées](../examples/bob_p2_all_in_one/README.fr.md) / [EN](../examples/bob_p2_all_in_one/README.md). [Rapport P2](M19_P2_ALL_IN_ONE_2026-11-21.md), historique EN/FR, README racine actualisés. **P2d installable, 136 020 octets SHA256 `ce5f...`, inchangée** ; `LAST_GOOD P1e` inchangée. Aucun nouveau token, builder, binaire ou branche. La note historique « ne pas promouvoir avant tests » ci-dessous était valable avant la présente autorisation.


## 21 novembre 2026 — P2a à P2e : test ALL IN ONE avant promotion exemple

Demande auteur : « dernier test intègre toutes les fonctions du P2 ; si cela fonctionne et lui convient, le basculer ultérieurement dans `examples/` ». **NE PAS PROMOUVOIR avant l'essai et l'autorisation suivante.**

**Dernière observation réelle P2e.1** : [journal 769 octets CRLF](evidence/M19_P2E1_AMAL_RUNTIME_PASS_RETRY_2026-11-21.TXT), SHA256 `1a6e32042f6f0e664f84d983b26e95deaecae51311340430dca7f44fd06fe1d8`, `PRG_STATE 1`, `RESULT 1`, `ERR 0`, `VALID_SAMPLES 240`, `SWAPS 241`, `PIX0=PIX1=29`, `SWAP_REFUSALS=SWAP_RECOVERED=RETRY_VBLS=120`, `VERDICT PASS`, fermeture AGA OK. Ce PASS appartient au **banc P2e.1 précédent, 10 421 octets**, [source figée](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/299b0f78a7e23c7fdabcdd401755839eb5e90fa2/tests/current/M19_P2E1_AMAL_TWO_BOBS.asc), **pas** au programme intégré.

**Nouvel unique ASC actif** : [M19_P2_ALL_IN_ONE.asc](../tests/current/M19_P2_ALL_IN_ONE.asc), **25 056 octets ASCII**, Git blob `c48d334fd4508d402d28399bffdfec08d4cb4acb`, `SOURCE_TAG P2_FULL_V1_20261121`. Phase1 = P2e/P2d AMAL et auto Update conservés ; phase2 = **P2a collision 8 assertions** ; phase3 = **P2b Flip 4 orientations, 20 pixels, silhouettes F/L 32×32** ; phase4 = **P2c Planes 5 masques, 10 pixels, P2d Auto Update Off**. Les refus de Swap restent comptés et 4 retries VBL maximum sont conservés. **Nouveau runtime WinUAE et Compiler NON TESTÉS** ; préflight CI à valider.

**Journal nouveau** : `RAM:M19_P2_FULL_RUNTIME.TXT` (Compiled `RAM:M19_P2_FULL_COMPILED.TXT`), séparé de `M19_P2E1_AMAL_RUNTIME.TXT`. Instructions : [tests/current/README.md](../tests/current/README.md), contrat : [M19_P2_ALL_IN_ONE_2026-11-21.md](M19_P2_ALL_IN_ONE_2026-11-21.md). `dist/AMOSPro_AGA.Lib` **P2d identique**, `LAST_GOOD` P1e protégée, aucune autre branche.


## 21 novembre 2026 — P2e.1 Runtime FAIL ERR 15, diagnostic ciblé Swap

Nouveau log utilisateur [M19_P2E1_AMAL_RUNTIME_FAIL_ERR15_2026-11-21.TXT](evidence/M19_P2E1_AMAL_RUNTIME_FAIL_ERR15_2026-11-21.TXT) conservé **567 octets CRLF**, SHA256 `aa9dc89dcd0790e6ca68c25754dd39968d1318d74621a0bd911d275331f7330f`. `PRG_STATE 1`, `RUN_MODE RUNTIME`, `FRAME 2`, `VALID_SAMPLES 1`, `SWAPS 2`, `BG0/BG1 1/1`, **`ERR 15`**, `RESULT 0`, `VERDICT FAIL`, `CLOSE_RETURNED 1`. Échec sur **l'appel `Aga Swap` de la deuxième frame**, avant vérification pixel ; les deux AMAL ont des positions plausibles et la fermeture fonctionne. **[Analyse exacte](M19_P2E1_RUNTIME_ERR15_DIAG_2026-11-21.md)**.

Dans P2d, le Swap auto peut refuser un `Safe` pending, une transaction d'Update en échec/DIRTY ou le Swap matériel. **Cause non discriminée.** Un banc diagnostique minimal reprend le même AMAL, les mêmes masques F/L et le même protocole de nom de log, et **journalise un maximum de quatre retries VBL** après un premier refus ; échec toujours bloquant s'il persiste. Nouvel ASC unique : [M19_P2E1_AMAL_TWO_BOBS.asc](../tests/current/M19_P2E1_AMAL_TWO_BOBS.asc), 10 421 octets, Git blob `a150f85f952b20c1292b143b5ae9c1b8d016d3e0`. **Gate B du nouveau banc NON TESTÉE**, Compiler NON TESTÉ, Lib P2d / LAST_GOOD P1e inchangées. Prochain log : `RAM:M19_P2E1_AMAL_RUNTIME.TXT` ; conserver explicitement les compteurs `SWAP_REFUSALS`, `SWAP_RECOVERED` et `RETRY_VBLS`.


## 21 novembre 2026 — Logs séparés automatiquement par Prg State (P2e.1 et Flip)

La convention historiquement vérifiée dans `tests/passed/M19_P25_R87_BOBS_SMOKE_01.asc` et `tests/passed/M19_P2_OBJECTS_01.asc` avait été perdue dans les deux derniers exemples. Le journal unique écrasait une éventuelle preuve Runtime/Compiler. **Correctif limité aux sources AMOS et documentations** : le nouvel ASC P2e.1 de 9 134 octets (Git blob `ac151e107eda820594d16c7821f9e02592fa1b72`) et la démo Flip de 3 114 octets (Git blob `ba9321d035c1ba5278517c22d251eb569c37898d`) choisissent désormais `_INTERPRETED` / `_RUNTIME` / `_COMPILED` selon `Prg State=0/1/-1`, ou `_UNKNOWN` en secours. Noms RAM <=30 caractères ; `RUN_MODE` et `PRG_STATE` sont journalisés, chemin `RAM LOG` affiché en sortie. Nouveau contrôle statique `tools/test_amos_log_modes.py` relié à la CI documentation, sans toucher aux témoins historiques ni aux Lib.

**P2e.1 Gate B Runtime et Gate C Compiler restent NON TESTÉES sur cette version**. Fichier Runtime : `RAM:M19_P2E1_AMAL_RUNTIME.TXT`, fichier Compiler : `RAM:M19_P2E1_AMAL_COMPILED.TXT`. Démo Flip : `RAM:AGA_BOB_FLIP_RUNTIME.TXT` / `RAM:AGA_BOB_FLIP_COMPILED.TXT`.


## 21 novembre 2026 — Retour visuel P2e.1 : écran AGA masqué et Bobs carrés

Retour utilisateur : l'écran AGA n'apparaît pas sans raccourci **Amiga+A** ; les carrés ne sont pas adaptés à une vérification visuelle du retournement Bob. L'ASC actif P2e.1 est corrigé **uniquement au niveau du banc** : ajout de `Amos To Back` après initialisation des deux back buffers, remplacement des images carrées par des **F/L masqués 16×16**. ASC actif : 8800 octets, Git blob `edcbbdc9d863dd96f6b5ad22abe44ba0d4c37aaf`. **Ancien préflight du banc 8430 octets ne qualifie plus le nouvel ASC** ; nouveau préflight CI et Runtime à réaliser. **Aucun PASS WinUAE P2e.1 acquis** par ce changement.

Une démo publique visuelle [FLIP_VISUAL.asc](../examples/aga_bob_flip/FLIP_VISUAL.asc) montre un **F 32×32 asymétrique** en modes normal/H/V/HV et applique `Amos To Back`. Elle n'est ni l'ASC actif, ni un test WinUAE passé. Le programme P2e.1 conserve les oracles pixels des deux bobs. Lib P2d et LAST_GOOD inchangées, repo `main` uniquement.


## 21 novembre 2026 — P2e.1 actif pour Gate B Runtime WinUAE

L'auteur a demandé de poursuivre et de **basculer la campagne**. Le nouvel unique ASC [M19_P2E1_AMAL_TWO_BOBS.asc](../tests/current/M19_P2E1_AMAL_TWO_BOBS.asc), 8 430 octets, SHA256 `3ecef4545829e0a705a1a4b09178ec53f981d29ab290d5ecdca579c895d4336a`, pilote deux canaux AMAL 0/1 et deux Bobs AGA 16×16 avec une banque AGBO commune et 16 octets de tampon AMAL. **Préflight officiel strict PASS** sur la source exacte, sans erreur/avertissement ; deux canaux, un Synchro et un seul Swap explicite par frame. **Gate B P2e.1 NON TESTÉE**, Gate C réservée au futur exemple global P2.

**P2e.0 Gate B PASS** conservée, ASC exact dans l'[historique Git](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/55ca846e9a44065b0e1ba3e8c9a68041ce37746e/tests/current/M19_P2E0_AMAL_BRIDGE.asc), log original [docs/evidence](evidence/M19_P2E0_AMAL_BRIDGE_RUNTIME_2026-11-21.TXT), 397 octets CRLF, SHA256 `5ea95d1335fa35f3a2fe743b84febf210b2b2d10fb481ff5fa76f4d0bf13e0fc`. Pas de copie dans `tests/passed/`, aucun autre ASC sous `tests/current/`.

La Lib **P2d inchangée** (136 020 octets, SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`) et LAST_GOOD **P1e protégée** (`7922f558...`). Lire [la notice P2e.1](../tests/current/README.md), récupérer `RAM:M19_P2E1_AMAL_TWO_BOBS.TXT` après Runtime. Ne pas annoncer un PASS WinUAE sans nouveau journal.


## 21 novembre 2026 — P2e.0 Runtime PASS ; P2e.1 source de conception preparee

Le journal exact utilisateur `M19_P2E0_AMAL_BRIDGE(2).TXT` (397 octets, SHA256 `5ea95d1335fa35f3a2fe743b84febf210b2b2d10fb481ff5fa76f4d0bf13e0fc`) confirme **Gate B Runtime PASS** de l'ASC P2e.0 courant : `PRG_STATE 1`, `RESULT 1`, `ERR 0`, `VALID_SAMPLES 240`, `SWAPS 241`, `PIX_SAMPLES 29`, `CHG_X/Y/A 239/119/7`, `CLOSE_RETURNED 1`, `VERDICT PASS`. Le mot de flags `1792=$0700` impose un suivi diagnostique de l'octet fort (`Peek(_ADDR)` propose), pas de validation des flags a cette date. Gate C finale reportee, Gate D non testee.

**Suite source-only :** P2e.1 deux canaux AMAL et deux Bobs 16x16, tampons de 8 octets separes dans une banque de 16 octets, un seul `Synchro` et un seul `Aga Swap` par tick. [Plan](M19_P2E1_AMAL_TWO_BOBS_DESIGN_2026-11-21.md), [banc texte non active](../tests/design/M19_P2E1_AMAL_TWO_BOBS_UNVALIDATED.txt) de 8 420 octets, SHA256 `f0054af6f44ec6cfbbb1dcc233322c516e3e026954f3149d3e60149177a35537`. **Controle structurel local PASS uniquement** ; preflight officiel, WinUAE Runtime et Compiler P2e.1 NON TESTES. Ne pas deplacer ni remplacer l'ASC courant sans decision distincte. Bibliotheque P2d et LAST_GOOD P1e inchangees.


## 21 novembre 2026 — P2e.0 second Runtime : animation correcte, ERR 21 sur flags

L'auteur fournit le second journal `M19_P2E0_AMAL_BRIDGE(1).TXT`, **342 octets** SHA256 `918f262be52ba0f12bc1435c8c129be9afc4f972997f4eb238822107c8f6be1d` : `PRG_STATE 1`, `FRAME 241`, `VALID_SAMPLES 240`, `SWAPS 241`, `BG0/BG1 1/1`, `SWAP_RESULT 1`, `PIX_SAMPLES 29`, `MOVE_X/Y 1`, `IMAGE1/2 1`, `CLOSE_RETURNED 1`. **Aucun refus du Swap ; 29 vérifications de pixels conformes.** Le verdict du programme est encore **FAIL, `ERR 21`**, uniquement parce que `FLAG_X/Y/A 0`. Le manuel indique ces bits à l'offset +0, mais leur absence sous `Synchro Off` / `Synchro` n'est pas élucidée.

**ASC actif corrigé** [`M19_P2E0_AMAL_BRIDGE.asc`](../tests/current/M19_P2E0_AMAL_BRIDGE.asc), **6 795 octets**, SHA256 `62c94e9560134c0602b6e79b8cb2c78bf5adf207364d85d5a8953201ba61125f` : `FLAG_X/Y/A` restent des observations non bloquantes, et `CHG_X/Y/A` comptabilisent les différences de valeurs effectives entre deux cycles. `ERR 21` repose désormais sur ces transitions, sans inventer de flags. **Gate B du nouvel ASC non testée**, Gate C individuelle reportée. Lib P2d et LAST_GOOD P1e inchangées ; aucune branche ajoutée.

## 21 novembre 2026 — P2e.0 premier Runtime FAIL ; banc diagnostique corrigé

Le journal utilisateur **P2e.0 initial** (300 octets SHA256 `f2f6914bd719c0409346c0bebdba451775b1d9491c293f442e8a8334a8c5b650`) apporte `PRG_STATE 1`, `ERR 15`, `FRAME 1`, `SWAPS 1`, `LAST_X 97`, `LAST_Y 101`, `LAST_IMAGE 1`, `CLOSE_RETURNED 1`, `VERDICT FAIL`. Le premier `Aga Swap` après placement du Bob échoue. Les trois valeurs AMAL sont correctes ; le rendu n'a pas été présenté. La cause du refus n'est **pas** démontrée.

**ASC de campagne corrigé** [`M19_P2E0_AMAL_BRIDGE.asc`](../tests/current/M19_P2E0_AMAL_BRIDGE.asc), **6 089 octets**, SHA256 `27e8a13215b9d286ce7d43b52fa7f11c1238f277e9300b8fd7256998c61a4e12`. Il initialise le fond sur chacune des deux pages physiques via `Aga Blit Fill(96,100,48,32,0)`, comme dans P2d Runtime PASS. Les sorties `BG0`, `BG1`, `SWAP_RESULT` discriminent refus de préparation / refus du Swap. **Gate B du correctif en attente** ; CI préflight à confirmer. La source AMAL, la Lib P2d `ce5fb614...` et LAST_GOOD P1e `7922f558...` ne changent pas. Aucun Compiler individuel.

## 21 novembre 2026 — P2e.0 activé pour Runtime WinUAE

**Bascule explicitement demandée par l'auteur** : unique ASC actif [`M19_P2E0_AMAL_BRIDGE.asc`](../tests/current/M19_P2E0_AMAL_BRIDGE.asc), 5 632 octets, SHA256 `bf1d53b54736e990f30ca3a5e79605f2cc88a7a4d0d9886ab166b9a48fe09fa4`. Script source local vérifié octet-identique au Git blob après écriture, préflight officiel strict PASS ; **Gate B Runtime P2e.0 NON TESTÉE**, Gate C individuelle non demandée. [Protocole WinUAE](../tests/current/README.md).

Le test P2d précédent, **Runtime PASS 43/43**, reste accessible [octet pour octet dans Git](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7f78e93b11220199cda4bebff9168fea160ce74d/tests/current/M19_P2D_BOB_AUTO_UPDATE.asc) ; pas d'archivage automatique. Les bibliothèques `dist/AMOSPro_AGA.Lib` P2d (`ce5fb614...`) et `LAST_GOOD` P1e (`7922f558...`) sont inchangées. P2e.0 lit les 8 octets AMAL de la banque 28, contrôle X/Y/image/flags, applique un seul `Aga Swap` par frame et vérifie la page arrière précédente. Prochain élément requis : retour WinUAE réel `RAM:M19_P2E0_AMAL_BRIDGE.TXT`.

## 21 novembre 2026 — P2d Runtime PASS, P2e.0 AMAL expérimental

Le journal original reçu pour P2d rapporte `PRG_STATE 1`, `RESULT 1`, `ERR 0`, `PROBE_PREALLOC 1`, `CHECKS 43`, `CLOSE_RETURNED 1`, `VERDICT PASS` (SHA256 `28f7ebfff3d77e7cc65469df3c246f23487eb1696376d2e078be5543eb13ee7b`). **Gate B Runtime PASS 43/43** sur ce banc. Pas de Gate C individuelle : l'auteur souhaite un futur exemple intégrant toutes les fonctions P2, à tester en interprété et avec AMOS Compiler.

[P2e.0 AMAL](M19_P2E0_AMAL_BRIDGE_2026-11-21.md) : pont AMAL original via 8 octets (flags, X, Y, image) vers un Bob AGA, sans token ni nouveau binaire. [ASC expérimental](../tests/design/M19_P2E0_AMAL_BRIDGE_UNVALIDATED.txt) source-only : **aucune validation Runtime ni Compiler P2e.0**. L'unique ASC actif P2d, sa Lib et LAST_GOOD P1e sont inchangés. Reste : preflight officiel sur l'ASC P2e.0 et WinUAE ciblé avant P2e.1 multi-canaux.

## 21 novembre 2026 — P2d installable, Bob Auto Update

[Lib P2d active](../dist/AMOSPro_AGA.Lib), 136 020 octets, 100 commandes, 203 entrées AP20, SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`. [Campagne WinUAE](../tests/current/README.md) de 43 contrôles, Runtime et AMOS Compiler à qualifier. Gate A MC68020 PASS. LAST_GOOD P1e.

## 21 novembre 2026 — P2d Auto Update, raccordement natif en mémoire

La [candidate MC68020 P2d](M19_P2D_BOB_AUTO_UPDATE_MODEL.md) ajoute `Aga Bob Auto Update(Mode)` et raccorde Update au Swap explicite. Elle se reconstruit à 136 020 octets, 100 commandes et 203 entrées AP20, SHA256 `ce5fb614c7acae9b1bb88e1d793d73dbe7ba747edc285acb7d9e72ac3104176f`. Le banc natif couvre les deux implantations et les refus de rendu ou de présentation. Lib installable P2c, ASC actif P2c et LAST_GOOD P1e.

## 21 novembre 2026 — P2c Runtime PASS, lancement de P2d

P2c passe 34/34 en Runtime WinUAE, `PRG_STATE 1`, `ERR 0`, `CLOSE_RETURNED 1` et `VERDICT PASS`. [Preuve Runtime](M19_P2C_BOB_PLANES_MODEL.md). Gate C Compiler non testée.

[P2d](M19_P2D_BOB_AUTO_UPDATE_MODEL.md) définit un mode facultatif qui prépare la page arrière à l’appel explicite de Swap. Les neuf tests hôtes vérifient le rendu, la conservation d’une page prête après refus de présentation et la récupération après échec. P2c reste la candidate installable et P1e la référence LAST_GOOD.

## 21 novembre 2026 — P2c installable, Bob Planes

**Lib active** [M19 P2c](../dist/AMOSPro_AGA.Lib), 135 596 octets, SHA256 `eebd7175035f6e6afbd7ed4d2bf5363bd6f816887993db22b848f8d5cfe48d3d`, 99 commandes et 202 entrées AP20. `Aga Bob Planes(N,Masque)` sélectionne les plans de destination par Bob sans modifier le masque AGBO. Gate A passe à deux implantations avec restauration de fond et Flip. [Banc WinUAE de 34 contrôles](../tests/current/README.md). Runtime et AMOS Compiler P2c à qualifier. LAST_GOOD P1e.

## 21 novembre 2026 — P2b validée sous WinUAE, poursuite P2c

Les deux journaux fournis pour le banc P2b corrigé indiquent `CHECKS 21`, `ERR 0`, `CLOSE_RETURNED 1` et `VERDICT PASS`. Empreintes SHA256 des journaux d'origine :

- Runtime `PRG_STATE 1` — `748bf3b6aba0dfa700f70921db9938465c6d9b53d8e725f6a27e9ae23907aa70`.
- AMOS Compiler `PRG_STATE -1` — `91997cdea916bae6ed93f1028333e76517beb2d126cddb244192c0fffd8caf38`.

P2c commence par le [modèle hôte de sélection des plans par Bob](M19_P2C_BOB_PLANES_MODEL.md), 7 tests PASS. Le raccordement natif au peintre AGA doit être qualifié en opaque et masqué avant l’update automatique et AMAL.

## 21 novembre 2026 — P2b installable, Bob Flip

**Lib active** [M19 P2b](../dist/AMOSPro_AGA.Lib), 135 352 octets, SHA256 `96f4bc7e1d604d57d615e198eb43ca6abc800cdc3853c6e9ac2827ad6a86e448`, 98 commandes et 200 entrées AP20. `Aga Bob Flip(N,Mode)` sélectionne normal, H, V ou HV pour un Bob actif. Cache Chip par slot, partagé par le rendu et les collisions, revalidé par identité de banque et génération. Gate A native PASS à deux implantations. [Banc et journal attendus](../tests/current/README.md). Runtime et Compiler P2b PASS 21/21 sur le banc corrigé `562f243`. LAST_GOOD P1e.

## 21 novembre 2026 — P2b noyau planaire privé et préparation Chip

**Gate A privée MC68020 PASS.** [Contrat et preuve](M19_P2B_BOB_ORIENTATION_HOST.md) · [émetteur](../tools/m19_p2b_planar_orientation020_emit.py) · [banc natif](../tools/test_m19_p2b_planar_orientation020_gate_a.py). Deux entrées privées, 562 octets, SHA256 `c4632d93c8af5c856dafd5e27d2003bc805830ff29c3644c412a94735acace69`. Plans et masque retournés dans une destination séparée, préparation par Exec simulé et libération sur refus. 216 sorties comparées octet pour octet sur deux implantations MC68020. Le noyau natif P2a accepte le masque produit et respecte le clipping du banc. **Suite** : cache par identité de banque, génération, image et orientation, état par Bob et validation des cycles Update, Bank Free, Close et End. Lib active P2a, LAST_GOOD P1e et ASC de campagne préservés.

## 21 novembre 2026 — P2a Runtime PASS sur le premier ASC, P2b modèle hôte

**P2a :** le journal utilisateur `M19_P2A_BOB_COL.TXT` indique `PRG_STATE 1`, `ERR 0`, `CHECKS 8`, `VERDICT PASS`. Le format correspond au premier ASC de collision, qui écrit le verdict après le retour de `Aga Screen Close`. La ligne `CLOSE_RETURNED` est propre au banc republié sous `tests/current/`. Gate C Compiler et Gate D matérielle non testées.

**P2b :** [modèle et contrat](M19_P2B_BOB_ORIENTATION_HOST.md), **6 tests hôtes P2b et 40 régressions hôtes P2a PASS**. Orientation par Bob, couleurs et visibilité transformées ensemble, hotspot signé effectif, limites P1d et collisions. Suite : qualifier le noyau privé MC68020 et le cycle des variantes Chip avant de fixer une API publique. La Lib active P2a, LAST_GOOD P1e et l'ASC de campagne gardent leurs empreintes.

## 21 novembre 2026 — Livraison initiale P2a, Gate A PASS

**Lib active** : [dist/AMOSPro_AGA.Lib](../dist/AMOSPro_AGA.Lib), **129 544 octets**, SHA256 `e2d149f67da9eb3a8c7222113338a8e0ad3f08fb512792a54b825987e88d92fe`, 97 commandes/198 AP20 ; [exemple](../tests/current/M19_P2A_BOB_COL.asc), [guide](M19_P2A_PUBLIC_CANDIDATE_2026-11-21.md). API `Aga Bob Col(A,B,Mode)` : collisions rectangle (0) et masque (1). Gate A publique source-native sur deux relocations PASS (5 tests), préflight ASC PASS. **Suivant : lancer le test sous WinUAE**, récupérer `RAM:M19_P2A_BOB_COL.TXT` (attendu `VERDICT PASS`, `CHECKS 8`). Gate B WinUAE / C Compiler / D physique NON TESTÉES. **LAST_GOOD P1e protégée** 124 444 octets, inchangée, aucune promotion.


## 21 novembre 2026 — P2a : UNE requête native MC68020 de collision, Gate A privée PASS

**[Rapport P2a intégral](M19_P2A_FULL_QUERY_NATIVE_2026-11-21.md) · [Émetteur de l'unique appel MC68020](../tools/m19_p2a_collision_query020_emit.py) · [9 tests d'intégration](../tools/test_m19_p2a_collision_query020_gate_a.py) · [CI native 91/91 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44905618103).** L'entrée privée de **484 octets**, SHA256 `c7bc01b85932eaa98bf9143733382e8c40f736f3989c12633775d63605609cb9`, pilote en **un seul appel 68020** les contrôles réels P0f/P0j-b3, l'extraction des hotspots signés par P0j-b1/P1b (874 octets), le clipping écran et les zones P1d (packer 1 742 octets), puis le noyau de collision rectangle/masque (764 octets). D3=1 hit, 0 no hit, -1 refus, D2=0. Le banc a détecté puis corrigé la préservation d'A3 ; ABI, sélection de banque, source Chip et pile sont testées sous Unicorn MC68020.

**Tests : 91/91 PASS** = 17 géométrie hôte, 23 AGBO hôte, 9 noyau collision, 9 P0f apparié, 8 paire Chip P0j, 8 packer P1d, 8 hotspots P1b natifs, 9 requête en appel unique. **Statut source-only : pas de token AP20, pas de nouvelle Lib, pas de changement à l'ASC ni à la P1e LAST_GOOD.** Gate A de la chaîne native privée PASS ; **Gate A d'intégration dans la Lib et Gates B Runtime WinUAE / C vrai Compiler / D physique NON TESTÉES.** Prochain verrou : rattacher les dimensions écran / la table P1d à la **vraie AGA State propriétaire**, puis audit ABI/AP20 avant éventuelle API publique.


## 21 novembre 2026 — M19 P2a : deux images Chip résolues par les vrais P0f et P0j-b3

[Émetteur 946 octets](../tools/m19_p2a_pair_chip_resolve_emit.py) · [8 nouveaux tests natifs](../tools/test_m19_p2a_pair_chip_resolve_gate_a.py) · [rapport](M19_P2A_PAIR_CHIP_RESOLVE_2026-11-21.md) · [CI P2a 66/66 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44903500981). Noyau source-only MC68020 SHA256 7ee9fa70673b8827bde31d12e1023982a7439f80c77c34e84d9c73438e678548. Le nouveau pont assemble les deux lectures natives P0f, la résolution de leurs deux images/masques Chip via P0j-b3 et une seconde vérification P0f, puis publie **120 octets** atomiquement. Deux implantations testées, tampon inchangé sur tout refus, sélection de banque et ABI préservées.

**66 tests PASS** : 40 hôtes, 9 noyau collision MC68020, 9 pont P0f apparié MC68020 et 8 pont P0f+P0j-b3 MC68020. **Cache Chip préexistant obligatoire.** Reste : hotspots signés P1b, clipping écran et limites P1d, deux descripteurs de collision de 40 octets, puis appel du noyau 764 octets. Gate A privée P0f/P0j PASS, chaîne collision intégrée non testée ; WinUAE B / Compiler C / matériel D non testés. Pas de Lib, LAST_GOOD ou ASC modifiés.


## 21 novembre 2026 — M19 P2a : paire de Bobs contrôlée par le vrai P0f, 328 octets natifs

[Émetteur](../tools/m19_p2a_pair_checked_read_emit.py) · [Banc de validation](../tools/test_m19_p2a_pair_checked_read_gate_a.py) · [Rapport privé](M19_P2A_PAIR_CHECKED_READ_2026-11-21.md) · [CI P2a PASS (58 tests)](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44901815788). **MC68020 source-only, 328 octets**, SHA256 `3e2cdedb603fb090f0bfd4b46cf3ecc1e3684ace2ddf922b7b3076c6efa6d5dd`. Le pont appelle deux fois le **vrai `identity_check` P0f** avec `A5` propriétaire et `Bnk.GetAdr` simulé ; il publie atomiquement deux enregistrements natifs P0e de 24 octets après validation des deux banques, générations et stamps. Deux placements, 9/9 tests MC68020 PASS ; le noyau antérieur de collisions 764 octets reste validé indépendamment (9/9). Registres et sélection de banque préservés.

**Statuts :** 17 + 23 hôtes, 9 noyau MC68020 et 9 pont P0f MC68020 = **58/58 PASS** ; la policy CPU/livraison PASS. **Reste à faire :** résoudre les images et masques via le P0j-b3 *sur un tampon sûr*, construire deux descripteurs de 40 octets avec limites P1d et joindre le noyau de collision. Pas d'API AP20/Lib/ASC P2a ; Gate A chaîne native complète/B WinUAE/C Compiler/D physique : NON TESTÉES. P1e LAST_GOOD 124 444 octets reste intacte.


## 21 novembre 2026 — M19 P2a noyau MC68020 isolé PASS

[Source du noyau MC68020](../tools/m19_p2a_collision020_emit.py) · [Banc natif](../tools/test_m19_p2a_collision020_gate_a.py) · [Rapport de validation](M19_P2A_COLLISION020_NATIVE_2026-11-21.md) · [CI PASS 44901130823](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44901130823). Noyau privé **764 octets**, SHA256 `2546b269cad753c6b401c5d3cf3330e0f96545e64506a023d381b60c154450b7`, deux modes : 0 rectangle, 1 masque AGBO. ABI D2=0 et D3=1/0/-1, registres AMOS et mémoire source préservés. **9 tests natifs MC68020 PASS sur 2 implantations, dont 720 comparaisons aléatoires et 240 cas de masques non alignés**, ajoutés aux 40 tests hôtes préexistants. Contrôle CPU / livraison PASS (CI 44901130811). Une première CI a trouvé A3 clobber ; corrigé via A6 préservé, puis relancé PASS.

**Portée stricte :** CPU 68020 émulé et **descripteurs déjà validés par le banc**, pas de capture réelle des objets/banks à partir d'AMOS, pas de token AP20, pas de `.Lib` P2a, pas de WinUAE ni Compiler. **P1e LAST_GOOD demeure inchangée** (124 444 octets SHA256 `7922f558af378c07ff0ac339e3baeca11861c3e7feb3114d8f0c6c380158cd42`) et ASC de campagne inchangé. **Gate A du noyau isolé PASS ; Gate A intégration AP20 non testée, Gate B/C/D P2a non testées.** Suite : pont natif contrôlé entre objets actifs/stamps/banques P1e et ces 40 octets de descripteur.


## 21 novembre 2026 — P2a : raccord source réel PASS (sans API native)

[Modèle raccord AGBO/P1e](../tools/m19_p2a_agbo_bridge.py) · [23 tests supplémentaires](../tools/test_m19_p2a_agbo_bridge.py) · [CI 40/40 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44899748782) · [contrat source et API proposée](M19_P2A_COLLISIONS_HOST_2026-11-21.md).

Formats vérifiés par les sources : **64 enregistrements P0e de 24 octets**, stamps P0f de 16 octets (pointeur/génération/tête de liste/taille), AGBO v1 (32 octets en-tête, 40 octets entrée image, masque MSB à pas 16 pixels), table P1d de **65 × 16 octets**. Les 23 tests supplémentaires couvrent les refus sur génération/stamp périmés, OFF, suppression d'image, plusieurs banques, hotspots et limites, plus la banque ABK 26 réelle source-pinnée. Vérification sur données **hôtes de référence**, pas lecture mémoire WinUAE. Lien à l'ABI de `Aga Bob Col(A,B,Mode)` **proposé uniquement**, non approuvé ni intégré : 0 rectangle/1 masque, retour 1/0/-1 à auditer.

**P1e LAST_GOOD et campagne ASC strictement inchangées.** P2a Gate A native/B Runtime/C Compiler/D physique : non testées. Prochaine tâche : noyau MC68020 source-only et preuves contre le modèle avant tout token AP20.


## 21 novembre 2026 — M19 P2a collisions Bob–Bob (modèle hôte)

[Contrat P2a](M19_P2A_COLLISIONS_HOST_2026-11-21.md) · [Modèle Python](../tools/m19_p2a_bob_collision_model.py) · [17 tests](../tools/test_m19_p2a_bob_collision_model.py) · [CI dédiée](../.github/workflows/m19-p2a-bob-collisions-host.yml). Rectangles puis masques, hotspots et clipping global/local. Tests Python source-only ; aucune modification P1e LAST_GOOD ni ASC, aucun token AP20, aucune Gate native P2a / Runtime / Compiler / physique revendiquée. Raccord aux données AGBO P1e à préparer après vérification des champs source.

## 21 novembre 2026 — M19 P1e LAST_GOOD, ouverture P2

**Autorisation expresse de l’auteur :** « non pas de compile promot la lib, met a jour les CI et on continu sur le chantier P2 ». Promotion sur `main` de la Lib active P1e en `LAST_GOOD` par copie Git blob strictement identique (**124 444 octets**, SHA256 `7922f558af378c07ff0ac339e3baeca11861c3e7feb3114d8f0c6c380158cd42`, blob `5bb0c476c2b286495a1d0cf7d4415dbbc4eec369`). L’ancienne P0 `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d` est conservée dans l’historique Git.

**Gate A native MC68020 : PASS ; Gate B Runtime WinUAE : PASS 2/2.** Deux journaux distincts `M19_P1E_BANK_EDIT(1).TXT` et `M19_P1E_BANK_EDITbis.TXT`, de 2 412 octets chacun, identiques par comparaison octet pour octet (SHA256 `3059b4fada16af884616756877ce0512831b752a8a299ad27db922d46b2644f3`). Dans chacun : `RESULT 1`, `ERR 0`, `FRAMES_OK 405`, `EDIT_FRAMES_OK 3`, `EDIT_PIXELS_OK 9`, `EDIT_REJECT_OK 2`, `CLOSE_RETURNED 1`, `BANKS_ERASED 4`, `VERDICT PATH_OK`. Le champ `LIB_SHA256` des logs est une étiquette produite par l’ASC, pas un contrôle autonome du fichier installé dans WinUAE. **Gate C vrai Compiler NON TESTÉE et non demandée ; Gate D physique NON TESTÉE.** [Rapport](M19_P1E_PROMOTION_2026-11-21.md).

**P2** : commencer par les collisions Bob–Bob, modèle rectangulaire de référence puis test exact des masques, avant tout changement d’API ou de binaire. Retournements H/V non destructifs ensuite. Pas de nouvelle Lib ni remplacement de l’ASC dans cette phase de cadrage. [Contrat P2](M19_BOBS_MULTI_IMAGE_ABK_API_DESIGN.md#p2--fonctions-avancées--compatibilité-progressive).


## 21 novembre 2026 — M19 P1e Del Bob / Ins Bob pour WinUAE

La bascule autorisée installe **P1e** dans `dist/AMOSPro_AGA.Lib` sur `main`. Taille 124 444 octets, SHA256 `7922f558af378c07ff0ac339e3baeca11861c3e7feb3114d8f0c6c380158cd42`, 96 commandes, 196 entrées AP20, cinq groupes MC68020, PC16 maximal 14 130. [Builder](../tools/build_m19_p1e_bank_edit_in_memory.py) · [Gate A native PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44892222083) · [Campagne WinUAE](../tests/current/README.md). Cet état était celui de la bascule initiale ; voir la promotion P1e et la Gate B PASS documentées en tête de page.

## 21 novembre 2026 — M19 P1d Limit Bob, Lib de travail pour WinUAE

Signature approuvée par l’auteur. [Contrat](M19_BOBS_MULTI_IMAGE_ABK_API_DESIGN.md#p1d--limit-bob) · [Builder](../tools/build_m19_p1d_limit_bob_in_memory.py) · [Banc MC68020](../tools/test_m19_p1d_limit_bob_gate_a.py).

**P1d active** — 121 432 octets, SHA256 `47fc7c5d056211a62a50b5405b8952db0bb715ace72a8dc257c4a90def2eb785`, 94 commandes, 192 entrées AP20, cinq groupes et PC16 maximal 32 530. Gate A locale PASS sur 76 scénarios natifs et deux placements. Le banc vérifie les pixels et les masques, les quatre modes de tri, les refus avant DMA, l’ouverture et la restauration du décor des deux pages via Update/Clear. Services Amiga simulés.

P1d est livrée sur `main` avec le [banc WinUAE](../tests/current/README.md). P0 reste `LAST_GOOD`. **Gate B Runtime PASS sur les mesures des deux passages**, 24/24 pixels de clipping sur chaque passage. [Résultats et portée](M19_P1D_LIMIT_BOB_RUNTIME_2026-11-21.md). Gates C et D à tester.

**P1e** — [Contrat Del Bob / Ins Bob](M19_BOBS_MULTI_IMAGE_ABK_API_DESIGN.md#p1e--del-bob-et-ins-bob) approuvé. Les opérations AGBO et le repackeur privé MC68020 sont testés sur 132 scénarios natifs. Les deux commandes passent le [banc intégré MC68020](../tools/test_m19_p1e_bank_edit_gate_a.py) avec services Amiga simulés sur deux placements. Candidate reconstruite en mémoire, 124 444 octets, SHA256 `7922f558af378c07ff0ac339e3baeca11861c3e7feb3114d8f0c6c380158cd42`. P1d était la Lib active avant la bascule P1e.

## 21 novembre 2026 — M19 P1c Bob Priority installée dans la Lib de travail

L'auteur a approuvé `_OK=Aga Bob Priority(Mode)` à quatre modes. Implémentation MC68020 dans le [builder P1c](../tools/build_m19_p1c_bob_priority_in_memory.py) à partir de P1b reconstruite octet pour octet. [Contrat](M19_BOBS_MULTI_IMAGE_ABK_API_DESIGN.md#p1c--priorité-daffichage-des-bobs). Le mode 0 conserve le parcours historique. Les autres modes utilisent les coordonnées Y logiques et les ID des Bobs actifs. Le réglage revient à 0 à l'ouverture réussie d'un écran.

**Candidate P1c** — 119 916 octets, SHA256 `658717f41e73ea0410ddcea682929d357df1a80fefd40d8ae0dece037a37613c`, 93 commandes et 190 entrées AP20, groupes [142,153,156,179,183], PC16 maximal 32 144. [Banc Gate A](../tools/test_m19_p1c_bob_priority_gate_a.py). **Gate A locale PASS** sur 36 scénarios natifs répartis sur deux placements, avec l’ABI et le dispatch AP20 modélisés, les quatre modes, les hotspots, les refus avant DMA et les deux pages via Update/Clear. Régression P1b intégrée : 98 contrôles PASS.

**Bascule autorisée par l’auteur le 21/11/2026.** P1c est la Lib de travail sur `main`. P0 reste `LAST_GOOD`. [Banc WinUAE](../tests/current/README.md) — huit sondes de priorité sur les deux pages, quatre phases hotspot et 405 frames de régression. **Gates B Runtime et C Compiler PASS sur les mesures du banc**, deux journaux Runtime et un compilé. [Résultats et portée](M19_P1C_PRIORITY_GATES_BC_2026-11-21.md). Gate D à tester.

## 21 novembre 2026 — M19 P1b Hot Spot — Gate B Runtime WinUAE PASS

**Autorisation utilisateur :** « go jusqua la lib » = aller jusqu'à la **bascule du seul binaire actif** P1b et du banc WinUAE, pas une promotion de `LAST_GOOD`. Réalisation exclusivement sur `main`. [Commit de bascule `2af4844`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/2af4844d803430a550a825a309a2862b51f5e9d6).

**Identité exacte :** `dist/AMOSPro_AGA.Lib` **P1b 119 176 octets**, SHA256 `2bf9a3bb46725c8cd3a65042fec06b35e71b5e4a0876201b1e7e874388fe48d4`, blob Git `8bc11d556971ea7a90bd57b00f231ca26cac0958`. 92 commandes / 188 AP20 entrées, unités MC68020 `[142,153,156,177,181]`, PC16 max31444, 352 octets natifs ajoutés. [Builder P1b déterministe](../tools/build_m19_p1b_hotspot_in_memory.py) reconstruit intégralement P1a puis modifie uniquement le BRA source-identifié dans BOBS et ajoute son pont hotspot après `explicit_image_resolve_entry`, vers le Safe Blitter d'origine. Getters P1a conservent X/Y logiques, aucun nouveau token. **`LAST_GOOD` P0 117 896 octets SHA256 `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d`, blob `6e23a1dc783145adb41f1a9b02fc6fc8f3b80ff2`, inchangée.**

**Gate A P1b : PASS intégrée** [CI 44836896149](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44836896149), **98 contrôles** du vrai code MC68020 avec Amiga/Blitter simulés et deux implantations ; 258 contrôles natifs supplémentaires du helper. Résolution AGBO/génération, cache Chip, masque, pixels, clipping, 64 Bobs, objet invisible no-op, background front inchangé. [Rapport](M19_P1B_HOTSPOT_CANDIDATE_2026-11-21.md).

**Unique ASC actif modifié** : `tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc`, **17 566 octets ASCII LF**, neuf étapes et 405 frames P0 + trois Bank Free + 14×3 getters conservés, **quatre phases hotspot** supplémentaires, journal `RAM:M19_P1B_HOTSPOT.TXT` ; ressource `tests/current/M19_P1B_HOTSPOT_BANK26.abk`, **200 octets, hotspot (+4,+3)**, SHA256 `8dda90831afb616854c03094a34b728c6cb95bc4952c77af152d8cfe4a16f325`. Bank26 doit être libre et l'ABK copiée dans le répertoire courant AMOS AVANT d'exécuter ASC via `Project → Merge ASCII`. [Procédure et valeurs attendues](../tests/current/README.md). 405 frames + 4 phases, `HOTSPOT_FRAMES_OK 4`, `HOTSPOT_GETTERS_OK 12`, `BANKS_ERASED 3`, `VERDICT PATH_OK` attendu.

**Gate B P1b Runtime WinUAE : PASS fonctionnel.** Deux lancements dans la même session AMOS et quatre observations visuelles confirmés par l'auteur. Les deux journaux donnent `PRG_STATE 1`, 405/405 frames, 42/42 getters P1a, 4/4 phases hotspot, 12/12 getters hotspot, trois banques effacées et `PATH_OK`. [Rapport Gate B](M19_P1B_HOTSPOT_CANDIDATE_2026-11-21.md#résultats-runtime-winue). **Gates C véritable Compiler et D Amiga physique à tester.**

**CI globale :** des régressions historiques verrouillées sur une ancienne SHA active étaient rouges après bascule ; les adaptateurs R82/R84 et README bilingues ont été mis à jour pour reconnaître l'empreinte P1b sans modifier les octets historiques. Ne déclarer que les CI effectivement PASS ; P1c (priorités) et P1d (`Limit Bob`) restent à décider.


## 21 novembre 2026 — M19 P1b Hot Spot, premier jalon natif MC68020 PASS (source-only)

**Référence actuelle :** P1a `dist/AMOSPro_AGA.Lib` **118 816 octets** SHA256 `165a24edcd4c00074d6ddce4a98317f720ed3236d61ba006333574743b55063a` ; P0 `dist/AMOSPro_AGA_LAST_GOOD.Lib` **117 896 octets** SHA256 `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d` ; **un seul ASC** sous `tests/current` (`M19_B8_BOB_CLEAR_UPDATE_BC_01.asc`, 14 871 octets). **Aucune modification** de ces trois fichiers lors du travail P1b. Gate A P1a PASS, Gate B P1a PASS fonctionnel sur deux journaux, Gates C/D P1a non testées.

**Livraison P1b (source-only) :** [helper natif](../tools/m19_p1b_hotspot_origin_emit.py) qui lit les hotspots AGBO v1 signed16 offsets +28/+30, calcul `X_draw=X_Bob-hot_x`, `Y_draw=Y_Bob-hot_y`, et garde clipping/signed16 avant tout DMA ; [modèle de frame](../tools/m19_p1b_hotspot_draw_model.py) préservant bob X/Y, masque et double buffer ; [test](../tools/test_m19_p1b_hotspot_source_gate_a.py), [workflow dédié](../.github/workflows/m19-p1b-hotspot-source-gate-a.yml). **CI 44835297656 PASS**, cinq tests dont **258 cas natifs MC68020** sur deux implantations, tests de masques, stages, source/stack/ABI ; [politique CPU 44835297650 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44835297650). Rapport : [M19 P1b — Gate A partielle](M19_P1B_HOTSPOT_SOURCE_GATE_A_2026-11-21.md).

**Limite explicite :** la primitive demande une entrée AGBO et des dimensions logiques **déjà validées** ; elle **n'est PAS encore branchée** dans le code installé. Le rendu natif actuel P1a ignore les hotspots non nuls. `D3=0` sur objet entièrement hors écran signifie **no-op réussi**, à traiter comme tel par le futur branchement. **Gate A complète du rendu P1b non acquise ; Gates B/C/D P1b non testées.**

**Prochaine action :** relier le pointeur AGBO vérifié après `explicit_image_resolve_entry` au helper avant `private_bob_blit_entry`, sans altérer les X/Y logiques des 64 Bobs ni les bytes P0/P1a installés ; valider rendu réel MC68020/Blitter simulé et sécurité de `Clear → Update → Swap`, préparer builder P1b en mémoire puis seulement envisager la bascule après autorisation. **La CI globale historique `Artifact integrity` échoue encore sur un ancien allowlist P1a**, indépendamment de la Gate A source-only P1b, ne pas annoncer intégrité globale PASS.


## 21 novembre 2026 — P1a Gate B Runtime PASS ; lancement M19 P1b Hot Spot

**P1a : Gate A MC68020 PASS (110 contrôles), Gate B Runtime WinUAE PASS fonctionnel** sur deux journaux distincts et une capture à l'étape 4/9. [Preuves détaillées et limites](M19_P1A_RUNTIME_B_2026-11-21.md) : chaque log **1 168 octets / 54 lignes**, `RESULT 1`, `ERR 0`, `FRAMES_OK 405`, `STAGES_OK 9`, `QUERY_CASES 14`, `QUERY_VALUES_OK 42`, `QUERY_VALUES_BAD 0`, trois appels Bank Free, `CLOSE_RETURNED 1`, `VERDICT PATH_OK`. Différence unique : `RETRY_VBL` 363 et 362. Le SHA étiqueté dans l'ASC ne prouve pas les octets chargés dans WinUAE.

**Cible active et protection inchangées :** `dist/AMOSPro_AGA.Lib` **P1a 118 816 octets**, SHA256 `165a24edcd4c00074d6ddce4a98317f720ed3236d61ba006333574743b55063a` ; `dist/AMOSPro_AGA_LAST_GOOD.Lib` **P0 117 896 octets**, SHA256 `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d` ; seul ASC sous `tests/current` : `M19_B8_BOB_CLEAR_UPDATE_BC_01.asc`, 14 871 octets. **Gate C vrai Compiler P1a NON TESTÉE, D Amiga physique NON TESTÉE.** Aucune promotion P1a autorisée.

**Décision auteur :** « oui allons y » après proposition d'enregistrer la Gate B P1a puis d'engager **M19 P1b application des hotspots au rendu Bob**. Procéder d'abord **en source-only** après inspection du véritable trajet `AGBO → staging Chip → renderer Safe Blit` et de l'ABI, avec tests MC68020/masques/clipping. Ne pas éditer la Lib active, `LAST_GOOD`, les ASC actuels/passés ni les archives pour cette première phase. Les priorités, `Limit Bob`, Sprites et M20 restent en attente.


## 20 novembre 2026 — Bascule autorisée M19 P1a dans la seule Lib active ; WinUAE Gate B à faire

**Autorisation :** « va y » en réponse à la proposition explicite de bascule P1a pour Gate B WinUAE (ou poursuite de P1b) ; intervention **limitée** à l'unique `dist/AMOSPro_AGA.Lib` et à l'unique ASC de campagne, tests statiques et documents sur **`main`**. La Lib active P1a est reconstruite depuis les sources Gate A puis installée **118 816 octets**, SHA256 `165a24edcd4c00074d6ddce4a98317f720ed3236d61ba006333574743b55063a`, blob Git `21a8620ad56a94627eb211b2faa7c5bed3f5d334`. **`LAST_GOOD` P0 protégée, 117 896 octets, SHA256 `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d` ; aucun changement**. [Commit bascule `d5fa6b1`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/d5fa6b1b4664817afe2419e5f7138a10e43f9405).

**Nouveau test sur le même chemin actif** [`tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc`](../tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc), **14 871 octets**, programme ASCII unique. Il conserve la boucle P0 de 405 frames, 403 Clear, 405 Update, 50 Off, trois Bank Free et réactivation, en ajoutant **14 vérifications de chaque fonction X/Y/I = 42 valeurs**, erreurs **25**, journal `RAM:M19_P1A_BOB_GETTERS.TXT`. Pas de déplacement ou nouvelle archive ; ancien ASC P0 intact dans Git au commit parent.

**Gate A P1a : 110 contrôles MC68020 PASS** ([CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44829640179)). **Gates B Runtime / C Compiler / D physique P1a NON TESTÉES** ; les anciens PASS de P0 et B7 ne sont pas transférables. [Protocole WinUAE détaillé](../tests/current/README.md) : AGA PAL, MC68030 JIT ON, `git pull origin main`, copier uniquement `dist/AMOSPro_AGA.Lib` dans APSystem, redémarrer AMOS, `Project → Merge ASCII` dans un programme vide, **deux Runtime successifs sans redémarrage ni `Erase All`**, sauvegarder les deux journaux et observer aucune traînée/freeze, retour AMOS après Close. Attendus `QUERY_CASES 14`, `QUERY_VALUES_OK 42`, `QUERY_VALUES_BAD 0`, `RESULT 1`, `ERR 0`, `VERDICT PATH_OK`.

**CI :** les workflows historiques de l'ancienne P0 vérifient parfois une SHA active fixe et doivent être adaptés **sans modifier leurs sources ni résultats historiques**. Les nouveaux contrôles doivent conserver l'identité de P0 `LAST_GOOD`. Ne pas déclarer toutes les CI PASS sans preuves. **M19 P1b Hot Spot non engagé en natif**, M20/Sprites en attente.



## 20 novembre 2026 — M19 P1a getters X/Y/I Gate A MC68020 PASS, candidate source-only

**Ordre validé :** `Aga X Bob(N)`, `Aga Y Bob(N)`, `Aga I Bob(N)` sont des **fonctions numériques à un argument N**, avec `D3=-32769` en cas de refus (ID absent/off, propriétaire étranger, etc.), hors domaines de X/Y signés et d'image. L'auteur a confirmé « ok go » après la proposition explicite. **Le code natif et les 3 tokens AP20 sont développés, mais aucun binaire n'est installé.**

**Preuve :** [rapport P1a complet](M19_P1A_BOB_GETTERS_GATE_A_2026-11-20.md), [Gate A MC68020 110 vérifications PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44829476430), [politique CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44829476435). **Candidate générée uniquement en mémoire**, **118 816 octets**, SHA256 `165a24edcd4c00074d6ddce4a98317f720ed3236d61ba006333574743b55063a`, **92 commandes/188 entrées AP20**, groupes `[142,153,156,177,181]`, PC16 max `31092` ; source native ajoutée au cinquième groupe B8 (838 octets). Les signatures 1-argument `00` et `GetP` sont vérifiées. Les stubs sont 185, 186, 187 (B8 group181 offsets 13894,13942,13990). Builder [`build_m19_p1a_getters_in_memory.py`](../tools/build_m19_p1a_getters_in_memory.py), emitter [`m19_p1a_bob_getters_emit.py`](../tools/m19_p1a_bob_getters_emit.py), [test](../tools/test_m19_p1a_getters_gate_a.py).

**Incident résolu dans P1a :** le point d'entrée de lecture en BOBS est `relay_read_entry` ; les nouveaux stubs de fin de table dépassaient PC16 vers le groupe BOBS (`-44510`) et le builder les a refusés. La solution sûre les route vers le **cinquième groupe B8**, déjà atteignable, avec un pont vérifiant callback A5+1CC/+1D0, marqueur source B8RG, TypeOfMem et signature native. **Les octets BOBS d'origine restent inchangés.** Deux placements CPU020 simulés pour l'interpréteur et le Compiler, **pas un vrai Compiler**.

**Protections vérifiées :** `dist/AMOSPro_AGA.Lib` et `dist/AMOSPro_AGA_LAST_GOOD.Lib` P0 restent 117 896 octets, SHA256 `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d`, **même blob Git**. Un seul ASC actif `tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc` (12 837 octets), ni tests passés ni archives modifiés. **P1a Gates B Runtime, C vrai Compiler et D réel NON TESTÉES.** L'audit global historique `Artifact integrity` reste indépendant et ne doit pas être déclaré PASS sans résultat complet.

**Suite :** demander une décision **distincte de bascule** P1a de la seule Lib active et du test ASC pour une Gate B WinUAE ; **ne pas remplacer LAST_GOOD P0**. Ou avancer sur P1b Hot Spot en source-only avant bascule. P1c/P1d, Sprites et M20 en attente.



## 20 novembre 2026 — M19 P1 engagée, première Gate A source-only PASS

**Instruction de l'auteur :** poursuivre M19 avec **P1** après la promotion de P0. Première tranche réalisée **sur `main` uniquement** : [commit code `8fe77df`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/8fe77df60ecb807974b98e676a642a5c601dae07), [CI P1 source-only PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44827972362), [rapport et suites](M19_P1_BOB_READ_HOTSPOT_SOURCE_2026-11-20.md), [chantier mis à jour](../Chantier%20BOB.md). 

**P1a Lecture X/Y/Image :** test de `object_read` sur le **vrai code natif privé P0e MC68020** dans Unicorn à deux adresses de relocation : 64 slots de 24 octets (banque, image, X/Y signés, activité), refus sans écriture en cas d'ID absent/off/propriétaire étranger, réactivation. **Aucune nouvelle fonction publique n'existe** ; noms possibles `Aga X Bob(N)`, `Aga Y Bob(N)`, `Aga I Bob(N)` sous réserve de validation de syntaxe et d'une politique de refus non ambiguë (X/Y peuvent valoir -1 et 0).

**P1b Hot Spot :** le format **AGBO v1 existant** porte déjà `hotspot_x/y` signés dans les 40 octets par image. Ajout de `set_hotspot(payload,image_id,x,y)` dans [modèle hôte](../tools/m19_p0a_multi_bob_abk.py), sans modifier le format : copie transactionnelle, conservation des pixels/masques/autres images, incrémentation de génération seulement si valeur changée, Save/Load ABK vérifié. **Le dessin natif n'utilise pas encore ces champs** ; aucune commande `Hot Spot` AGA installée.

**Protections :** la Lib active P0 et `LAST_GOOD` restent byte-identiques, **117 896 octets**, SHA256 `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d` ; `tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc`, tests passés et archives inchangés. **P1 Gate B/C/D NON TESTÉES**. La CI `Artifact integrity` du HEAD P0 antérieur restait rouge sur une assertion SHA R84 du test historique R71, indépendamment des tests P1 PASS ; ne pas l'attribuer au P1.

**Prochaine étape :** décider des signatures et des erreurs de lecture X/Y/I, puis builder **AP20 uniquement en mémoire** avec shims MC68020 et test ABI/relocation, sans installer une autre `.Lib` ni toucher à `LAST_GOOD`. Enchaîner ensuite hotspot natif + application au rendu, puis priorités, `Limit Bob` et `Del/Ins Bob` ; Sprites et M20 toujours en attente.



## 20 novembre 2026 — M19 P0 terminée, LAST_GOOD promue avant P1

**Décision de l'auteur :** P0 est terminée et sa bibliothèque de travail est promue LAST_GOOD avant d'engager **M19 P1**. Sur `main`, [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib) et [`dist/AMOSPro_AGA_LAST_GOOD.Lib`](../dist/AMOSPro_AGA_LAST_GOOD.Lib) sont désormais **byte-identiques**, **117 896 octets**, SHA256 `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d`, 89 commandes/185 entrées AP20, MC68020 minimum. [Commit de promotion `71ff386`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/71ff3862929b729bb44db20294aec9b048775cbf). **R84**, ancienne LAST_GOOD, reste source-reproductible en **67 904 octets** SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d` et consultable dans le Git précédent. Aucun artefact secondaire et aucune archive modifiée.

**Validation à la promotion :** Gate A **PASS** (225 contrôles MC68020), Gate B **PASS fonctionnel selon les deux journaux Runtime reçus** (405/405 frames, 9/9 étapes, 3 Bank Free, zéro échec, fermeture AMOS) ; **Gate C AMOS Compiler P0 NON TESTÉE et reportée** ; Gate D physique NON TESTÉE. Les deux journaux sont identiques et ne prouvent pas un second lancement distinct, ni une inspection visuelle ; leur champ SHA est une étiquette ASC. [Rapport Runtime](M19_P0_BANK_FREE_RUNTIME_B_2026-11-20.md).

**Sécurité :** les builders historiques R82/R83/R84 restent figés par SHA, et la politique n'admet que cette transition R84→P0 du fichier protégé. Le seul ASC `tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc` est inchangé ; ni test passé ni archive touché. **M19 P1 est la prochaine étape à concevoir, pas encore implémentée** : fonctions Bob X/Y/Image, hotspot, priorité et clipping. M20 attend.


## 20 novembre 2026 — Gate B M19 P0 Bank Free PASS fonctionnel (journaux fournis)

**État de référence :** M19 P0 Bank Select/Free demeure l'unique Lib de test sur `main` : [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib), **117 896 octets**, SHA256 attendu `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d`, builder [M19 P0 exact](../tools/build_m19_b8_s1_bank_free_in_memory.py). **Gate A : PASS 225 tests MC68020** ([CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44801203756)).

**Gate B Runtime WinUAE : PASS fonctionnel d'après les deux journaux transmis le 20/11/2026** (`M19_P0_BANK_FREE1.TXT`, `M19_P0_BANK_FREE2.TXT`). Chaque fichier a 1 043 octets, 48 lignes, SHA256 `5dd8d1c7e15fb13bb0ba1ad7aa083c8928fb5b5af1f459df0d03631308e411e8`. Ils sont **octet par octet identiques** : `RUN_MODE RUNTIME`, `PRG_STATE 1`, `RESULT 1`, `ERR 0`, `FRAMES_OK 405`, `STAGES_OK 9`, `CLEAR_OK 403`, `UPDATE_OK 405`, `BANK_FREE_CALLS 3`, `BANK_FREE_REARM 1`, échecs 0, `CLOSE_RETURNED 1`, `BANKS_ERASED 2`, `VERDICT PATH_OK`. **Limites** : pas d'identifiant indépendant des lancements, pas de preuve visuelle dans le journal, `LIB_SHA256` est une étiquette ASC et non un hash de la Lib chargée. [Compte rendu précis Gate B](M19_P0_BANK_FREE_RUNTIME_B_2026-11-20.md) et [protocole](../tests/current/README.md).

**Gate C AMOS Compiler P0 : reportée, NON TESTÉE. Gate D Amiga physique : NON TESTÉE.** R84 `LAST_GOOD` reste protégée. **Régressions CI historiques : PASS** sur la version du code `05c283a6` : [Artifact integrity 44823490337](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44823490337) et [AGA native CPU / chemins 44823490306](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44823490306). Ces contrôles hôtes ne remplacent ni la Gate B Runtime ni la Gate C Compiler. **M19 reste en cours** (prochaines fonctions Bob) ; M20 reste en attente.


## 20 novembre 2026 — P0 Bank Free installée sur main, Gate A PASS

**Lib active :** [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib), **117 896 octets**, SHA256 `f4db949114517f8d3b4d39b70c60b4f63d8d51a6433fecdadbbbfce96bf6689d`, **89 commandes / 185 entrées AP20**, cinq unités natives MC68020, PC16 maximum 31 092. Source [builder exact](../tools/build_m19_b8_s1_bank_free_in_memory.py). **Gate A : PASS 225 contrôles** (104 sélection Chip + 121 Bank Free), deux relocations et AmigaOS/Blitter simulés ; [CI 44801203756](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44801203756). Le binaire est en `dist/` sur `main` depuis [`9fb051c`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/9fb051c304c79d30259dd9ba86f0fe7566566925).

**Nouveau contrat :** `Aga Bob Bank N` prépare immédiatement en Chip une banque AGBO peuplée ; `Aga Bob Bank Free N` est une instruction publique sans retour qui désactive les Bobs de N, refuse pendant READY/DIRTY, attend `WaitBlit`, libère le cache Chip et garde la banque AMOS pour `Save`/`Load`. [Rapport P0](M19_P0_BANK_FREE_GATES_2026-11-20.md).

**ASC de campagne unique :** [`tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc`](../tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc), **12 837 octets**, reprend les 405 frames de B8 S1, ajoute trois phases Free/réactivation et journalise dans `RAM:M19_P0_BANK_FREE.TXT`. [Protocole WinUAE](../tests/current/README.md). **Gate B Runtime et C Compiler NON TESTÉES sur P0** : les deux passes 405/405 de S1 sont historiques, sans transfert de qualification. R84 `LAST_GOOD` reste intacte : 67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`. M19 continue, M20 attend.


## 20 novembre 2026 — M19 P0 repris : préparation Chip à la sélection de banque

L'auteur a confirmé que **M19 est toujours en cours**, et a demandé de commencer par la préparation Chip de `Aga Bob Bank N` avant `Aga Bob Bank Free N`. Développement sur **`main` seulement** : [source MC68020 append-only](../tools/m19_b8_s1_bank_prestage_emit.py), [builder AP20 en mémoire](../tools/build_m19_b8_s1_bank_prestage_in_memory.py), [banc native](../tools/test_m19_b8_s1_bank_prestage_gate_a.py), [rapport](M19_P0_BANK_PRESTAGE_2026-11-20.md). **Gate A MC68020 PASS : 104 contrôles sur deux relocations ([CI 44796391673](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44796391673))**, candidate AP20 **116 548 octets**, SHA256 `577fe698f040a13ea0a12c88fc80f31fd316eed011a305955eb5be635c8613bf`, source-only ; aucun nouveau token ou binaire installé, aucune intervention sur l'unique ASC actif ni `LAST_GOOD`.

Base inchangée : B8 S1 **116 104 octets**, SHA256 `3d00b745591533a66d76c8c6e28fc8eca86da795e2e5e0cee06a6e22f548292a`, Gate A précédente PASS / Gate B Runtime PASS sur deux journaux / Gate C reportée. La candidate de préparation vérifie l'AGBO original, prépare en Chip les banques **non vides**, réutilise le cache si identité/génération inchangées et exige un End sécurisé ; aucune copie Chip au choix d'une banque vide. `Bank Free` et M20 attendent les résultats et les décisions étape par étape.

**Attention historique :** la section « démarrage M20 P0 » suivante décrit un prototype déjà enregistré ; elle n'autorise pas la poursuite de M20 tant que les Bobs M19 ne sont pas terminés.


## 20 novembre 2026 — Runtime S1 confirmé, démarrage M20 P0

**M19 B8 S1 : Gate A native PASS et Gate B Runtime WinUAE PASS sur deux journaux transmis.** Ils portent l'étiquette SHA256 S1 (ce champ est écrit par l'ASC et ne lit pas la Lib installée), RUN_MODE RUNTIME, PRG_STATE 1, RESULT 1, ERR 0, FRAMES_OK 405/405, STAGES_OK 9/9, CLEAR_OK 403, UPDATE_OK 405, 50 commandes Bob Off, aucun échec Fill/Copy/Clear/Update/Swap, CLOSE_RETURNED 1, BANKS_ERASED 2 et VERDICT PATH_OK. L'ASC du dépôt ne contient pas de VBL de diagnostic ajouté dans la boucle. **Gate C AMOS Compiler S1 : reportée par décision de l'auteur ; aucune validation revendiquée.** Gate D matériel non testée. R84 LAST_GOOD protégée.

**M20 P0 livré sur main en source host-only** : [modèle pixel](../tools/m20_tilemap_model.py), [banc](../tools/test_m20_tilemap_model.py), [protocole et réserves](M20_TILEMAP_P0_HOST_MODEL.md), [CI 44789691639 : 13 tests PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44789691639). Modélise tilemap 16×16, caméra indépendante pour chaque page physique, repaints des strips et des tuiles modifiées, Bobs opaques et DIRTY/READY avec Swap explicite. **N'est PAS une implémentation MC68020/AMOS ni une validation Gate A/B/C M20.** Aucune nouvelle API, Lib ou ASC ; S1 116 104 octets SHA256 3d00b745591533a66d76c8c6e28fc8eca86da795e2e5e0cee06a6e22f548292a et R84 LAST_GOOD inchangées.

**Prochain chantier sans test Compiler demandé :** étude du rendu planaire des tuiles 16×16, du clipping bitplane, des masques, de l'accès Fast/Chip et de la synchronisation avec B8 S1. Le contrat des nouvelles commandes nécessitera une décision explicite avant exposition publique.


## 20 novembre 2026 — S1 ACTIF, SafePort borné, Gate A PASS ; Gates B/C WinUAE à réaliser

**Bascule native S1 autorisée (« ok go ») et vérifiée sur `main`:** [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib) **116 104 octets**, SHA256 `3d00b745591533a66d76c8c6e28fc8eca86da795e2e5e0cee06a6e22f548292a`, MC68020+, **88 commandes / 184 entrées AP20**, cinq unités natives `[142,153,156,177,181]`, PC16 maximal `29962`. [Émetteur append-only](../tools/m19_b8_safe_retry_emit.py) + [builder exact](../tools/build_m19_b8_safe_retry_in_memory.py) + [119 tests natifs](../tools/test_m19_b8_safe_retry_gate_a.py). L'ancien natif B8 `00969199df0be556c53a2dcce03609127810216c28a3180c1aa97795621299ae` reste byte-exact en préfixe et reconstruisible, les tokens publics inchangés. Seul le stub public `Aga Bob Clear` (index 182) appelle désormais `WaitTOF` **au maximum 3 VBL** si SafePort reste pending, puis retente le Clear natif exact ; autres refus toujours bloquants, pas de Swap implicite, jamais de succès simulé.

**Gate A native S1 PASS** [CI 44780312459](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44780312459) — 119 cas CPU020 sur deux relocations, latence 1/2/3 VBL, Safe jamais reçu, manque de snapshot, propriétaire inconnu, absence de graphics.library, callback non autorisé, et tests B7/B8 précédents. Les services OS/Gfx et notifications sont **simulés**. **Gates B Runtime WinUAE, C vrai AMOS Compiler, D matériel : NON TESTÉES sur S1.**

**Preuve d'origine du défaut sous WinUAE sur l'ancienne B8 :** Runtime et Compiler sans VBL de diagnostic `ERR 18`, 316/405 frames, 314 Clear ; puis Runtime 317/405 avec VBL ponctuel stage8 frame2, 360/405 avec VBL stage8, enfin **Runtime `PATH_OK` 405/405, 403 Clear, 405 Update, 50 Off, 0 échec** avec VBL aux stages8/9. Cela démontre une dépendance au timing, pas une preuve définitive de l'origine interne du refus.

**Seul ASC actif :** [`M19_B8_BOB_CLEAR_UPDATE_BC_01.asc`](../tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc) **11 092 octets**, **aucun VBL ajouté à la boucle `For _STEP=1 To 45`**. Faire `git pull origin main` sur Windows, copier S1 dans le slot AGA `APSystem`, redémarrer AMOS, `Project → Merge ASCII` depuis **ce nouveau fichier** et non l'ancien ASC local modifié ; lancer deux fois Runtime puis compiler un nouvel exécutable, conserver les 3 logs `RAM:M19_B8_CLEAR_UPDATE.TXT`. Attendu `ERR 0 / PATH_OK / 405 FRAMES / 9 STAGES / 403 CLEAR / 405 UPDATE` ; ceci n'est **pas encore obtenu sur S1**. Le R84 `LAST_GOOD` 67 904 octets SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d` reste protégé.

**L'entrée B8 du 20 novembre qui suit est historique**, décrivant l'ancienne Lib avant S1.


## 20 novembre 2026 — M19 B8 LIVRÉE sur `main` pour Gates B/C

**Bascule explicitement autorisée par « allons y » :** la bibliothèque active de travail [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib) est maintenant **M19 B8 — 115 744 octets**, SHA256 `00969199df0be556c53a2dcce03609127810216c28a3180c1aa97795621299ae`, **88 commandes et 184 entrées AP20**, cinq unités natives MC68020 (groupes `[142,153,156,177,181]`), portée PC16 maximale **29 962**. La [candidate B8](../tools/build_m19_b8_first_update_in_memory.py) est source-reconstructible octet pour octet. La bascule initiale est enregistrée par le [commit 157a2cb](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/157a2cba27f731a9271f9e41b810dd5eb26cdae1). Les garde-fous et références historiques ont été adaptés pour accepter ce nouveau SHA sans changer les anciennes sources.

**Seul test actif :** [`M19_B8_BOB_CLEAR_UPDATE_BC_01.asc`](../tests/current/M19_B8_BOB_CLEAR_UPDATE_BC_01.asc), 11 092 octets, [protocole WinUAE/Compiler](../tests/current/README.md). Il teste 9 étapes × 45 frames, 403 `Clear` après initialisation de deux pages, 405 `Update`, 405 Swap et 50 désactivations, avec modification dynamique du décor après `Clear`. La création d'un Bob initial arme le callback B7 sans dessiner. **Les deux premiers appels `Update` ne sont pas précédés de `Clear`**, car aucun snapshot n'existe encore.

**Preuves exactes :** [CI 44635843744](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44635843744) **Gate A native MC68020 PASS** (59 vérifications premier Update, 36 intégrations B7/B8, 60 régressions B7, OS/Blitter simulés). **Gates B Runtime WinUAE et C véritable AMOS Compiler : NON TESTÉES sur B8** ; rien n'est installé ni exécuté sur l'émulateur Windows par la CI. La B7-m2 précédente, elle, a ses propres Gates B/C PASS ; elles ne sont pas transférables. R84 `dist/AMOSPro_AGA_LAST_GOOD.Lib` **67 904 octets**, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`, intacte.

**Prochain contrôle réel :** `git pull origin main` sur Windows, copier la Lib active dans l'emplacement AGA d'`APSystem`, redémarrer AMOS, importer l'ASC par `Project → Merge ASCII`, deux exécutions Runtime consécutives + compilation d'un nouvel exécutable et récupération de trois journaux `RAM:M19_B8_CLEAR_UPDATE.TXT`. Attendus : `ERR 0`, `PATH_OK`, `FRAMES_OK 405`, `STAGES_OK 9`, `CLEAR_OK 403`, `UPDATE_OK 405`. Ne pas annoncer B/C sans ces logs et les captures/freeze diagnostics.



## 19 novembre 2026 — M19 B8 : premier Update sans Draw préalable, Gate A native intégrée PASS

**SOURCE-ONLY sur `main`, AUCUNE installation :** [émetteur du bootstrap B7 + entrée B8 premier Update](../tools/m19_b8_first_update_emit.py), [builder complet AP20](../tools/build_m19_b8_first_update_in_memory.py) et [banc MC68020 du premier Update](../tools/test_m19_b8_first_update_gate_a.py). [**CI 44635843744 PASS : 59 contrôles MC68020**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44635843744), deux implantations indépendantes avec services OS/graphismes simulés. Le banc valide le vrai chemin setter Bob B7 → armer End sans dessin → Bind B8/AllocMem des deux sauvegardes → Arm callback → préflight B7 → capture du back → vrai Draw B7 → Finish READY → Clear/restauration → Close et deux FreeMem, ainsi que le refus/rollback si aucun End B7 n'est amorcé. Les 36 contrôles B7/B8 intégrés antérieurs et 60 régressions du trampoline passent également. Le banc a détecté puis fait corriger un défaut de retour D2 du wrapper Bob (commit `cb0885e`).

**Candidate HUNK/AP20 réellement reconstruite en mémoire : 115 744 octets**, SHA256 `00969199df0be556c53a2dcce03609127810216c28a3180c1aa97795621299ae`, **88 commandes / 184 entrées**, groupes `[142,153,156,177,181]`, PC16 max **29 962**. Deux fonctions numériques nouvelles **uniquement dans la candidate** : `Aga Bob Clear` (index 182), `Aga Bob Update` (index 183). L'ancien setter public Bob (stub 174) est redirigé vers une routine qui arme B7 End **sans dessiner**, après un SET réussi. Il faut donc qu'un `Aga Bob` SET ait été exécuté avant le premier Update ; sans SET préalable, la commande retourne actuellement **0** (refus propre, aucun dessin). Ce cas limite doit être pris en compte dans la campagne WinUAE et dans le contrat public final. Pas de Swap implicite. Une nouvelle session Open/Close via un autre chemin contournant le hook reste un risque ABA non qualifié.

**Gates B/C/D B8 NON TESTÉES.** `dist/AMOSPro_AGA.Lib` B7-m2 (102 400 octets, SHA256 `242e5ed7e8f732bf4e613a462b8dd266269f8d6977911bac867f5db26f8c39c6`), seul ASC de campagne et R84 `LAST_GOOD` inchangés, vérifiés en CI. **Ne pas basculer la Lib automatiquement : autorisation explicite distincte requise** pour placer cette candidate dans l'unique `dist/AMOSPro_AGA.Lib` et lancer les Gates Runtime WinUAE et AMOS Compiler. [Rapport B8 détaillé](M19_B8_CLEAR_UPDATE_MODEL_2026-11-19.md).


## 19 novembre 2026 — M19 B8 : Clear/Update atomique privé, Gate A intégrée PASS

**Code sur `main` et uniquement en mémoire :** [étapes `Clear/Prepare/Finish/Abort`](../tools/m19_b8_clear_update_tx_emit.py), [entrée atomique Update déjà enregistré](../tools/m19_b8_atomic_registered_update_emit.py), [builder exact](../tools/build_m19_b8_atomic_registered_update_in_memory.py), [banc CPU natif B7+B8](../tools/test_m19_b8_atomic_integrated_b7_gate_a.py). [**CI 44628023301 : PASS, 80 contrôles MC68020**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44628023301) sur la transaction et le préflight B7 source-vérifié ; [**CI 44628948845 : PASS, 48 contrôles atomiques + 36 contrôles B7/B8 intégrés + 60 régressions B7**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44628948845), deux relocations. Les vrais B7 préflight 64 images, Draw, Close et B8 copies sont exécutés dans le banc intégré **avec OS/graphismes simulés**, pas AMOS Runtime/Compiler. `Safe`, restauration par page, décor dynamique, `DIRTY/READY`, A5, rollback et Close répété sont couverts.

**Candidate SOURCE-ONLY AP20 actuelle : 115 180 octets**, SHA256 `62b9d3236197d5b7340237278719d3caa17b0b3df456c4bbe300c03d801dcae2` ; **86 commandes / 1104 AP20**, groupes `[142,153,156,177,181]`, PC16 max **29 558**. **Ne pas installer**, pas de nouveaux tokens. L'Update privé fonctionne **seulement après enregistrement B7 End existant** ; reste à créer un bootstrap du premier Update qui capture le décor avant le moindre Bob, puis l'API AMOS complète et un ASC de campagne après autorisation distincte. B7-m2, unique ASC validé et `LAST_GOOD` R84 inchangés. [Rapport détaillé](M19_B8_CLEAR_UPDATE_MODEL_2026-11-19.md).


## 19 novembre 2026 — M19 B8 : trampoline natif B7 Close/Draw/End ↔ B8, Gate A PASS

**Livré sur `main`, source-only, rien à installer :** [émetteur B7 local](../tools/m19_b8_b7_hook_emit.py), [relais de B8 au callback B7](../tools/m19_b8_cross_unit_arm_emit.py), [builder AP20 en mémoire](../tools/build_m19_b8_b7_trampoline_in_memory.py), [tests MC68020](../tools/test_m19_b8_b7_trampoline_gate_a.py). [**CI 44619276851 PASS — 60 contrôles MC68020**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44619276851) sur deux implantations natives distinctes ; relai indirect sans `BSR` PC16 inter-unités, vérification callback End/marqueur `B8RG`/propriétaire A5, chaîne B7 `Draw`/`Close`/`End`, maintien des snapshots sur Safe/Disp pending et libération une seule fois après fermeture confirmée. L'échec intermédiaire dans le banc était un chevauchement entre le code de la cinquième unité et les allocations de la fixture ; test corrigé et relancé PASS.

**Candidate AP20 strictement en mémoire : 113 192 octets**, SHA256 `40de1b32206de8d784249b60a43d7f5f047828a2657c6651d4cb73bfeef09750`, **86 commandes**, **1104 AP20**, cinq unités `[142,153,156,177,181]`, PC16 max **29 558**. Seuls les anciens stubs Close 179 et Draw 180 sont redirigés, dans l'image non installée. Les natifs B7-m2 originaux restent préservés en préfixe et l'API publique est inchangée.

**Prochaine étape :** rendre l'enregistrement B8 effectif dans un orchestrateur `Clear/Update` avec rollback et garde `DIRTY/READY`, traiter la génération `Open/Close` (ABA), puis préparer un seul banc ASC ; ne remplacer `dist/AMOSPro_AGA.Lib` **qu'après une autorisation distincte**. B7-m2 installée, ASC validé et R84 `LAST_GOOD` inchangés, confirmés par CI. Gates B/C/D pour B8 **NON TESTÉES**. [Rapport technique](M19_B8_CLEAR_UPDATE_MODEL_2026-11-19.md).


## 19 novembre 2026 — M19 B8 : Safe/WaitBlit et post-Close/End privés, Gate A PASS

**Sur `main` :** [`m19_b8_safe_lifecycle_emit.py`](../tools/m19_b8_safe_lifecycle_emit.py), [banc natif](../tools/test_m19_b8_safe_lifecycle_gate_a.py), [builder AP20](../tools/build_m19_b8_safe_lifecycle_in_memory.py) ; [**CI 44614557930 : PASS, 36 scénarios MC68020**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44614557930) sur deux implantations. `Exec/GetMsg` consommé une seule fois pour une notification Safe disponible (refus si absente), préservation du bit Disp, `graphics.library/WaitBlit`, revalidation de la page arrière et capture/restauration. Entrée privée post-Close/End : deux `FreeMem` au plus, seulement si le Screen réel est déjà nul ; propriétaire étranger, écran ouvert et double cleanup refusés/sûrs. **Les OS, notifications et succès Close/End sont modélisés ; aucun hook public B7-m2 n'est encore raccordé.**

**Candidate AP20 SOURCE-ONLY : 112 276 octets**, SHA256 `8800e55f0ea0865a3b8042cb8457f27bfbf7684b84ca7d90874baec472c6a744`, **86 commandes / 1104 entrées**, cinquième groupe 9 870 octets, PC16 maximal 28 938 inchangé ; les quatre anciens groupes/181 sections B7-m2 sont byte-exact. **Nouveau chantier : relier réellement Close/End B7-m2 au nettoyage B8 sans casser les callbacks/relocations, valider les échecs Safe/Disp et l'ABA, puis `Clear`/`Update` et `DIRTY/READY`.** Gates B/C/D B8 non établies, aucun `Aga Bob Clear/Update` public ni modification de `dist/AMOSPro_AGA.Lib`, `LAST_GOOD` ou de l'ASC actif. [Rapport](M19_B8_CLEAR_UPDATE_MODEL_2026-11-19.md).


## 19 novembre 2026 — M19 B8 : gestionnaire natif privé de deux snapshots, Gate A PASS

**Réalisé sur `main` :** nouveau [coordonnateur MC68020](../tools/m19_b8_page_manager_emit.py), [test natif](../tools/test_m19_b8_page_manager_gate_a.py) et [builder AP20 source-only](../tools/build_m19_b8_page_manager_in_memory.py). [**CI 44611440112 : PASS 58 cas MC68020**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44611440112), deux placements et appels système simulés. Le service coordonne les deux BitMap réels et leur géométrie, propriétaire A5, allocations transactionnelles, captures/restaurations sur le back uniquement, validité séparée par page, refus Safe pending, pages aliasées, propriétaire étranger, snapshots périmés et rollback. Le Close privé est idempotent et sans double FreeMem ; il n'est **pas encore relié** au vrai `Screen Close`/`End`.

**Candidate AP20 en mémoire uniquement :** **111 396 octets**, SHA256 `98166666ebe11c8c7210b3f734c5615567a9eb221c7ecf440fa1c005f97add37`, **86 commandes / 1104 entrées**, cinq groupes `[142,153,156,177,181]`, cinquième groupe 9 000 octets, portée PC16 max 28 938 inchangée. Toutes les 181 anciennes sections B7-m2 restent byte-exact ; **aucun token public Clear/Update**.

**Prochain chantier :** brancher Close/End et un protocole réel Safe/Disp/WaitBlit, qualifier réouverture et ABA d'écran, puis les wrappers `Clear`/`Update` et le verrou DIRTY/READY. **Gates B/C/D non testées pour B8**. `dist/AMOSPro_AGA.Lib` B7-m2 (102 400 octets, SHA256 `242e5ed7e8f732bf4e613a462b8dd266269f8d6977911bac867f5db26f8c39c6`), seul ASC validé (SHA256 `a5b5325b677984fd18114e6983df1bebb3f04e3ce626a482fb4ef5a50665cdec`) et R84 `LAST_GOOD` restent inchangés. [Rapport B8](M19_B8_CLEAR_UPDATE_MODEL_2026-11-19.md).


## 19 novembre 2026 — M19 B8 : primitives CPU020 et cinquième unité AP20 privées PASS

**En cours, rien à installer.** Après le modèle Python 14 tests, les trois primitives natales sont testées sous Unicorn MC68020 : [copie de plans 36 cas](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44605103071), [sélecteur du back BitMap/Safe 34 cas](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44606589452), [pool de deux allocations `AllocMem/FreeMem` 52 cas](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44607135635), avec appels système simulés. La candidate AP20 **4 unités** ([CI 44607378131](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44607378131)) a laissé seulement **256 octets** de marge PC16 : abandon de cette organisation. La **nouvelle cinquième unité native source-only** [CI 44607784087 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44607784087) est reconstruite par [`build_m19_b8_fifth_group_in_memory.py`](../tools/build_m19_b8_fifth_group_in_memory.py) : **106 020 octets**, SHA256 `4b5371726c5eb5ac8bd1d9092c42efc41b0d74e9c8940019b9e0f6d8d0f96be3`, 1104 entrées AP20, 86 commandes, 5 groupes `[142,153,156,177,181]` ; préservation octet pour octet des 181 entrées et quatre unités B7-m2, PC16 max 28 938 inchangé. **Aucun token `Aga Bob Clear`/`Aga Bob Update` ; pas de Code d'API publique ni de Gate B/C transférée.** À faire : gérer les pages et `Safe/Disp` avec allocations réelles, raccorder Close/End, exposer puis tester Clear/Update en MC68020 et AMOS/Compiler. [Rapport et prérequis](M19_B8_CLEAR_UPDATE_MODEL_2026-11-19.md). Bibliothèque B7-m2, ASC validé et R84 `LAST_GOOD` inchangés.


## 19 novembre 2026 — M19 B8 Clear/Update : référence pixel livrée, API native non intégrée

Après Gates A/B/C **PASS sur Bob Lifecycle B7-m2**, début du chantier P0 `Clear`/`Update` sur `main`. [Rapport B8](M19_B8_CLEAR_UPDATE_MODEL_2026-11-19.md) ; [modèle deux pages](../tools/m19_bob_clear_update_model.py) ; [14 tests de référence](../tools/test_m19_bob_clear_update_model.py) **PASS en Python et [CI 44603406407](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44603406407)** ; politique CPU et chemins de livraison [CI 44603406558](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44603406558) PASS. Test de 405 frames, 64 Bobs, masques, chevauchements, fond dynamique sur deux pages, rejet des sources périmées et restauration après échec simulé. C'est **un modèle logiciel de vérité de pixels, PAS une Gate A native** : aucune nouvelle entrée AP20, aucun code MC68020 de Clear/Update, aucun test AMOS/WinUAE. Cible de prototype : `Clear` restaure le fond de la page arrière, `Update` prévalide/capture/dessine sans Swap implicite, fermeture propre après allocation de l'historique. Le coût d'un snapshot 320×256×8 plans est **81 920 octets/page** (163 840 pour deux), performance native encore inconnue. Bibliothèque **B7-m2 102 400 octets** SHA256 `242e5ed7e8f732bf4e613a462b8dd266269f8d6977911bac867f5db26f8c39c6` et **ASC validé 10 911 octets** inchangés. R84 `LAST_GOOD` inchangée, pas d'installation native ou promotion.


## 19 novembre 2026 — B7-m2 : Gates A/B/C PASS, cycle de vie Bob clôturé sur le banc dédié

**Rapport vérifié :** [`M19_B7M2_GATES_BC_2026-11-19.md`](M19_B7M2_GATES_BC_2026-11-19.md). Lib active unique `dist/AMOSPro_AGA.Lib` B7-m2, **102 400 octets**, SHA256 `242e5ed7e8f732bf4e613a462b8dd266269f8d6977911bac867f5db26f8c39c6` ; 86 commandes / 181 entrées AP20, quatre unités natives, source `tools/build_m19_b7m2_close_reset_in_memory.py::build_close_reset()`. **Gate A native MC68020 PASS** (75 groupes, [CI 44413813790](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44413813790)). **Gate B Runtime PASS** : deux lancements successifs dans la même session AMOS, sans `Erase All` ni redémarrage WinUAE (405/405 frames, 9/9 étapes, 50 Off, zéro erreur Fill/Copy/Draw/Swap, `ERR 0`, `PATH_OK` ; `RETRY_VBL` 337 et 335). **Gate C Compiler PASS fonctionnelle** : vrai exécutable compilé avec `RUN_MODE COMPILED`, `PRG_STATE -1`, `RESULT 1`, `ERR 0`, 405/405 frames, 9/9 étapes, 50 Off, 356 reprises VBL, `CLOSE_RETURNED 1`, `BANKS_ERASED 2`, `PATH_OK`. L'ancien essai compilé `ERR 1` était bloqué volontairement par le banc Runtime-only : corrigé avant le succès C. La relance du binaire compilé et les pixels complets de son rendu ne sont pas vérifiés ; **Gate D physique NON TESTÉE**. Le seul ASC `tests/current/M19_B7M1_BOB_LIFECYCLE_RUNTIME_01.asc` est conservé **inchangé** (10 911 octets, SHA256 `a5b5325b677984fd18114e6983df1bebb3f04e3ce626a482fb4ef5a50665cdec`). **`LAST_GOOD` R84 inchangée ; pas de promotion, branche, nouvelle Lib ni nouvelle API.**


## 19 novembre 2026 — Gate B B7-m2 PASS ; Gate C : banc débloqué (préflight statique attendu)

L'auteur fournit deux journaux WinUAE Runtime B7-m2 successifs dans la **même session AMOS, sans Erase All ni redémarrage** : `PRG_STATE 1`, `ERR 0`, `FRAMES_OK 405`, `STAGES_OK 9`, `OFF_COMMANDS_ISSUED 50`, `PATH_OK` sur les deux runs. Captures : étape 8/9 64 Bobs visible. **Gate B B7-m2 PASS** pour ce scénario de cycle de vie. Un premier essai Compiler a renvoyé `PRG_STATE -1`, `ERR 1`, zéro frame : l'ASC Runtime-only avait un refus explicite `If _PRG=-1 / _ERR=1 : Goto _CLEANUP`. Le banc est corrigé sur `main` pour attribuer `_MODE$="COMPILED"` au mode -1 et réserver `ERR 1` aux modes inconnus. Le chemin de l'unique ASC reste `tests/current/M19_B7M1_BOB_LIFECYCLE_RUNTIME_01.asc`, désormais **10911 octets**, SHA256 `a5b5325b677984fd18114e6983df1bebb3f04e3ce626a482fb4ef5a50665cdec`. La Lib B7-m2 reste strictement identique (102 400 octets, SHA256 `242e5ed7e8f732bf4e613a462b8dd266269f8d6977911bac867f5db26f8c39c6`). **Gate C vrai binaire AMOS Compiler : NON TESTÉE après correction ; prochain essai nécessaire.** Aucun changement `LAST_GOOD`, aucune promotion. [Procédure](../tests/current/README.md).


## 18 novembre 2026 — Bascule B7-m2 autorisée, Gate B WinUAE à effectuer

L'auteur a autorisé la bascule de l'unique `dist/AMOSPro_AGA.Lib` sur `main` vers **B7-m2**, 102 400 octets, SHA256 `242e5ed7e8f732bf4e613a462b8dd266269f8d6977911bac867f5db26f8c39c6`, builder `tools/build_m19_b7m2_close_reset_in_memory.py::build_close_reset()`. Gate A native MC68020 **PASS** ([CI 44413813790](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44413813790)), 75 groupes, quatre unités, 86 commandes / 181 entrées. Le test actif `tests/current/M19_B7M1_BOB_LIFECYCLE_RUNTIME_01.asc` conserve son chemin et son journal historiques, mais affiche le SHA B7-m2, 10 866 octets, SHA256 `92a8dd65f5768cceaeed1cf0226e1e0e23077ec3ea9e18c2a373e9aaeba17675`. Rejouer deux fois les 405 frames sous WinUAE AGA PAL 68030/JIT ON, sauver les journaux séparément. Ancien B7-m1 : premier lancement PASS, second FAIL ERR 14. **B7-m2 Gate B encore non exécutée**. `LAST_GOOD` R84 inchangée, aucun nouveau token, aucun Compiler Gate C ni matériel Gate D. [Notice de test](../tests/current/README.md).


## 18 novembre 2026 — B7-m1 : relance FAIL, preparation B7-m2 Close-reset

Deux journaux WinUAE Runtime confirment : premier lancement PASS (405/405,
9/9, ERR 0, rendu visuel correct), deuxieme sans Erase All FAIL
(ERR 14, DRAW_FAILS 1, 0 frame). La Gate B complete n'est pas acquise.
La chaine B5 -> B7-m1 a contourne l'ancien reset des 64 slots Bob lors
de Aga Screen Close. Un suffixe source-only B7-m2, un builder AP20 en
memoire et un test CPU020 Close -> nouvelle ouverture -> Draw ont ete
prepares et Gate A MC68020 PASS (75 groupes de controles,
[CI 44413813790](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44413813790)).
Candidate source-only B7-m2 : 102 400 octets,
SHA256 `242e5ed7e8f732bf4e613a462b8dd266269f8d6977911bac867f5db26f8c39c6`.
Bibliotheque B7-m1, ASC actif et LAST_GOOD inchanges.
Aucune bascule binaire, aucun test Compiler. Voir le rapport
[Close/reset B7-m2](M19_B7M2_CLOSE_RESET_GATE_A_2026-11-18.md).


## 18 novembre 2026 — test Bob Off/On prêt pour Gate B Runtime

**Livrable actif :** [`tests/current/M19_B7M1_BOB_LIFECYCLE_RUNTIME_01.asc`](../tests/current/M19_B7M1_BOB_LIFECYCLE_RUNTIME_01.asc), **10 866 octets**, SHA256 `faed496a977a151850255f39f0ac134bd80014975b6dcd7942b27b351c05645d`, pour **B7-m1 installée strictement inchangée** (102 360 octets, SHA256 `838245ce1ad2a4120bb2512df8b2147ae89dc6b3eebe2ba2a9f633f2e9a56403`). [Notice WinUAE](../tests/current/README.md). Programmé en neuf étapes de 45 frames (2/1/0/2/4/8/16/64/16) avec `Aga Bob Off` (50 commandes émises), réactivation, masques, 2 banques (24/25), restitution locale par back buffer et journal **`RAM:M19_B7M1_BOB_LIFECYCLE.TXT`**. Aucun `Timer`, aucun benchmark, aucun essai Compiler.

**Validation :** préflight AMOS strict PASS ; 21 tests du préflight PASS ; modèle graphique de **405 scènes sur deux buffers, 6 305 segments Copy et 50 Off modélisés PASS** ; [Gate A native B7-m1 194 contrôles PASS](M19_B7M1_BOB_LIFECYCLE_GATE_A_2026-11-18.md). **Gate B du nouveau test NON TESTÉE**, Gate C Compiler et Gate D matériel NON TESTÉES. L'ancien programme décor 720 images est [conservé au commit cb3d97a](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/cb3d97aec357bc726ea26047b6d3cb2c90b82247/tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc) avec sa Gate B antérieure PASS. `LAST_GOOD` R84, l'exemple public et les sources natifs restent intacts. Branche **`main` uniquement**.

## 18 novembre 2026 — M19 Bob Off/On : nouvelle Gate A native PASS

**Décision en cours :** l'auteur souhaite poursuivre le développement de l'extension, **sans nouveau benchmark**, après publication de [l'exemple quatre Bobs](../examples/bob_local_restore/README.fr.md). Le prochain jalon technique porte sur `Aga Bob Off`, réactivation, multi-banques et cycle de vie MC68020.

**Réalisé sur `main` :** nouveau [test source `tools/test_m19_b7m1_bob_lifecycle_gate_a.py`](../tools/test_m19_b7m1_bob_lifecycle_gate_a.py) et [workflow dédié](../.github/workflows/m19-bob-lifecycle-gate-a.yml), sans modification native ni nouvelle Lib. La source vérifie **octet pour octet** que `build_multiframe()` produit `dist/AMOSPro_AGA.Lib` B7-m1 (**102 360 octets**, SHA256 `838245ce1ad2a4120bb2512df8b2147ae89dc6b3eebe2ba2a9f633f2e9a56403`). **[Gate A CI 44404123651](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44404123651) PASS : 194 contrôles fonctionnels comptabilisés**, deux placements natifs MC68020 (émulation Unicorn ; AmigaOS, DMA et Safe/Disp simulés).

**Scénarios PASS en Gate A :** Off Bob 1 puis Bob 2, Draw sans Bob actif, réactivation masquée/opaque dans les mêmes banques ; progressions **1/4/8/16/64** Bobs sur banques 10/11 ; réduction **64 → 16** par Off ; identité source périmée inactive ignorée et active refusée **avant Blitter** ; garde `DIRTY` empêchant `Aga Swap` ; Close/End et libérations au plus une fois. [Rapport précis](M19_B7M1_BOB_LIFECYCLE_GATE_A_2026-11-18.md). Un premier essai CI a refusé une coordonnée de banc **320** alors que le framebuffer simulé fait **65 pixels** ; la correction a ensuite PASS (ce n'était pas une anomalie du moteur).

**Suivant :** **Gate B fonctionnelle** sur un **seul ASC** (Off/On + persistance + masques, aucune mesure FPS), à préparer avant tout test WinUAE. La démo publique et l'ancien test validé dans `tests/current/` restent inchangés. **Gate B de ce nouveau jalon NON TESTÉE, Gate C vrai Compiler NON TESTÉE, Gate D matériel NON TESTÉE.** `LAST_GOOD` R84, archives, API et Lib B7-m1 inchangées ; uniquement `main`.

## 18 novembre 2026 — clôture des benchmarks, exemple Bob local et reprise M19

**Consigne de l'auteur :** arrêter les benchmarks. La dernière démonstration (quatre Bobs sur décor multicolore) devient un **programme d'exemple interactif** : [`examples/bob_local_restore/BOB_LOCAL_RESTORE.asc`](../examples/bob_local_restore/BOB_LOCAL_RESTORE.asc), **8 001 octets**, SHA256 `08edb560c4ca5c409c7d6e7f74110d05018d4f522160ea799ff43b9f3a7d470e`. Écran PAL 320×256×256, titre fixe via `Aga Text` dans y=0..31, source de fond intacte y=32..63, restauration locale sur chacune des deux pages, quatre Bobs multi-banques 24/25. Sortie touche/clic et borne automatique 2 400 frames, retour à AMOS, sans IFF, nouveau Timer ni log de benchmark. [Notices FR/EN](../examples/bob_local_restore/README.fr.md).

**Validation :** préflight AMOS strict **PASS**, 21 contrôles du préflight **PASS** ; oracle Python de **360 compositions pixel-exactes** sur deux pages, 1 696 copies simulées et 252 traversées de tuile **PASS**. C'est un **nouvel ASC** ; sa Gate B WinUAE **NON TESTÉE** malgré la Gate B PASS du banc source 720/720. Compiler C et matériel D NON TESTÉES. Dernier banc exact conservé intact dans `tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc` comme référence de régression, sans nouvelle mesure.

**Poursuite de l'extension :** [`M19_NEXT_BOB_LIFECYCLE_2026-11-18.md`](M19_NEXT_BOB_LIFECYCLE_2026-11-18.md) : qualifier `Aga Bob Off`, réactivation, multi-banques 1..64, échecs DIRTY/Swap et Close/End. Débuter par inspection source et tests MC68020 Gate A, sans nouvelles API ni benchmark. **Lib B7-m1 inchangée** : 102 360 octets, SHA256 `838245ce1ad2a4120bb2512df8b2147ae89dc6b3eebe2ba2a9f633f2e9a56403`, R84 LAST_GOOD protégée, branche `main` uniquement.

## 18 novembre 2026 — B7-m1 décor texturé : Gate B Runtime PASS

**Journal WinUAE reçu :** `M19_B7M1_DECOR_BENCH.TXT` (**1 216 octets**, SHA256 `d789cc71067795a801b17e2a455fa57f0db9db4468480877940056d20ec7b720`), `RUN_MODE RUNTIME`, `PRG_STATE 1`, `RESULT 1`, `ERR 0`, **`FRAMES_OK 720/720`**, `FILL_FAILS 0`, `COPY_FAILS 0`, `DRAW_FAILS 0`, `SWAP_FAILS 0`, `CLOSE_CALLED 1`, `BANKS_ERASED 2`, `VERDICT PATH_OK`. Confirmation de l'auteur : **« graphiquement pas de soucis »** ; nouveau banc réel décor et quatre Bobs mobiles **Gate B PASS**. Un deuxième lancement de ce banc n'est pas documenté.

**Résultats sur 2×120 frames par cas :** A décor complet + Bobs = **239/240 ticks, 25,05 FPS** ; B décor complet seul = **240/239 ticks, 25,05 FPS** ; C restauration locale + Bobs = **123/122 ticks, 48,98 FPS**. Durée C **−48,85 %**, cadence **+95,51 %** ; surface copiée **−96,62 %**, malgré 520 Copy contre 360 en A/B. **`RETRY_VBL 719`** : durées incluant Safe/Disp, ne mesurent pas la vitesse isolée du Blitter. [Rapport avec les six séries](M19_B7M1_DECOR_BENCH_RUNTIME_2026-11-18.md).

**Référence inchangée :** seul ASC [`tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc`](../tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc) **9 624 octets**, SHA256 `8a3aa82a637334558d918ea0626c9ca661d5f78a1e67ed40ad99ed5a3b1f1904` ; Lib [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib) B7-m1 **102 360 octets**, SHA256 `838245ce1ad2a4120bb2512df8b2147ae89dc6b3eebe2ba2a9f633f2e9a56403`. **Gate A PASS, Gate B PASS sur ce scénario ; Gate C vrai Compiler et Gate D matériel NON TESTÉES**. Aucune promotion `LAST_GOOD`, changement de branche, source natif ou archive.

## Historique du 18 novembre 2026 — préparation du benchmark décor avant la Gate B

**Banc précédent à fond uni = Gate B PASS :** fichier de résultats WinUAE `M19_B7M1_CLEAR_BENCH.TXT` (SHA256 `91f272adb39713bef53359a3d75f210d5299c96d24abf0904b355fab5357258c`), `RESULT 1`, `ERR 0`, **720/720 frames**, zéro échec Fill/Draw/Swap, retour AMOS ; l'auteur confirme « ça fonctionne nickel ». Séries A **239/240 ticks**, B **240/239**, C **123/122** : C réduit le temps moyen mesuré de **48,85 %** (25,05→48,98 FPS moyens recalculés). `RETRY_VBL 719` : les résultats incluent la synchronisation Safe/Disp, **pas** le seul coût du Blitter. [Rapport détaillé](M19_B7M1_CLEAR_BENCH_RUNTIME_2026-11-18.md). L'ASC exact de ce test reste [conservé en historique](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/2d019a555447ab3cd294d1c4b4e69928d7afd9db/tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc).

**Nouvelle campagne autorisée :** même chemin actif unique [`tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc`](../tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc), **9 624 octets**, SHA256 `8a3aa82a637334558d918ea0626c9ca661d5f78a1e67ed40ad99ed5a3b1f1904`, décor non uniforme auto-généré par le Blitter (sans IFF) + quatre Bobs mobiles. A/B/C/C/B/A, 120 frames par série ; A et B copient trois fois la bande témoin 320×64, C restaure seulement les anciennes zones à partir de cette bande **sur chaque back buffer**, avec découpage y modulo 64. Journal `RAM:M19_B7M1_DECOR_BENCH.TXT` : `RUN_TICKS`, `RUN_WAITS`, `RUN_COPIES`, `RUN_COPY_PIXELS`. **PREFLIGHT PASS** et oracle exact de **720 scènes, 84 découpages de tuile, 2 480 copies simulées PASS**. [Protocole Runtime](M19_B7M1_DECOR_BENCH_RUNTIME_2026-11-18.md).

**Gates :** nouveau banc décor **B NON TESTÉ**, vrai AMOS Compiler **C NON TESTÉ**, Amiga réel **D NON TESTÉ**. **Lib B7-m1 totalement inchangée** : `dist/AMOSPro_AGA.Lib` 102 360 octets SHA256 `838245ce1ad2a4120bb2512df8b2147ae89dc6b3eebe2ba2a9f633f2e9a56403`. `LAST_GOOD` R84, archives et autres dépôts protégés ; uniquement `main`.

## 18 novembre 2026 — benchmark B7-m1 A/B/C : ASC actif PREFLIGHT PASS, Runtime à mesurer

**Retour WinUAE du banc précédent :** journal B7-m1 `FRAMES_OK 120`, `ERR 0`, `DRAW_FAILS 0`, `SWAP_FAILS 0`, `PATH_OK`. L'auteur indique **quatre exécutions réussies sans Erase All ni traînées** et un affichage correct de deux Bobs mobiles + deux fixes/clippés ; ralentissement perçu non mesuré. **Gate B PASS pour ce scénario uniquement**, ni pour le nouveau benchmark ni pour le Compiler. [Rapport historique](M19_P0J_B7_ANIM_RUNTIME_2026-11-18.md).

**Nouveau banc sur `main` :** même chemin unique [`tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc`](../tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc), maintenant **7 555 octets**, SHA256 `0f18cb608f75cda0390f86d25169bd4312561efd4d2051435a6803ceff42f689`, variante A/B/C (A Fill+4 Bobs, B Fill seul, C anciennes zones+4 Bobs) ; **six séries de 120 frames** dans l'ordre A B C C B A. Tous les Bobs A/C sont maintenant mobiles. `Timer` mesure les ticks à 50 Hz, sans Wait Vbl artificiel en frame réussie. Pour C, première paire de frames réinitialise les deux pages ; anciennes positions mémorisées séparément pour chaque back buffer. **PREFLIGHT PASS**, oracle géométrique double buffer 240 frames PASS. [Protocole](M19_B7M1_CLEAR_BENCH_RUNTIME_2026-11-18.md).

**Résultat à fournir :** `RAM:M19_B7M1_CLEAR_BENCH.TXT` avec `RUN_TICKS`, `RUN_FPS_X10`, `RETRY_VBL` et `ERR`, plus observation graphique (traînées/clipping). **Gate B du benchmark NON TESTÉE.** B7-m1 `dist/AMOSPro_AGA.Lib` conserve 102 360 octets, SHA256 838245ce1ad2a4120bb2512df8b2147ae89dc6b3eebe2ba2a9f633f2e9a56403. Aucun changement à R84 LAST_GOOD, Compiler, API, archives ou branche.

## 18 novembre 2026 — B7-m1 distribuée dans la Lib de travail, Gate B Runtime à effectuer

**Bascule explicitement autorisée (« va y ») :** la candidate **M19 P0j-b7-m1** remplace la seule `dist/AMOSPro_AGA.Lib` sur `main`, **102 360 octets**, SHA256 `838245ce1ad2a4120bb2512df8b2147ae89dc6b3eebe2ba2a9f633f2e9a56403`, reconstruite octet pour octet par `tools/build_m19_p0j_end_lifecycle_in_memory.py::build_multiframe()`. 86 commandes / 181 sections AP20 / quatre unités MC68020 ; End réarmé via B7 → P0c → B7. La B7 historique SHA256 `f69e048b9478145e9dae2c5ebbdec39736ad7df5dfa0034a201feb863078ab0b` reste reconstituable par `build()`, pas une autre Lib distribuée. `LAST_GOOD` R84 protégée.

**Seul ASC actuel :** [M19_P0J_B7_ANIM_RUNTIME_03.asc](../tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc) reste sous le même chemin pour garder le banc de campagne, mais porte désormais la provenance B7-m1, **4 730 octets**, SHA256 `a5a263e38faa2dfba75bf94beac4915c6ddea85e8c345f9a2f7eb0316d8190dd`. Four Bobs (banques 24/25), 120 frames, Clear → Draw → Swap ; Close explicite, effacement des banques et log `RAM:M19_B7_ANIM_RUNTIME.TXT`. Aucune seconde Lib ni second ASC.

**Gates :** [Gate A MC68020 B7-m1](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44384533532) **PASS 793 contrôles multiframe**, deux placements natifs, services OS simulés ; R84 et sources B7 conservés. **Gate B WinUAE 68030/JIT ON NON TESTÉE** sur cette candidate, **Gate C non demandée/non testée**, D non testée. Le `ERR 14` précédemment observé concerne l'ancienne B7. Sous WinUAE, copier la nouvelle Lib depuis GitHub dans `APSystem`, lancer **seulement en Runtime**, sauvegarder le log avant reset puis relancer sans `Erase All`. [Protocole](../tests/current/README.md). Pas de promotion LAST_GOOD ni publication.

## Historique du 18 novembre 2026 — B7-m1 Gate A avant la bascule

**Correctif source-only :** le P0c d'origine refuse le callback B7 installé au premier Draw. Une nouvelle entrée b7_multiframe_draw_entry vérifie les pointeurs End, le contexte AMOS et la signature AGA, remplace temporairement B7/B7 par P0c/P0c, puis délègue au wrapper B7 qui réarme son callback. Refus des callbacks tiers et des paires incohérentes. [Rapport](M19_P0J_B7_MULTIFRAME_GATE_A_2026-11-18.md).

**Preuve native :** [CI 44383118836](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44383118836) PASS : 793 contrôles multiframe, 120 Draw/Swap dans chacun des deux placements MC68020, quatre Bobs, callbacks étrangers, signature, Close/End et Safe/Disp. Les 88 contrôles B7 historiques passent aussi. [CI CPU/chemins 44383118843](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44383118843) PASS. Les notifications Safe/Disp entre Swap et Draw sont acquittées par le mock : pas une preuve WinUAE.

**Protections :** unique Lib installable B7 strictement inchangée (102 072 octets, SHA256 f69e048b9478145e9dae2c5ebbdec39736ad7df5dfa0034a201feb863078ab0b) ; R84 LAST_GOOD, ASC actif et archives inchangés. La candidate B7-m1 n'est construite qu'en mémoire, sans nouvelle Lib. Gate B/C de B7-m1 NON TESTÉES, aucun Compiler ni promotion. Le résultat ERR 14 reste celui de la B7 installée.

## 18 novembre 2026 — animation B7 Runtime uniquement

**Un seul ASC actif :** [M19_P0J_B7_ANIM_RUNTIME_03.asc](../tests/current/M19_P0J_B7_ANIM_RUNTIME_03.asc), 4 718 octets, SHA256 0f92b7ee5e1d60b1c0ab78c0d96a7d1aaebb97f3db12696a62c9a73783ad7cb6. Banc **120 frames**, quatre Bobs sur banques 24/25 : deux mobiles en aller-retour, deux fixes rognés, masque rouge et image opaque jaune, effacement du back buffer avant chaque Draw et Swap explicite. **Gate B animation NON TESTÉE ; pas de nouvel essai Compiler**. [Notice de campagne](M19_P0J_B7_ANIM_RUNTIME_2026-11-18.md).

**B7 inchangée :** dist/AMOSPro_AGA.Lib 102 072 octets, SHA256 f69e048b9478145e9dae2c5ebbdec39736ad7df5dfa0034a201feb863078ab0b ; 86 commandes et 181 entrées AP20, Gate A MC68020 PASS 88 cas. R84 LAST_GOOD, archives et autres dépôts intacts. Le banc animation appelle **Aga Screen Close explicitement**, retourne à AMOS et efface ses seules banques 24/25. Pour la première exécution, Erase All dans une session ne contenant aucune banque utile est acceptable ; la deuxième exécution doit réussir **sans Erase All**. Journal RAM:M19_B7_ANIM_RUNTIME.TXT (FRAMES_OK 120, erreurs Fill/Draw/Swap nulles). PATH_OK seul n'est pas une preuve visuelle.

**Banc précédent :** [End sans Close](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/0e7be49a079f75f0ac628625d567b86a3afa042d/tests/current/M19_P0J_B7_END_NO_CLOSE_BC_02.asc) reste inchangé dans l'historique Git. Le premier parcours rendait la main à l'éditeur ; la relance échouait avec ERR 2, expliqué par les banques AMOS encore réservées, et Erase All permettait de relancer. Cela n'établit pas une fuite de Chip RAM.


## Historique du 18 novembre 2026 — banc End sans Close (remplacé)

**Bibliothèque inchangée** : `dist/AMOSPro_AGA.Lib`, 102 072 octets, SHA256 `f69e048b9478145e9dae2c5ebbdec39736ad7df5dfa0034a201feb863078ab0b`, 86 commandes/181 entrées AP20/quatre unités. **Gate A native MC68020 PASS (88 contrôles).** Nouvelle priorité : vérifier sous WinUAE le callback automatique `End` **sans** instruction `Aga Screen Close` sur la voie nominale. [Procédure et critères](M19_P0J_B7_END_NO_CLOSE_BC_2026-11-18.md).

**Ancien ASC actif, conservé en historique** : [`tests/current/M19_P0J_B7_END_NO_CLOSE_BC_02.asc`](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/0e7be49a079f75f0ac628625d567b86a3afa042d/tests/current/M19_P0J_B7_END_NO_CLOSE_BC_02.asc), 3 785 octets, SHA256 `35b2cfbfc7e2661bd5c7736811619547ca32127dc7e9d97794bc3403780118ae`. Réutilise quatre Bobs multi-banques masqués/opaques, Draw et Swap, puis écrit et ferme le journal **avant** `End`. Les logs `RAM:M19_B7_END_RUNTIME.TXT` et `RAM:M19_B7_END_COMPILED.TXT` portent `PRE_END_OK 1` mais **ne prouvent pas** une fermeture réussie. Il faut constater la sortie réelle vers AMOS (Runtime) ou le contexte appelant du binaire compilé, sans écran restant, Guru ni freeze, et tenter une relance. **Gates B/C de ce scénario : NON TESTÉES.**

Le [test B7 Draw + Swap + Close précédent](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a078ed085ae14352135cfe909c3c6f06e34befca/tests/current/M19_P0J_B7_DRAW_BC_01.asc) est conservé **octet pour octet dans l'historique Git** ; la capture compilée communiquée précédemment concerne uniquement ce scénario. Ne pas déplacer ni retoucher les archives protégées sans autorisation distincte. **R84 LAST_GOOD et `dist/AMOSPro_AGA.Lib` inchangées, aucune autre branche ni nouvelle API.**


## Bascule B7 canonique pour les Gates B/C — 17 novembre 2026

**Sur autorisation explicite (« ok go »)**, la candidate B7 Gate A MC68020 PASS est maintenant livrée comme **unique bibliothèque de travail installable** : [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib), **102 072 octets**, SHA256 `f69e048b9478145e9dae2c5ebbdec39736ad7df5dfa0034a201feb863078ab0b`, reconstruite octet pour octet par [`build_m19_p0j_end_lifecycle_in_memory.py`](../tools/build_m19_p0j_end_lifecycle_in_memory.py). **86 commandes, 181 entrées AP20, 4 unités natives, PC16 max 28 600 octets.** `Aga Bob Draw` est exposée comme **fonction numérique 0/1 sans argument**, avec verrou `Aga Swap` et callback `End` B7. La CI refait la chaîne B7 depuis les sources figées et vérifie l'empreinte de la Lib réellement présente dans `dist/`.

**Historique, ancien ASC actif avant le banc End :** [`M19_P0J_B7_DRAW_BC_01.asc`](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a078ed085ae14352135cfe909c3c6f06e34befca/tests/current/M19_P0J_B7_DRAW_BC_01.asc) (3 9104 octets, SHA256 `f411f13f8213a8ce7b72d7bf205a19cfca7d3ae3ff10087752ddf24f8af7e3af`), capture dans deux banques AMOS libres 24/25, masque index 0, quatre Bobs persistants dont deux clippés, un Draw puis Swap explicite, Close, logs `RAM:M19_B7_RUNTIME.TXT` et `RAM:M19_B7_COMPILED.TXT`. [Notice B/C](../tests/current/README.md) : WinUAE AGA PAL 68030/JIT activé, import via Project → Merge ASCII dans un programme vierge, installer le B7 unique dans `APSystem`, vérifier son SHA **sur la copie installée**, tester d'abord Runtime puis un nouvel exécutable du vrai AMOS Compiler V2.

**Statuts : B7 Gate A PASS (88 cas [CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44185874211)) ; Gates B/C/D NON TESTÉES sur B7.** Le précédent test `M19_AP20_ISLANDS_01.asc`, déjà validé B/C avec l'ancienne Lib, n'a jamais été modifié et demeure [accessible au commit précédent](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/0423b15982853630653565cee634c7d4ab5f072a/tests/current/M19_AP20_ISLANDS_01.asc) ; il est retiré de la campagne active pour n'y laisser qu'un seul fichier. **R84 LAST_GOOD (67 904 octets), archives et autre dépôt inchangés.** Un `End` avec Safe/Disp réellement différés reste un scénario Runtime/Compiler distinct non encore qualifié.



## M19 P0j-b7 — sécurisation native du callback End : Gate A PASS (88 contrôles)

Le diagnostic B6 sur **les vraies instructions natives R88** a PASS en CI ([run 44185013731](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44185013731)) : Safe/Disp manquants entraînent un refus coopératif borné par `WaitTOF`, sans destruction prématurée des ScreenBuffers ou des ports ; les réponses tardives sont consommées une seule fois. **Blocage prouvé :** quand `End` finit par fermer l'écran, B6 laisse la barrière Bobs `DIRTY` persistante, contrairement à `Aga Screen Close`.

**Historique du prototype B7 avant l'autorisation de bascule** : conserver B6 (candidate 101 476 octets, SHA256 `3843a3ea3fac05365d7773ed803ca4ab2c288db6fcecce0210b966151c6d2b91`) et les 86 tokens / 181 entrées AP20 / quatre unités ; ajouter un wrapper MC68020 de `Aga Bob Draw` qui enregistre un callback End protégé, puis contrôler la fermeture réelle. Après un End incomplet Safe/Disp, rester `DIRTY`, garder le callback pour une tentative ultérieure, **ne jamais libérer de ScreenBuffer/MsgPort en attente**. Après fermeture réelle, réinitialiser le verrou ; sous conflit de callbacks ou signature AGA End corrompue, refuser le Draw et bloquer Swap. B7 ne touche pas à la fonction AGA End historique, seulement à l'appel BOBS et à l'ancien stub Draw dans le HUNK AP20 reconstruit en mémoire.

[Source B7, tests et limites](M19_P0J_END_LIFECYCLE_GATE_A_2026-11-17.md). **Gate A MC68020 PASS : 88 contrôles** sur deux placements ([CI 44185874211](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44185874211)), après **44 contrôles de diagnostic B6** ; candidate B7 **102 072 octets**, SHA256 `f69e048b9478145e9dae2c5ebbdec39736ad7df5dfa0034a201feb863078ab0b`, source native BOBS **21 544 octets**, SHA256 `4f5305f4b42e0af0b30e557adaf38b92fb2347e598dc123c9e7bb11002a4afbf`, **86 commandes, 181 sections, quatre unités**, portée PC16 maximale 28 600 octets. Le workflow de politique CPU/chemins est également PASS. **Gates B/C/D non testées.** Cette ligne décrit la Gate A source-only historique avant la bascule autorisée signalée en tête de cette page ; le binaire et l'ASC ont depuis été remplacés pour les essais B/C, mais `LAST_GOOD` et les archives restent inchangés.


## M19 P0j-b6 — fonction numérique `Aga Bob Draw` : Gate A PASS (52 contrôles)

[Builder AP20 et protocole](M19_P0J_PUBLIC_DRAW_API_GATE_A_2026-11-17.md). Le constructeur B6 dérive strictement de la candidate B5 SHA256 `a5a08853f331b7c70d8e71eb95911bee3d8944f18feb107fda2249f10477d55e`, sans changer la source MC68020 des quatre unités ni les 180 sections précédentes. **Un seul token AMOS supplémentaire** est proposé : `_OK=Aga Bob Draw`, fonction numérique, **zéro argument**, résultat `1` si rendu complet ou `0` si refus. Son nouveau stub AP20 (index 180) pointe sur `guarded_frame_draw_entry` B5 ; le Swap public reste lui-même protégé. Le banc B6 doit vérifier GetP/ABI et relocalisation interpréteur + modèle Compiler sur deux implantations natives, images masquées, erreurs avant/après DMA et absence de Swap après refus.

**Gate A MC68020 PASS (52 contrôles)** ([CI 44183835343](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44183835343)) : candidate en mémoire **101 476 octets**, SHA256 `3843a3ea3fac05365d7773ed803ca4ab2c288db6fcecce0210b966151c6d2b91` ; **86 commandes, 181 entrées AP20, 4 unités**, PC16 max 28 000. Gates B/C/D non exécutées. Le test AMOS actif, `dist/AMOSPro_AGA.Lib`, `LAST_GOOD` R84 et les archives ne sont pas modifiés ; ce token expérimental n'est **pas disponible dans la Lib installable**. La véritable signature AMOS Compiler V2 et les séquences Screen Close/End après Safe pending restent à valider indépendamment.

## M19 P0j-b5 — verrou de Swap après échec d'une frame (Gate A PASS 86 contrôles)

[Émetteur natif et protocole de tests](M19_P0J_SWAP_BARRIER_GATE_A_2026-11-17.md). Les trois points d'entrée **privés** sont `guarded_frame_draw_entry`, `guarded_swap_entry` et `guarded_close_entry`. La première routine active une barrière **DIRTY avant tout risque de DMA** et passe à READY seulement après le rendu complet P0j-b4 ; un refus laisse DIRTY persistant. La deuxième redirige **dans une candidate AP20 construite uniquement en mémoire** le token public existant `Aga Swap`, vérifie DIRTY/owner/State/DB/front et appelle seulement si autorisé la routine native AGA Swap originelle (signature figée, cible calculée à partir de A5+$1c8). La troisième raccorde la fermeture native P0c, sans réinitialiser DIRTY si l'écran reste ouvert. Deux stubs AP20 supplémentaires sont placés après BOBS pour respecter la portée PC16 ; **85 commandes inchangées, aucune `Aga Bob Draw` publique**.

**Politique conservatrice provisoire :** même un échec du préflight avant DMA exige Close/Reopen avant un nouveau Swap. Un Draw réussi ne peut pas lever un échec précédent. Pas de reconstruction partielle silencieuse, pas de Swap implicite. Le code n'est **ni distribué ni installé** ; Gate A MC68020 **PASS : 86 contrôles** ([CI 44182795423](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44182795423)), candidate **101 460 octets**, SHA256 `a5a08853f331b7c70d8e71eb95911bee3d8944f18feb107fda2249f10477d55e`, 85 commandes / 180 sections AP20 / quatre unités ; B/C/D non exécutées. `dist/AMOSPro_AGA.Lib`, ASC actif, `LAST_GOOD` et archives inchangés. Le futur retour AMOS public proposé est `_OK=Aga Bob Draw` (1 après rendu complet, 0 après échec), **syntaxe/token non publiés et non encore validés par le véritable Compiler**.

## M19 P0j-b4 — parcours Safe/Blitter 64 Bobs sans shadow : Gate A PASS

[Rapport et contrat d'échec](M19_P0J_NO_SHADOW_DRAW_GATE_A_2026-11-17.md). **Gate A MC68020 PASS (104 contrôles natifs renforcés)** sur deux implantations AP20 V2, [CI 44179811049](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44179811049) ; premier banc 60 contrôles [CI 44174998272](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44174998272). Le parcours privé exécute P0h/P0j-a avant DMA, P0j-b2 Chip par banque, P0j-b3 masque/image par banque, puis le peintre P0d Safe/WaitBlit ; **64 Bobs pixel-exacts sur banques 10/11, zéro écriture de `bank_active_state`, aucun Swap**. **Candidate source-only en mémoire : 100 596 octets**, SHA256 `b6a318118d0f8c58ab839d905c4094b8de27b6f481d411c647626266d69a6a7b`, 85 commandes / 178 entrées / quatre unités. Source BOBS 20 104 octets, SHA256 `6cde37acbee13004acf4cf23582b267a11247c28c85011896de7570c190b60e8`.

**Risque bloquant avant Draw public :** si un échec survient après le premier Blit, le back buffer peut être partiel ; la commande n'a pas de Swap implicite, mais `Aga Swap` n'est **pas verrouillé** contre une présentation explicite ultérieure. Les tests renforcés de masque corrompu avant DMA, clipping pixel-exact et échec SafePort au deuxième Bob ont **PASS dans la Gate A 104 contrôles**. Le back partiel du cas tardif est confirmé, et le mock ne valide pas Close AGA complet avec Safe pending. Définir une politique vérifiable de page arrière invalide / reconstruction et un statut AMOS public avant toute exposition de `Aga Bob Draw`. **Gates B/C/D pour B4 non exécutées ; aucun binaire, ASC, LAST_GOOD ni archive touchés.**

## M19 P0j-b3 — descripteur d'image Chip par banque (source-only)

[Nouveau résolveur P0j-b3](M19_P0J_EXPLICIT_IMAGE_RESOLVE_GATE_A_2026-11-17.md) : reçoit D3=banque d'origine, D0=image, et rejoint l'ancien P0d après validation directe du cache Chip, sans sélection globale. **Gate A MC68020 PASS : 52 contrôles**, [CI 44174319362](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44174319362), masque transparent réel en Chip compris. Source BOBS **19 338 octets** SHA256 `ac4252e15ec04467d6789869f0f247c49249c5799276bfc07099811529d51437`, candidate AP20 **99 832 octets** SHA256 `90b5d69743bb93c5de9f97039e802e9bedd6866302e7b655efdde4c4a2f5e585`, uniquement en mémoire. B/C/D non effectuées. Le peintre P0d et le parcours de 64 Bobs restent à raccorder à cette nouvelle voie.


## M19 P0j-b2 — préparation Chip explicite, source-only

[Source et banc P0j-b2](M19_P0J_EXPLICIT_BANK_STAGE_GATE_A_2026-11-17.md). Deux fonctions privées MC68020 chargent la banque par numéro et réutilisent les validations P0c et le registre Chip sans modifier le shadow sélectionné. **Gate A MC68020 PASS : 46 vérifications**, [CI M19 44172967134](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44172967134). Source BOBS **19 208 octets**, SHA256 `1e2f5102e384e717326b3038ee3efda0ed331c2cd644e1e4d7a643e280db26ff`; candidate AP20 en mémoire **99 672 octets**, SHA256 `8e1ef5daccde882aa78adb93c13108ee0d085063540920cbecfa80b4dddaad8d` (85 commandes, 178 entrées, quatre unités). Deux banques préparées avec sélection inchangée et cache réutilisé sans copie ; P0d reste à adapter, Gates B/C non testées. Lib officielle/ASC/R84 protégés.


## M19 P0j-b1 — accès Chip explicite par banque, premier sous-jalon

[Implémentation + banc P0j-b1](M19_P0J_EXPLICIT_BANK_LOOKUP_GATE_A_2026-11-17.md). Nouvelle entrée native privée `explicit_bank_lookup_entry` : vérifie directement AGBO, génération et P0c Chip par numéro de banque, **sans consulter ni modifier `bank_active_state`**. Test source-only sur deux banques déjà préparées ; **Gate A MC68020 PASS : 68 cas**, [CI M19 44170930154](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44170930154). Code natif 18 802 octets SHA256 `6f8d3d3edc887e707288d49981019c58b640b7a1f20b2b235bf73fafaebca7cf` ; candidate AP20 source-only **99 280 octets**, SHA256 `757025bbcf846694d8ecc0377a28fa08344d9b82964501dfdc4a7f0c4b6c171e` ; B/C non exécutées. Le banc surveille les écritures dans `bank_active_state` pendant le lookup : zéro écriture autorisée. La préparation Chip et le résolveur d'image doivent encore devenir explicites avant la nouvelle commande Draw. Lib installable / ASC / LAST_GOOD protégés.


## M19 P0j-a — prévalidation des images de toute la frame (source-only)

[Implémentation et limites P0j-a](M19_P0J_IMAGE_PREFLIGHT_GATE_A_2026-11-17.md). Source native MC68020, 64 objets, banque source individuelle, ID et géométrie d'image contrôlés avant le premier Chip/Blit. Nouveau wrapper privé P0j devant le rendu P0i inchangé. **Gate A MC68020 PASS : 68 contrôles**, [CI M19 44167065047](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44167065047). Source natif P0j SHA256 `a91a0b99a05811a7f333738e1327b90a90dfe1aa947ec712d4290f568b88f618` (18 176 octets) ; candidate AP20 V2 source-only **98 652 octets**, SHA256 `4d43956a5dfbc1ae9cb1baf7058f48e6748f8bf80ef948fcc6b0a1872960a4ab`, 85 commandes/178 entrées/quatre unités ; B/C non exécutées. Les tests couvrent image absente n°64, profondeur, stride, masque et longueur des pixels corrompus avant le premier Blit. **La projection temporaire de sélection P0i est encore présente : étape explicite par banque restante.** Lib/ASC et LAST_GOOD inchangés.


## M19 P0i — rendu privé multi-banques, source-only (17/11/2026)

[Implémentation / protocole P0i](M19_P0I_MULTIBANK_DRAW_GATE_A_2026-11-17.md). Routage de chaque Bob vers la banque AGBO enregistrée (10/11 test), cache Chip P0c, Blitter P0d Safe/WaitBlit ; précontrôle P0h des 64 objets avant rendu, pas de Swap. Le shadow privé de sélection est restauré sur tous les chemins mais **le prototype n'est pas réentrant** : aucune commande publique Draw. **Gate A MC68020 PASS : 76 contrôles**, [CI M19 44163799991](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44163799991). Candidate AP20 strictement source-only **97 820 octets / SHA256 `004a04f9819fc2df9498ec8887e3de8a6533a7f620f04743c1fa1ae6ee872fa4`**. **64 Bobs réellement peints**, 32 issus de la banque 10, 32 de la banque 11, rendu pixel-exact et deux allocations Chip réutilisées. La sélection est restaurée, front non modifié et aucun Swap. Le prototype utilise néanmoins un shadow privé temporairement projeté (**non réentrant**) et peut laisser le back buffer partiel en cas de Bob invalide tardif : **ne pas exposer `Aga Bob Draw` avant correction**. Gates B/C/D non testées pour P0i. Bibliothèque canonique et ASC inchangés.


## M19 P0h — précontrôle de frame 64 Bobs (source-only)

[Source + protocole de validation P0h](M19_P0H_FRAME_PREFLIGHT_GATE_A_2026-11-17.md). Nouveau `frame_bank_preflight_entry` privé MC68020 : contrôles de 1 à 64, objets inactifs sautés, banques périmées refusées **avant tout dessin**, API et R84 inchangées. Repack AP20 par îlots pour rester loin de la limite PC16 du P0g. **Gate A MC68020 PASS : 60 contrôles**, [CI M19 44153906156](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44153906156). Candidate source-only **97 248 octets / SHA256 `2c5c371754a3b54c797c7b413769ef2536db92cdad7eba3db8185bb88dea7782`**. Aucun dessin ni préparation Chip multi-banques ici ; Gates B/C non testées pour P0h. La Lib installable reste à **96 908 octets**, SHA256 `34f4e3c13f9a079e3e586e50b054b83459bb32bd7c5d15211b55437275e6bf56`.


## M19 P0g — nouvelle lecture privée avant Draw (17/11/2026)

Développement source-only sur `main` : [P0g lecture sécurisée](M19_P0G_CHECKED_READ_GATE_A_2026-11-17.md). Un nouveau point d'entrée BOBS relie l'`identity_check` existant à la lecture d'un objet persistant ; il refuse les banques effacées/rechargées **sans sortie partielle**, conserve la lecture brute pour distinguer inactif/périmé et ne modifie aucune commande publique. **Gate A MC68020 PASS : 52 tests, deux implantations**, [CI 44150293973](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44150293973). Candidate source-only 96 752 octets, SHA256 `e1f8f8c04e24a38651ade50b6878cffb1dd288a766b104fb5c9fa9ae314d9536`; B/C/D de cette candidate non testées. La bibliothèque installable reste la quatre-unités SHA256 `34f4e3c13f9a079e3e586e50b054b83459bb32bd7c5d15211b55437275e6bf56`, l'ASC actif et R84 LAST_GOOD inchangés.


## M19 — nettoyage des sondes cinq unités après Gates B/C (17/11/2026)

**État actif sur `main` :** bibliothèque canonique [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib) revenue à la version **quatre unités fonctionnelles**, **96 908 octets**, SHA256 `34f4e3c13f9a079e3e586e50b054b83459bb32bd7c5d15211b55437275e6bf56`, **85 commandes, 178 entrées AP20**. Seul ASC actif : [`M19_AP20_ISLANDS_01.asc`](../tests/current/M19_AP20_ISLANDS_01.asc). **Gates A/B/C PASS historiques de cette image exacte**, selon les [preuves à quatre unités](M19_AP20_V2_GATES_BC_2026-11-17.md).

**Expérience à cinq unités : Gate A/B/C PASS** pour le scénario dédié `M19_AP20_UNIT5_01.asc`, résultats de deux sondes (`UNIT5_SUM 5222400` et `UNIT5_TAIL 5898757`) et quatre Bobs confirmés par les journaux Runtime (`PRG_STATE 1`) et Compiler (`PRG_STATE -1`). Observation utilisateur : image identique à la précédente, **sans nouvelle capture**. [Rapport, empreintes et limites](M19_AP20_V2_UNIT5_GATES_BC_2026-11-17.md). Les sondes et les 40 Kio ne font plus partie de la bibliothèque installable, car l'unité n'avait aucune autre fonction native utile. La capacité d'ajout d'un cinquième groupe reste démontrée par l'historique et son builder, **mais non présente dans le binaire épuré**.

**`LAST_GOOD` R84 et les archives restent protégés ; aucune promotion.** La prochaine unité native supplémentaire devra être une fonctionnalité réelle et être validée indépendamment. Les sections suivantes constituent des jalons antérieurs et non le statut actuel.


## M19 AP20 V2 — CINQUIÈME UNITÉ NATIVE, GATE A MC68020 PASS (17/11/2026)

**Nouvelle expérience source-only validée sur `main` :** l'unité n°5 est **ajoutée en fin de code AP20**, sans modifier les octets ni les offsets relatifs des **178 entrées existantes** et des quatre unités déjà validées en B/C. La candidate expérimentale fait **138 044 octets**, SHA256 **`967a03f7a955f295f41b9391f8743d6e081305ca96084cd907b9d7603039dbe1`**, avec **87 commandes (dont deux fonctions de diagnostic), 181 entrées AP20 et cinq unités**. Le nouveau bloc est de 41 060 octets, dont une table de **40 Kio effectivement lue** ; son second point d'entrée est à l'offset **41 012 octets (`$A034`)**, au-delà du PC16 signé. Toutes les liaisons PC16 existantes restent identiques, maximum **854 octets**.

**Gate A réelle MC68020 : PASS**, y compris exécution de deux fonctions au travers de BSR.W interpréteur et deux modèles de relocation JSR.L Compiler, sortie `D3/D2`, pile, registres et test négatif sur les données, lors des CI [initiale 44135037050](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44135037050) et [candidate SHA-pinnée 44135445819](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/44135445819). [Rapport et sources](M19_AP20_V2_FIFTH_UNIT_GATE_A_2026-11-17.md). Cette simulation n'est **pas** une compilation AMOS réelle.

**Gates B/C de la candidate à CINQ unités NON TESTÉES :** `dist/AMOSPro_AGA.Lib` reste la candidate à **quatre unités**, 96 908 octets, SHA256 `34f4e3c13f9a079e3e586e50b054b83459bb32bd7c5d15211b55437275e6bf56`, et **l'unique ASC actif `tests/current/M19_AP20_ISLANDS_01.asc` reste inchangé**. Les Gates A/B/C PASS précédentes et la capture de la version compilée concernent **seulement ce banc à quatre unités**. La prochaine bascule vers cinq unités demande une autorisation explicite et la validation avec le vrai Compiler V2. `LAST_GOOD` R84 protégée, Gate D NON TESTÉE, Bobs persistants/Draw/End toujours non validés.

Les sections en dessous sont des checkpoints antérieurs et ne doivent pas faire croire que les Gates B/C de la cinquième unité sont déjà PASS.

## M19 AP20 V2 — VALIDATION RUNTIME / VRAI COMPILER (17/11/2026, dernier statut)

**Gates A, B et C : PASS sur le scénario de dispatch/Blitter `M19_AP20_ISLANDS_01.asc`.** Deux journaux fournis par l'auteur le 17/11/2026 : **Runtime `PRG_STATE 1`, `RESULT 1` / `ERR 0`** et **Compiled `PRG_STATE -1`, `RESULT 1` / `ERR 0`**. Les quatre Bobs, le masque et le clipping gauche/droite passent les assertions dans les deux modes. **L'auteur précise explicitement que la capture d'écran transmise provient de la version COMPILÉE** : preuve visuelle de Gate C seulement. [Rapport d'évidence, hashes des TXT et de l'image](M19_AP20_V2_GATES_BC_2026-11-17.md).

**Candidate inchangée** : `dist/AMOSPro_AGA.Lib`, 96 908 octets, SHA256 `34f4e3c13f9a079e3e586e50b054b83459bb32bd7c5d15211b55437275e6bf56`, 85 commandes / 178 entrées AP20, portée PC16 854 octets, quatre unités natives. **Gate D NON TESTÉE ; ajout d'une cinquième unité, objets Bobs persistants, `Aga Bob Draw` et nettoyage `End` NON VALIDÉS.** Le SHA mentionné dans les TXT est un texte fixe du banc, pas une preuve indépendante du SHA de la copie installée.

**CI :** le test historique `tools/test_opt020_p1e_benchmark_static.py` a été corrigé le 17/11/2026 pour reconnaître la candidate AP20 dans le chemin post-R82, sans comparer l'ancienne R69 à la bibliothèque active. [CI Artifact integrity](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/artifact-integrity.yml) pour vérifier l'état de la campagne. **Pas de promotion de `LAST_GOOD` R84**, pas d'archive ou d'autre branche. P0d reste reconstructible par son builder historique.

**Les paragraphes « Gate B/C en attente » figurant plus bas datent du checkpoint de bascule AVANT la réception des journaux. Le verdict actif est celui indiqué ci-dessus.**

## M19 — AP20 V2 ISLANDS, BIBLIOTHÈQUE DE TEST ACTIVE (17/11/2026)

**Bascule de test expressément autorisée par l'auteur le 17/11/2026** sur `main`, **sans promotion LAST_GOOD**. La bibliothèque canonique unique [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib) est la candidate **AP20 V2 par îlots**, **96 908 octets / SHA256 `34f4e3c13f9a079e3e586e50b054b83459bb32bd7c5d15211b55437275e6bf56`** ; 85 commandes publiques, 178 entrées AP20, quatre unités natives conservées. Source figée P0f SHA `6175705e22ed0c3f52c1ba317b2fad7aaca5af0db507c63a1ed629a724609a45` ; [builder](../tools/build_m19_ap20_islands_in_memory.py) et [rapport](M19_AP20_V2_DISPATCH_ISLANDS_2026-11-16.md). PC16 max **854** au lieu de **32 576** dans P0f. **Gate A MC68020 et CI M19 PASS** ([run 43973879479](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43973879479)), mais acceptation des stubs et unités entrelacés par le **vrai AMOS Compiler V2 NON TESTÉE**.

**Unique programme de validation actif :** [`tests/current/M19_AP20_ISLANDS_01.asc`](../tests/current/M19_AP20_ISLANDS_01.asc), dérivé du test visuel P0d avec quatre Bobs, masque, clipping, Swap, Close. [Préparation WinUAE, journaux et verdicts](../tests/current/README.md). Gates B Runtime et C vrai Compiler (WinUAE 68030/JIT ON) **EN ATTENTE DU TEST UTILISATEUR**, Gate D physique NON TESTÉE. P0d reste disponible dans le commit historique précédent et via [son builder source](../tools/build_m19_p0d_bob_blit_in_memory.py) : **91 300 octets / SHA256 `bc13229fdc38b2420f6680aa000f58e1480d867a53c32fa4290139142eb919be`**, Gates B/C précédemment PASS sur son propre test. **`dist/AMOSPro_AGA_LAST_GOOD.Lib` R84 inchangée** (67 904 octets / SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`). Pas de nouvelle API Draw, ni d'archive, ni de binaire alternatif.

**Critère de décision :** valider d'abord `Prg State 1` et la visibilité des quatre Bobs, puis **`Prg State -1` produit par le vrai Compiler**, avec deux journaux et même SHA installé. Ne pas confondre ce palier de dispatch avec une validation des Bobs persistants/End P0f ni des Sprites matériels.

Les sections P0d/P0e/P0f ci-dessous sont les checkpoints historiques antérieurs à la bascule de test ; elles ne décrivent plus le binaire de travail actif.

## M19 — chantier infrastructure AP20 V2 : dispatch par îlots source-only (16/11/2026)

**Priorité actuelle avant de poursuivre P0e/P0f Draw et les Sprites matériels :** tester une réorganisation durable AP20 V2, sans déplacer les grands blocs natifs. [Rapport technique](M19_AP20_V2_DISPATCH_ISLANDS_2026-11-16.md). Source nouvelle sur `main` : [remappeur](../tools/ap20_v2_island_dispatch.py), [builder](../tools/build_m19_ap20_islands_in_memory.py), [banc MC68020](../tools/test_ap20_v2_island_dispatch.py). **Gate A ciblée MC68020 et workflow M19 complet PASS** ([CI run 43973879479](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43973879479), commit de test `0639440`) ; politique CPU/chemins PASS ([run 43973879253](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43973879253)). Le vrai AMOS Compiler reste une preuve distincte.

**Candidate exclusivement reconstruite en mémoire** depuis P0f SHA `6175705e22ed0c3f52c1ba317b2fad7aaca5af0db507c63a1ed629a724609a45` : **96 908 octets, SHA256 `34f4e3c13f9a079e3e586e50b054b83459bb32bd7c5d15211b55437275e6bf56`**, **85 commandes publiques inchangées**, 178 entrées AP20, quatre unités natives conservées octet pour octet. Portée PC16 maximale **854 octets**, contre **32 576** dans P0f. Les entrées sont déplacées près de leur unité et `GetP` est replacé avant chacune ; cela suppose encore que le vrai Compiler accepte l'entrelacement des entrées et unités. **Gates B/C/D des îlots NON TESTÉES.** Les tests CPU ne simulent que l'accès au point d'entrée et la relocation, pas tout le code graphique.

**Protection stricte :** `dist/AMOSPro_AGA.Lib` reste **P0d** (91 300 octets, SHA256 `bc13229fdc38b2420f6680aa000f58e1480d867a53c32fa4290139142eb919be`), `tests/current/M19_P0D_BOB_BLIT_01.asc` unique et inchangé, `LAST_GOOD` R84 protégée. **Aucune bascule ni promotion autorisée par ce travail source-only.** La prochaine décision doit porter sur un test spécifique de compatibilité Runtime et vrai AMOS Compiler après autorisation de bascule du binaire unique et de son ASC ; ne pas déclarer l'architecture pérenne avant cette preuve.

## M19 P0f — banque AGBO figée par Bob, Set relié : Gate A MC68020 PASS (16/11/2026)

**Nouveau palier source-only sur `main` :** `Aga Bob N,X,Y,I` (uniquement dans la candidate en mémoire) capture désormais **l'adresse payload, la génération AGBO, la liste de banques AMOS et la taille** au moment de la création de chaque objet ; un helper privé `identity_check` vérifie par **`Bnk.GetAdr`** la banque réelle, même lorsque la sélection courante a changé. Le registre de 64 objets P0e reste octet pour octet identique ; 64 cachets de 16 octets sont ajoutés dans AGA. L'enregistrement **capture d'abord, publie l'objet ensuite, publie le cachet en dernier**, sans modifier l'ancien objet si validation ou insertion refusée. **Aucune nouvelle copie Chip ni Swap.**

**Gate A native PASS :** [50 tests](../tools/test_m19_p0f_bank_stamp_native.py) d'identité de banque, [44 tests](../tools/test_m19_p0f_object_identity_native.py) transactionnels et [40 tests](../tools/test_m19_p0f_public_bound_native.py) du vrai wrapper AMOS, sous MC68020 en deux implantations simulées ; [CI M19](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43971958606). Builder final [`tools/build_m19_p0f_public_bound_in_memory.py`](../tools/build_m19_p0f_public_bound_in_memory.py) : **96 744 octets / SHA256 `6175705e22ed0c3f52c1ba317b2fad7aaca5af0db507c63a1ed629a724609a45`**, **85 commandes/95 entrées AP20**, **PC16 max 32 576, marge 190**, groupe AGA 61 604 sous la limite. **Deux octets de ciblage BOBS modifiés par variante source** ; le chemin P0e original et la P0d active restent inchangés. [Rapport complet](M19_P0F_BANK_IDENTITY_GATE_A_2026-11-16.md).

**À faire :** `Aga Bob Draw` doit distinguer objets inactifs vs banque périmée, prévalider tous les objets, réutiliser Safe/Chip/Blitter sans créer de banque ni Swap. Le contrôle identifie pointeur+génération mais **pas ABA avec même adresse et même génération** ; garantir l'époque d'allocation si exigée. Le reset `Aga Screen Close` P0e efface les objets mais pas encore les 64 cachets ; `End` doit être raccordé **sans hook concurrent** avec `program_end_arm/bridge` P0d. **P0f Gates B/C/D NON TESTÉES. Ne pas livrer la .Lib P0f avant la Gate A du Draw et de End et une autorisation distincte de bascule.**

**Protections inchangées :** `dist/AMOSPro_AGA.Lib` reste **P0d** (91 300 octets, SHA256 `bc13229fdc38b2420f6680aa000f58e1480d867a53c32fa4290139142eb919be`), `tests/current/M19_P0D_BOB_BLIT_01.asc` toujours seul, `LAST_GOOD` R84 préservée. Les sections P0e qui suivent sont des jalons historiques, non le statut actuel.

## M19 P0e — groupe AP20 réparti et Close reset : Gates A MC68020 PASS (16/11/2026)

**Le problème PC16 est résolu pour le palier `Aga Bob N,X,Y,I` + `Aga Bob Off N`.** La candidate expérimentale est **source-only**, construite en mémoire, **non installée**. Déplacement du gros pont 470 octets du groupe BOBS vers le groupe AGA, après le registre 64 objets (2 332 octets) ; BOBS conserve un relais de 332 octets, puis un nouveau wrapper Screen Close de 24 octets. Les anciens groupes natifs P0d, ses 83 commandes, son dessin Safe/Chip/Blitter et son ABI sont conservés **octet pour octet en préfixe**. La distance interpréteur RBSR maximale est **32 576**, marge **190 octets** (contre 32 760, marge 6 avant répartition).

**Candidate mémoire source vérifiée : 94 532 octets / SHA256 `8185ae2d056da209a88c0b91e315d1cbb97acabadf7b55352e8cd7a348c1b207`** ; **85 commandes / 95 entrées AP20**. Builders : [`tools/build_m19_p0e_split_public_in_memory.py`](../tools/build_m19_p0e_split_public_in_memory.py) et [`tools/build_m19_p0e_split_close_in_memory.py`](../tools/build_m19_p0e_split_close_in_memory.py). [Gate A pont native PASS 56 cas](../tools/test_m19_p0e_split_bridge_gate_a.py) ; [Gate A reset avant original Screen Close PASS 16 cas](../tools/test_m19_p0e_split_close_gate_a.py), deux implantations MC68020 avec vraie initialisation et vraie fermeture natives AGA, services OS simulés. [CI M19 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43969689292). **Ce PASS n'est PAS un essai WinUAE ni un vrai exécutable AMOS Compiler.** [Rapport complet](M19_P0E_SPLIT_AP20_CLOSE_GATE_A_2026-11-16.md).

**À faire impérativement avant toute candidate P0e installable :**
- `Aga Bob Draw` : itération des objets 1..64, partage d'images Chip sans recopie, *banque source de chaque objet* (pas celle sélectionnée par le programme courant), Blitter vers le back buffer Safe P0d, clipping/masque, aucun Swap implicite.
- Stocker l'**identité/génération de la banque source** lors de `Aga Bob` (la sixième Long du slot est actuellement réservée) puis refuser tout `Erase/Load` périmé. Ne jamais recréer une banque absente pendant Draw. Cette absence de verrou d'identité est un blocage de sûreté, **pas une option de confort**.
- Reset au callback `End` **sans conflit avec les hooks d'End déjà armés par P0d**, ni régression de la commande publique P0d `Aga Bob Blit`.
- Nouvelle Gate A du moteur complet et de chaque nouvelle entrée AP20 (marge actuelle seulement 190 octets), avant **demande séparée d'autorisation de bascule `.Lib`/ASC** ; Gates B Runtime, C véritable Compiler et D matériel indépendantes.

**Protections :** `dist/AMOSPro_AGA.Lib` **P0d inchangée** (91 300 octets, SHA256 `bc13229fdc38b2420f6680aa000f58e1480d867a53c32fa4290139142eb919be`), son seul ASC `tests/current/M19_P0D_BOB_BLIT_01.asc` inchangé, `dist/AMOSPro_AGA_LAST_GOOD.Lib` R84 intacte. Les sections précédentes ci-dessous sont des checkpoints historiques ; elles peuvent contenir une ancienne contrainte PC16 ou un ancien état sans Close reset.

## M19 P0e — wrappers publics Set/Off Gate A, réserve PC16 épuisée (16/11/2026)

**Dernier palier sur `main` :** les deux nouveaux tokens expérimentaux **`Aga Bob N,X,Y,I`** et **`Aga Bob Off N`** ont été ajoutés **uniquement à un constructeur de bibliothèque en mémoire**, depuis la source exacte du pont P0e (sha `f49037880fe75a3314364642336b3e5fb8f9e7854214cc1a23049fbc1becd0de`). [Wrappers natifs MC68020](../tools/m19_p0e_public_object_ops_emit.py), [builder AP20 V2](../tools/build_m19_p0e_public_object_ops_in_memory.py), [tests CPU020/ABI](../tools/test_m19_p0e_public_object_ops_gate_a.py) et [rapport détaillé](M19_P0E_PUBLIC_OBJECT_OPS_GATE_A_2026-11-16.md). **Gate A PASS : 48 contrôles** natifs des wrappers publics et deux placements mémoire, plus les 60 contrôles préexistants du pont, tokens/GetP/HUNK/Compiler V2 statiques vérifiés. Les services Amiga/WinUAE ne sont pas exécutés ; **B/C P0e NON TESTÉES**. `Aga Bob Draw` et l'effacement des objets lors de `Close/End` **ne sont PAS implémentés**.

**Candidate privée non installée :** **94 232 octets, SHA256 `a1aab227dd8c1e19be88f11878513f341edfc92bf19f33520a029625a3827969`**, **85 commandes / 95 entrées AP20**, +38 octets natifs BOBS. **RBSR PC16 maximal 32 760, marge seulement 6 octets**. Le stub **n°0**, spécial/ancien, est la contrainte dominante ; on ne peut pas le déplacer librement. [Banc négatif Draw](../tools/test_m19_p0e_pc16_draw_rejection.py) : l'ajout naïf d'un troisième stub de seulement huit octets ferait **32 768**, dépassement signé et refus ; ce contrôle structurel empêche les ajouts non sûrs. **Prochain travail : redistribuer les unités natives AP20 pour récupérer de la portée depuis le stub 0, avant tout nouveau token**. En particulier déplacer/compactifier le pont privé BOBS, voire le faire résider dans le groupe AGA via une ancre validée et un petit trampoline ; conserver source/ABI/End/Close et tester les deux modes. Pas de simple `append` supplémentaire au groupe BOBS.

**Priorités après restructuration :** écrire `Aga Bob Draw` (objets 1..64, banques historiques distinctes, sélection/restauration contrôlée, staging Chip sûr après Erase/Load, Blitter P0d Safe/masque/clipping, **sans Swap implicite**) ; intégrer `object_reset` à la fermeture écran et au callback End **avant** destruction de l'AGA State ; nouvelle Gate A complète avant toute demande de bascule candidate installable. L'actuelle sélection de banque P0d est privée et sa revalidation reste nécessaire. Ne pas confondre les wrappers PASS avec un moteur de Bobs persistants livré.

**Protection maintenue :** seule `dist/AMOSPro_AGA.Lib` **P0d** (91 300 octets, SHA256 `bc13229fdc38b2420f6680aa000f58e1480d867a53c32fa4290139142eb919be`) reste installable, avec ses Gates B/C utilisateur PASS. `tests/current/M19_P0D_BOB_BLIT_01.asc` est toujours le seul ASC actif ; `dist/AMOSPro_AGA_LAST_GOOD.Lib` R84 jamais modifiée. Les sections ci-dessous sont des jalons historiques.

## M19 P0e — pont BOBS-AGA source-only, Gate A MC68020 PASS (16/11/2026)

**Pont de relocation V2 développé sur `main` et testé**, toujours **sans nouvelle bibliothèque installée**. [Émetteur](../tools/m19_p0e_v2_object_bridge_emit.py) : **502 octets natifs MC68020 ajoutés en mémoire au groupe BOBS**, cinq entrées privées (`put_selected`, `put`, `off`, `read`, `reset`). La variante `put_selected` lit **le vrai `bank_active_state` BOBS** sous garde CPU, conserve le numéro de banque dans un objet P0e stocké côté AGA ; les autres entrées utilisent l'ABI du registre de 64 Bobs. Le pont obtient la base native AGA via **`A5+$1C8`** (initialisation AGA réelle), vérifie `State-$168` signature End, `State+56130` code P0e, `TypeOfMem` sur les pointeurs et les 16 octets de la signature P0e, avant `JSR` dans la seconde unité. Aucune adresse absolue imposée et aucun Swap/DMA.

**[Gate A MC68020 du pont PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43966602587)** : **60 contrôles** natifs, **vraie initialisation AGA source-pinnée exécutée** et BOBS/AGA placés séparément en deux implantations simulant interpréteur/Compiler. Refus : CPU<020, propriétaire A5 étranger, banque nulle, état écran fermé, cible/signature altérée, pointeur non mappé, sauvegarde ABI/stack et absence de mutation après échec. Les services OS restent simulés : **pas de Gate B/C du nouveau pont**. [Builder mémoire](../tools/build_m19_p0e_v2_bridge_in_memory.py) source exact : **94 144 octets SHA256 `f49037880fe75a3314364642336b3e5fb8f9e7854214cc1a23049fbc1becd0de`**, **83 commandes et 93 entrées AP20 inchangées**, groupe BOBS 23 614, AGA 58 912, et **PC16 maximal 32 698 (seulement 68 octets sous limite de contrôle 32 766)**. [Rapport détaillé et blocages](M19_P0E_V2_CROSS_UNIT_BRIDGE_GATE_A_2026-11-16.md).

**Prochaine étape (pas encore autorisée en livraison installable) :** créer une structure AP20 V2 permettant plusieurs **nouveaux tokens publics** sans dépasser PC16 ; `Aga Bob N,X,Y,I` appellera le pont vers l'objet avec banque sélectionnée ; `Aga Bob Off N` le désactivera ; `Aga Bob Draw` parcourra 1..64 et réutilisera **P0d Safe/Chip/Blitter**, sans Swap implicite. Ajouter au **vrai Close/End** le reset d'objets AVANT destruction de AGA State ; vérifier `Erase/Load` et l'identité de banque avant le rendu. Nouvelle Gate A de candidate complète requise **avant demande de bascule .Lib/ASC**. Toutes les mentions plus anciennes d'un « pont manquant » ci-dessous sont des checkpoints historiques.

**Protections :** `dist/AMOSPro_AGA.Lib` **P0d toujours active** (91 300 octets, SHA256 `bc13229fdc38b2420f6680aa000f58e1480d867a53c32fa4290139142eb919be`), **Gates A/B/C P0d PASS**, le seul ASC `tests/current/M19_P0D_BOB_BLIT_01.asc` inchangé et `LAST_GOOD` R84 intacte. Aucune promotion ni autre branche.

## M19 P0e — registre privé des Bobs persistants : Gate A MC68020 PASS (16/11/2026)

**Cible active toujours P0d**, `dist/AMOSPro_AGA.Lib` (91 300 octets, SHA256 `bc13229fdc38b2420f6680aa000f58e1480d867a53c32fa4290139142eb919be`), seul ASC `tests/current/M19_P0D_BOB_BLIT_01.asc`, R84 `LAST_GOOD` intacte. Les **Gates B/C P0d sont désormais PASS** selon deux fichiers TXT reçus directement (`PRG_STATE=1` et `-1`, `RESULT=1`, `ERR=0`) **et confirmation visuelle explicite de l'auteur** des quatre Bobs, masque et clipping. [Preuves et limites](M19_P0D_GATES_BC_2026-11-16.md) : aucune capture jointe ni SHA indépendant de la copie installée ; Gate D physique NON TESTÉE.

**Nouveau travail P0e livré sur `main` — source-only privé, non installé :** [`tools/m19_p0e_object_table_emit.py`](../tools/m19_p0e_object_table_emit.py) gère **64 objets** indexés, banque/image/X/Y/actif, ordre par ID, réutilisation de la même image, Off, relecture et reset ; **2 332 octets natifs MC68020**, pas de nouvelle banque AMOS, pas de copie Chip, pas de DMA. [Gate A CPU020 PASS : 316 cas / deux placements](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43964286301) avec contrôle ABI, propriétaires A5, bornes, Off, reset, CPU refusé. [Builder source P0e](../tools/build_m19_p0e_object_table_in_memory.py) **Gate A AP20 PASS** : ajout privé en fin de groupe AGA V2 92, groupe 58 912 octets (limite 65 534), candidate **en mémoire uniquement 93 632 octets / SHA256 `588345837105bdade12f8ab289b8a46f22cd1be5f9a14c8f88ca9f2220e28790`**, table P0d 83 commandes/93 entrées inchangée ; déplacement RBSR max 32 196 identique. [CI AP20](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43964566218). **Aucun token `Aga Bob`, `Aga Bob Off` ou `Aga Bob Draw` n'a été installé.**

**Prochaine étape technique :** établir et tester un pont de relocation sûr entre le registre P0e du groupe AGA et le registre de banque sélectionnée/staging/painter P0d du groupe BOBS ; l'objectif public reste `Aga Bob N,X,Y,I` (banque source capturée à la création), `Aga Bob Off N`, puis `Aga Bob Draw` (tous les objets actifs dans le back buffer après restauration du fond par l'application, aucun Swap implicite). **Ne pas ajouter les nouveaux objets dans BOBS** : marge PC16 existante de seulement 570 octets. Inspecter l'ancre source-validée du callback End AGA sans l'utiliser avant preuve CPU/Compiler. À implémenter et soumettre à Gate A complète **avant toute nouvelle autorisation de bascule .Lib/ASC**. Rapport détaillé : [`docs/M19_P0E_OBJECTS_GATE_A_2026-11-16.md`](M19_P0E_OBJECTS_GATE_A_2026-11-16.md).

## M19 P0d — candidate installable active pour Gates B et C (bascule autorisée le 16/11/2026)

**Bascule P0c → P0d expressément autorisée par l'auteur**, sur `main`. Seule bibliothèque de campagne : [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib), **91 300 octets**, SHA256 `bc13229fdc38b2420f6680aa000f58e1480d867a53c32fa4290139142eb919be`, **83 commandes / 93 entrées AP20**, reconstruite octet pour octet par [`tools/build_m19_p0d_bob_blit_in_memory.py`](../tools/build_m19_p0d_bob_blit_in_memory.py) depuis la base P0c source-vérifiée. Seul ASC actif : [`tests/current/M19_P0D_BOB_BLIT_01.asc`](../tests/current/M19_P0D_BOB_BLIT_01.asc). L'ancien ASC P0c demeure dans l'historique Git sans duplication ni archivage forcé ; son code est remplacé uniquement dans `tests/current/`.

**Première fonction publique :** `_OK=Aga Bob Blit(_I,_X,_Y)` (image AGBO de la banque choisie, préparation Chip paresseuse au premier appel, masque indépendant, vrai back buffer AGA Safe, Blitter/WaitBlit, aucun Swap implicite, callback End armé et synchronisé). **Ce n'est pas encore l'API des objets Bob persistants.**

**Statuts : Gate A native MC68020 PASS (108 scénarios publics, API/ABI et code réel exécuté sous Unicorn, OS/graphics/DMA simulés)** ; préflight ASC strict PASS ; **Gate B Runtime WinUAE NON TESTÉE ; Gate C réel AMOS Compiler NON TESTÉE ; Gate D physique NON TESTÉE**. [Rapport et provenance](M19_P0D_PUBLIC_BOB_BLIT_GATE_A_2026-11-16.md) · [protocole d'installation et contrôle visuel](../tests/current/README.md). Tester WinUAE AGA PAL 68030/JIT ON, installer et vérifier SHA du fichier réel en `APSystem`, puis import dans un programme vide via `Project → Merge ASCII`, exécuter Runtime `PRG_STATE 1` et Compiler `PRG_STATE -1`, observer quatre Bobs/clipping, lire `RAM:M19_P0D_RUNTIME.TXT` et `RAM:M19_P0D_COMPILED.TXT`.

**Protections :** `dist/AMOSPro_AGA_LAST_GOOD.Lib` R84 67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d` **strictement inchangée** ; ni promotion, ni release, ni autre dépôt ou branche. P0c Gates B/C historiques valent uniquement pour le test Screen Close de P0c. **Toutes les sections plus anciennes ci-dessous (P0d source-only / P0c active) sont des checkpoints historiques, non le statut installable actuel.**


## M19 P0d — premier Bob public AP20/MC68020 Gate A PASS (16/11/2026)

**Nouveau jalon sur `main`, SOURCE-ONLY :** fonction expérimentale `_OK=Aga Bob Blit(_I,_X,_Y)`, **premier Bob immédiat** sur le back buffer AGA avec `Aga Swap` strictement explicite. L'objet Bob persistant `Aga Bob N,X,Y,I` du contrat fonctionnel **n'est pas encore développé**. La sélection `Aga Bob Bank N` accepte toujours une banque vide ; à la première fonction `Aga Bob Blit`, le wrapper [source MC68020](../tools/m19_p0d_public_blit_emit.py) prépare la banque AGBO en Chip après vérification, arme le callback P0c `End`, réutilise les données aux appels suivants, reconstruit après changement de génération et lance [le pont Safe/Blitter P0d](../tools/m19_p0d_safe_bank_blit_emit.py). **Écart assumé du contrat cible :** préparation initiale différée au premier dessin, et non dès la sélection de banque, afin de préserver le cas création de banque vide ; à évaluer pour la future API de préparation anticipée.

**[Gate A publique CPU020 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43959009697) :** **108 scénarios** du wrapper public natif + ABI AMOS (3 paramètres numériques, `A3` avancé de 8), `End` armé, 2 banques, profondeur 1/4/8, masques, clipping, restaging, Safe, refus sans Double Buffer/CPU 020. Régressions privées : 720+90+84 scénarios. [Politique CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43959010076). Tous les appels OS/graphismes et DMA sont **simulés dans les Gates A**. [ASC de conception](../tests/design/M19_P0D_BOB_BLIT_01_UNVALIDATED.asc) **préflight strict PASS**, pas activé et sans test WinUAE/Compiler.

**Candidate AP20 V2 uniquement en mémoire** par [builder P0d source-backed](../tools/build_m19_p0d_bob_blit_in_memory.py) : **91 300 octets**, SHA256 `bc13229fdc38b2420f6680aa000f58e1480d867a53c32fa4290139142eb919be`, **83 commandes, 93 entrées**, fonction `aga bob blit` index **88**, BOBS groupe **91**, entrée native **22 688**, ancien groupe AGA conservé au nouveau numéro 92. **Marge RBSR signée faible : déplacement maximal 32 196** ; ne pas poursuivre par ajout aveugle d'autres fonctions au même groupe. Rapport complet : [`docs/M19_P0D_PUBLIC_BOB_BLIT_GATE_A_2026-11-16.md`](M19_P0D_PUBLIC_BOB_BLIT_GATE_A_2026-11-16.md).

**Prochaine étape :** obtenir **autorisation explicite de bascule** P0c→P0d dans `dist/AMOSPro_AGA.Lib` et du seul ASC `tests/current/` **après** Gate A ; ensuite WinUAE **B Runtime** et **C vrai Compiler** avec banc visuel autonome et logs. **Aucune bascule ni promotion faite.** Canonique actuel P0c : 87 020 octets, SHA256 `277802d4aefbe007b86cb8a4dbb9f0703f3a24014971a1824ba38f82d7d7b51a` ; `tests/current/M19_P0C_SCREEN_CLOSE_BRIDGE_01.asc` inchangé ; `dist/AMOSPro_AGA_LAST_GOOD.Lib` R84 intacte. Les sections P0d précédentes ci-dessous sont les checkpoints du moteur privé avant ce wrapper public.

## M19 P0d — image AGBO réelle préparée → back buffer AGA Safe → Blitter : Gate A privée PASS (16/11/2026)

**État exact sur `main` :** trois nouveaux composants sources natifs **MC68020 minimum**, tous **privés et non intégrés à la .Lib installable** :

- [Résolveur image AGBO → allocation Chip P0c](../tools/m19_p0d_bank_image_resolve_emit.py) : valide par `registry_lookup_entry` la banque AMOS sélectionnée, l'identité/génération AGBO et les bornes de l'image/masque avant de produire un descripteur de 36 octets. **988 octets** natifs append-only ; [90 scénarios CPU020 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43953867237) sur deux placements du code, incluant banque modifiée, invalide ou non sélectionnée, opaque et masquée.
- [Peintre Chip → graphics.library Blitter](../tools/m19_p0d_private_blit_emit.py) : maintenant **2 214 octets** ; [720 scénarios pixel-exacts + 4 refus PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43954837037) en 1/4/8 plans, largeurs 1/17/31/32/37, pixels non alignés, masques indépendants. **Correctif nécessaire issu du banc intégré : clipping selon la largeur/hauteur logiques de l'écran, non `BitMap.BytesPerRow*8` qui inclut le padding**. Dimensions logiques passées par A3, validées contre les dimensions physiques ; A3 préservé par l'appelant.
- [Pont Safe / buffer inactif → peintre](../tools/m19_p0d_safe_bank_blit_emit.py) : **664 octets** de wrapper ; [84 scénarios CPU020 intégrés PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43954837037), écran 65 pixels avec stride physique 96, toutes géométries, deux placements V2 simulés, les deux orientations du double buffer, SafePort prêt ou indisponible, masque, absence de Swap implicite et fermeture P0c. Lit **l'état AGA réel `A5+0x1C8`**, `State+32` DBState et le `ScreenBuffer.sb_BitMap` opposé au front, après contrôle de `Safe`. Utilise `GetMsg` non bloquant, **aucun `ReplyMsg`, WaitPort ou `Aga Swap`**.

**[CI complète M19 Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43954837037)** et [politique CPU/chemins PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43954837048). Les trois bancs exécutent réellement les instructions 68020 sous Unicorn, mais **AMOS/Exec/Intuition/graphics et les effets DMA sont simulés**. Pas de preuve d'exécution WinUAE Runtime (Gate B), véritable AMOS Compiler (Gate C) ou Amiga physique (Gate D) pour le nouveau rendu. La Gate A du **préfixe P0c installé** reste indépendante de la Gate A des nouveaux appendices privés.

**Blocage avant un Bob visible depuis AMOS :** aucun token public ne déclenche encore le `registry_prepare_entry`, `program_end_arm_entry` puis `safe_bank_blit_entry`. La sélection publique actuelle `Aga Bob Bank N` gère seulement métadonnées et banque ; elle ne prépare pas encore Chip. Une intégration AP20 / Compiler V2 avec signature d'API **à valider spécifiquement** est nécessaire, suivie d'une Gate A de **l'ensemble exact candidat** et d'une bascule explicitement autorisée de la seule `dist/AMOSPro_AGA.Lib` et du seul ASC `tests/current/` avant Gates B/C. Pas de nouveau binaire alternatif ni artefact CI installable.

**Protections :** `dist/AMOSPro_AGA.Lib` P0c **87 020 octets, SHA256 `277802d4aefbe007b86cb8a4dbb9f0703f3a24014971a1824ba38f82d7d7b51a`**, `tests/current/M19_P0C_SCREEN_CLOSE_BRIDGE_01.asc` et `dist/AMOSPro_AGA_LAST_GOOD.Lib` R84 sont inchangés. Aucun nouveau `.asc` actif, aucune promotion, aucun dépôt/branche supplémentaire. La section P0d suivante documente le premier peintre **20104 octets avant correction du clipping** : elle est conservée comme checkpoint historique, pas comme état du noyau courant.

## M19 P0d — premier noyau Blitter Bob AGA privé : Gate A MC68020 PASS (16/11/2026)

**Source-only sur `main`** : [`tools/m19_p0d_private_blit_emit.py`](../tools/m19_p0d_private_blit_emit.py) construit un noyau privé de dessin **2 0104 octets, MC68020 minimum**, sans token AP20, sans nouvelle `.Lib`, sans ASC supplémentaire. [Banc natif](../tools/test_m19_p0d_private_blit_native.py) : **720 scénarios pixel-exacts** (profondeurs 1/4/8, largeurs 1/17/31/32/37, masques transparence index 0/non nul ou opaque, clipping, deux placements du code) + **4 refus** (source Fast, profondeur incompatible, stride invalide, CPU sans AFF_68020). [CI ciblée complète PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43952569895), incluant le noyau sous Unicorn MC68020 et le garde ABI. Les services Exec/graphics et les transferts Blitter sont **simulés** : cette Gate A ne valide ni le DMA réel, ni WinUAE, ni le Compiler.

**Contrat privé du peintre :** source AGBO planaire *déjà préparée en vraie Chip par P0c*, masque 1 bit indépendant, BitMap back **déjà sécurisé par Safe**, `BltBitMapRastPort` opaque ou `BltMaskBitMapRastPort` masqué, `WaitBlit` avant retour, aucun `Aga Swap` automatique. Le noyau refuse les profondeurs source/écran différentes et ne gère pas le buffer, la sélection d'image, l'identité/génération de banque, les objets persistants ou la récupération des notifications Safe. **Un appelant natif vérifié doit encore le relier au registre P0c et au vrai back buffer AGA**, avec contrôle intégral des plages source/masque et de leur propriété avant DMA. Ne pas présenter ce noyau privé comme un Bob déjà affichable par une commande AMOS.

**Prochaine action :** auditer le chemin `Aga Bob Bank` existant et l'ABI AP20, puis intégrer une préparation Chip déclenchée en contexte public et un rendu Bob unique dans le back buffer sûr. Passer Gate A **sur le candidat complet** avant de demander une bascule explicitement autorisée de `dist/AMOSPro_AGA.Lib` et du seul ASC actif. Tests réels Gates B/C uniquement après cette bascule. **P0c 87 020 octets / SHA256 `277802d4aefbe007b86cb8a4dbb9f0703f3a24014971a1824ba38f82d7d7b51a`**, `tests/current/M19_P0C_SCREEN_CLOSE_BRIDGE_01.asc`, et R84 `LAST_GOOD` restent inchangés ; aucune promotion, pas d'archive, ni de nouveau binaire.

## M19 P0c — journaux Gates B et C PASS (16/11/2026)

Deux fichiers transmis par l'auteur : **`M19_P0C_RUNTIME.TXT`** (`PRG_STATE 1`) et **`M19_P0C_COMPILED.TXT`** (`PRG_STATE -1`). Dans **les deux** : `RESULT 1`, `ERR 0`, `VERDICT PASS` et `CLOSE_FIRST`, `CLOSE_WITH_DB`, `CLOSE_REOPEN` à **1**. **Gate A MC68020 PASS ; Gate B Runtime et Gate C Compiler PASS selon ces journaux** pour les trois séquences de fermeture. [Preuves, SHA256 des deux TXT et limites](M19_P0C_GATES_BC_2026-11-16.md).

Bibliothèque de travail **inchangée** : `dist/AMOSPro_AGA.Lib` P0c, **87 020 octets**, SHA256 `277802d4aefbe007b86cb8a4dbb9f0703f3a24014971a1824ba38f82d7d7b51a` ; seul ASC `tests/current/M19_P0C_SCREEN_CLOSE_BRIDGE_01.asc` **inchangé**. Les TXT n'attestent ni l'empreinte de la copie installée dans WinUAE, ni les captures/CPU/JIT/ligne d'écran, ni le retour après dernier `End`. Callback End privé, interpréteur strict et Gate D **NON TESTÉS**. `LAST_GOOD` R84 intacte, aucune promotion. **Les sections antérieures ci-dessous sont des checkpoints historiques.**

## M19 P0c — CANDIDATE ACTIVE pour Gates B/C (autorisation du 16/11/2026)

**Bascule autorisée sur `main`** : binaire unique [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib), **87 020 octets**, SHA256 `277802d4aefbe007b86cb8a4dbb9f0703f3a24014971a1824ba38f82d7d7b51a` ; **104 commandes / 92 entrées AP20**, source [builder P0c](../tools/build_m19_p0c_screen_close_in_memory.py) dérivée du P0b figé. **Seul ASC actif** : [`tests/current/M19_P0C_SCREEN_CLOSE_BRIDGE_01.asc`](../tests/current/M19_P0C_SCREEN_CLOSE_BRIDGE_01.asc) ; son design reste inchangé. Gate A native MC68020 PASS ; Gates B Runtime WinUAE et C vrai AMOS Compiler **NON TESTÉES**, Gate D NON TESTÉE. CPU 68030/JIT ON pour essais fonctionnels. **Aucune promotion `LAST_GOOD`** (R84 SHA inchangé), ni publication/ZIP/artefact CI. Le test actif P0b quitte `tests/current/` et reste accessible par Git, sans archivage forcé.

**Actions :** installer la Lib canonique dans le slot AGA d'AMOS, redémarrer, importer l'ASC par `Project → Merge ASCII`, exécuter Runtime puis Compiler et recueillir deux journaux distincts. [Protocole complet](M19_P0C_GATES_BC_WINUAE_PREPARATION_2026-11-16.md). **Les sections P0c/P0b qui suivent sont des checkpoints historiques antérieurs à cette bascule**, et ne désignent plus la candidate ou l'ASC actif.



## M19 P0c — Screen Close public + callback End privé : Gate A MC68020 PASS (16/11/2026)

**CORRECTIF DE DISTRIBUTION (16/11/2026) :** ne plus distribuer P0c par l'artefact CI `M19_P0C_CLOSE_EXPERIMENT_GATE_A_UNINSTALLED`, ni l'exécuter directement depuis `tests/design/`. La règle est **une seule Lib dans `dist/AMOSPro_AGA.Lib` et un seul ASC dans `tests/current/` sur `main`**, uniquement après autorisation explicite du remplacement de P0b. Le workflow conserve les vérifications Gate A **en mémoire** sans exporter de `.Lib`. P0b, son test actif et `LAST_GOOD` restent inchangés ; **Gates B/C P0c en attente**. [Consignes à jour](M19_P0C_GATES_BC_WINUAE_PREPARATION_2026-11-16.md).

**Nouveau candidat expérimental source-only (NON INSTALLÉ dans `dist/`)** : [builder AP20 V2](../tools/build_m19_p0c_screen_close_in_memory.py), **87 020 octets**, SHA256 `277802d4aefbe007b86cb8a4dbb9f0703f3a24014971a1824ba38f82d7d7b51a`, 104 commandes, 92 entrées AP20. Seuls le stub public `Aga Screen Close` (token 8) et le groupe BOBS 90 append-only changent ; groupe AGA 91 et API P0b restent intacts. Le vrai AGA Init, la vraie routine Screen Close et le vrai callback AMOS End sont exécutés sous Unicorn MC68020 avec services OS mockés. Pont `A5+0x1C8` → AGA State → ancienne routine Close (`+0x638`) sans BSR.W inter-unités ; libération Chip via `WaitBlit` **avant** l'ancienne fermeture. [Source Screen Close](../tools/m19_p0c_screen_close_bridge_emit.py) et [source End privé](../tools/m19_p0c_program_end_bridge_emit.py).

**[CI Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43925480841) :** 38 scénarios réel Close, 54 scénarios End privé, 42 preclose, 64 registre, 120 AGBO/Chip, 64 Chip, 116 P0b ; [ASC de design préflight PASS](../tests/design/M19_P0C_SCREEN_CLOSE_BRIDGE_01_UNVALIDATED.asc). [Rapport de Gate A](M19_P0C_SCREEN_CLOSE_BRIDGE_GATE_A_2026-11-16.md). L'artefact `M19_P0C_CLOSE_EXPERIMENT_GATE_A_UNINSTALLED` produit par cette **ancienne exécution** est une preuve historique ; il ne constitue pas un canal de distribution autorisé et les futurs runs n'en produisent plus.

**Verrou maintenu :** le callback `End` n'est armé que par l'entrée **privée** `program_end_arm_entry`, après staging Chip ; les commandes AMOS P0b ne préparent pas de Chip Bob et **ne l'appellent pas**. Il n'existe toujours pas de véritable rendu Bob ni de commande publique staging. **Gate B Runtime et Gate C Compiler P0c NON TESTÉES** ; aucune affirmation de fonctionnement de la Lib installée. Le test de design reste NON ACTIF ; ne lancer aucune Gate B/C P0c avant une bascule explicitement autorisée de la bibliothèque et de l'unique ASC courant. `dist/AMOSPro_AGA.Lib` P0b (104 376 octets) et R84 `LAST_GOOD` inchangées.

## M19 P0c — garde de pré-fermeture AGA natif, Gate A privée PASS (16/11/2026)

**Nouvelle source native MC68020 :** [`tools/m19_p0c_screen_preclose_emit.py`](../tools/m19_p0c_screen_preclose_emit.py), émetteur **source-only**, append-only sur le [registre P0c](../tools/m19_p0c_bank_registry_emit.py). Il ajoute `screen_preclose_entry` : vérification CPU/état, récupération de la base graphique **depuis `A5+0x1C8` → `State+8`** (et non le A4 du caller), contrôle de l'adresse de l'état, nettoyage des contextes Chip via `registry_close_entry`. Si le nettoyage échoue, il retourne **0 sans fermer l'écran** et sans écraser les allocations. Si le registre est vide, la fermeture répétée retourne **1**. **Le vrai `CloseWindow`/`CloseScreen` n'est jamais exécuté par cette entrée privée.**

**[CI Gate A privée PASS — 42 scénarios MC68020](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43920983278)** ([test](../tools/test_m19_p0c_screen_preclose_native.py)), unité BOBS privée **11 294 octets**, préfixes natifs P0b/P0c immuables. En régression dans la même CI : **64 PASS** registre, **120 PASS** AGBO/Chip, **116 PASS** API P0b, politique CPU/livraison séparée. Erreur initiale corrigée : une adresse temporaire `State+8` était prise à tort pour `GfxBase` en l'absence de celui-ci ; une variable de frame distincte évite tout appel `WaitBlit` sur ce faux pointeur.

**Point de liaison précisément identifié (non résolu)** : le token AP20 **`Aga Screen Close` est n°8, ciblant le groupe AGA V2 n°91, offset 2008**. Le registre BOBS est dans le groupe n°90. Le source `src/R88/*AGA_NATIVE.s` n'est qu'une **restauration mnémotechnique partielle d'audit** : interdit de l'utiliser pour patcher le vrai code de production. Le module AGA R88 comporte **56 580 octets de natif**, donc un simple `BSR.W` depuis BOBS n'est pas une solution à supposer. **Aucun hook automatique n'a été installé** sur la véritable commande de fermeture ni sur l'**End AMOS**. La fermeture du test est un modèle d'ordre d'appels et **non** l'exécution du Close historique réel.

**Suite bloquante :** retrouver/construire une liaison **source-auditée** entre le groupe AGA et l'entrée privée BOBS, avec contexte `GfxBase` vivant, et tester sur le *même candidat exact* l'entrée publique `Aga Screen Close`, le cleanup de sortie du programme et les relocations V2, avant toute nouvelle `.Lib` ou essai WinUAE/Compiler. Le binaire **P0b 104 376 octets** (SHA256 `f272a98a9d07eb66dc515fc4598b16f9fd64cb55d84c36ec29068f9f074a44d9`), R84 `LAST_GOOD` et l'unique ASC P0b validé restent **intacts**.

## M19 P0c — registre natif automatique de Chip par banque : Gate A privée 64 PASS (16/11/2026)

L'[émetteur du registre MC68020](../tools/m19_p0c_bank_registry_emit.py) ajoute **quatre points d'entrée privés** au préfixe P0b/P0c inchangé : préparation, lookup, libération d'une banque et fermeture globale. Un nœud **Exec AllocVec 32 octets, MEMF_PUBLIC|MEMF_CLEAR** par banque référence le contexte Chip 20 octets, sans banque AMOS supplémentaire ; l'état natif persistant mémorise **A5 propriétaire + tête de liste**. Une nouvelle entrée n'est chaînée **qu'après** réussite de la validation AGBO et de la préparation Chip. Les libérations attendent le Blitter via le helper P0c existant ; les boucles sont bornées à **256 contextes** et la fermeture est idempotente. Deux banques simultanées, états périmés, échecs d'allocation, ABI et nettoyage après effacement d'ABK sont couverts.

**[CI Gate A CPU MC68020 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43917996936) : 64 scénarios registre, 120 validation AGBO, 64 helper Chip, 116 régression P0b, 11 094 octets de l'unité native privée ; [règles CPU/livraison PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43918000042).** Les services système **AMOS/Exec/graphics sont mockés**. Pas de nouvelle `.Lib`, aucun nouveau token AP20, aucune validation WinUAE/Compiler P0c.

**Limite bloquante :** l'entrée privée `registry_close_entry` est testée, mais **PAS raccordée à `Aga Screen Close`** du binaire installable. Un écran réellement fermé par la Lib actuelle n'appelle pas ce cleanup. Il reste à valider l'insertion de ce callback dans le cycle natif Open/Close (avec GfxBase toujours disponible), et l'invalidation robuste après `Erase`/`Load`/réutilisation d'adresse (ABA), avant le rendu Blitter. Le test actif P0b reste seul, bibliothèque P0b **104 376 octets**, SHA256 `f272a98a9d07eb66dc515fc4598b16f9fd64cb55d84c36ec29068f9f074a44d9` et R84 `LAST_GOOD` inchangées.

## M19 P0c — banque AGBO vérifiée + staging Chip privé : Gate A 120 PASS (16/11/2026)

Le nouvel [émetteur natif privé](../tools/m19_p0c_checked_bank_stage_emit.py) **MC68020 uniquement** ajoute au préfixe source P0b inchangé le contrôle de la banque AMOS réellement sélectionnée, la vérification de **toutes** les images/masques et des bits hors largeur, puis appelle le [noyau Chip privé](../tools/m19_p0c_chip_stage_emit.py). Trois chemins privés (staging, lookup d'identité/génération, release après `WaitBlit`) ont été éprouvés avec **deux contextes Chip indépendants sur deux banques**. [Banc CPU020](../tools/test_m19_p0c_checked_bank_stage_native.py) : **120 scénarios PASS**, 10 044 octets de code natif groupé, deux placements CPU 020 ; [CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43916465599). Le noyau Chip précédent conserve **64 PASS**, P0b **116 PASS**. [Rapport](M19_P0C_CHIP_DMA_PRIVATE_GATE_A_2026-11-16.md).

**Limites impératives :** Gate A **privée et simulée** (services Exec/AMOS/graphics mockés), aucun token AP20 ni `.Lib` P0c, pas de vraie allocation Chip WinUAE ni de dessin Blitter/objet Bob. Le **registre natif automatique des contextes par numéro de banque** et son cleanup à la fermeture restent à intégrer ; les deux contextes testés sont pour l'instant fournis explicitement au wrapper privé. Après `Erase`/`Load`, une **resélection de banque** reste obligatoire ; une réutilisation de l'adresse identique (« ABA ») ne peut pas être exclue par le seul couple pointeur/génération. Ne pas promettre la détection des `Poke` arbitraires. La bibliothèque P0b validée (104 376 octets, SHA256 `f272a98a9d07eb66dc515fc4598b16f9fd64cb55d84c36ec29068f9f074a44d9`) et la R84 `LAST_GOOD` sont inchangées.

## M19 P0c — staging Chip natif privé : Gate A MC68020 PASS (16/11/2026)

**Suite source-only de P0b** : [émetteur natif MC68020](../tools/m19_p0c_chip_stage_emit.py) (1 304 octets) et [banc Unicorn CPU020](../tools/test_m19_p0c_chip_stage_native.py) : **64 cas PASS** sur les allocations `AllocVec(MEMF_CHIP|MEMF_PUBLIC)`, `TypeOfMem`, `CopyMem`, remplacement atomique, `WaitBlit` avant `FreeVec`, garde CPU, registres/pile et identités périmées. [CI Gate A privée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43914021013) et [rapport de détail](M19_P0C_CHIP_DMA_PRIVATE_GATE_A_2026-11-16.md). **Exec/graphics sont MOCKÉS : pas encore de véritable allocation Chip WinUAE ni de commande AP20 P0c.** Ne pas annoncer un Bob affichable. Le seul binaire installable reste P0b (104 376 octets, SHA256 `f272a98a9d07eb66dc515fc4598b16f9fd64cb55d84c36ec29068f9f074a44d9`) et les résultats Gate B Runtime / Gate C Compiler P0b demeurent valides. `LAST_GOOD` R84 n'a pas été promue.

**Prochaine intégration bloquante :** wrapper validant tout AGBO + banque AMOS, véritable table native des contextes Chip et invalidation, puis dessin Blitter des Bobs masqués à dimensions variables (sans `Swap` implicite). Le test unique `tests/current/M19_P0B_MC68020_MASK_BANK.asc` et les archives restent intacts.

## M19 P0b — Gates A, B Runtime et C validées (16/11/2026)

**État courant de main :** bibliothèque unique [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib), 104 376 octets, SHA256 `f272a98a9d07eb66dc515fc4598b16f9fd64cb55d84c36ec29068f9f074a44d9`, 104 commandes / 92 entrées AP20. **Gate A MC68020 PASS** (116 scénarios commandes + 104 noyau), **Gate B Runtime WinUAE PASS** (`PRG_STATE 1`), **Gate C véritable AMOS Compiler PASS** (`PRG_STATE -1`), suivant les deux journaux fournis le 16/11. [Rapport et empreintes de l'ABK](M19_P0B_GATES_BC_2026-11-16.md). Interpréteur strict (`PRG_STATE 0`) et matériel physique NON TESTÉS. Ne pas confondre les anciennes mentions « NON TESTÉS » ci-dessous avec ce résultat plus récent.

**Suite du chantier :** préparer une représentation *privée* des images AGBO en vraie Chip RAM, vérifier les plages DMA entières et la durée de vie de l'allocation, puis seulement développer le dessin Blitter et les objets persistants. Le code natif actuel `Aga Bob Bank` gère sélection/métadonnées : il ne prépare pas encore de Chip DMA. Le format AGBO v1, les quatre commandes P0a/P0b validées et R84 `LAST_GOOD` sont conservés sans modification/promotion. Le test M19 P0b reste l'unique ASC actif.

## Historique M19 P0b — livraison initiale Gate A (avant Gates B/C)

**Livraison active sur `main` :** [`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib) (**104 376 octets**, SHA256 `f272a98a9d07eb66dc515fc4598b16f9fd64cb55d84c36ec29068f9f074a44d9`, 104 commandes / 92 entrées AP20) avec [ASC unique `tests/current/M19_P0B_MC68020_MASK_BANK.asc`](../tests/current/M19_P0B_MC68020_MASK_BANK.asc) et [notice](../tests/current/README.md). **Deux nouvelles instructions :** `Make AGA Bob Mask I,C` et `No AGA Bob Mask I` ; index transparent explicite (0 peut être opaque), masque 1 bit indépendant, préservation des autres images, transaction atomique. [CPU Gate A MC68020 PASS — 116 scénarios pour Make/No + 104 noyau](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43758224492), source candidate reconstruite/validée en CI [43758332071](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43758332071). **Runtime P0a : PASS sur journal utilisateur ; Runtime P0b et vrai AMOS Compiler P0b : NON TESTÉS.** WinUAE fonctionnel **68030/JIT ON** ; 68020/JIT OFF uniquement pour benchmark. Aucun IFF/ABK initial requis : génération par le test AMOS. `LAST_GOOD` R84 et archives inchangées, **aucune promotion**. Les sections P0a ci-dessous sont historiques.


## ACTIF M19 P0a — bibliothèque et ASC en chemins canoniques

**Livraison M19 P0a sur main :** `dist/AMOSPro_AGA.Lib` **79 660 octets**, SHA256
`e98a1a17a5e1de579dd100c5cdeba2b8372f62f175274a4412ddeea21034e3b0`.
**Seul ASC de campagne :** `tests/current/M19_P0A_MC68020_BANK_GET.asc` ; voir
[`tests/current/README.md`](../tests/current/README.md). L'ancien R88 est conservé
à l'octet près dans `dist/experimental/AMOSPro_AGA_R88_v0.13.33_M19_P28_GATE_A_ONLY.Lib`.
Le builder P0a reprend cette **archive R88** par SHA, jamais la bibliothèque active.
**R84 LAST_GOOD inchangée, aucune promotion.** Nouvelle bibliothèque : **Gate A MC68020 PASS** ;
**Gates B/C NON TESTÉES**. Tests fonctionnels WinUAE **68030 + JIT ON** ;
68020/JIT OFF uniquement pour benchmark. Le nouvel ASC est autonome ; aucune
ressource IFF ou ABK initiale nécessaire. **Les anciens paragraphes ci-dessous
restent un historique et ne désignent plus la bibliothèque ni l'ASC actifs.**


## Configuration WinUAE de l'auteur — validation fonctionnelle / benchmarks

**Gates B/C : WinUAE MC68030 + JIT activé**, en AGA PAL, interprété/Runtime puis AMOS Compiler réel. **MC68020 + JIT désactivé : benchmarks seulement.** Les documents historiques de tests 68020/JIT OFF restent des archives et ne remplacent pas ce choix. **Cible de génération native inchangée : MC68020 minimum.**


## M19 P0a — livraison GitHub disponible, candidate MC68020 non promue

**Livree sur `main` :** [Lib MC68020](../dist/experimental/AMOSPro_AGA_M19_P0A_MC68020_GATE_A.Lib) (**79 660 octets**, SHA256 `e98a1a17a5e1de579dd100c5cdeba2b8372f62f175274a4412ddeea21034e3b0`), [ZIP WinUAE avec exemple](../dist/experimental/AMOSPro_AGA_M19_P0A_MC68020_GATE_A_WINUAE.zip), [ASC autonome](../examples/m19_p0a_68020/M19_P0A_MC68020_BANK_GET.asc) et [notice](../examples/m19_p0a_68020/README.fr.md). **Aucune ressource externe necessaire** ; l'ABK est cree dans RAM: par le test. Le publisher reconstruite la meme candidate depuis R88, passe Gate A CPU MC68020 (74 cas) et preflight ASC, verifie SHA et la met dans `dist/experimental/` avec une archive ZIP. R88 `dist/AMOSPro_AGA.Lib`, ASC R88 actif et R84 `LAST_GOOD` conserves, **aucune promotion**. **Gate B WinUAE, Gate C vrai AMOS Compiler, Gate D physique : NON TESTEES.** L'exemple sert a produire les nouveaux journaux `RAM:M19_P0A_INTERPRETED.TXT`, `RAM:M19_P0A_RUNTIME.TXT` et `RAM:M19_P0A_COMPILED.TXT`; ne pas annoncer PASS avant execution reelle.


## M19 P0a — MC68020 exclusif : Gate A 74/74 PASS

**Décision utilisateur du 15/11/2026 : aucun nouveau noyau 68000/68010, aucun fallback, aucune double voie CPU000/CPU020.** Implémentation MC68020/68EC020 exclusive de `Aga Bob Bank N` et `Get AGA Bob I,X1,Y1,X2,Y2`, capture par **`BFEXTU` + `BFINS`** (champs de bits de largeur variable 1..16, sans lecture au-delà de X2). Les deux points d'entrée refusent un CPU inférieur avant de manipuler la banque ou la mémoire AGA. Seule la base figée R88 est conservée comme patrimoine ; les parties nouvelles sont 68020 exclusivement.

**GATE A CPU MC68020 PASS**, [exécution GitHub Actions 43754375272](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43754375272), commit exact `27fb718c127ed82cd610a3f5d622274046f82fa7` : **52 scénarios Get + 22 Bank**, deux dispositions CPU020 (interprétée et Compiler V2 simulée) sous Unicorn, **44 tests hôte/statiques PASS**, décodage Capstone M68K_020, préflight de la transaction et préservation des pixels / images / masques. Les anciennes Gates A CPU000 restent un **historique obsolète pour ce chantier** et ne servent pas de preuve 020.

**Candidate uniquement en mémoire :** 79 660 octets ; SHA256 `e98a1a17a5e1de579dd100c5cdeba2b8372f62f175274a4412ddeea21034e3b0` ; **80 commandes / 90 entrées AP20**. Aucun écrit dans `dist/`, R88 v0.13.33 et R84 `LAST_GOOD` inchangées, ASC actif intact. **Gate B WinUAE, Gate C vrai Compiler, Gate D physique : NON TESTÉES.** La préparation Chip pour le moteur d'affichage Bob reste à coder ; ne pas prétendre que les Bobs sont déjà affichables sous AMOS. Source de règles : [`EXTENSION_SOURCE_RULES.md`](../EXTENSION_SOURCE_RULES.md).


## M19 P0a — Get AGA Bob Gate A CPU PASS (source R88 uniquement)

**Candidate en mémoire et non installée :** `Aga Bob Bank N` + `Get AGA Bob I,X1,Y1,X2,Y2`. [CI Gate A](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43753489991) **PASS sur commit `8352aaef331caeccac5cd45aa0631614846568d0`** : 50 scénarios CPU MC68000 Get pixel-exacts, 20 scénarios CPU Bank, 42 tests hôte/statiques ; deux dispositions natives simulées. Candidate de **79 640 octets**, SHA256 `988a1d2151fd9c53c03d047af3eac23c5dc8ba4c1152ca2338635c9410deb526`, 80 commandes / 90 entrées AP20. [Rapport complet](M19_P0A_R88_GET_AGA_BOB_GATE_A.md). Source native figée **R88** `7c575a02087d550611b8e966a7708b5f6a8c4b71`, **aucun exemple/code R89/R90**. R88 `dist`, R84 `LAST_GOOD`, tests actifs et passés **intacts** ; **WinUAE Gate B, AMOS Compiler réel Gate C, physique D NON TESTÉES**. La préparation des Bobs pour le Blitter en Chip est encore à implémenter ; pas de promotion automatique.

## M19 P0a — `Aga Bob Bank N` AP20 depuis R88 : GATE A CPU PASS

Commande **expérimentale** `Aga Bob Bank N` (instruction 1 argument) ajoutée par builder **en mémoire** `tools/build_m19_p0a_r88_bank_in_memory.py` à partir de la Lib **R88 SHA256 69e47f8571dc5e7e50c1aa341bfed9f65ef3f973c015788668f2034041632fbc**. [Gate A 68000 + AP20 / Compiler-style relocation](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43751680955) **PASS : 20 cas CPU**, et **36 contrôles hôte+statiques PASS**, commit testé `0b1eea12aabbb42caabe03e1eeced9e8dd24145b`. Binaire reconstruit **en mémoire uniquement**, 76 408 octets, SHA256 `82060e0fedf3357f64426817348b218381dc8ed3b640552bd89c0ca433e79d74`, 79 commandes / 89 entrées AP20 ; [rapport](M19_P0A_R88_BANK_SELECT_GATE_A.md). **AUCUNE Gate B/C**, aucun `Get AGA Bob`, préparation Chip non implémentée, aucun binaire installé ni promotion. R88, ASC actif, R84 `LAST_GOOD` intacts. Le groupe BOBS R88 était de 7 038 octets et son offset d'append est **7004**, pas 5186 (R87). Aucun code ni exemple R89/R90 utilisé.


## M19 P0a — transaction native 365 (source R88 uniquement)

**Étape 3, code natif privé :** `tools/m19_p0a_amos_bank_transaction_emit.py` (874 octets 68000/68020 déterministes) et ses [7 tests de préflight statique](../tools/test_m19_p0a_amos_bank_transaction_emit.py) ; [audit complet](M19_P0A_NATIVE_BANK_TRANSACTION_2026-11-15.md). La source AMOS Professional 365 `marc365` épingle `Cur_Banks(A5)=$05EA` et `Lst.Cree`/`Lst.Del`/`Bnk.Change`, d'où un remplacement de banque **sans Bnk.Reserve destructif et sans seconde banque AMOS numérotée** : stage privé → contrôle d'identité → publication → notification → libération. **32/32 contrôles locaux PASS** (25 modèle + 7 statiques) ; **aucune Gate A CPU**, **aucune Gate B/C**, **aucune commande AP20**. `dist`, R84 LAST_GOOD, R88 et `tests/current/` inchangés. Le code et les exemples R89/R90 sont hors périmètre.


## M19 P0a — capture transactionnelle (depuis R88 uniquement)

Deuxième étape P0a : `tools/m19_p0a_capture_transaction.py` et `tools/test_m19_p0a_capture_transaction.py` ajoutés, avec 14 nouveaux tests hôte PASS (25 au total avec les 11 tests du format AGBO). Capture bitmap planaire Safe, stride physique, coins inclusifs, banques multiples, remplacement d'image sans perte, échec d'allocation sans mutation et resélection obligatoire après `Erase`/`Load`. [Rapport](M19_P0A_CAPTURE_TRANSACTION_2026-11-15.md). **Ce modèle n'est ni une instruction AP20, ni une Gate A native.** La transaction de remplacement d'une banque AMOS Professional 365 reste à vérifier sur son implémentation exacte avant toute mutation native. Aucun binaire, ASC, R84 `LAST_GOOD` ou builder R88 modifié.


## M19 P0a — développement depuis R88 (modèle de banque ABK, pas de nouvelle Lib)

Suite à la demande explicite de reprendre **M19 Bobs multi-images uniquement depuis R88**, la première brique **P0a hôte** est ajoutée : `tools/m19_p0a_multi_bob_abk.py`, 11 tests locaux PASS dans `tools/test_m19_p0a_multi_bob_abk.py`, format et limites dans [`M19_P0A_ABK_FORMAT_2026-11-15.md`](M19_P0A_ABK_FORMAT_2026-11-15.md). Provenance figée : R88 `7c575a02087d550611b8e966a7708b5f6a8c4b71`, sans emploi de code ni d'exemple des builds ultérieurs. Payload `AGBO` v1 multi-images non compressées, masque indépendant, AMOS `AmBk` DATA, contrôle des corruptions, remplacement atomique dans le modèle. **Aucune commande AP20 ajoutée, aucune Gate A native/B/C, aucun nouveau ASC, aucune modification de `dist` ni de `LAST_GOOD`.** Prochaine étape technique : résoudre l'agrandissement non destructif des banques AMOS avant `Aga Bob Bank`/`Get AGA Bob` natifs.


> **Consolidation documentaire (15/11/2026) :** les 33 corrections approuvées sont réunies dans [`EXTENSION_SOURCE_RULES.md`](../EXTENSION_SOURCE_RULES.md). Les 1 903 lignes précédentes sont conservées [en archive non normative](EXTENSION_SOURCE_RULES_HISTORIQUE_2026-11-15.md). Aucun binaire, builder, ASC ni test validé n'a été modifié par cette consolidation ; `LAST_GOOD` R84 reste protégée, aucune promotion automatique. Le checkpoint de travail documenté ci-dessous décrit R88 ; **ne pas supposer que c'est encore le HEAD ou le dernier chantier**, vérifier les commits de `main`, le builder et `dist/AMOSPro_AGA.Lib`. Les étapes de Bob multi-images restent distinctes du cache AGPC R88 et des Sprites matériels AGA. L'historique chronologique ci-après est conservé pour provenance, pas comme suite d'instructions concurrentes.

---

**NOUVEAU CHANTIER DOCUMENTÉ — SPRITES MATÉRIELS AGA (15/11/2026), PAS DE CODE NI DE TEST :** [contrat S0/S1/S2/S3](AGA_HARDWARE_SPRITES_S0_S3_ROADMAP.md). Deux moteurs **séparés** : Bobs logiciels M19 (Blitter, banque multi-images 256 couleurs, priorité P0) versus **Sprites matériels AGA** (8 canaux DMA, largeur 16/32/64 via FMODE, 3 couleurs+transparent, paires attachées 15+transparent, choix de tranches de palette AGA, Chip/Copper/Intuition). **S0 audit** écran privé/ressources/ownership avant API ; **S1** Sprite 16 px ; **S2** attaché/largeurs/coordonnées/palettes ; **S3** multiplexage/AMAL facultatif/collisions. Les « 56 computed Sprites » du manuel AMOS OCS ne sont PAS 56 canaux AGA. Ne pas installer de nouvelle API sans vérification AP20/Compiler et Gates distinctes. R84 LAST_GOOD et R88 inchangées. Note de liaison ajoutée au [plan M19 historique](M19_SPRITES_BOBS_AMAL_PLAN.md) et au [contrat Bob](M19_BOBS_MULTI_IMAGE_ABK_API_DESIGN.md).

---

**FEUILLE DE ROUTE M19 P0/P1/P2 (15/11/2026) — DOCUMENTATION UNIQUEMENT :** le [contrat Bobs AGA](M19_BOBS_MULTI_IMAGE_ABK_API_DESIGN.md) contient désormais l'inventaire fonctionnel tiré des chapitres 7.01–7.04 du manuel AMOS. **P0 :** banques/capture/mask/Chip, objets persistants, `Aga Bob Off`, `Aga Bob Update`, `Aga Bob Clear`/`Aga Bob Draw` ; rendu dans le back buffer AGA, **pas de `Aga Swap` implicite**. **P1 :** lecture X/Y/image, hotspot, priorités, Paste, Limit, édition de banque. **P2 :** collisions, HREV/VREV/REV, Set Bob, intégration AMAL, automatisation éventuelle. Les nouveaux noms AGA sont des propositions **non implémentées** ; préflight/token AP20/Compiler avant codage. **R84 LAST_GOOD inchangée, R88 candidate inchangée ; aucune nouvelle Gate validée.**

---

**M19 Bobs AGA — CONTRAT UTILISATEUR MIS À JOUR (15/11/2026), CONCEPTION UNIQUEMENT :**
- **API cible** (non implémentée) : `Aga Bob Bank N`, `Get AGA Bob I,X1,Y1,X2,Y2` (**sans `To`**, bornes inclusives), `Make AGA Bob Mask I,C`, `No AGA Bob Mask I`, `Aga Bob N,X,Y,I`, `Aga Bob Bank Free N`. `Save`/`Load` AMOS natifs pour les ABK.
- **Banques multi-images 1..8 bitplanes/256 couleurs** : Bobs planaires **non compressés** et masques séparés ; pas de RLE dans les Bobs animés. **AGAPIC/RLE/Fast existant conservé pour les grandes images**, sans refonte.
- **Numéros de banques AMOS choisis par l'auteur** : `Aga Bob Bank N` sélectionne/crée la banque et prépare automatiquement les données DMA en **vraie Chip RAM** si nécessaire. `Load` AMOS peut rester en Fast : la préparation est déclenchée explicitement par `Aga Bob Bank N`, **sans commande AMCAF, copie manuelle ni seconde banque numérotée**.
- **Sécurité** : une entrée Chip associée par banque, réutilisable par plusieurs Bobs ; `Aga Bob Bank Free` libère seulement les ressources internes, invalide les Bobs dépendants. Après un `Load`/`Erase` natif qui remplace une banque, la resélection `Aga Bob Bank N` est contractuelle. Vérifier `MEMF_CHIP` réel, la durée de vie des pointeurs, `Safe`/`Swap`, la sauvegarde ABK, le Compiler.
- **État** : aucune nouvelle commande testée ni build produite ; R88 reste candidate, R84 `LAST_GOOD` protégée ; aucune promotion, branche, release ou modification du test ASC actif.
- [**Contrat complet M19 Bobs AGA**](M19_BOBS_MULTI_IMAGE_ABK_API_DESIGN.md).

---

## M19 P2.8 — diagnostic WinUAE du 15/11/2026 : banque AGPC en Fast RAM

**R88 v0.13.33 Gate A PASS (130 cas) ; WinUAE Runtime B FAIL sur le banc original, `ERR 12`**. Le journal `M19_P28_DIAG_RUNTIME.TXT` montre `B11/B13 LENGTH 360`, `AGPCACHE`, flags AGPC 3, mais `CHIP_AFTER_LOAD=CHIP_BEFORE=1 796 336` et `FAST_AFTER_LOAD-FAST_BEFORE=-768` : les deux banques de 384 octets (avec enveloppe AMOS) resident en Fast RAM. `Aga Cache Blit` renvoie 0 dans les deux modes sur les deux banques, conforme au refus `MEMF_CHIP` du coeur M18. **Diagnostic termine sans Guru : `DIAG_DONE 1`, `ERR 0`, `CLOSE_RETURNED 1`** ne constituent pas une Gate B PASS.

**ASC actif corrige (tests/courant)** : [`M19_P28_R88_CACHE_BLIT_FPS_01.asc`](../tests/current/M19_P28_R88_CACHE_BLIT_FPS_01.asc), Git blob `001396551cad6fed57903b714bc374e0988f63ea`, staging AGPC en **vraies banques Chip Data 11/13** (via temp 20, copie exacte du payload 360 octets et du nom AGPCACHE, sans modifier les flags AMOS). **Correction PREPAREE uniquement** : nouvelle Gate B WinUAE attendue ; Gate C Compiler non testee. Les binaires R88 candidat, R87 archive et R84 `LAST_GOOD` sont inchanges. Pas de branche, promotion, tag ni release. [Rapport du diagnostic](M19_P28_R88_CHIP_BANK_DIAGNOSTIC_2026-11-15.md).

---

## CANDIDATE ACTIVE R88 — correction du chemin (15/11/2026)

**`dist/AMOSPro_AGA.Lib` contient R88 v0.13.33** (**75 040 octets**, SHA256 `69e47f8571dc5e7e50c1aa341bfed9f65ef3f973c015788668f2034041632fbc`). La **R87 v0.13.32 précédente** est archivée sans changement dans `dist/experimental/AMOSPro_AGA_R87_v0.13.32_M19_P25_BC_PASS.Lib` (**73 184 octets**). Les quatre banques P2.8 restent dans `tests/fixtures/m19_p28/`, l'unique ASC dans `tests/current/M19_P28_R88_CACHE_BLIT_FPS_01.asc`. **Gate A native R88 PASS ; Gates WinUAE B/C NON TESTÉES.** R84 `dist/AMOSPro_AGA_LAST_GOOD.Lib` intacte et non remplacée. Aucun tag, release, promotion ni branche. [Contrat du changement](M19_P28_R88_ACTIVE_CANDIDATE_2026-11-15.md).

---

## ARCHIVAGE R88 GATE A SUR GITHUB — uniquement expérimental

La bibliothèque **R88 v0.13.33 (75 040 octets, SHA256 `69e47f8571dc5e7e50c1aa341bfed9f65ef3f973c015788668f2034041632fbc`)** est conservée sur `main` sous [`dist/experimental/AMOSPro_AGA_R88_v0.13.33_M19_P28_GATE_A_ONLY.Lib`](../dist/experimental/AMOSPro_AGA_R88_v0.13.33_M19_P28_GATE_A_ONLY.Lib). Les **quatre banques ABK v1/v2** du banc sont également conservées durablement sous [`tests/fixtures/m19_p28/`](../tests/fixtures/m19_p28/). [Vérificateur SHA/taille](../tools/verify_p28_archive.py) et [CI de génération](../.github/workflows/m19-p28-agapic-planar-cache-gate-a.yml) : Gate A PASS. **R87 candidate active et R84 `LAST_GOOD` restent intactes, WinUAE Runtime et Compiler R88 non testés, aucun binaire promu.**

---

## CHANTIER ACTUEL — P2.8 R88 expérimental : Gate A native PASS, banc WinUAE préparé

**R88 v0.13.33 est construite en mémoire uniquement** : **75 040 octets**, SHA256 `69e47f8571dc5e7e50c1aa341bfed9f65ef3f973c015788668f2034041632fbc`. 78 commandes / 88 entrées AP20 ; nouvelle commande tentative `Aga Cache Blit(CacheBank,X,Y,Mode)`, **16×16×8 seulement, cache AGPC en Chip RAM**, alpha 1-bit indépendant des couleurs, v1/v2. **Gate A 68020 PASS : 130 cas Interpreter + Compiler V2 emulé**, en complément des 288 oracles host et 48 cas M18 core. L'ancien échec d'oracle venait d'un stride physique de 18 octets contre 10 attendus à tort par le test ; correction et rerun PASS [CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43730486672). **Ce n'est PAS WinUAE/AMOS Compiler réel.**

**Nouveau seul ASC actif** : `tests/current/M19_P28_R88_CACHE_BLIT_FPS_01.asc` (350 lignes, Git blob `a9ee1aaa64d9b588e5b2d6e6134d63ec848e6181`, préflight AMOS strict PASS). **Quatre banques sources** v1/v2 AGAPIC/AGPC générées par `tools/m19_p28_winuae_bundle.py`, même motif et masque indépendant. La CI fournit une archive séparée **`M19_P28_R88_GATE_A_ONLY_WINUAE_BUNDLE`** avec la **bibliothèque expérimentale R88**, l'ASC, les quatre ABK et les consignes d'installation. **Pas d'écriture dans dist, aucune promotion.**

L'ASC compare **8 captures complètes** avant 12 séries de dessin seul (4/8/16, 64 répétitions AB/BA) et 12 séries de **frames complètes** (4/8/16, 24 frames par série, 288 Swap), incluant fond, Wait Vbl et Swap. Récupérer **`RAM:M19_P28_RUNTIME.TXT` / `RAM:M19_P28_COMPILED.TXT`**, puis analyser gains de dessin et FPS réels séparément. **Gates B/C R88 NON TESTÉES, aucun gain P2.8 encore démontré.**

**R87 active inchangée** `dist/AMOSPro_AGA.Lib` (73 184 octets, SHA256 `02d97cfaea9949f9a5d5a5ae6ce4ac4754cde353667a8c5b0b821f1aeb03c302`), **R84 `LAST_GOOD` inchangée**. main exclusivement, pas de branche, tag, release ou promotion.

---

## CHANTIER EN COURS — M19 P2.8 P0 (alpha independant)

**Sources nouvelles sur `main` :** `tools/m19_p28_agapic_planar_cache.py` et `tools/test_m19_p28_agapic_planar_cache.py` ; [contrat P2.8](M19_P28_AGAPIC_PLANAR_CHIP_ALPHA_2026-11-15.md) ; [workflow Gate A](../.github/workflows/m19-p28-agapic-planar-cache-gate-a.yml). Convertir AGAPIC v1/v2 en snapshot planaire **avec alpha independant des indices couleur**, garder l'ownership en banque DATA et rejeter les buffers/preparations incomplets. Cas 16×16×8 : bloc 288 octets compatible avec le **coeur M18/P5 natif existant**, mais **PAS avec l'ancien wrapper AP20**, qui imposait `alpha == OR des plans couleur` et doit etre remplace avant toute API publique AGPC. **Gate A native a executer en CI** ; **AUCUN nouveau binaire R88, AUCUNE Gate B/C P2.8, AUCUN FPS mesure pour P2.8**.

**Priorite suivante apres Gate A :** pont AGPC/AP20 pour une vraie banque Chip verifiee `TypeOfMem`, puis images hors 16×16, un benchmark complet avec fond, double buffering, Swap et cout de staging inclus. R87 et R84 `LAST_GOOD` restent identiques ; main exclusivement, aucune promotion.

---

## PRIORITÉ ACTUELLE — M19 P2.8 : cache AGAPIC planaire et vrai rendu masqué

**Constat P2.7 (WinUAE réel, 15/11/2026)** : le rendu AGAPIC RLE coûte **553 contre 225 ticks FICON8** en Runtime, **522 contre 198** en Compiled (somme 4/8/16 Bobs), soit **−59,31 % / −62,07 %**. La copie Blitter **opaque, pré-stagée** économise **41,67 % / 45,90 %** par rapport au CPU opaque. **Les neuf captures comparées sont identiques en Runtime et Compiled** (`PARITY_OK 9`, `PARITY_BAD 0`), `RESULT 1`, `ERR 0`, mémoire stable, fermeture réussie. **P2.7 Gate B Runtime PASS / Gate C Compiled PASS**. [Résultats détaillés](../benchmarks/RESULTATS_M19_P27_R87_CPU_RLE_FICON_BLITTER_2026-11-15.md), [log Runtime](../benchmarks/M19_P27_RUNTIME.TXT), [log Compiled](../benchmarks/M19_P27_COMPILED.TXT).

**Étape à développer :** cache AGAPIC pré-décodé, **sans perte du masque alpha indépendant** (y compris couleur zéro opaque), préparation hors frame, propriété AMOS de la mémoire, validité après Erase/Load et Blitter masqué Chip→Chip (reprendre M18 pour ABI, Safe et WaitBlit). Benchmarker **cache CPU vs vrai cache Chip/Blitter**, staging inclus/amorti, puis la frame complète avec Swap, décor et FPS. **P2.8 reste NON IMPLÉMENTÉ / NON TESTÉ.** Pas de modifications de l'actuel binaire R87 avant nouveaux tests natifs, aucune promotion automatique, branche `main` uniquement, R84 `LAST_GOOD` protégée.

**Source P2.7 archivée** `tests/passed/M19_P27_R87_CACHE_CPU_BLITTER_01.asc` **inchangée** (Git blob `e1062818abdfeb2d7e699d8c1dc9e9696250af65`). Une copie reste dans `tests/current/` comme référence unique jusqu'à la préparation du prochain ASC ; ne pas l'interpréter comme un nouveau test à refaire.

---

## HISTORIQUE — M19 P2.7, préparation du banc cache et Blitter

**Un seul ASC actif** : `tests/current/M19_P27_R87_CACHE_CPU_BLITTER_01.asc` (Git blob `e1062818abdfeb2d7e699d8c1dc9e9696250af65`). R87 v0.13.32 inchangée, 73 184 octets, SHA256 `02d97cfaea9949f9a5d5a5ae6ce4ac4754cde353667a8c5b0b821f1aeb03c302`. Le programme crée le **même motif** 16×16 en AGAPIC v1/v2 et FICON8, vérifie **9 comparaisons intégrales** (opaque, masqué, X décalé, clipping, copie Blitter), puis chronomètre 4/8/16 Bobs masqués et un transfert opaque Blitter 8 Bobs. **Ne pas confondre copie Blitter opaque déjà stagée et rendu AGAPIC masqué natif**. **Gate A nouveau modèle/préflight local : PASS ; Gate B/C P2.7 NON TESTÉES.** WinUAE demandé : MC68020 14 MHz, PAL, JIT OFF, même ASC en Runtime et AMOS Compiler V2. Journaux `RAM:M19_P27_RUNTIME.TXT` et `RAM:M19_P27_COMPILED.TXT`. [Contrat P2.7](M19_P27_AGAPIC_CACHE_BACKENDS_2026-11-15.md).

**P2.6 désormais qualifié** : Runtime et Compiled `RESULT 1 / ERR 0 / VERDICT PASS` dans les journaux transmis ; gains Batch **2,42 % / 0,43 %** cumulés. ASC **archivé octet pour octet** dans `tests/passed/M19_P26_R87_DRAW_BENCH_01.asc`. [Résultats](../benchmarks/RESULTATS_M19_P26_R87_DRAW_2026-11-15.md). **Ne pas refaire le smoke ou le Batch pour P2.7.** R84 `LAST_GOOD` intangible. main seulement, pas de branche/tag/release/promotion.

---

## HISTORIQUE — M19 P2.6 R87 : préparation du banc BASIC vs Batch (15/11/2026)

**À tester maintenant :** `tests/current/M19_P26_R87_DRAW_BENCH_01.asc` (**267 lignes**, Git blob `c6c03b24bb273027492776ba24e53193ec52198b`). Uniquement **4/8/16 Bobs**, 64 répétitions, passes AB puis BA, **12 séries draw-only**, sans Z-sort, Fill, Swap, VBL ou allocation *pendant les chronos*. Le programme journalise les ticks bruts `BASIC_TICKS`, `BATCH_TICKS`, `PASS0_N` et `PASS1_N` dans `RAM:M19_P26_RUNTIME.TXT` puis `RAM:M19_P26_COMPILED.TXT`. **P2.6 Runtime/Compiled NON TESTÉ**, aucun gain présumé. Configuration WinUAE 68020/14 MHz/PAL/JIT OFF. [Protocole](M19_P26_R87_DRAW_PERFORMANCE_2026-11-15.md).

**Le smoke P2.5 R87 a déjà PASS en Runtime et Compiled** (`RESULT=1`, `ERR=0`, `VERDICT=PASS`, `DRAW=3`, `REJECT=3`, mémoire Chip/Fast stable). Son fichier source est maintenant archivé **sans modification** : `tests/passed/M19_P25_R87_BOBS_SMOKE_01.asc`, Git blob `347e35d4e79b4afc331a732f33c448bbb61ddef9`. Les journaux P2.5 ne sont **pas** des benchmarks ; ne pas relancer un nouveau smoke à la place de P2.6. Le brouillon P2.4 reste en `tests/design/` non validé.

**Candidate R87 v0.13.32 inchangée** : `dist/AMOSPro_AGA.Lib`, 73 184 octets, SHA256 `02d97cfaea9949f9a5d5a5ae6ce4ac4754cde353667a8c5b0b821f1aeb03c302`. R84 `LAST_GOOD` intouchable. **main uniquement**, pas de tag, branche supplémentaire, release ou promotion.

---

## HISTORIQUE — M19 P2.5 R87, smoke AMOS après audit du skill

Le nouveau **seul test actif** est `tests/current/M19_P25_R87_BOBS_SMOKE_01.asc` (Git blob `347e35d4e79b4afc331a732f33c448bbb61ddef9`, 209 lignes) : base du véritable test R86 P2.3 PASS, retrait du Probe R87, des fausses validations pixel et du benchmark non qualifié. Vérification des banques **avant tout Erase** via `_BANKS_SAFE`. Préflight strict `amos-pro-aga-rules` **PASS**, 21 tests du checker **PASS** en local ; nouvelle CI dédiée à contrôler. **Gates B/C R87 NON TESTÉES.**

L'ancien `M19_P24_BOBS_PIXELS_BENCH_01.asc` est déplacé **octet pour octet** dans `tests/design/M19_P24_BOBS_PIXELS_BENCH_01_UNVALIDATED.asc`. Il comportait 611 lignes et n'a jamais été validé en Runtime/Compiler ; il n'est plus l'ASC actif ni un test `passed`. Ses travaux de pixel oracle et de benchmark reprendront une fois le smoke R87 validé sous AMOS.

**Fichiers attendus WinUAE pour le test actuel :** `RAM:M19_P25_RUNTIME.TXT` puis `RAM:M19_P25_COMPILED.TXT` (68020/14 MHz/PAL/JIT OFF). Résultat ciblé : `RESULT 1`, `ERR 0`, `VERDICT PASS`, `CAPTURE 2`, `DRAW 3`, `REJECT 3`, `CLOSE_RETURNED 1`. [Guide et problèmes corrigés](M19_P25_R87_AMOS_SMOKE_REVIEW_2026-11-15.md).

La candidate `dist/AMOSPro_AGA.Lib` **R87 v0.13.32 est inchangée** ; R84 `LAST_GOOD` reste intouchable. Pas de branche, tag, release ou promotion.

---

## CHANTIER ACTIF — M19 P2.5 R87 : suppression du témoin BOBS (15/11/2026)

**Branche `main` uniquement.** Le nouveau constructeur `tools/build_m19_p25_no_probe.py` retire définitivement **du candidat R87** le token `Aga Bob Probe`, son stub et la routine `PROBE_CODE` ; `Aga Bob Batch` reste identique, indice AP20 **82**, groupe BOBS **85**, 77 commandes et 87 entrées AP20. Le nouveau test natif MC68020 `tools/test_m19_p25_no_probe.py` vérifie ABI, absence de Probe, contenu moteur, portée BSR.W, pixels, sécurité du front, erreurs et R84 historique. Le workflow R86 obsolète est désactivé en push pour éviter un retour arrière automatique.

**État validé du chantier :** candidate R87 v0.13.32 enregistrée dans `dist/AMOSPro_AGA.Lib` (**73 184 octets**, SHA256 `02d97cfaea9949f9a5d5a5ae6ce4ac4754cde353667a8c5b0b821f1aeb03c302`) ; **CI native MC68020 Gate A 9/9 PASS** ([run 43719479059](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43719479059)), P2.4 statique PASS. Aucun binaire R86 ne reste actif, ses preuves demeurent historiques. **R84 `LAST_GOOD` absolument inchangée.** Le seul ASC actif `tests/current/M19_P24_BOBS_PIXELS_BENCH_01.asc` est ciblé **R87** (plus d'appel au Probe). Les anciens logs R86 P2.3 **ne valident pas** R87. **Gates B/C R87 NON TESTÉES**, aucun gain de performance présumé. Nouvelle validation sous WinUAE 68020/14 MHz/JIT OFF via `RAM:M19_P24_RUNTIME.TXT` et `RAM:M19_P24_COMPILED.TXT`. Aucune branche/tag/release ou promotion.

[Contrat R87](M19_P25_R87_NO_PROBE_2026-11-15.md) · [Test actuel](../tests/current/M19_P24_BOBS_PIXELS_BENCH_01.asc).

---

## HISTORIQUE — M19 P2.4, banc pixels + benchmark non validé (15/11/2026)

**Nettoyage obligatoire avant toute version publiable après les essais P2.4 :** retirer du **binaire natif** la commande temporaire `Aga Bob Probe` (token public, stub AP20, routine `PROBE_CODE` et toutes références embarquées), sans supprimer le moteur `Aga Bob Batch`. Mettre à jour le générateur, les offsets et les références de groupe AP20, contrôler ABI/relocations/portée BSR.W et limite 65 534 octets, puis construire la **nouvelle candidate uniquement dans `dist/AMOSPro_AGA.Lib`**, sans toucher à R84 `LAST_GOOD`. Rejouer les tests statiques/MC68020 et obtenir de **nouveaux** résultats WinUAE Runtime et Compiled : les Gates R86 ne sont pas transférables automatiquement au binaire nettoyé. Les tests et rapports restent archivés dans `tests/passed/`, `tools/` et `docs/` pour la non-régression : seule la sonde de diagnostic embarquée doit disparaître. Aucun tag, release ou promotion sans validation explicite.

- **Branche main uniquement** ; aucun tag, aucune release, aucune promotion. Binaire **R86 v0.13.31** dans `dist/AMOSPro_AGA.Lib` : 73 232 octets, SHA256 `63ad295d49c807cda1ba7e2482855fe8c00d6f9e71987f3aa9bc3fdbedd5a93f`. **R84 LAST_GOOD** reste figée : 67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`.
- **Test actif unique** : `tests/current/M19_P24_BOBS_PIXELS_BENCH_01.asc`. **L'ancien ASC P2.3 archivé sans changement** : `tests/passed/M19_P23_BOBS_BATCH_01.asc`, blob Git `19ad2044252783454f4082c118e53b34a6b83478`. Le P2.3 dispose déjà de **Gates A/B/C PASS** ; son rapport demeure [M19_P23_R86_WINUAE_RUNTIME_COMPILED_2026-11-15.md](M19_P23_R86_WINUAE_RUNTIME_COMPILED_2026-11-15.md).
- **Nouveau P2.4** : 19 indices de couleur vérifiés par décodage d'une capture AGAPIC v1 1×1 (pas de faux flag `CLIP`/`MASK`/`ORDER`), front contrôlé après Swap explicite, parité d'images complètes BASIC/Batch 144×144 sur **4/8/16 Bobs**, comparaison de tous les octets RLE.
- **Mesure unique prévue** : draw-only, **64 itérations × 2 passages AB/BA** pour 4/8/16 Bobs ; **12 sous-runs et 3 584 dessins par méthode**. Aucun Swap, Wait VBL, fond, capture, tri Z ou allocation dans les plages chronométrées. `Timer` en ticks ; ne pas comparer directement les ms P2.1, périmètres différents. WinUAE cible 68020/14 MHz/PAL/JIT OFF.
- **Gates P2.4 WinUAE B Runtime/C Compiled : PENDING**, nouveaux journaux attendus `RAM:M19_P24_RUNTIME.TXT` et `RAM:M19_P24_COMPILED.TXT`. Ne pas annoncer de gain sans mesures réelles. **Gate statique P2.4 PASS** ([run 43701540717](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43701540717) : 19 points, 256 indices et 3 cas de parité modélisés). Cette validation est distincte des Gates WinUAE.
- **CI générale historique** : dernier diagnostic `build_aga_r84_agapic.py` refuse encore le SHA de la candidate R86 lors d'un test de reconstruction R84 ; chantier d'outillage séparé, aucune modification de la bibliothèque R84.

[Contrat de validation P2.4](M19_P24_PIXEL_ORACLE_BENCH_PLAN_2026-11-15.md).

---

## HISTORIQUE — M19 P2.3 R86 : Gates A/B/C PASS, pas de promotion (15/11/2026)

**Branche `main` uniquement**, aucun tag, release ou changement de branche. **Candidate active** `dist/AMOSPro_AGA.Lib` R86 v0.13.31 : **73 232 octets**, SHA256 `63ad295d49c807cda1ba7e2482855fe8c00d6f9e71987f3aa9bc3fdbedd5a93f`, **78 commandes / 88 entrées AP20**, blocs C2P 5 558 / IFF 2 508 / BOBS 5 226 / AGA 56 580. `Aga Bob Batch(DescriptorBank,Count)` fonctionne dans le scénario livré, `Aga Bob Probe` est conservée. **R84 `dist/AMOSPro_AGA_LAST_GOOD.Lib` toujours figée** (67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`).

**Gates :** A native MC68020 **8/8 PASS** ([CI](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43700178749)), **B WinUAE Runtime PASS** (`PRG_STATE 1`, `RESULT 1`, `ERR 0`), **C WinUAE Compiled PASS** (`PRG_STATE -1`, `RESULT 1`, `ERR 0`). Les deux journaux fournis établissent `VERDICT PASS`, `CAPTURE 2`, `DRAW 3`, `REJECT 3`, `CLOSE_RETURNED 1`, mémoire Chip/Fast revenue au point initial dans chaque exécution. **BASIC_TICKS 13 / BATCH_TICKS 13 dans les deux modes : aucun gain démontré** sur quatre itérations avec fond inclus.

**Périmètre réel :** les flags `ORDER`/`CLIP`/`MASK` de cet ASC sont mis à 1 après retour positif et ne vérifient pas indépendamment les pixels WinUAE ; les comparaisons de pixels sont celles de la Gate A native. Les logs affichent la chaîne de version ASC, **pas le SHA256 du binaire chargé**. Gate D Amiga physique non exécutée ; ne pas promouvoir `LAST_GOOD`.

**Seul test actif** : `tests/current/M19_P23_BOBS_BATCH_01.asc` ; blob Git `19ad2044252783454f4082c118e53b34a6b83478`, **ne pas modifier le test couvert par ces journaux**. Ancien témoin P2.2 déjà archivé octet pour octet dans `tests/passed/M19_P22_4UNIT_PROBE_01.asc`. Si un nouveau test est décidé, archiver d'abord le P2.3 sans le modifier puis ne garder qu'un ASC dans `tests/current/`.

**Suite recommandée** : nouveau banc ciblé avec oracles de pixels WinUAE pour transparence, chevauchement et clipping ; comparaison BASIC/Batch sur durée suffisante et sans confondre le coût du fond ou le cache Z. **Aucune campagne supplémentaire n'a encore été exécutée.** Le contrôle général `Artifact integrity` peut rester en échec pour des tests historiques/expérimentaux sans remettre en cause la CI ciblée ; vérifier sa cause exacte au besoin.

**État CI générale au 15/11/2026 : FAIL**, [run 43700905076](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43700905076). La vérification **R86 à quatre unités** dans `test_generate_current_native_source.py` passe désormais (`STRICT R86 FOUR-UNIT SOURCE PROVENANCE PASS`), mais l'étape suivante réexécute le constructeur historique `build_aga_r84_agapic.py` qui refuse encore le SHA de la R86 active (`AssertionError: Unknown active dist binary during historical R84 rebuild`). **C'est un garde-fou de compatibilité des outils historiques, pas un échec du moteur R86 ou des Gates A/B/C**. Adapter ce contrôle de façon ciblée lors d'un chantier CI dédié, sans altérer la R84 figée et sans contourner la validation d'origine.

**Rapport signé par les deux journaux** : [M19 P2.3 R86 Runtime / Compiled](M19_P23_R86_WINUAE_RUNTIME_COMPILED_2026-11-15.md) · [Contrat API](M19_P23_BOBS_BATCH_CONTRACT.md).

---

## HISTORIQUE — M19 P2.3 R86 avant les journaux WinUAE (15/11/2026)

Sur `main` exclusivement, deux nouvelles commandes actuelles : `Aga Bob Batch(DescriptorBank,Count)` et témoin `Aga Bob Probe`. R86 v0.13.31: 78 commandes publiques, 88 entrées AP20, quatre unités natives. Le constructeur `tools/build_m19_p23_bob_batch.py` produit **uniquement** `dist/AMOSPro_AGA.Lib` avec `--write-dist` ; `LAST_GOOD` R84 reste intouchable (67904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`). CI dédiée : `.github/workflows/m19-p23-bobs-batch-gate-a.yml`. Ne pas annoncer un PASS sans le résultat d'exécution de la nouvelle CI.

**Test actif unique** : `tests/current/M19_P23_BOBS_BATCH_01.asc`. Ancien témoin R85 à archiver dans `tests/passed/` avec les mêmes octets. Le Batch dessine en groupe sur le back buffer, ne fait pas Swap/Wait VBL, et peut laisser un frame partiel en cas d'erreur sur un Bob tardif : **si résultat 0, ne pas Swap**. Tests WinUAE Runtime et Compiled **en attente des vrais journaux** `RAM:M19_P23_RUNTIME.TXT` et `RAM:M19_P23_COMPILED.TXT` ; performance pas encore mesurée.

**Point CI préexistant** : `Artifact integrity` échoue déjà sur le jalon expérimental `Experimental Compiler V2 68000 bridge Gate A` (run 43698493395), indépendamment du test spécifique BOBS R85. [Contrat API](M19_P23_BOBS_BATCH_CONTRACT.md).

---


## ÉTAT ACTUEL — M19 P2.2 R85, témoin quatrième bloc PASS (15/11/2026)

**Correction de l'organisation : seul ASC actif = [`tests/current/M19_P22_4UNIT_PROBE_01.asc`](../tests/current/M19_P22_4UNIT_PROBE_01.asc)**, déplacé sans modification depuis `tests/design/`. **Ne plus chercher le nouveau test dans `tests/design/`.** Précédent P2.1 PASS archivé exactement dans [`tests/passed/M19_P21_ZCACHE_BENCH_01.asc`](../tests/passed/M19_P21_ZCACHE_BENCH_01.asc), blob Git `f75af1a84b4c658d5f1cb330d58d248413e72cc7`. Le source P2.2 correspond au blob Git `cd564aa660f8927b1c4d0b63456de58b5535fae0`.

**Journaux fournis** `M19_P22_4UNIT_RUNTIME.TXT` (`PRG_STATE 1`) et `M19_P22_4UNIT_COMPILED.TXT` (`PRG_STATE -1`) : **RESULT 1, VERDICT PASS, ERR 0, AGA_DETECT -1, BOB_PROBE 1, CLOSE_RETURNED 1** pour chacun. **Gate B Runtime du témoin PASS ; Gate C Compiled du témoin PASS.** [Rapport avec logs bruts](M19_P22_4UNIT_WINUAE_RUNTIME_COMPILED_2026-11-15.md). Ce résultat atteste le routage du quatrième groupe, pas `Aga Bob Batch`, pas un rendu d'images.

**Binaire de travail :** `dist/AMOSPro_AGA.Lib` R85 v0.13.30 (67 988 octets, SHA256 `4accb5768503735b38b465a41a7ea712b400dcf92b4becad563ff7a95abdd84f`). **R84 `LAST_GOOD`** protégée dans `dist/AMOSPro_AGA_LAST_GOOD.Lib` (67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`). Aucune promotion. `main` exclusivement, aucune autre branche.

**Suite technique :** implémenter un véritable rendu groupé dans le quatrième bloc BOBS, puis valider cette fonctionnalité séparément. Les anciens états et liens cités plus bas sont des **notes historiques** et ne changent pas le test actif.

---


## HISTORIQUE — M19 P2.2, avant essais Runtime et Compiled (15/11/2026)

**Consigne explicite :** le binaire de travail est directement **[`dist/AMOSPro_AGA.Lib`](../dist/AMOSPro_AGA.Lib)**, **pas dans `build/` ni un sous-dossier**. Version expérimentale **R85 v0.13.30** : 67 988 octets, SHA256 `4accb5768503735b38b465a41a7ea712b400dcf92b4becad563ff7a95abdd84f`, 77 commandes, 87 entrées AP20, quatre blocs C2P 5 558 / IFF 2 508 / BOBS 40 / AGA 56 580. **[`dist/AMOSPro_AGA_LAST_GOOD.Lib`](../dist/AMOSPro_AGA_LAST_GOOD.Lib)** reste R84 v0.13.29, 67 904 octets, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`, conservée **octet pour octet**, jamais écrasée.

**État technique :** **Gate A native/MC68020 PASS** (CI [43696972204](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43696972204)). Routage des 4 groupes : entrée publique `Aga Bob Probe` (index 82), groupes C2P=83, IFF=84, BOBS=85, AGA=86. Le témoin renvoie 1, **aucun rendu de Bob/BATCH encore** ; **Gates B WinUAE et C Compiler R85 NON TESTÉES**. Le constructeur `tools/build_m19_p22_fourth_unit_probe.py --write-dist` ne modifie que la Lib active après contrôle SHA de LAST_GOOD ; `--emit-base64` sert à constituer exactement le blob Git.

**Suite :** importer [`tests/design/M19_P22_4UNIT_PROBE_01.asc`](../tests/design/M19_P22_4UNIT_PROBE_01.asc) avec le **candidat R85**, jamais avec R84. Contrôler Gate B Runtime 68020 puis Gate C Compiler avant l'API de dessin groupé `Aga Bob Batch`. Un seul test actif reste `tests/current/M19_P21_ZCACHE_BENCH_01.asc` (P2.1 PASS) ; le témoin est volontairement dans `tests/design`. `main` seulement, ni nouvelle branche ni promotion LAST_GOOD.

[Contrat et historique du quatrième bloc](M19_P22_FOURTH_BOBS_UNIT_2026-11-15.md).

---


## M19 P2.2 — QUATRIÈME GROUPE NATIF BOBS, témoignage AP20 isolé (15/11/2026)

**Accord de l'auteur : « on se lance »** pour le quatrième bloc natif. Le premier incrément est volontairement **une preuve d'infrastructure** : `tools/build_m19_p22_fourth_unit_probe.py` reconstruit en mémoire une **bibliothèque expérimentale à quatre groupes** à partir de R84 v0.13.29 `LAST_GOOD`, conserve les 76 commandes R84 et les trois corps C2P/IFF/AGA, ajoute seulement `Aga Bob Probe` (témoin qui renvoie 1, **aucun dessin de Bob**). Le véritable `Aga Bob Batch(Bank,Count)` n'est **pas** encore implémenté et ne doit pas être présenté comme disponible.

**Gate A :** `tools/test_m19_p22_fourth_unit_probe.py` utilise l'émulateur Unicorn MC68020 pour l'interpréteur, le dispatcher V2, l'exécution du témoin et les retours ABI. [Workflow dédié](../.github/workflows/m19-p22-fourth-unit-gate-a.yml) : en cas de succès, dépose un fichier **expérimental téléchargeable** `M19_P22_4UNIT_PROBE_GATE_A_ONLY`. **En attendant le résultat CI, les Gates A/B/C P2.2 sont non validées.** Témoin AMOS volontairement placé sous `tests/design/M19_P22_4UNIT_PROBE_01.asc` ; **ne pas l'utiliser avec R84 seule**.

**Protection :** `dist/AMOSPro_AGA.Lib` et `dist/AMOSPro_AGA_LAST_GOOD.Lib` restent strictement inchangés, tout comme l'unique ASC actif `tests/current/M19_P21_ZCACHE_BENCH_01.asc` (P2.1 PASS). `main` seulement, aucune branche/tag/release. [Contrat et statut](M19_P22_FOURTH_BOBS_UNIT_2026-11-15.md). Prochaine étape si Gate A PASS : Gate B WinUAE et Gate C Compiler avec binaire expérimental, puis étude de la boucle Batch AGAPIC/FICON8 et de ses appels inter-unités.

---


## M19 P2.1 — DERNIER BENCHMARK TERMINÉ : Gate B Runtime 68020 PASS (15/11/2026)

**Journal utilisateur :** `M19_P21_ZCACHE_RUNTIME.TXT`, `RUN_MODE RUNTIME`, `PRG_STATE 1`, `CPU 68020`, `CPU_ATTNFLAGS 3`, `RESULT 1`, `VERDICT PASS`, `ERR 0` ; profil 14 MHz/JIT OFF précisé par l'auteur (non enregistré par le programme). **240 frames, 9 088 dessins, cinq invalidations, douze séries complètes**, `SORT_CALLS_TOTAL 1225`, `CACHE_BUILDS_TOTAL 17`, `CACHE_HITS_TOTAL 1188`, erreurs Sort/Fill/Draw/Swap 0/0/0/0, `SAFE_RETRIES 0`, `SWAP_RETRIES 0`, deltas Chip/Fast 0, `CLOSE_RETURNED 1`.

**Résultats (moyenne P0/P1, Timer PAL nominal 20 ms/tick) :** temps de composition BASE → CACHE : **4 Bobs 60,17 → 56,67 ms/frame (−5,8 %)** ; **8 Bobs 96,33 → 81,33 (−15,6 %)** ; **16 Bobs 189,67 → 132,00 (−30,4 %)**. Présentation VBL/Swap compris : 4 Bobs 80 → 61 ms, 8 Bobs 101 → 100 ms, 16 Bobs 200,5 → 140 ms.

**Conclusion :** le cache de l'ordre `(Z, ID)` avec invalidation explicite est recommandé dans le gestionnaire BASIC ; aucun changement de production n'est autorisé par ce test. Le dessin et le fond demeurent coûteux à 16 Bobs. **Fin du dernier essai demandé ; ne pas proposer une nouvelle campagne de benchmark.** Aucune API native décidée, R84 v0.13.29 `LAST_GOOD` intacte, `main` uniquement. Gates Compiler M19 et matériel physique non testées.

**Rapport officiel :** [Résultats M19 P2.1 Z-cache 68020/noJIT](../benchmarks/RESULTATS_M19_P21_ZCACHE_68020_NOJIT_2026-11-15.md). Seul ASC actif inchangé : [M19_P21_ZCACHE_BENCH_01.asc](../tests/current/M19_P21_ZCACHE_BENCH_01.asc).

---


## M19 P2.1 — dernier essai Z BASE vs CACHE, profil 68020 sans JIT (15/11/2026)

**Décision auteur :** « dernier essai », directement sous profil **WinUAE MC68020 14 MHz, PAL, JIT OFF**. **Un seul ASC actif** : [tests/current/M19_P21_ZCACHE_BENCH_01.asc](../tests/current/M19_P21_ZCACHE_BENCH_01.asc). L'ancien banc [M19_P2_BENCH_BOBS_01.asc](../tests/passed/M19_P2_BENCH_BOBS_01.asc) est **archivé avec son blob Git identique** (`4345d8728af1d6dba29a5936463219ac49b3b109`), et son [rapport 68020 PASS](../benchmarks/RESULTATS_M19_P2_BOBS_68020_14MHZ_NOJIT_2026-11-15.md) reste la référence.

**P2.1 PRET, AUCUN LOG WinUAE ENCORE :** même source AGAPIC/FICON8 que P2 (4,8,16 objets) ; `BASE` trie à chaque frame, `CACHE` conserve l'ordre jusqu'à modification Z/visibilité/compte. Cinq contrôles d'invalidation avant mesure ; deux passages inversés BASE→CACHE puis CACHE→BASE. Chaque mode × N × passage : 120 demandes d'ordre, 60 compositions fond+Bobs (sans Swap) et 20 VBL+Swap. 120 Fill séparés ; résultat attendu `FRAME_OK 240`, `DRAW_OK 9088`, `SORT_CALLS_TOTAL 1225`, `CACHE_BUILDS_TOTAL 17`, `CACHE_HITS_TOTAL 1188`, `CACHE_INVALID_TESTS 5`, `BENCH_CASES 12`, `RESULT 1`, `ERR 0`. **Gate B de P2.1 à recevoir**, ne pas assimiler au précédent PASS.

**Journal attendu :** `RAM:M19_P21_ZCACHE_RUNTIME.TXT`, voir [instructions tests/current](../tests/current/README.md) et [protocole détaillé](../benchmarks/README_M19_P21_ZCACHE_68020_NOJIT.md). Échap signale `ERR 41`. `Timer` PAL nominal 20 ms/tick, aucune mesure de cycles CPU directe. Toute attente Safe en phase COMP invalide l'interprétation « temps CPU pur ». Pas d'AMOS Compiler ni de matériel physique testé pour P2.1.

**Aucun changement de bibliothèque :** R84 v0.13.29 `LAST_GOOD` protégée ; `main` uniquement, **aucune branche ni commande AP20 native nouvelle**. Le résultat du dernier A/B doit guider la décision sur le tri BASIC, pas déclencher automatiquement une nouvelle API.

---


## M19 P2 — benchmark MC68020/14 MHz/JIT OFF PASS ; analyse et prochaines optimisations (15/11/2026)

**Nouveau journal utilisateur :** `M19_P2_BENCH_BOBS_RUNTIME 68020 14Mhz noJIT.TXT`. `RUN_MODE RUNTIME`, `PRG_STATE 1`, `CPU 68020`, `CPU_ATTNFLAGS 3`, `RESULT 1`, `VERDICT PASS`, `ERR 0`, `FRAME_OK 240`, `DRAW_OK 9088`, erreurs Sort/Fill/Draw/Swap `0/0/0/0`, `SAFE_RETRIES 0`, `SWAP_RETRIES 0`, Chip/Fast delta 0, `CLOSE_RETURNED 1`. **14 MHz et JIT OFF déclarés par l'auteur, non auto-journalisés.** Bibliothèque R84 `LAST_GOOD` et source benchmark intactes.

**Deux passages, ticks bruts** (800 tris / 120 fonds / 120 compositions / 40 présentations par charge) :
- **4 Bobs :** tri 162/163 ; fond 188/188 ; comp 360/361 ; disp 160/160.
- **8 Bobs :** tri 604/604 ; fond 188/188 ; comp 578/577 ; disp 202/201.
- **16 Bobs :** tri 2347/2347 ; fond 188/188 ; comp 1137/1137 ; disp 401/401.

**PAL nominal 20 ms/tick :** composition ~**60,08 / 96,25 / 189,50 ms/frame** ; présentation ~**80,00 / 100,75 / 200,50 ms/frame** ; tri BASIC ~**4,06 / 15,10 / 58,68 ms/appel** (4/8/16). Fond constant ~31,33 ms/frame ; reste de dessin estimé ~6,2 ms par Bob, selon soustraction de séries indépendantes. À 16 objets, le tri représente ~31 % du temps de composition, avec des Z pourtant fixes.

**Comparaison :** 68030 avec JIT activé (test précédent PASS) composait ~23,25 / 23,42 / 23,83 ms/frame, non extrapolable au 68020 sans JIT. [Rapport 68020 et analyse détaillée](../benchmarks/RESULTATS_M19_P2_BOBS_68020_14MHZ_NOJIT_2026-11-15.md) · [Rapport 68030/JIT](../benchmarks/RESULTATS_M19_P2_BOBS_68030_JIT_2026-11-15.md). Les deux benchmarks sont qualifiés **Runtime WinUAE**, pas Compiler ou matériel.

**Suite recommandée, non engagée :** benchmark A/B **cache d'ordre Z en BASIC** (trier uniquement si Z, création, suppression, visibilité changent), puis mesure isolée des formats AGAPIC opaque/masqué et FICON8 et de la stratégie de fond. **Ne pas créer d'API native sans preuve d'un gain ciblé.** Le test actif reste `tests/current/M19_P2_BENCH_BOBS_01.asc`, seul ASC. P2.0 fonctionnel archivé, R84 `LAST_GOOD` inchangée, `main` uniquement.

---


## M19 P2 — benchmark complet 68030/JIT PASS, 68020 sans JIT attendu (15/11/2026)

**Second journal utilisateur `M19_P2_BENCH_BOBS_RUNTIME(1).TXT` :** WinUAE Runtime, `CPU 68030`, **JIT activé selon l'auteur (non enregistré dans le log)**, `RESULT 1`, `VERDICT PASS`, `ERR 0`, `FRAME_OK 240`, `DRAW_OK 9088`, `DRAW_FAIL 0`, `SWAP_FAIL 0`, `SAFE_RETRIES 1` global, `COMP_SAFE_RETRIES 0` sur les six séries, Chip/Fast delta 0, fermeture 1.

**Ticks P0/P1 (800 tris / 120 fonds / 120 compositions / 40 présentations) :** N4 tri 0/0, fond 139/140, comp 140/139, disp 80/80 ; N8 tri 1/1, fond 140/139, comp 140/141, disp 80/80 ; N16 tri 6/6, fond 139/139, comp 143/143, disp 80/80. `Timer` PAL 20 ms/tick nominal : composition ≈ 23,25 / 23,42 / 23,83 ms/frame. **Ne pas extrapoler cette exécution JIT au MC68020 physique.**

**Rapport de référence :** [68030 JIT PASS](../benchmarks/RESULTATS_M19_P2_BOBS_68030_JIT_2026-11-15.md) ; [premier run interrompu](../benchmarks/RESULTATS_M19_P2_BOBS_4_8_16_2026-11-15.md) conservé. Source `tests/current/M19_P2_BENCH_BOBS_01.asc` inchangée, seul ASC actif, bibliothèque R84 v0.13.29 `LAST_GOOD` inchangée.

**Suite annoncée :** nouvel essai du même ASC en **MC68020 à 14 MHz, JIT OFF, PAL** ; conserver le journal distinct. Aucune API native approuvée.

---


## M19 P2 — premier journal benchmark 4/8/16, arrêt Échap (15/11/2026)

**Source active inchangée :** [tests/current/M19_P2_BENCH_BOBS_01.asc](../tests/current/M19_P2_BENCH_BOBS_01.asc) (SHA blob `4345d8728af1d6dba29a5936463219ac49b3b109`). Bibliothèque R84 v0.13.29 `LAST_GOOD` inchangée. CI [`6138657` Artifact integrity PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43691301111).

**Journal utilisateur `M19_P2_BENCH_BOBS_RUNTIME.TXT` :** `RUN_MODE RUNTIME`, CPU annoncé `68030`, `RESULT 0`, `VERDICT FAIL`, **`ERR 20` = `Aga Key` a retourné 69 (Échap)**, `FRAME_OK 41/240`, `DRAW_OK 1736` (arithmétique des phases cohérente), `DRAW_FAIL 0`, `SWAP_FAIL 0`, `SAFE_RETRIES 0`, `SWAP_RETRIES 0`, `CHIP_DELTA 0`, `FAST_DELTA 0`, `CLOSE_RETURNED 1`.

**Mesures partielles P0 :** 4 Bobs : tri `0` tick/800, fond `139` ticks/120, composition `140` ticks/120, présentation `80` ticks/40 ; 8 Bobs : tri `1`, fond `140`, composition `140`, présentation **non terminée**. **16 Bobs et second passage totalement non mesurés**, les cases zéro sont des valeurs par défaut. Timer PAL nominal 20 ms/tick ; 4/8 composition ≈ 23,33 ms/frame, surtout liée au fond, mais la précision du timer et le mode Runtime interdisent d'en déduire une accélération ou une conclusion native. [Rapport détaillé](../benchmarks/RESULTATS_M19_P2_BOBS_4_8_16_2026-11-15.md).

**Prochaine action :** refaire l'ASC **inchangé** sans presser Échap, laisser 240 frames, conserver le fichier RAM: avant tout nouvel essai. Si `ERR 20` survient sans appui Échap, instrumenter le clavier au lieu de présumer une erreur d'utilisateur. Pour l'analyse cible, exécuter ensuite 68020/14MHz, PAL/JIT OFF, séparément du 68030. **Gate B benchmark non acquise ; aucune API native décidée.**

---


## M19 P2 — benchmark 4, 8 et 16 Bobs PRÊT, WinUAE à exécuter (15/11/2026)

**Accord utilisateur « ok » pour le benchmark proposé après le PASS P2.0.** Bibliothèque R84 v0.13.29 `LAST_GOOD` inchangée, `main` uniquement. Aucune nouvelle instruction native, API AP20, branche ou release.

**Seul ASC actif :** [tests/current/M19_P2_BENCH_BOBS_01.asc](../tests/current/M19_P2_BENCH_BOBS_01.asc). Le P2.0 validé Runtime est archivé **octet pour octet** dans [tests/passed/M19_P2_OBJECTS_01.asc](../tests/passed/M19_P2_OBJECTS_01.asc) ; son [rapport PASS](M19_P2_WINUAE_RUNTIME_2026-11-15.md) reste la preuve, **pas** le benchmark qui n'a pas encore été testé.

**Protocole :** [benchmarks/README_M19_P2_BOBS_4_8_16.md](../benchmarks/README_M19_P2_BOBS_4_8_16.md). 4/8/16 objets, sources partagées générées avant chrono (1/4 AGAPIC masqués, 1/4 AGAPIC opaques, 1/2 FICON8 masqués), deux passages `P0/P1`. `Timer` PAL : **800 tris BASIC**, **120 Fill seuls**, **120 compositions sans Swap**, **40 frames VBL+Swap** par charge et passage. `Safe` contrôlé avec retries bornés, `Aga Swap` explicite, zéro dessin en interruption. Le banc **n'inclut pas AMAL**, afin d'isoler tri + dessin.

**Attendu :** exécution AMOS Runtime sous WinUAE AGA PAL / 68020 14MHz / JIT OFF (68030 possible pour contrôle séparé), banques 11..23 libres, rapport `RAM:M19_P2_BENCH_BOBS_RUNTIME.TXT`. `RESULT 1`, `ERR 0`, 16 objets préparés, `FRAME_OK 240`, `DRAW_OK 9088`, aucun échec Draw/Swap. Les champs `N4/N8/N16_P0/P1_*_TICKS` contiennent les **mesures à recevoir**. Attention : `Timer` donne un temps écoulé, pas des cycles CPU ; retries Safe/Swap à conserver.

**Statut : source construite et contrôlée statiquement, mais Gate B benchmark / chiffres WinUAE NON VALIDÉS.** Compiler M19 et Amiga physique non testés. La décision d'implémenter un gestionnaire natif n'est pas prise.

---


## M19 P2.0 — Gate B Runtime WinUAE PASS (journal reçu le 15/11/2026)

**Source de référence :** `tests/current/M19_P2_OBJECTS_01.asc` (sous-routines à préfixe `_`), bibliothèque R84 v0.13.29 `LAST_GOOD` inchangée. L'auteur a transmis `M19_P2_OBJECTS_RUNTIME.TXT`. **Gate B du prototype P2.0 PASS dans ce scénario** (`RUN_MODE RUNTIME`, `PRG_STATE 1`, CPU déclaré 68030, `RESULT 1`, `VERDICT PASS`, `ERR 0`).

**Mesures :** 240 frames, sources AGAPIC/FICON8 `6/4`, cinq objets créés et un supprimé, ID périmé/frame invalide/banque absente refusés `1/1/1`, masquage et réapparition `1/1`, priorité Z `2`, égalité stable `1`, sonde de superposition `PROBE_OK 1`/`PIXEL_DIFF 1`, 4 cas de clipping, 2 objets intégralement hors écran, 217 frames avec quatre objets dessinés, mouvements AMAL `239/239`, changements de frames `15/10`, `DRAW_FAIL 0`, `SWAP_FAIL 0`, Chip/Fast delta `0/0`, `CLOSE_RETURNED 1`. [Rapport complet](M19_P2_WINUAE_RUNTIME_2026-11-15.md).

**Qualification limitée :** WinUAE Runtime 68030, 320×256, 256 couleurs/8 plans, banc P2.0 uniquement. **Ni AMOS Compiler M19 (Gate C), ni `PRG_STATE 0`, ni Amiga AGA physique (Gate D), ni cadence 50 FPS ne sont établis** par ce journal. La sonde RLE porte sur un seul pixel. Aucun développement d'API native approuvé.

**CI sur le commit préexistant `c65c820` :** [Artifact integrity PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43690337384) et [R84 Gate A ciblée PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/43690337256). La validation Runtime ci-dessus est **indépendante** de cette CI. Le journal utilisateur ne comprend pas les valeurs affichées `LOG OPEN ERR` / `LOG CLOSE ERR`.

**Suite conseillée :** mesurer d'abord le coût CPU/Chip du gestionnaire BASIC avec des charges croissantes, puis décider si des commandes AP20 natives sont réellement justifiées. L'étude des sprites matériels AGA reste le volet P3 distinct. Conserver la bibliothèque et le banc P2.0 validé sans modification.

---


## M19 P2.0 — correction du nom des sous-routines et préflight (15/11/2026)

**Retour WinUAE de l'auteur :** capture AMOS Professional avec `Syntax error` à `Gosub Sort _OBJECTS`. Cause vérifiée : `SORT` est un mot-clé AMOS et le nom source `SORT_OBJECTS` était séparé en deux tokens. Le commit source déjà présent sur `main`, [`18b01a6`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/18b01a6976b9ac61a2c2bf676e69da558f8571b2), préfixe les 7 sous-routines et tous leurs `Gosub` par `_` (dont `_SORT_OBJECTS`), sans changer leurs traitements ni la bibliothèque R84.

**Régression CI identifiée :** le test historique `tools/test_current_ram_log.py` imposait `End` comme dernière instruction physique. Le P2.0 utilise **`End` puis les sous-routines `Gosub` terminées par `Return`**, syntaxe normale. Le contrôle est adapté pour accepter ce cas **sans autoriser un programme sans End ni boucle infinie terminale**. `tools/test_current_amos_blocks.py` signale désormais les noms commençant par une commande réservée (`SORT_`, `MOVE_`, etc.) et inclut un test de régression pour `Gosub SORT_OBJECTS`.

**Statut :** correction structurelle / source uniquement ; **un nouvel essai AMOS/WinUAE reste nécessaire** avant de prétendre P2.0 Gate B PASS. P1 archived unchanged, `LAST_GOOD` inchangée, aucun nouveau token/AP20. [Test actif](../tests/current/M19_P2_OBJECTS_01.asc) · [Consignes](../tests/current/README.md).

---


## M19 P2.0 — prototype BASIC, un seul ASC actif (15/11/2026)

**Accord auteur : « ok go » pour commencer le prototype P2.0**, pas d'autorisation d'ajouter un token/une API native. R84 v0.13.29 `LAST_GOOD` protegee, 68020 minimum. L'experience AP20 V3 parallele du commit `a36c8ed` est hors du perimetre M19 ; aucun de ses fichiers n'est modifie.

**Unique test actif :** [tests/current/M19_P2_OBJECTS_01.asc](../tests/current/M19_P2_OBJECTS_01.asc). Le banc P1 WinUAE-PASS a ete **archive octet pour octet** dans [tests/passed/M19_P1_AGAPIC_BOBS_01.asc](../tests/passed/M19_P1_AGAPIC_BOBS_01.asc). Ne pas annoncer P2.0 PASS sans journal WinUAE.

**Contenu :** gestionnaire AMOS BASIC par `Dim` et `Gosub/Return` : 4 objets initiaux (2 AGAPIC AMAL manuel + 1 FICON8 BASIC + 1 AGAPIC opaque BASIC), masquage/retour, changements de frames cadences, tri stable Z/ID, sondes 1x1 de priorite, quatre clips et culling, suppression ID4 puis nouveau ID5, refus d'ID mort et de frame/banque invalides. Fond complet sur back buffer Safe, `Aga Swap` explicite, journal `RAM:M19_P2_OBJECTS_RUNTIME.TXT`. Dimension 320x256x256, sources generees par le test, banques 11..23 libres.

**Qualification :** controles structurels de source et simulation de compteurs de 240 frames, **pas une compilation ni une execution AMOS**. Gate B P2.0 Runtime WinUAE EN ATTENTE ; C Compiler, D materiel et mode interprete strict non testes. Voir [instructions](../tests/current/README.md) et [contrat P2](M19_P2_OBJECT_MANAGER_CONTRACT.md). Reprendre directement avec le log WinUAE, puis decider si la gestion native est vraiment necessaire.

---


## M19 P2 — contrat d'objets proposé, pas d'API nouvelle (15/11/2026)

**Nouvelle référence de conception :** [M19_P2_OBJECT_MANAGER_CONTRACT.md](M19_P2_OBJECT_MANAGER_CONTRACT.md). L'auteur a autorisé l'étude P2. Proposition de **prototype d'abord en AMOS BASIC**, réutilisant AGAPIC v1/v2 et FICON8, avec objets logiques (ID, source/frame, X/Y et hotspot, Z stable, visibilité), mouvement BASIC ou AMAL manuel, composition uniquement sur back buffer Safe, zéro rendu en interruption et Swap explicite.

**Historique avant feu vert P2.0 :** proposition de contrat ; la version actuelle de reprise est en tête du fichier. Aucune signature AP20 native approuvée ; le P1 WinUAE PASS est maintenant archivé. R84 v0.13.29 `LAST_GOOD` et archives intactes.

**CI du commit P1-documentation :** les marqueurs de version EN/FR sont désormais validés dans le contrôle README ; un ancien préflight `tools/test_opt020_p1e_benchmark_static.py` rejette encore `M19_P1_AGAPIC_BOBS_01.asc` parce que sa liste de noms possibles s'arrête à R84. Le garde est limité au **benchmark historique hors tests/current** + **unique ASC actif** dans cette mise à jour. Pas de modification des formules du benchmark ni du binaire. **CI complète à revérifier**.

**Suite :** validation du contrat P2, puis un ASC P2.0 BASIC en remplaçant/archivant proprement le P1 courant ; Gate B Runtime sur le nouveau scénario, avant toute décision d'API native. Aucun sprite matériel : sujet P3.

---


## M19 P1 — Gate B Runtime WinUAE PASS (journal reçu le 15/11/2026)

**Source testée :** `tests/current/M19_P1_AGAPIC_BOBS_01.asc`, R84 v0.13.29 `LAST_GOOD` intacte. Journal auteur `M19_P1_AGAPIC_BOBS_RUNTIME.TXT` et capture WinUAE.

**Résultats :** `PRG_STATE 1`, `CPU 68030`, `RESULT 1`, `VERDICT PASS`, `ERR 0`, `CAP_OK 6`, `META_OK 6`, `PROBE_OK 1`, `PIXEL_DIFF 1`, `FRAME_OK 240`, déplacements 239/239, 15/10 changements d'image, 3 inversions de priorité, 46 frames avec chevauchement, 240 clips, 0 échecs de dessin/Swap, delta Chip/Fast 0, fermeture 1. **P1 Gate B PASS** sur le scénario Runtime 68030, 8 plans. [Rapport](M19_P1_WINUAE_RUNTIME_2026-11-15.md).

**Limites :** aucune validation M19 Compiler Gate C, interprété strict ni Amiga physique Gate D ; aucun nouvel objet matériel ni API.

**CI GitHub :** échec antérieur dans `tools/test_readme_api_coverage.py` en raison des marqueurs exacts de version absents des deux README, sans relation avec le rendu P1. Libellés ajustés dans ce commit documentaire, **nouvelle CI à vérifier**.

**Suite :** concevoir et faire valider le contrat d'objets P2 avant toute signature d'API ou implémentation native.

---


## M19 P1 EN COURS — multi-Bobs AGAPIC v1/v2 (14/11/2026)

**Unique ASC actif** : [tests/current/M19_P1_AGAPIC_BOBS_01.asc](../tests/current/M19_P1_AGAPIC_BOBS_01.asc). P0 archivé à [tests/passed/M19_P0_AMAL_BOBS_01.asc](../tests/passed/M19_P0_AMAL_BOBS_01.asc). Bibliothèque R84 v0.13.29 `LAST_GOOD` intacte ; `main` uniquement.

**Historique avant la validation Runtime P1 : prototype préparé** : six images AGAPIC 24×24, v1/v2, masquées et opaques, deux canaux AMAL en synchronisation manuelle, animation d'image contrôlée toutes les 16/24 frames, ordre de rendu alterné, comparaison de deux captures RLE 1×1 avec ordre de dessin inversé, quatre clips et redessin du fond dans le back buffer Safe avant Swap.

**Essai attendu :** AMOS Runtime, 320×256×256, banques 11..19 libres, puis journal `RAM:M19_P1_AGAPIC_BOBS_RUNTIME.TXT` et observation visuelle. `CAP_OK 6`, `META_OK 6`, `PIXEL_DIFF 1`, `FRAME_OK >= 180`, mouvements, frames, priorités, `DRAW_FAIL 0`, `SWAP_FAIL 0`, fermeture correcte. Gate B P1 maintenant attestée (voir première section) ; Gates C/D non testées. [Consignes](../tests/current/README.md) · [Plan M19](M19_SPRITES_BOBS_AMAL_PLAN.md).

---


## M19 P0 — résultat WinUAE et suppression du clignotement (14/11/2026)

**Validation reçue :** `M19_P0_AMAL_BOBS_RUNTIME.TXT` : `PRG_STATE 1` (Runtime), `CPU 68030`, `RESULT 1`, `ERR 0`, 211 frames, déplacements X/Y = 210/210, aucun refus Draw/Swap, mémoire Chip/Fast à delta 0, `CLOSE_RETURNED 1`. Le rendu des deux Bobs a été confirmé. **Gate B M19 P0 PASS dans ce scénario** ; aucune extrapolation au mode strictement interprété, Compiler ou matériel physique.

**Diagnostic visuel :** le clignotement était lié aux expressions AMAL `Let A=3-A` et `Let A=7-A` (alternance d'image à chaque frame), pas à une erreur observée de dessin/Swap. L'auteur confirme qu'il disparaît en retirant ces expressions. Source `tests/current/M19_P0_AMAL_BOBS_01.asc` mise à jour pour conserver les images fixes 1 et 3. **Nouveau journal de la version corrigée non reçu** ; le PASS chiffré correspond à la version initiale.

**Suite engagée :** P1 a désormais son banc actif ; voir la première section. Conserver R84 `LAST_GOOD` et ne pas ajouter d'API sans contrat approuvé. [Rapport](M19_P0_RUNTIME_DIAGNOSTIC_2026-11-14.md) · [Plan](M19_SPRITES_BOBS_AMAL_PLAN.md).

---


## Chantier M19 P0 ENGAGE — 14/11/2026 (apres R84 promue)

**Plan de référence approuvé :** [M19 sprites matériels, Bobs et AMAL](M19_SPRITES_BOBS_AMAL_PLAN.md). Première étape : AMAL manuel (`Synchro Off`, deux programmes `Amal ... To adresse`, `Synchro` dans la boucle BASIC), deux Bobs logiciels via `Aga F Icon` dans le back buffer AGA privé, sans dessin en interruption. **Aucune nouvelle commande native** ; R84 et `LAST_GOOD` restent identiques et protégées.

**Test AMOS courant unique :** `tests/current/M19_P0_AMAL_BOBS_01.asc` (remplace comme banc actif l'ancien R84 déjà figé dans `tests/passed/AGAPIC_R84_V1_V2_01.asc`). Ce P0 est un prototype source et doit être contrôlé sous AMOS/WinUAE ; **Gate B M19 P0 Runtime désormais attestée sur le scénario initial ; Gate C et mode strictement interprété non attestés**. Rapport attendu `RAM:M19_P0_AMAL_BOBS_<RUN_MODE>.TXT`. Suivre [tests/current/README.md](../tests/current/README.md). Un seul ASC courant et aucun binaire M19.

---


## R84 v0.13.29 — PROMUE `LAST_GOOD` le 14/11/2026 (autorisation explicite)

**Circuit unique sur `main` :** `dist/AMOSPro_AGA.Lib` = `dist/AMOSPro_AGA_LAST_GOOD.Lib`, **67 904 octets**, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`, **76 commandes / 85 entrées AP20**, trois modules C2P/IFF/AGA (5 558 / 2 508 / 56 580 octets). **R83 historique** : SHA256 `01cc389fc5d28f306e52c7e4ec29b653d56c92807289c51731e685b0d3469feb`, 64 188 octets, reconstruite par `tools/build_aga_r83_modular.py` et conservée dans Git.

**Validation :** Gate A CPU native/CI PASS (44 cas Info + 47 captures) ; **Gate C AMOS Compiler PASS** sur WinUAE 68030 avec une banque incluse lors de la compilation, 4/8 plans, `RESULT 1`, `ERR 0`, `CLOSE_RETURNED 2`, Chip 0 et Fast **−11 920 octets**. **Gate B Runtime corrigée : NON attestée séparément**, ce que l’auteur accepte en autorisant la promotion, sans nouvel essai. Quatre fichiers ABK restent dans `RAM:` au moment de la mesure Fast ; aucune fuite native n'est établie par ce delta. `PRG_STATE 0` strict et Amiga physique Gate D non testés.

**Test actif unique :** `tests/current/AGAPIC_R84_V1_V2_01.asc`, copie identique figée dans `tests/passed/`. Pas de branche ni binaire parallèle, aucun tag, release GitHub ou publication Aminet. [Rapport de promotion](AGAPIC_R84_LAST_GOOD_PROMOTION_2026-11-14.md) · [Journal compilé](AGAPIC_R84_COMPILER_GATE_C_2026-11-14.md).

Les états R84 candidate, R83 et antérieurs ci-dessous sont **historiques**.

---

## HISTORIQUE — R84 v0.13.29 avant promotion (14/11/2026)

- **Unique binaire de travail :** `dist/AMOSPro_AGA.Lib`, R84 **67 904 octets**, SHA256 `46f274c6051f171132f4dcf6f0e8c3a8ccef16162dfa6a804cab6c3a7bf08e6d`, 76 commandes / 85 entrées AP20 ; unités C2P 5 558, IFF 2 508, AGA/AGAPIC 56 580 (marge 8 954 octets).
- **`LAST_GOOD` R83 protégée :** `dist/AMOSPro_AGA_LAST_GOOD.Lib`, 64 188 octets, SHA256 `01cc389fc5d28f306e52c7e4ec29b653d56c92807289c51731e685b0d3469feb`, ses Gates A/B/C validées. **R84 candidate NON PROMUE.**
- Nouveaux points d’entrée : `Aga Bank Image Info(Bank,Champ)` (5 champs, v1 palette/ModeID absents=0, échec=-1) et `Aga Bank Image Capture(Bank,X,Y,Width,Height,TransparentIndex,Version)` (v1 ou v2). Ancienne `Aga Image Capture` préservée.
- **Gate A native CPU/CI R84 PASS** : 44 cas d'Info v1/v2, 47 captures v1/v2 sur vrai 68020 émulé, structure AP20/ABI, métadonnées/flux RLE, palette/ModeID, banque occupée, mémoire, dispatch.
- **Gates B Runtime WinUAE et C AMOS Compiler EN ATTENTE.** Test unique actif : `tests/current/AGAPIC_R84_V1_V2_01.asc`. Le test R83 est déjà dans `tests/passed`. Exécuter les 2 modes, collecter `RAM:AGAPIC_R84_RUNTIME.TXT` et `RAM:AGAPIC_R84_COMPILED.TXT`. Ne pas déduire une Gate D physique ni `PRG_STATE 0`.
- Pas de nouvelle branche, pas de tag/release/Aminet, pas de binaire parallèle. Ne promouvoir que sur nouvelle autorisation explicite.

[Roadmap](ROADMAP.md) · [Contrat](AGAPIC_R84_V1_V2_CONTRACT_2026-11-14.md) · [Rapport Gate A](AGAPIC_R84_GATE_A_2026-11-14.md).

Les sections R83 et antérieures ci-dessous sont **historiques**.

---

## ÉTAT COURANT — R83 v0.13.28 PROMUE LAST_GOOD (14/11/2026)


## 27-11-2026 — S2c P1a/P1b validés, P1c intégré en source

- P1a : 114 cas, Gate A complète [46071110206](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46071110206) PASS ; correctif hauteur 1.
- P1b : 75 scénarios de registre v5, [46071530949](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46071530949) PASS.
- P1c : [intégration publique et Close/End](M19_S2C_P1C_PUBLIC_MIXED_2026-11-27.md), Gate A en attente. S2r active et LAST_GOOD protégée.
