# G4 — Sprites et Bobs : dimensions écran réelles, Copper à sécuriser

**État au 7 décembre 2026 · branche `main` · sources uniquement, pas de publication de Lib.**

## G4-P11

**Résolveur Bob dynamique, régressions publiques et deux cycles complets de coexistence Sprite/Bob : PASS locaux et en CI sur la candidate exacte, sous modèle OS.** Cette preuve porte sur la nouvelle image décrite ici ; le reçu P10 ci-dessous reste conservé avec son SHA, sa CI et son périmètre propres.

### Delta natif et provenance

Le [nouvel adaptateur source opt-in](../tools/m19_g4_bob_resolve_source.py) authentifie le résolveur et le bridge S2k historiques, puis fournit une copie source au [builder G4](../tools/build_m19_g4_sprite_public_link.py). Le builder reconstruit d'abord P10 **BYTE EXACT**, SHA256 `a34a19e17e96d661d79304af1c05a65d44ff24e724e40612bad94aac9e16af8d`, et authentifie l'ancienne queue Bob avant son remplacement. Il ne modifie aucun source historique. Le builder impose désormais un contrôle automatique de l'image P10 entière BYTE EXACT avant la substitution Bob. **Le nouveau build confirme cette garde et reproduit le même SHA256 P11 `024bf4e91dc7c1d0af5690ef260f60a45a2b11067793aeb7a4d5d052dfe34ff2`.**

Deux dépendances devaient être corrigées ensemble. `br_context` exigeait encore un écran 320×256 ; `br_geometry` réutilisait ces constantes pour les tests d'origine et le clipping. De plus, la queue Bob possède **sa propre copie de `s2k_validate`** : la version dynamique déjà présente dans le groupe Sprite ne changeait pas ce validateur local. Le tail P11 assemble donc le [noyau G4 dynamique](../src/native/m19_g4/M19_G4_COLLISION_DYNAMIC_MC68020.s) avec le résolveur adapté.

Le nouveau contexte admet W=16..32767 et H=1..32767, capture W/H dans chacun de ses deux snapshots et exige leur égalité avant publication. Chaque snapshot passe de 48 à 56 octets ; la frame privée passe de 352 à 368 octets, sans changer le descripteur de sortie de 56 octets. Le clipping lit les dimensions capturées, sans nouvelle lecture tardive du State. Les dimensions d'image du résolveur passent à 32767 ; **l'ID d'image conserve sa borne actuelle 1..4096**, issue du contrat existant. Les limites globale/locale, l'identité relue, les hotspots signés, les flips, les contrôles d'étendue et les sorties inchangées en cas de refus restent vérifiés.

| Identité P11 en mémoire | Valeur constatée |
| --- | --- |
| Image liée | **194956 octets**, SHA256 `024bf4e91dc7c1d0af5690ef260f60a45a2b11067793aeb7a4d5d052dfe34ff2` |
| Delta par rapport à P10 | **Seul le groupe Bob 248 change** ; ses 61008 premiers octets sont identiques |
| Queue Bob | 2314 → **2334 octets** ; entrée groupe 61008, offset dispatcher UWORD **60974** conservé |
| Unité Bob | **63342 octets**, **2192 libres** sur 65534 |
| Liaisons | Sprite→Bob **310**, **16694** avec réserve de 16 Kio ; maximum public PC16 **6390**, inchangés |
| Inventaire | **257 AP20 / 118 noms / 119 signatures**, tokens et titre conservés ; CORE 145 → LIFE 146 inchangé |

Les cinq callbacks du bridge restent dérivés des labels source Bob préservés et sont joints en PC32 ; l'identité reste relative au vrai State. Le lien G2384 est authentifié avant le delta P11 : son reçu strict et ses onze tests de relocation ne sont pas élargis pour accepter une autre provenance.

### Qualification P11 constatée

Le [banc du résolveur](../tools/test_m19_g4_bob_resolve_cpu.py) reçoit directement l'image liée, sans la reconstruire. Il exécute ses véritables bridge, résolveur et noyau MC68020 à deux adresses de code. Les services Bob sont des modèles explicites permettant d'injecter les dérives ; ce banc ne constitue pas une preuve de rendu de Bobs actifs.

| Bloc | Preuve locale sur P11 | CI P11 |
| --- | --- | --- |
| Provenance et liaison | **PASS** : image P10 entière BYTE EXACT avant delta, ancienne queue S2k authentifiée, préfixe Bob identique, unité AP20 et PC16 contrôlés ; build frais P11 identique | **PASS** |
| Résolveur dynamique, banc final durci | **94 descripteurs + 96 comparaisons rectangle/pixel par placement, deux placements : 380 PASS** | **PASS** |
| Helpers Sprite et garde canal 1 | **322 helpers + 68 contrôles natifs PASS** | **PASS** |
| [Pont mixte public](../tools/test_m19_g4_sprite_bob_cpu.py) | **Deux cycles PASS**, runtime/Sprite16 et direct/Sprite64 ; chacun **27 requêtes publiques / 19 passages du pont** ; positifs 320×256, 352×288/16 couleurs et 640×480/256 ; callbacks Bob modélisés | **PASS** |
| Régressions publiques sur la nouvelle image | **25 scénarios P9, six cycles de commandes et dix-huit fermetures PASS** ; nouvelle exécution locale sur P11, distincte du reçu P10 | **PASS** |
| [Coexistence Sprite/Bob actifs](../tools/test_m19_g4_sprite_bob_active_cpu.py) | **Deux cycles complets PASS locaux et CI** : runtime 352×288/16, Close ; direct 640×480/256, End. Services Bob natifs ; confirmation finale indépendante PASS | **PASS** |
| Mapping interne et protection | Onze contrôles Sprite→Bob ; CORE 145 → LIFE 146 aux offsets 0/4 ; fichiers protégés inchangés | **PASS** |
| Preuves distinctes de capture et liaison | **48 cas P0a + banc autonome G2384 PASS locaux**, séparés des comptes précédents | **PASS** |

Les cas du résolveur couvrent 352×288, 640×480 et les bornes WORD, les images au-delà de 4096, les masques impairs et leur padding, les flips/hotspots, les limites invalides même pour un Bob invisible, les dépassements signés, les owners invalides et les dérives W/H/contexte/identité entre lectures. Le marqueur observé sur le banc final durci est `G4_BOB_RESOLVE_DYNAMIC_MC68020_PASS 380` ; les destinations des buffers des modèles et les comptes 94/96/380 sont aussi verrouillés. L'oracle de collision utilise les plans originaux ; les requêtes rectangle/pixel sont exécutées dans les deux ordres. ABI, pile, canaries, neutralité du code et du contexte, puis sortie inchangée sur refus sont contrôlés.

### Coexistence active : portée CPU et modèle OS

Le banc actif figé, SHA256 source `d6e292a6f47f2a281daa45098f1a1b8306f7af1a1b4a9c7e12f88799671d01ad`, exécute les vrais tokens Open/DoubleBuffer, Bank/Get/Mask/SET/getters/Update, les collisions mixtes, Limit/Flip, Clear/Off et Close/End. Les six services Bob et les boucles B8 de capture/restauration exécutent les octets candidats ; leurs hooks ne sont que des compteurs. Le Bob est réellement peint dans les plans du modèle, avec Sprite17 et Sprite42 témoin actifs. Les oracles indépendants vérifient capture et masque, transparence/opaque sur un pixel, flips, clipping, FRONT intact et restitution exacte des deux fonds physiques.

Le scénario de récupération **Safe porte sur des pages dont les fonds ont déjà été capturés**. `Update` refusé sans Safe laisse les pages et allocations intactes, mais conserve **DIRTY**. Le retour de Safe ne suffit pas à lui seul : `Update` refuse encore ; la séquence qualifiée est **Safe → Clear réussi → Update réussi**. Le banc ferme ensuite avec un Bob rendu et les deux Sprites actifs, vérifie les libérations, les passages LIFE, les banques et le pointeur OS conservés, puis une seconde fermeture idempotente.

**AMOS Main, AmigaOS et les opérations graphiques Blt* restent modélisés.** Le modèle graphique lit les vrais plans et masques produits par le natif, contrôle BitMap, BACK, Safe et WaitBlit ; les écritures qualifiées portent sur tous les plans. Ce n'est pas une mesure de DMA, de scanout ou du matériel, ni une exécution AMOS Runtime/Compiler. Les deux marqueurs `G4_PUBLIC_SPRITE_BOB_ACTIVE_CASE_PASS` et l'agrégat `G4_PUBLIC_SPRITE_BOB_ACTIVE_MC68020_PASS 2` ont été observés, puis confirmés par une exécution indépendante sur le même SHA256 P11. Les comptes des callbacks natifs et des lectures/écritures de pages sont identiques entre les deux passages. La revue indépendante des frontières et gardes n'a identifié aucun défaut concret restant.

### Reçu CI P11 exact

Le [run natif 47910720500](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47910720500) et son [job 146947125889](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47910720500/job/146947125889) sont **SUCCESS sur `main` au commit [`174c8e731c3de078dab5afc5187f6be026e87c89`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/174c8e731c3de078dab5afc5187f6be026e87c89)**, terminé le 7 décembre 2026 à **21:38:24 heure de Paris** (20:38:24 UTC). `SOURCE_CHAIN_PASS` confirme les reconstructions **alpha.14 et P10 BYTE EXACT**. La candidate contrôlée est bien **194956 octets**, SHA256 `024bf4e91dc7c1d0af5690ef260f60a45a2b11067793aeb7a4d5d052dfe34ff2` ; Bob 248 conserve son préfixe 61008, sa queue 2334 et son unité 63342 octets.

Les logs donnent exactement **322 helpers, 68 contrôles canal 1, 380 contrôles du résolveur (94 descripteurs + 96 comparaisons par placement), deux cycles actifs, 25 scénarios P9, six cycles de commandes, 18 fermetures et deux cycles mixtes**. Ces derniers conservent **27 requêtes publiques/19 passages du pont chacun**. Les cycles actifs runtime 352×288/16 Close et direct 640×480/256 End reproduisent les mêmes lectures/écritures de pages et compteurs de callbacks que les passages locaux. Le marqueur final `G4_P11_DYNAMIC_BOB_COEXISTENCE_MC68020_PASS` confirme `resolver 380`, `active cycles 2`, `public transactions 25`, `commands 6`, `lifecycle 18`, `mixed 2` avec le même SHA256. Le mapping Sprite→Bob (11 contrôles), CORE 145 → LIFE 146 (offsets 0/4), le banc autonome G2384 et les 48 cas P0a passent également ; l'étape finale **Protected files SUCCESS** confirme les actifs inchangés.

| Contrôle complémentaire sur le même commit | Reçu exact | Résultat |
| --- | --- | --- |
| Politique CPU et livraison | [Run 47910720548](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47910720548) / [job 146947127666](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47910720548/job/146947127666) | **SUCCESS** : sept fichiers source contrôlés, politique de livraison PASS |
| Documentation | [Run 47910720438](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47910720438) / [job 146947127801](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47910720438/job/146947127801) | **SUCCESS** : API 118, ROADMAP 8970 caractères sur ce commit |

Ces reçus CI sont attribués au seul commit source `174c8e73` et à l'image ci-dessus. La présente mise à jour documentaire ne transfère aucun statut à un autre binaire.

### Limite restante du pipeline Bob

L'acceptation d'un descripteur d'image supérieur à 4096 dans ce banc **ne généralise pas encore la chaîne AGBO réelle**. Le [résolveur P0d utilisé par le callback IMAGE](../tools/m19_p0d_bank_image_resolve_emit.py) conserve W/H≤4096 et stride≤512 ; le [dessin Safe P0j](../tools/m19_p0j_explicit_safe_draw_emit.py) conserve un plafond écran 4096. Ces dépendances relèvent du chantier **G5**. Les deux cycles actifs utilisent 352×288 et 640×480, dans le domaine de ces gardes préservées ; ils ne qualifient pas un pipeline Bob au-delà de 4096.

La candidate reste uniquement en mémoire. Alpha.14, `LAST_GOOD`, ASC/ABK et archives sont protégés ; aucune activation de Lib ni nouvelle campagne manuelle. **Gate A intégrale et Gates B/C/D non qualifiées.** Les PASS locaux et CI ciblés ci-dessus sont attachés à leur SHA exact et ne réécrivent aucune preuve P10.

## G4-P10

**Candidate P10 assemblée et authentifiée ; qualification CPU ciblée PASS locale et en [CI 47900920542](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47900920542) sur [`52ee4a2a`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/52ee4a2a7404a71cb310380da024727fc6b87855).** Le premier passage sur l'image P9 a validé les quatre cycles ordinaires de commandes, puis refusé le septième canal sur écran étendu. L'audit a aussi trouvé une liaison interne Sprite→Bob restée sur son ancien groupe. Les deux corrections source décrites ci-dessous sont maintenant intégrées dans une nouvelle image unique en mémoire. Sur cette image : **322 helpers existants, 68 contrôles natifs de garde canal 1, 25 régressions P9, six cycles de commandes, deux cycles du pont Sprite/Bob et dix-huit fermetures PASS locaux et en CI**. L'agrégat contrôlé de 26 scénarios P10 contient exactement six commandes, dix-huit fermetures et deux cycles mixtes ; les 25 régressions P9 restent comptées séparément.

### Portée exacte de P9 et complément P10

La [preuve P9 ci-dessous](#g4-p9) reste acquise : 322 helpers et 25 scénarios CPU PASS dans la CI 47894014105. Son banc utilisait toutefois **le stub privé S2g `Sprite5` pour créer, déplacer et changer les sprites** ; ce stub n'appartient pas aux 119 signatures publiques. Il exécutait déjà le moteur transactionnel natif et certaines commandes publiques (`Flip`, collision rectangulaire, `Off`, libération de banque). Ce résultat ne prouvait pas encore l'entrée annoncée **`Aga Sprite` à quatre arguments**, ni les commandes de limites et les fermetures actuellement ajoutées.

### Défauts supplémentaires découverts par les vrais chemins publics

La garde S3a.2 historique du **canal 1** contenait les comparaisons ViewPort `DWidth=320` et `DHeight=256`, après ses preuves de pointeur, d'étendue mémoire et de chaîne ViewPort. Le builder G4 copiait cette garde sans adaptation. Le nouvel overlay opt-in remplace uniquement ces deux dimensions par le domaine WORD signé validé : largeur 16..32767, hauteur 1..32767. Le mode, la palette, les réservations OS, FMODE, les slots et les listes Copper restent contrôlés ; la hauteur physique des sprites reste bornée à 256.

La queue native `Aga Sprite Bob Col` du **Sprite 202 visait encore le groupe 240**, devenu `GetP` après les insertions AP20. Les tokens publics `Get AGA Bob` et `Aga Screen Close` désignent le **Bob 248**. Le [correctif de relocation](../tools/m19_g2384_sprite_bob_relocate.py) authentifie l'alpha.14, les groupes complets et les routes publiques, puis change uniquement l'UWORD de groupe dans cette queue RBSR ; offset et payload Bob sont conservés, hors les huit bornes P0a déjà corrigées. Le [banc de mapping](../tools/test_m19_g2384_sprite_bob_map.py) contrôle deux variantes 020 et neuf corruptions/refus. Les références CORE 145 → LIFE 146 restent distinctes et protégées.

| Banc P10 sur la même image liée | Cas et critères contrôlés | Statut |
| --- | --- | --- |
| Sous-routines liées P9 + garde canal 1 | 322 helpers existants ; 68 contrôles natifs nouveaux en deux placements, V39/V40, dimensions positives/refus, Get1/receipt, propriété des canaux et Copper | **PASS locaux et CI** |
| Régressions du banc P9 | 25 scénarios transactionnels réexécutés sur la nouvelle image, distincts de leur preuve CI P9 historique | **PASS locaux et CI** |
| [Commandes publiques](../tools/test_m19_g4_sprite_commands_cpu.py) | 4 cycles en placements CPU runtime/direct : 352×288/16 couleurs et 640×480/256 ; `Sprite4`, limites globales avant le premier sprite, limites locales, différées, vides et remise à zéro ; flips H/V/HV ; rendu planar et collisions rectangle/pixel comparés à un oracle indépendant ; refus atomiques | **4 cycles PASS locaux et CI** |
| Même banc, canal conditionnel | 2 cycles supplémentaires : six canaux ordinaires puis canal 1 compatible, réservation étrangère et saturation refusées, limites/flip/changement d'image sans altération des pairs ni du pointeur OS | **2 cycles PASS locaux et CI** |
| [Fermetures publiques et callback End](../tools/test_m19_g4_sprite_lifecycle_cpu.py) | 18 cas : token public `Aga Screen Close`, wrapper authentifié par la chaîne source finale P2b/P2d, route native Bob → CORE → LIFE ; callback End authentifié dans l'initialiseur CORE ; placements runtime/direct/relay, état vide, mixte et sept canaux ; unité Sprite rendue inexécutable avant fermeture, puis idempotence | **PASS locaux et CI** |
| Collision Sprite/Bob par la queue RBSR corrigée | 2 cycles en 320×256, chacun 25 requêtes publiques et 17 passages du pont natif, callbacks Bob modélisés ; refus en 352×288 conservé car le résolveur Bob impose encore ses dimensions historiques | **PASS locaux et CI** |
| Mapping AP20 interne | 11 contrôles Sprite→Bob ; CORE 145 → LIFE 146 aux offsets 0 et 4 | **PASS locaux et CI** |
| Fichiers protégés | Étape 11 « Protected files unchanged » du job P10 | **PASS CI** |
| Capture P0a et banc autonome de liaison batch G2384 | 48 cas Bob CPU et régression batch séparée | **PASS locaux ; aucune preuve CI supplémentaire attribuée** |

Le modèle de fermeture traverse le **préambule natif Bob**, mais **n'instancie aucun Bob actif** : il ne qualifie ni la coexistence Sprite/Bob ni la restauration de leurs fonds. De même, les deux cycles de collision mixte utilisent des callbacks Bob modélisés : ils qualifient le chemin natif et la liaison, pas des Bobs réellement rendus. L'oracle de commandes lit les plans originaux ; il ne réutilise ni les helpers natifs à tester ni le raster historique à écran fixe. Les cas pixel distinguent explicitement rectangle chevauchant/pixels transparents et collision réelle au-delà de X=320/Y=256. Les limites désirées ne changent le rendu et les collisions qu'après publication par `Sprite` ou `Flip`.

### Identité et protections conservées

**Nouvelle image P10 en mémoire : 194936 octets**, SHA256 `a34a19e17e96d661d79304af1c05a65d44ff24e724e40612bad94aac9e16af8d` ; **257 entrées AP20, 118 noms / 119 signatures**. Sprite groupe 202 : **32948 octets, 32586 libres** ; Bob groupe 248 : **63322 octets**, pont S2k de 2314 octets inchangé à l'offset natif 60974. PC16 Sprite→Bob **310**, **16694 avec réserve de 16 Kio** ; maximum public 6390. CORE 145 → LIFE 146 (2194 octets) reste identique à P9.

La comparaison avec P9 conserve les tokens et le titre ; seuls le Sprite 202 et ses sept stubs publics 189..201 changent. Les huit corrections de bornes de `Get AGA Bob`, le payload Bob et les deux appels CORE→LIFE restent intacts. L'alpha.14 source demeure la référence reconstruite BYTE EXACT avant les overlays. Les 322 helpers, les 68 contrôles de garde canal 1 et les 25 régressions P9 passent localement et en CI sur la nouvelle image, ainsi que les six cycles de commandes, les deux cycles du pont mixte et les dix-huit fermetures. Le marqueur `G4_PUBLIC_SPRITE_LIFECYCLE_MC68020_PASS 18` confirme tous les placements et profils de fermeture ; l'agrégat `G4_P10_PUBLIC_TOKEN_LIFECYCLE_MC68020_PASS 26` est vérifié avec la répartition 6/18/2. Les reçus CI P9 restent des preuves historiques distinctes. Les 48 cas Bob P0a et le banc autonome de liaison batch G2384 conservent une preuve locale séparée.

### Reçu CI exact et delta d'orchestration suivant

Le [run 47900920542](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47900920542) et son [job 146915813426](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47900920542/job/146915813426) sont **SUCCESS** sur le commit [`52ee4a2a7404a71cb310380da024727fc6b87855`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/52ee4a2a7404a71cb310380da024727fc6b87855). Les logs authentifient le SHA256 ci-dessus, les comptes 322/68/25/6/18/2, les onze contrôles de relocation Sprite→Bob, les deux appels CORE→LIFE aux offsets 0/4 et la dernière étape 11 « Protected files unchanged » PASS. La [politique CPU/chemins 47901634847](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47901634847) est également **PASS sur cette révision** : le contrôle CPU porte sur son unique fichier modifié ; le contrôle de livraison (`delivery policy`) passe aussi. Les treize fichiers du delta initial ont été contrôlés séparément en local : ce run ne leur attribue pas une nouvelle preuve CI de politique.

Le commit suivant [`15afe1dc176ee7ccf39efc9a2e5f88df65502b30`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/15afe1dc176ee7ccf39efc9a2e5f88df65502b30) ajoute **quatre lignes dans le seul workflow G4**, pour exécuter le banc autonome de liaison batch et les 48 régressions P0a avant la qualification Sprite. Il ne modifie aucun code natif, builder, banc fonctionnel ou octet de la candidate ; le reçu fonctionnel précédent porte sur la même image. Son [run 47901067574](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47901067574) a subi un **`startup_failure` interne GitHub sans aucun job**, avec relance indisponible. Ce run n'est ni un PASS ni un échec d'exécution des tests ; aucune preuve CI des deux vérifications ajoutées n'en est déduite.

La **Gate A intégrale et les Gates B/C/D restent non qualifiées** pour G4. Les termes runtime/direct/relay désignent des placements CPU, pas AMOS Runtime ni le vrai Compiler. Alpha.14, `LAST_GOOD`, ASC/ABK et archives restent protégés ; aucune nouvelle Lib, promotion ni campagne manuelle intermédiaire. S3c/exclusif et le test Copper refusé restent fermés.

**Suite :** généraliser ensemble le contexte et les limites du résolveur Bob encore fixé à 320×256, puis qualifier la coexistence Sprite/Bob actifs et la restitution des fonds. Capture AGSP, palette/Playfield et modes pertinents restent à consolider avant une seule campagne B/C groupée autorisée ; aucun essai manuel intermédiaire. G4 n'est pas entièrement clos. La matrice canonique du [contrat global](GENERALISATION_API_0_15.md) place Bobs/AGAPIC/Batch en G5 et Copper en G6 ; les anciennes étiquettes des relevés historiques ne changent pas cet ordre.

Les sections P9 et antérieures ci-dessous sont conservées comme preuves datées, dans leur périmètre exact.

## G4-P9

**État courant : [CI CPU/AP20 47894014105 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47894014105) sur le commit [`57dd37b0d230e4a0677ae453646519f77f840d85`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/57dd37b0d230e4a0677ae453646519f77f840d85).** Les 322 helpers MC68020 et les 25 scénarios publics CPU passent localement et en CI sur la même image. Les sections P1 à P8 ci-dessous conservent leurs états et leurs preuves historiques ; leurs anciens SHA et limites ne constituent pas le reçu courant.

### Cause précise du refus restant

La [CI publique 47891263079 — FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47891263079), au commit parent [`1225314db02b290a74d9c90cd7faa653e02552fa`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/1225314db02b290a74d9c90cd7faa653e02552fa), refusait encore le premier affichage en 352×288 avec `-208`. Les dimensions du premier affichage et du déplacement/échange avaient déjà été généralisées par les commits [`5a856cf8`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/5a856cf8db6976294826123194c6de34c5dc4d97), [`3faecb44`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/3faecb445319c340a7f3b9903c57e61be8f2059a) et [`1225314d`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/1225314db02b290a74d9c90cd7faa653e02552fa).

Le défaut restant est distinct : `s2d_c_hide` prépare les descripteurs avec `MoveSprite(0,257)`, puis exige le pointeur Copper neutre avant `ChangeExtSpriteA`. **Y=257 est dans le ViewPort de 288 lignes** : le modèle OS publie donc les données du descripteur, et la garde de neutralité refuse correctement la transaction. La matrice de diagnostic confirme 320×256 PASS et 352×288 FAIL en 16 comme en 256 couleurs ; la profondeur n'explique pas ce refus.

Le contrat utilisé provient du source V40 [`simplesprites.asm` 39.41](https://github.com/Arquivotheca/amiga-os-src/blob/3.1/os-source/v40_src/kickstart/graphics/a/simplesprites.asm), blob Git `9795ab23dfb810f04511002fc05d20df48203027` : vers les lignes 1043–1045, Change copie les coordonnées de l'ancien descripteur avant Move ; autour de 1109 et 1169–1170, Move traite les coordonnées et les écrit en WORD ; vers 1471–1478, le masquage utilise `y > DHeight` signé ou la somme WORD négative `(y >> LACE) + hauteur`. **L'égalité `y == DHeight` ne constitue pas le critère de pointeur neutre.** Ces sources étayent le modèle CPU ; elles ne certifient pas toutes les ROM ni le DMA physique.

### Delta natif opt-in

[`m19_g4_sprite_public_source.py`](../tools/m19_g4_sprite_public_source.py) ajoute le helper privé `g4_hidden_y` à la copie source S3a.2 assemblée par le builder G4 :

| Cas | Coordonnée de préparation cachée |
| --- | --- |
| `1 ≤ ViewPort.DHeight < 32767` | `DHeight + 1` ; conserve 257 pour l'ancien écran de 256 lignes |
| `ViewPort.DHeight = 32767` | `-2 × hauteur_image - 1`, soit −513 à −3 pour une image de 1 à 256 lignes |

Ce repli demeure représentable en WORD signé et masque le blank de hauteur 1, l'image et le partenaire attaché, avec ou sans LACE. Le receipt, son ViewPort et la hauteur d'image sont déjà validés par les appels précédents. Le helper conserve D1–D7/A0–A6 et la pile ; A0 est sauvegardé parce que les gardes doivent ensuite relire leur témoin Copper. Les deux contrôles de coordonnées cachées utilisent le même helper que la préparation Move. Les gardes de neutralité Copper, de propriété des canaux, de palette, de durée de vie et de mémoire restent en place. Aucun vecteur OS ni nouvelle signature publique n'est ajouté.

La qualification hôte utilise désormais une **copie temporaire simple de la révision via `git archive`**, avec accès en lecture aux objets historiques par `GIT_DIR`. Seule cette copie reçoit les trois inputs S2k épinglés ; le checkout principal et la paire alpha.14 restent intacts. Le workflow ne crée plus de worktree ni de branche.

### Reçu source actuel

| Propriété reconstruite localement et vérifiée en CI | Valeur |
| --- | --- |
| Source de référence Sprite S3a.2 | Unité alpha.14 reconstruite BYTE EXACT avant application G4 |
| Image groupée G2384 + G4 | 194924 octets, uniquement en mémoire |
| SHA256 | `3a0147f719f04526f26fe70e2a91716d1767f08199e64be021aeb6aa20b1fe21` |
| Inventaire | 257 entrées AP20 ; 118 noms / 119 signatures inchangées |
| CORE → LIFE | Groupe 145 → groupe 146, LIFE 2194 octets ; les deux références corrigées sont conservées |
| Sprite | Groupe 202, 32938 octets ; 32596 octets libres |
| Lien interne Sprite → Bob | PC16 234 ; 16618 avec réserve 16 Kio |
| Plus grand PC16 public | 6390 |

### Qualification constatée et restante

La CI principale [47894014105](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47894014105) et son [job 146891576994](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47894014105/job/146891576994) sont terminés avec succès. Les logs donnent `G4_PUBLIC_REAL_LINKED_MC68020_CPU_PASS 322`, le SHA256 ci-dessus, `G4_PUBLIC_API_TRANSACTION_MC68020_PASS 25` et `G2384_CORE_LIFECYCLE_RELOCATION_PASS` pour les deux appels CORE 145 → LIFE 146 ; la dernière étape confirme les fichiers protégés inchangés. Sur la même révision, les contrôles [source G4 47894014109](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47894014109), [documentation 47894014110](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47894014110) et [politique CPU/chemins 47894014077](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47894014077) sont également **PASS**.

| Contrôle | Statut au présent relevé |
| --- | --- |
| Reconstruction alpha.14, assemblage VASM MC68020 et liaison G4 | **PASS local et CI** |
| Mode / State / ViewPort / ColorMap | **80 helpers CPU PASS locaux et CI** |
| Coordonnée cachée, WORD signé, avec/sans LACE | **36 helpers CPU PASS locaux et CI** |
| Limites Sprite / intersections / descripteurs | **56 + 30 + 120 helpers CPU PASS locaux et CI** |
| Total sous-routines de la vraie unité liée | **322 helpers MC68020 PASS locaux et CI** |
| Mapping CORE→LIFE | **PASS local et CI** |
| Liaison groupée G2384 | **PASS local** |
| Capture Bob P0a, bornes et transactions | **48 cas MC68020 PASS locaux** |
| Transactions publiques, oracle pixel, refus et nettoyages | **25 scénarios CPU PASS locaux et CI** |
| CI ciblées sur le commit livré | **4 workflows PASS : CPU/AP20, source, documentation, politique CPU/chemins** |
| Gate A intégrale / Runtime B / vrai Compiler C / Amiga D / visuel | **Non qualifiés pour G4** |

Le [banc public](../tools/test_m19_g4_sprite_public_api_cpu.py) exécute neuf cycles complets, quatre contrôles de refus et douze scénarios d'échec/nettoyage : première publication, deuxième sprite, changement d'image, flip, collision, sortie/rentrée d'écran, Off, allocations partielles et refus de Change après un vrai Move caché. Il conserve les assertions de propriété du fixture S3a.2 et contrôle les pixels produits. Les géométries incluent 160×128, 320×256, 352×288, 640×480 et les **bornes numériques** 32766/32767 en hauteur. Ces dernières testent les calculs WORD, pas l'existence de tels modes vidéo sur Amiga. Les dispositions « runtime » et « compiled » du banc sont des placements CPU, **pas** des exécutions AMOS B/C. Les appels OS sont modélisés.

**Suite :** intégrer ces preuves ciblées à la qualification transversale et poursuivre les dépendances restantes de la généralisation. `dist/AMOSPro_AGA.Lib` alpha.14, `LAST_GOOD`, `tests/current/SPRITE_PUBLIC.asc`, son ABK et les archives restent inchangés. Aucun binaire installable, promotion, test manuel intermédiaire, reprise S3c ou test Copper refusé.

## Historique G4-P1 à P8 — états et preuves conservés

Les sections suivantes décrivent les étapes antérieures. Leurs constats « non lié », « non testé » et leurs méthodes de copie sont datés ; l'état courant et le reçu de référence sont ceux de G4-P9 ci-dessus.

## Socle et périmètre autorisé

- Base protégée : `dist/AMOSPro_AGA.Lib` **0.15.0-alpha.14**, 180636 octets, blob Git `ceb5dab85ae1c69c1c8aa0ac2fe38fd0d221b3ff`. `LAST_GOOD`, `tests/current/SPRITE_PUBLIC.asc`, son ABK, archives et preuves historiques sont inchangés.
- Cible native **MC68020/68EC020 minimum**, AGA coopératif avec AmigaOS/Intuition. Aucun changement de branche et aucune API publique ajoutée.
- **S3c annulé**, pas de retour au mode Sprite Exclusive S3a.3, aucun test manuel Copper `OS_COPPER_REBUILD` à reproposer.
- **G2384** est maintenant la candidate AP20 groupée en mémoire : 9 corrections (Fast Icons 3, C2P 4, IFF 1, **Get AGA Bob P0a 1**) et 257 entrées, sans Lib installée. Les noyaux Sprite G4 (géométrie et collision) restent séparés jusqu'au raccordement cohérent du contexte public, des limites, de l'affichage, de la propriété Intuition et de la palette.

## G4-P1 : placement et clipping des sprites sur écran variable

**Source dérivée**, émetteur précédent `src/native/m19_s2/M19_S2J_GEOMETRY_MC68020.s`, blob Git `e6509f85faa2e50db3ab5f129b718587e564eebb`. **Nouvelle source** [M19_G4_SPRITE_GEOMETRY_DYNAMIC_MC68020.s](../src/native/m19_g4/M19_G4_SPRITE_GEOMETRY_DYNAMIC_MC68020.s). L'historique est inchangé.

- Le paramètre privé `A0` passe dans ce **nouveau noyau non raccordé** de 11 LONGs (44 octets) à 13 LONGs (52 octets) : deux LONGs supplémentaires `ScreenW` et `ScreenH`, issus de l'état AGA validé par le futur appelant public. `A1` reste l'espace de résultat de 8 LONGs.
- Les limites physiques 320 et 256 utilisées pour le bornage et le clipping disparaissent **du noyau**. Vérifications d'entrée de ScreenW/ScreenH, dimensions utiles et intersection à l'écran réel ; aucun write en cas de refus. Les dimensions écran de ce modèle suivent les champs signés 16 bits utilisés par l'API privée (W 16..32767, H 1..32767). Ne pas assimiler ces valeurs à une garantie matérielle de mode vidéo.
- **Reste en place :** largeurs de Sprite 16, 32, 64 ; hauteur de frame 1..256, à justifier séparément avant toute éventuelle extension ; mode flip 0..3, hotspot signé 16, 8 LONGs de résultat, gardes CPU/ABI. La largeur et la hauteur matérielles d'un sprite ne sont pas la résolution du playfield et ne se généralisent pas aux 8 plans d'un écran.
- Le noyau ne fait **aucun appel OS et aucune manipulation Copper/DMA**. Le chemin public S2j construit encore des bornes 320×256 dans `M19_S2J_PUBLIC_MC68020.s` et le descripteur collision S2k reconstruit les positions avec 320×256. Ces deux consommateurs doivent être adaptés **ensemble** à l'état écran, sans toucher à la propriété Intuition de ses sprites et du pointeur souris.

**CI Gate A** : [47849818098 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47849818098). Assembleur VASM épinglé, cible 68020, octets natifs exécutés sous Unicorn/MC68020, oracle original 320×256 + cas de nouveaux écrans 64×64 à 1280×720, clipping et sorties canari, géométries invalides et registres préservés. [Banc source](../tools/test_m19_g4_sprite_geometry_dynamic.py). Aucune validation B/C/D.

## G4-P2 historique : prototype R89, NON utilisé pour intégrer le Bob courant

**Source d'origine** `tools/m19_bobs_capture_emit.py` blob Git `ff1b26bbab7416b8059509d9859d877c32abf1ae`. **Nouveau candidat** [m19_g4_bobs_capture_emit.py](../tools/m19_g4_bobs_capture_emit.py), provenance R89, ancien emitter et builder intacts.

- Le refus inconditionnel des coordonnées X/Y à partir de **4096**, y compris lorsque le BitMap réel est plus grand, est supprimé. Les coordonnées restent bornées aux champs signés de l'état privé (`0..32767`), la capture reste limitée au rectangle **réellement inclus dans le bitmap**, sans autoriser un descripteur W/H supérieur à 32767.
- La profondeur 1..8, les vrais `BytesPerRow` / `Rows` et le contrôle des pointeurs de bitplanes en **Chip RAM**, le contrat Safe/WaitBlit et l'absence de swap sont conservés.
- Le container binaire **AGABOB01** demeure **131072 octets, 128 IDs et 24 octets par entrée**, sa taille est une contrainte du **format existant**, non une limite de résolution écran. Il faudrait une évolution versionnée du format pour une banque plus grande ; ne pas supprimer simplement le contrôle de taille.
- Les émissions sont source et isolées. Pour le banc CPU, la Lib **R84 originale** est lue temporairement à partir du commit officiel `56733658de27533533e4ce86cd3ea4f4dfd2b13a`, son SHA256 est vérifié puis elle est supprimée avec le répertoire temporaire. **La LAST_GOOD actuellement protégée n'est jamais remplacée.**

**CI Gate A** : [47850629238 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47850629238). **6 équivalences byte à byte** des banques historiques 1/4/8 plans sous deux dispositions AP20 + **10 captures de coordonnées X/Y supérieures à 4095**, pixels vérifiés, refus atomiques et contrôle mémoire. [Banc source](../tools/test_m19_g4_bobs_capture.py). La relocation vraie du Compiler et la coexistence G238 restent à qualifier.


## G4-P3/P4 — vraie capture Bob P0a/AGBO raccordée dans G2384

**Rectification importante de provenance :** le prototype G4-P2 R89 et son format **AGABOB01** ne correspondent **pas** au chemin Bob principal de l'alpha.14. Celui-ci est le moteur **P0a AGBO** avec transactions de banques, répertoire jusqu'à **4096 images** et taille totale jusqu'à **16 Mio**. Ne jamais substituer le prototype R89 à la routine courante ni mélanger ses formats.

[Audit de provenance AP20 47868172723 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47868172723) : la commande publique `Get AGA Bob I,X1,Y1,X2,Y2` utilise le Rbsr de son entrée native vers le même groupe Compiler V2 que `Aga Bob Bank` et les services Bob. Le groupe de G238 contient à l'offset prouvé `7038` **la totalité des 4550 octets** émis par [m19_p0a_get_bob_emit.py](../tools/m19_p0a_get_bob_emit.py), SHA source native `d511e4997718d29062a0c5bfc781a440abc705bf0bb62c6da03250ac6a6bb4ac`. Ce constat est une comparaison de **source émise à l'octet**, pas une sémantique reconstruite à partir du binaire.

[Source G4 P0a](../tools/m19_g4_p0a_get_bob_emit.py) : les **huit** comparaisons `4096` liées aux coordonnées demandées, largeur/hauteur d'images déjà stockées et dimensions écran sont généralisées à **32767**. Les limites **de format** (maximum 4096 IDs/entrées et taille 16 Mio) et les contrôles de profondeur, Chip RAM, Safe, transaction atomique, alloc/free, validation des pointeurs et propriété de banque restent inchangés. Tous les labels et octets du Bank Select partagé restent identiques. La valeur 32767 désigne le domaine numérique contrôlé de cet état privé : elle ne garantit pas l'existence de tels modes vidéo sur un Amiga donné.

[Builder G2384 groupé](../tools/build_m19_g2384_bob_dynamic_candidate.py) : prend l'image exacte G238 en mémoire, vérifie le SHA et les labels de l'émetteur P0a original, puis remplace **à longueur strictement identique** ce segment par sa version G4. Les **16 octets différents** correspondent aux huit opérandes immédiats `$1000 → $7FFF` ; aucune cible Rbsr, aucun autre groupe natif et aucune signature publique modifiés. Image : **257 entrées, 118 noms/119 signatures, neuf commandes corrigées**.

[CI G2384 47868874499 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47868874499) : deux jobs verts, **48 scénarios CPU MC68020** incluant équivalences des données anciennes sous deux dispositions AP20, X/Y supérieurs à 4095, bordures, invalides, rollback et fuites ; test AP20 déterministe opt020 oui/non et contrôle des archives immuables. [Tests CPU](../tools/test_m19_g4_p0a_bob_cpu.py) · [Liaison AP20](../tools/test_m19_g2384_bob_batch_link.py). **Aucune nouvelle Gate B Runtime / C vrai Compiler / D physique.**

## G4-P5 — Collision Sprite/Bob : coordonnées écran réelles, CPU PASS

[Noyau MC68020](../src/native/m19_g4/M19_G4_COLLISION_DYNAMIC_MC68020.s) dérivé octet/source de `M19_S2K_COLLISION_MC68020.s`, blob `32c4336f1135e5104b569bb74daa84ccd415a026`. Seules quatre comparaisons de bornes changent : `W/H<=4096`, `ClipRight<=320`, `ClipBottom<=256` deviennent des bornes **32767**. Les formats Planar, modes de flip, masques, profondeur Sprite **2 ou 4** et limites de largeur matérielles **16/32/64** et hauteur Sprite **256** demeurent. Le noyau ne fait ni DMA, ni allocation, ni appel OS.

[CI Collision G4 47869519527 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47869519527) : **530 cas CPU Unicorn MC68020**, deux relocations, oracles pixel historiques et grands écrans jusqu'aux coordonnées 32767, masques et images de dimensions supérieures à 4096, refus, ABI et canaris. **Source seule** : collision publique S2k et descripteur Sprite encore sur 320×256, pas de liaison à G2384.

## Blocage restant avant raccordement Sprite public

L'audit du chemin **effectivement appelé par S3a.2/alpha.14** montre d'autres constantes : dans `M19_S2D_PUBLIC_MC68020.s`, `p2i_display_mode` exige toujours **320×256 et 256 couleurs**, ainsi que des conditions `ViewPort.Modes` et `ColorMap` propres à la campagne initiale. La procédure `s2j_normalize` de `M19_S2J_PUBLIC_MC68020.s` borne les limites Sprite sur 320×256 **avant** que `p2i_context` ne vérifie l'état écran ; `s2k_sprite_desc` reconstruit toujours l'origine physique avec 320×256. Ces chemins ne deviennent **pas compatibles** par simple changement du noyau privé.

**Point de mémoire important :** l'ancien bloc d'entrée du noyau géométrique fait 44 octets (`K_G_IN` à 504), immédiatement suivi du résultat `K_G_OUT` à 548. Le nouveau bloc G4 fait **52 octets** : avant tout raccordement public, il faut décaler `K_G_OUT` à 556 et augmenter `I_FRAME` de 580 à au moins 588, de façon source-vérifiée, sans chevauchement ni débordement Compiler.

Ne pas supprimer aveuglément le contrôle de `ColorMap` ou du mode pour des écrans à moins de 5 plans : la palette des sprites matériels (registres 16..31) est distincte de celle du playfield et sa propriété doit être résolue pour les modes effectivement pris en charge. La résolution d'un bitmap et la **position physique DMA** sont aussi des contraintes différentes. Garder les canaux classiques conditionnels d'Intuition et le septième simple sous preuve, sans réintroduire le mode exclusif S3a.3.

## G5 — Copper : limites examinées, **pas encore corrigées en natif**

Les sources M7 historiques [contrat R16](../tools/m7_copper_contract.py) et [émetteur R18](../tools/build_m7_copper_raster_r18.py) confirment :

| Champ | Ancienne restriction | Traitement sûr |
| --- | --- | --- |
| Nombre d'instructions | `MAX_USER_INSTRUCTIONS=64` et `CInit(64)` | Capacité à rendre configurable/mesurée **avec allocation et rollback** ; ne pas relever le compteur sans agrandir la `UCopList` ni préserver le `CEND` permanent |
| Position de `CWait` | `V<=255`, `H<=222` | L'encodage WAIT Copper et les changements de trame/lignes >255 nécessitent une stratégie explicite. Une hausse simple du maximum risque d'écrire au mauvais moment |
| Couleurs | `COLOR00..31`, RGB4 `0..$FFF` | Pour un véritable raster **AGA 256 couleurs**, prendre en charge les banques de palettes et `BPLCON3` de manière coopérative, avec restauration d'état ; non réalisé en R18 |
| Propriété de la liste | `Screen.UserData`, `ViewPort.UCopIns`, `CEND` | Garder les validations de propriété, les remises en état et l'interdiction d'écraser les entrées Intuition |

**Conclusion G5 :** ces trois plafonds ne se lèvent pas avec une simple suppression de `cmp` : la source R18 est un ancien builder épinglé et sa chaîne de parents/dépendances a évolué. Aucun changement Copper natif ni résultat WinUAE n'est revendiqué à ce stade. La prochaine correction exige la source publique actuelle et un plan de conservation des listes Intuition. **Ne pas réouvrir le test manuel refusé**.

## Prochaine qualification, toujours groupée

1. Adapter **ensemble** `s2j_public_geometry`, `s2j_normalize`, `s2j_intersect`, limites `Aga Limit Sprite`, S2k collision et l'entrée du nouveau noyau 52-octets ; vérifier source State, mode, registres, format des limites packées et allocation mémoire sous MC68020.
2. Relier la capture Bob G4 dans son unité AP20 **avec** sa sélection de banque par PC relatif, sans modifier directement le bloc historique épinglé ; conserver source-qualifiés les formats AGABOB01/AGAPIC et comparer les sorties.
3. Étudier Copper sous un seul source candidat cohérent après audit du builder actuel et de l'ownership Intuition. Ne pas attribuer automatiquement huit sprites indépendants au système ; le contrat classique sept canaux conditionnels reste valable.
4. Reconstruire **une unique** future image AP20 in-memory incluant les nouvelles familles, puis lancer automatisation CPU/ABI/retours/allocations et enfin les seules Gates B Runtime / C vrai Compiler sur le banc transversal, avec autorisation. **Aucune campagne de tests manuels par micro-correctif.**

Aucun de ces modules G4 n'est intégré au binaire `dist/`, aucun fichier `tests/current/` n'est touché, et aucune Gates B/C/D nouvelle n'est déclarée.

## G4-P6 — raccordement Sprite public préparé en source (07/12/2026)

[Commit source G4-P6](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/4dc6c1236354cb6b40630c1697d7a4f1785d3024) et [CI ciblée 47876478370 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47876478370). Une **surcouche opt-in** `tools/m19_g4_sprite_public_source.py` travaille sur les copies transformées S3a.2 et **ne modifie pas** les builders qualifiés, les sources historiques, les binaires installables ni les ASC/ABK.

- `public()` : le garde initial `p2i_display_mode` lit les dimensions et le nombre de couleurs réels dans le State AGA, les compare au ViewPort courant et vérifie la ColorMap avant de permettre l'affichage. Les drapeaux `EXTENDED_MODE|SPRITES` sont exigés sans imposer l'égalité absolue `$5000`. HAM, EHB, DUALPF, PFBA restent refusés jusqu'à validation spécifique. La ColorMap doit fournir au moins 32 entrées et assez d'entrées pour la profondeur de l'écran : **les modes à 1–4 plans avec petite ColorMap ne sont donc pas encore garantis**, même si la restriction arbitraire de 8 plans est supprimée du garde source.
- `public()` : revalidation géométrique de `s2d_pub_context_now` sans perdre A1 sur les chemins de refus ; redimensionnement `K_G_IN` 52 octets, `K_G_OUT=556`, `I_FRAME=588`.
- `geometry_public()` : `s2j_normalize` intervient après validation du State, et les limites globales/locales ainsi que le clipping utilisent `ScreenW/ScreenH`, dans le domaine numérique contrôlé 16..32767 par 1..32767 ; format packé 15 bits conservé.
- `sprite_desc()` : l'origine publiée par S2k utilise les mêmes dimensions écran validées que le calcul S2j, sans retirer le contrôle des largeurs 16/32/64 ni la hauteur de frame 256.

**Qualification obtenue** : test statique des trois transformations, protection d'identité alpha.14 et politique CPU/delivery sur le SHA du commit. **NON TESTÉ / NON LIÉ** : compilation du groupe Sprite public VASM complet, image AP20 G2384+G4, reprise Intuition/Copper/partage de palettes, Runtime B, vrai Compiler C et physique D. La source P6 **ne rend pas la Lib active multi-résolutions**. Les prochaines étapes sont le raccordement source + assemblage MC68020, les contrôles de frame/PC16/ABI et les tests CPU publics ; ensuite seulement l'intégration in-memory de la candidate globale avec autorisation distincte pour tout binaire installable.

## G4-P7 — liaison complète du groupe Sprite public dans G2384 (07/12/2026)

**CI ciblée : [47880132852 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47880132852)** · [Commit de builder `90095a4`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/90095a431380e7ec79be4931634bae7e48d837f7).

Le builder opt-in `tools/build_m19_g4_sprite_public_link.py` utilise le builder historique uniquement comme fournisseur d'arbres source en lecture. Un **worktree Git détaché sur le même HEAD que main**, avec la paire historique S2k épinglée, permet de satisfaire les gardes des anciens builders sans écraser la Lib alpha.14 du checkout principal ni créer de branche. Le groupe Sprite alpha.14 est d'abord recompilé depuis les sources S3a.2 et comparé **octet pour octet** à l'unité 194 protégée. L'adaptateur G4-P6, le nouveau noyau géométrique 52 octets et le noyau collision dynamique sont ensuite assemblés ensemble par le VASM MC68020 épinglé.

| Propriété vérifiée | Valeur |
| --- | --- |
| Image G2384 + Sprite G4 | 194 740 octets, en mémoire uniquement |
| SHA256 | `6c357f8163a87952e00c29795acb78c4e56bcde3015cae22c2ec19082c4408ef` |
| AP20 | 257 entrées ; 118 noms, 119 signatures inchangées |
| Groupe Sprite après réindexation G2384 | 202, 32 752 octets, 32 782 octets libres |
| Groupe Bob | 240, lien interne préservé |
| Stubs Sprite RBSR recalculés | 7, identité publique vérifiée |
| PC16 interne Sprite→Bob | 234 ; 16 618 avec réserve 16 Kio |
| Plus grand déplacement PC16 public | 6 390, réserve incluse |

**Périmètre du PASS :** provenance source, VASM MC68020, composition AP20 en mémoire, tokens/signatures, stubs, limites d'unités, contrôles de déplacement et absence de modification de `dist/`/ASC/ABK. Les tests MC68020 indépendants des noyaux G4 précédents restent valables sur leurs sources exactes, mais **aucune campagne d'exécution de l'API Sprite publique G4 n'a encore été effectuée**. Ne pas annoncer une Gate A intégrale, ni des essais Runtime B, vrai Compiler C, Amiga D ou rendu visuel.

**Suite :** exercices CPU publics du Sprite en géométries et profondeurs variables, plus contrôle de propriété Intuition et palettes Sprite sur petits ColorMap, modes spéciaux/overscan et allocations, puis rassemblement G2384/G4 dans la qualification transversale. Aucun nouveau binaire installé/promu et aucun essai manuel intermédiaire.

## G4-P8 — 286 tests CPU MC68020 des sous-routines Sprite dans l'image AP20 liée (07/12/2026)

[CI source + CPU 47882754308 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47882754308) sur `dfc70296` ; [CI politique CPU / chemins 47882754267 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47882754267). Script : `tools/test_m19_g4_sprite_public_cpu.py`. Le runner reconstruit d'abord exactement l'unité Sprite alpha.14 depuis les sources S3a.2, puis le même candidat G2384+G4 avec **SHA256 inchangé** `6c357f8163a87952e00c29795acb78c4e56bcde3015cae22c2ec19082c4408ef` (194740 octets). Des symboles VASM explicitement émis comme témoins sont retirés avant création de l'image AP20 : les tests appellent **les octets de la vraie unité Sprite liée**.

| Sous-routine exécutée | Cas réels MC68020 |
| --- | ---: |
| `p2i_display_mode` (dimensions, couleurs, ViewPort, ColorMap, modes spéciaux/refus) | 80 |
| `s2j_normalize` (`Aga Limit Sprite`, rectangles hors écran, débordements, effacement des limites) | 56 |
| `s2j_intersect` (intersection et limites packées, refus des entrées hors bornes) | 30 |
| `AGSP_S2J_GEOMETRY` et `s2k_sprite_desc` (descripteurs publiés, clipping, flips, largeurs 16/32/64) | 120 |
| **Total** | **286 PASS** |

Jeux de dimensions : 64x64, 320x256, 352x288, 640x480 et 1280x720 ; profondeur logique 2, 4, 16, 32, 64 ou 256 couleurs avec ColorMap adaptée ; garde SP et registres selon ABI du helper ; contrôles de non-mutation de State/ViewPort/ColorMap ou cache de reçu selon l'entrée. Le banc **modélise uniquement** le résultat de `AGSP_I_SPAN`/TypeOfMem pour les pointeurs ColorMap, et ne constitue pas un AmigaOS réel.

**À ne pas surqualifier :** ces tests **n'appellent pas encore la transaction complète** des commandes publiques `Aga Sprite`, `Aga Limit Sprite`, `Aga Sprite Flip`, `Aga Sprite Col` ni `Aga Sprite Bob Col` via leurs tokens. Seuls leurs helpers MC68020 de la candidate assemblée sont exécutés. La palette matérielle Sprite sur les ColorMap de moins de 32 entrées reste explicitement refusée en source ; l'ownership Intuition, le Copper, le DMA, les callbacks OS, l'allocation/lifetime, le retour systeme et les Gates B/C/D nécessitent une qualification ultérieure. Aucun test WinUAE, AMOS Runtime ou vrai Compiler réalisé pour cette candidate.

**Suite** : tester les appels publics et cycles de vie au niveau AP20/ABI avec des versions de State et ViewPort variables en conservant les sept canaux classiques conditionnels, puis intégrer cette famille dans la qualification transversale unique. `dist/AMOSPro_AGA.Lib`, `LAST_GOOD`, `tests/current/SPRITE_PUBLIC.asc` et `AGSP_HOTSPOT_TEST.ABK` intacts.

