# G5-P5l-c2b2 — P1e natif 128 Bobs : allocation, repack, commit et rollback

**08/12/2026 — main, MC68020/68EC020+. Gate A CIBLEE CPU/AP20 VALIDEE ; pas de commande AMOS publique redirigee ni de Lib installee.**

## Perimetre, provenance et contrats exacts

Ce jalon est un nouvel etage **prive** et source-pinne dans l'unique groupe natif 263 P5k/P5lb/P5lc/P5ld/P5le/P5lf. Il reutilise **la meme table P5d de 128 slots et les memes 128 stamps P0f**, sans copier la vieille table historique 64.

- [Emitter](../tools/m19_g5_p5lf_p1e_alloc_repack_128_emit.py), [108 tests CPU MC68020](../tools/test_m19_g5_p5lf_p1e_alloc_repack_128_cpu.py), [builder RAM AP20](../tools/build_m19_g5_p5lf_ap20_128_private_in_memory.py), [test HUNK/V2/PC16](../tools/test_m19_g5_p5lf_ap20_private_link.py), [CI](../.github/workflows/m19-g5-p5lf-p1e-alloc-repack.yml).
- **Sources autoritatives :** prefixe P5le exact Git blob **d368509b6c76bc4b9b36464ebbe67bc3a77dc9b8**, repacker P1e historique identique Git blob **5b63555536c66a978b48da6164b79a69cd93178b** ; ces deux identites sont verifiees par le nouvel emitter. Parent AP20 P5le **218712 octets SHA256 4354ec9cf011904b66d9edcd303017b4fb0c6b6835b43f346daf6cb95deb2995**, lien de source P4b/P5k (pas de desassemblage Lib).
- **Entree privee :** P5lf P1e alloc/repack/commit 128 : D1 banque, D2 premier image ID, D3 dernier ID (0 = insertion, >=premier = suppression), D4 largeur, D5 hauteur, D6 profondeur (utilises lors de l'insertion). D2=0 / D3=1 succes ou 0 refus ; registres AMOS et pile preserves. Aucun nouveau token public, aucune mutation de l'ASC.

## Sequence native ajoutee et integrite

1. **Preflight avant allocation** : A5 propriétaire, P5k/B5 IDLE, banque cible et tete de liste AMOS par Bnk.GetAdr ; TypeOfMem debut/fin, taille, generation, numero et nom de banque ; validation de **tous les stamps actifs P5d/P0f** via P5lc et de **toutes les images de l'ancienne banque** via P5h.
2. **Sizing source historique** via le vrai repacker MC68020 P1e sur descripteur de neuf LONGs, sans copie ni modification d'ancien contenu. La taille releve du format AGBO v1 et de la geometrie image : pas de nouvelle limite d'ecran 320x256x8. Le repack conserve les bornes HISTORIQUES de format (MAX_SIDE 4096, MAX_PIXELS 4M, MAX_BANK_BYTES 16MiB), a reauditer avant l'API 0.15 generale.
3. **Lst.Cree original AMOS** avec MEMF_PUBLIC|CLEAR (et bit CHIP copie si requis par l'ancien noeud), sur un chaînon **local detache** et non sur la liste AMOS visible. Copie du numero/flags/nom de banque de l'ancien noeud ; le payload a +24 est repacke entierement par les octets source du repacker P1e. La longueur produite doit egaler celle calculee precedemment.
4. **Commit P5le deja qualifie** : revalidation complete de la nouvelle banque P5h, 128 proprietaires/stamps et cache B7 vide ; remplacement du noeud dans la liste AMOS, rafraichissement des 128 references et desactivations d'images supprimees, notification Bnk.Change, liberation de l'ancien noeud via Lst.Del.
5. **Rollback de TOUT refus apres allocation et AVANT publication** : Lst.Del detache et libere uniquement le nouveau noeud via la tete locale ; banque AMOS en service, signatures et Bobs 128 inchanges. L'injection d'un B5 DIRTY au moment de la publication confirme cette voie. Aucune allocation ne subsiste lors du refus.

## Preuves CI du 08/12/2026

**[CI G5-P5lf 48147961301 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48147961301)** sur [commit 5302123](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/5302123858e8cfece66f03e0fc761da241f16a10).

- **108 controles CPU MC68020 PASS** sur deux placements memoire interprete/compile **SIMULES** : succes Insert/Delete non vide, Bob128 et banque etrangere conserves, table unique de stamps, Lst.Cree refuse, Lst.Del rollback post-allocation, refus owner/B5/generation, zero fuite de noeud temporaire, conservation octet pour octet de la banque originale avant commit. Cas geometriques avec 1, 4 et 8 plans, largeurs non multiple de 16 et hauteurs variees. Ce sont des images AGBO, pas une preuve de tous les modes video.
- Regresions ciblees **80 P5le + 104 P5ld PASS**, audit des dix anciens consommateurs 64 **BLOCKED_PUBLIC_128 attendu**.
- **12 controles AP20/HUNK/V2/PC16 PASS** sur binaire **en RAM seulement** : **220784 octets**, SHA256 **3e5185fe2d30cbde63519fa32aac201035f4054733ff97e6e19dfed41df38b21**, **274 sections**, groupe natif **263 = 25038 octets**, deplacement PC16 maximal **25112**, nouveau stub PRIVE **273**. Toutes les sections 0..262 intactes, anciens stubs 264..272 octet pour octet ; prefixe P5le de groupe263 preserve. **118 noms/119 signatures AMOS inchangees**.
- Toutes les allocations, notifications et acces AMOS/Exec/Blitter ont des effets **MODELISES** dans les tests CPU. Aucune preuve WinUAE Runtime B, vrai Compiler C ni Amiga physique D sur cette candidate.

## Blocages et suite G5-P5l-c2b3

La fonctionnalite P1e **n'est pas encore publique**. Le chemin P5lf refuse pour l'instant un ancien AGBO sans image, la suppression de la derniere image, ainsi qu'un **cache Chip B7 present** : ce dernier doit etre libere par WaitBlit/checked_release avant la bascule avec preuve de quiescence. Ces cas seront traites avec des oracles de banque/rollback ; ne pas bricoler les vieilles commandes 64 pour annoncer 128.

Puis unifier les routes publiques P1e/P2d, Swap, Close/End, et requalifier le cycle d'ouverture/fermeture complet, Gate A INTEGRALE avant tout futur ASC transversal WinUAE Runtime B / vrai AMOS Compiler C (sur autorisation de Lib). Gate D physique est distincte.

**Protection :** dist/AMOSPro_AGA.Lib alpha.14 et LAST_GOOD, ASC actif SPRITE_PUBLIC.asc, ABK, tests/passed et archives conserves ; aucune candidate installee, aucune promotion, aucun nouvel essai manuel demande.
