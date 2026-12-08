# G5-P5l-c2b3 — banques AGBO vides et liberation controlee du cache Chip B7

**08/12/2026 — main, MC68020/68EC020+. Gate A CIBLEE source/CPU/HUNK-AP20 SUCCESS. Une seule candidate in-memory. Aucune commande publique ni Lib installee ne change.**

## Perimetre technique et source de verite

Ce jalon termine les deux cas jusqu'ici refuses par P1e **prive** et ajoute un chemin **prive explicite** de retrait du cache Chip original B7. Il preserve **l'unique table de 128 Bobs P5d et leurs 128 stamps P0f**, sans modifier les emitters historiques de 64 Bobs et sans annoncer l'API publique 128.

- [P5lg — emitter canonical empty](../tools/m19_g5_p5lg_p1e_empty_edge_128_emit.py), [CPU 98](../tools/test_m19_g5_p5lg_p1e_empty_edge_128_cpu.py), [RAM builder](../tools/build_m19_g5_p5lg_ap20_128_private_in_memory.py), [test AP20](../tools/test_m19_g5_p5lg_ap20_private_link.py).
- [P5lh — emitter cache retire](../tools/m19_g5_p5lh_b7_retire_chip_128_emit.py), [CPU 62](../tools/test_m19_g5_p5lh_b7_retire_chip_128_cpu.py), [RAM builder final](../tools/build_m19_g5_p5lh_ap20_128_private_in_memory.py), [test AP20](../tools/test_m19_g5_p5lh_ap20_private_link.py), [CI finale](../.github/workflows/m19-g5-p5lh-chip-retire.yml).
- Provenance source Git : P5lg exige le Git blob **0472b795166a0349c9bc8d0b019f1610d66e6a1c** du prefixe P5lf. P5lh exige le Git blob **1c7591f390e6e4a00e422a24b4a857ec0d49115a** de P5lg et prend la position reelle du code B7 des labels sources issus de P4b/P5k (pas du binaire desassemble). Les repackers P1e precedents restent byte-exacts, P5lf est prolonge append-only.
- Tout le code natif nouveau exige **MC68020 minimum**, cible officielle du projet. Les conditions geometriques P1e restent **celles du format AGBO historique** (4096 IDs, dimension individuelle MAX_SIDE 4096, 4M pixels/image, longueur format 16 MiB), pas des plafonds d'ecran 320x256x8. Revoir les limites format dans la matrice generale 0.15 ; ne pas les confondre avec les capacites ecran AGA.

## P5lg — insertion depuis une banque vide et suppression de derniere image

Un **AGBO canonique vide a exactement 32 octets**. P5h est volontairement reserve aux AGBO **contenant au moins une image** ; le chemin P5lg ajoute une porte strictement controlee pour un AGBO count=0 : en-tete magic AGBO/version/flags/reserved, generation non nulle, taille=32, offset directory=32, longueur totale=32, stride entree=40, zero image et zero Bob actif de cette banque si source vide. Toute corruption de l'entete est refusee.

La transaction **P5lg privee** reutilise le repack P1e source P5lf, dimensionnement exact, allocation via l'AMOS Lst.Cree sur **liste temporaire detachee**, puis :

1. **Ancien vide -> insertion** : nouveau payload complet verifie par la porte P5h de P5le, publication sur la vraie liste AMOS, rafraichissement P5d/P0f et Bnk.Change/Lst.Del.
2. **Suppression du/des derniers IDs -> nouveau vide** : nouveau payload strictement canonique a 32 octets, enregistrement AMOS proprement rechaine, tous les Bobs actifs de cette banque desactives et stamps correspondants remis a zero. Les 128 Bobs d'autres banques et leurs stamps restent inchanges.
3. **Refus prepublication** : erreur de banque/gen/owner, B5 DIRTY/READY, ancienne ou nouvelle banque corrompue, cache B7 actif, allocation AMOS refusee, image non supprimable => aucune mutation visible. Apres une allocation temporaire, le chemin du vrai Lst.Del la retire. Le chemin conserve la cible B5 IDLE et refuse tout DMA suppose quiescent.

P5lg a revele et corrige un defaut concret d'ABI dans **son propre helper imbrique** : l'appel BSR baisse A7 de 4 octets, donc la restauration du pointeur frame A4 prend **LEA 4(A7),A4** dans ce contexte. Les sources prefixe P5lf/P5le restent identiques. Les controles ont verifie le chemin de refus et le commit sur deux placements.

## P5lh — retrait B7 Chip avec original checked_release/WaitBlit

L'entree privee P5lh est **une operation explicite separee**, jamais un effacement arbitraire de pointeur. Elle valide d'abord le proprietaire P5d/A5, l'integrite P5lc/B8, B5 **IDLE**, le callback natif B7, les racines cache source-verifiees et le GfxBase reel avec TypeOfMem debut/fin. Elle invoque alors le **vrai registry_close_entry B7** derive des labels du groupe BOBS et son **checked_release_entry** : WaitBlit de graphics.library **AVANT** FreeVec des buffers Chip et de leurs metadonnees. Aucune reimplementation de WaitBlit, aucun FreeVec de pointeur non verifie.

Refus sans liberer la ressource si frame B5 READY, proprietaire A5 etranger ou GfxBase invalide. Double appel sans cache idempotent. Apres succes, la racine du registre et l'owner B7 reviennent a zero ; une nouvelle preparation/dessin P5k peut recreer le cache. P5lf et P5lg **refusent toujours** un cache actif : une phase P5lh reussie distincte doit preceder l'edition P1e, plutot qu'un nettoyage implicite non prouve. Les effets Exec, AMOS et graphics/Blitter sont **MODELISES** dans les tests CPU et la securite DMA physique reste non qualifiee.

## Preuves CI du 08/12/2026

**[CI P5lg source+CPU+AP20 48153242161 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48153242161)**.

**[CI P5lh source+CPU+AP20 48155460380 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48155460380)**, commit [6e67f6d](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/6e67f6d67588e78455447d42846789cc67cecfa9) ; derniere CI consolidee sur commit final voir NEXT_SESSION.

- **98 tests P5lg MC68020 PASS**, deux placements (interpreted / compiled **SIMULES**). Ancien vide->insert avec 1/4/8 plans et taille/stride non contraints a 320x256, non-vide->vide, Bob128 Off et stamps zero, autres banques conservees, erreurs/rollback.
- **62 tests P5lh MC68020 PASS**, deux placements : vraies instructions B7 source, retrait buffer/metadonnees apres WaitBlit du modele, B5 READY et mauvais owner refuses, GfxBase absent refuse, idempotence, regen puis nouvel appel, puis nouvelles editions P1e apres cache retire.
- Regressions **108 P5lf, 80 P5le** et autres P5d/B8/P2d selon le workflow final. Anciennes routes publiques historiques 64 conservent **10 consommateurs audites BLOQUANTS**, verdict attendu **BLOCKED_PUBLIC_128**, sans bypass.
- **12 controles AP20/HUNK/V2/PC16 PASS** sur candidate **EN RAM UNIQUEMENT** de **223612 octets**, SHA256 **37f495890764263a0436c7bdef46020cca84a428dc9ea3a94f39efb05cf50fa6**, **276 sections**, groupe natif **263 = 27854 octets**, deplacement PC16 maximal **27944**, nouveau stub PRIVE **275**. Sections AP20 0..262 intactes, anciens stubs 264..274 octet pour octet ; prefixe natif P5lg exact ; **118 noms/119 signatures AMOS identiques**.
- Native CPU policy, script de conservation alpha.14 et garde des fichiers proteges sont controles en CI. Les layouts interprete/compile de la simulation **ne sont PAS les Gates B/C**.

## Restant — G5-P5l-c2c, integrer sans reduire la securite

Raccorder l'ensemble des routes **publiques** P1e/P2d/Update/Clear, Swap, Close/End au **meme proprietaire 128**, avec une seule transaction comprenant retrait Chip pre-commit en securite, et garanties de quiescence. Reexaminer les 10 historiques 64, prouver le nettoyage des deux pages B8 et la compatibilite relocation compilee. Conserver un workflow CPU/AP20 automatique jusqu'a couverture des familles. **Gate A INTEGRALE non executee. Gates B AMOS Runtime, C vrai AMOS Compiler, D Amiga physique non executees pour cette candidate** ; aucune candidate ne peut etre promue/installee sur ces seules preuves.

**Fichiers intouchables :** dist/AMOSPro_AGA.Lib alpha.14, dist/AMOSPro_AGA_LAST_GOOD.Lib, tests/current/SPRITE_PUBLIC.asc, tests/current/AGSP_HOTSPOT_TEST.ABK, tests/passed et archives. Aucun nouvel ASC ou essai manuel, pas de changement de branche et aucune Lib ecrite sur disque.
