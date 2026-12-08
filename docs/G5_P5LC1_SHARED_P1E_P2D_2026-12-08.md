# G5-P5l-c1 — gardes P1e/P2d sur les 128 Bobs partages et B8

**08/12/2026, main — cible MC68020/68EC020+. CI CPU/AP20 ciblee SUCCESS, pas de binaire installe ni de token public modifie.**

## Sources et provenance

- [Garde natif source-pinne P5l-c1](../tools/m19_g5_p5lc_consumers_128_emit.py), [banc CPU exact](../tools/test_m19_g5_p5lc_consumers_128_cpu.py).
- [Builder RAM AP20](../tools/build_m19_g5_p5lc_ap20_128_private_in_memory.py) et [banc HUNK/V2/PC16](../tools/test_m19_g5_p5lc_ap20_private_link.py).
- Provenance code P5l-b exact : blob Git SHA1 **89f331ff531474864617c79572cf6783521ee779** ; P5e original garde 128 : blob Git SHA1 **3adf98e09e5d58e23ca35978e161e216258d7a8d**. L'emetteur P5l-c1 refuse un changement de ces sources, et conserve **tous les octets** de son prefixe natif P5l-b.
- Parent AP20 P5l-b : 216212 octets SHA256 **44e8ad176f7497a9a72c9a79a9c7daaa11d4efed321ed02dd6cf5f27fd857565**. Le builder recoit les deltas B7/banque/B5 de la vraie provenance liee **P4b/P5k**, jamais du B7 autonome (leurs placements different).

## Fonctionnalites privees codees et testées

1. **P2d tri-state 128 :** retourne 0 refuse, 1 aucun Bob actif, 2 au moins un actif ; scan de **128 vrais enregistrements P5d 24 octets** et refus des active flags autres que 0 ou 1. Un seul proprietaire A5 et les allocations/stamps P5d/P0f originaux. Les identites B8 non liees ou liees sont comparees a l'epoch, Screen/DB et aux deux BitMaps physiques avant le scan.
2. **P1e preflight 128, lecture seule :** compare les **16 octets de stamp** de tous les Bobs actifs du numero de banque cible avec la source, generation, tete de banque et longueur fournies par le futur appelant transactionnel. Le test modifie le stamp du **Bob 128** pour verifier un refus effectif. Aucune allocation de banque, modification des images, appel Bnk.Change, commit ni retour d'un edit reel ne sont executes.
3. **P2d capture initiale unique :** si un Bob est actif et B8 est proprement lie, utilise le chemin reel B8 SafePort/WaitBlit et sauvegarde la seule **page physique non affichee encore invalide**. Refuse de recapturer un fond deja valide, de copier lors de B5 DIRTY/READY, de changer de proprietaire/epoch, ou d'operer sans B8. Aucun Draw, Swap ou Update public. Avec zero Bob actif, retourne sans ecrire aucun fond.
4. Appels sauvegardant l'ABI AMOS : D2=0, D3=0/1/2 selon operation ; A5 et les autres registres conserves.

**Important :** ce stade rend possible la verification des references P1e/P2d sur le **meme etat** que P5k/B8 ; il ne rend pas les anciennes commandes publiques 64 compatibles avec 128 Bobs. La garde P1e seule **ne suffit pas** pour valider un remplacement effectif de banque : le futur code doit assurer la transaction AMOS, la validation des images de remplacement et le commit atomique des stamps.

## Preuves CI

**[CI G5-P5l-c1 48136411545 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48136411545)** sur [commit 644af98](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/644af98fd7717e6d9cbb6bf1ea735a16891eec1d) :

- **96 controles CPU MC68020 P5l-c1 PASS** : 2 placements, IDs 1/64/65/127/**128**, banques 10/11, generation invalide, owner etranger, table/stamp final, epochs B8, B5 DIRTY/READY, Safe capture chaque page et interdiction de la capture repetee. OS, graphics.library et Blitter MODELISES.
- **106 tests P5l-b et 72 tests P5e P1e/P2d PASS**, regressions d'etat partage.
- **19 controles AP20/HUNK/V2/RBSR/PC16 PASS** sur candidate reconstruite avec le VASM source/commit approuve.
- Audit 10 anciens consommateurs encore limites a 64 : **BLOCKED_PUBLIC_128 attendu**. Politique CPU et protections binaires controlees.

**Nouvelle candidate RAM seulement : 216812 octets, SHA256 45336429d4d58764d4ae9d80c7879df60b8a00a50689e7c5cd172aacb21a4e86, 271 sections AP20, groupe natif 263 = 21110 octets, PC16 max 21160.** Trois nouveaux stubs prives 268–270 ; sections historiques **0..262 byte-exactes**, groupe 263 conserve exactement son prefixe P5l-b et les quatre stubs P5l-b **264..267 restent byte-exacts**. Le PC16 numerique des stubs apres groupe augmente du seul delta de taille, conformement aux preuves de relocation ; 118 noms/119 signatures et anciennes commandes AMOS inchanges.

## Blocages et suite

**G5-P5l-c2 :** raccorder l'edition P1e complete (preflight de toutes les images, transaction AMOS et stamps 128 apres commit), puis P2d Update/Clear avec restauration B8 sur les deux pages, vrai Draw 128, guarded Swap, traitement des echecs et rearmement. Etablir enfin les trampolines Close/End publics et la quiescence OS/Blitter/DMA avant de les activer.

**Gate A integrale et Gates B vrai AMOS Runtime, C vrai AMOS Compiler, D Amiga physique : NON EXECUTEES** pour G5-P5l-c1. Aucune Lib installee, aucune verification DMA materielle ni campagne manuelle demandee.

Proteges sur main : Lib 0.15.0-alpha.14, LAST_GOOD, l'unique ASC SPRITE_PUBLIC.asc, l'ABK principal, tests/passed et archives ; tous inchanges.
