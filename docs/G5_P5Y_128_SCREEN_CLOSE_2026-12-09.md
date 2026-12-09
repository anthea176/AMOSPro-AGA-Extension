# G5-P5y — relais public `Aga Screen Close` 128 Bobs, mémoire seule

**09/12/2026 — MC68020/68EC020 minimum. Livré uniquement comme source + HUNK RAM non installable.**

- [Émetteur natif](../tools/m19_g5_p5y_public_close_128_emit.py)
- [Constructeur AP20 RAM](../tools/build_m19_g5_p5y_public_close_128_in_memory.py)
- [Tests CPU effectifs](../tools/test_m19_g5_p5y_public_close_128_cpu.py)
- [Test HUNK/relocation/dispatchers](../tools/test_m19_g5_p5y_public_close_128_ap20_link.py)
- [Workflow CI](../.github/workflows/m19-g5-p5y-public-close-128.yml)
- **[CI 48340874082 : SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48340874082)**

## Source et binaire RAM reconstitué

Parent **P5x exact** : 234916 octets, 301 sections, SHA256
`7745901a1843e8b4ccf43bb618a171cbb5e13f53b9c26fc158591df7082f132e`.
La source P5x est épinglée sur le Git blob
`9ed2a615edddbe1c2a2814f80d2f959282863add`.

L'émetteur P5y ajoute **46 octets natifs** après le préfixe P5x
source-identique (5306 octets), sans modifier les routines historiques.
Groupe natif AP20 **294**, nouvel offset **5306**. SHA256 des 5352 octets
natifs : `423bd589f7ab4667355f68aa3cf3925a63eea188058acbe4f6dd91df325deb49`.

Nouvelle image AP20 **RAM uniquement** : **234956 octets, 302 sections**,
SHA256 `8d8225cd934e2eb0794cd3de383bc166c7505f9a56c7669afb50d70ed32603d3`.
Les **119 signatures AMOS** demeurent inchangées ; plus grand déplacement PC16
**32416**, sous la limite 32766.

Le token existant `aga screen close` **instruction** signature `I`
passe de l'index **228** au relais AP20 **301**, qui pointe sur le groupe
**294**, offset **5306**. Aucun nouveau nom ni signature AMOS. Les cinq
routes Bob/Off/Draw/Auto Update/Swap de P5x restent inchangées.

**Contrôle de provenance important :** l'ancien relais Close index 228
pointe vers le **groupe 248**, offset **29036**, et non le groupe 263.
L'inventaire de tous les anciens relais publics a trouvé **0 référence
au groupe 263** déplacé vers 268 par P5u. Une hypothèse intermédiaire de
référence périmée concernant Close a donc été écartée par lecture du HUNK
et test CI. Aucun rebasing supplémentaire n'a été appliqué à l'aveugle.

## Comportement natif

L'adaptateur préserve **D0–D7/A0–A6**, donc D2/D3 et A3 propres à une
instruction AMOS, puis appelle **le code source P5t-b original**
`p5tb_close_while_end_bridge_128_entry` :
- contrôle exact owner, epoch, B8 et les deux callbacks End ;
- refuse les états B5 BUSY/inconnus, propriétaires étrangers, hooks
  étrangers ou demi-patchés ;
- accepte B5 IDLE et DIRTY/READY dont l'identité est valide ;
- utilise **le vrai B7 guarded Close** et son parcours
  Safe/Disp, avec retrait des deux snapshots physiques B8/P5d/P5k,
  sans deuxième Close ni raccourci OS ;
- **seulement en cas de réussite** remet à zéro les trois champs privés
  owner/epoch/Auto Update de P5x ; si Close refuse, les conserve.

L'ouverture/ARM demeure privée P5s/P5t-b ; le Close public expérimental
**refuse** si elle n'a pas initialisé ce propriétaire. Il ne faut donc
**JAMAIS installer cette image partiellement raccordée**.

### CI exacte : 48340874082 — PASS

| Contrôle | Résultat |
|---|---:|
| G5-P5y CPU MC68020, deux implantations simulées | **115 PASS** |
| Régression G5-P5x Auto Update/Swap | **143 PASS** |
| Régression P5t-b End/Close/Recovery | **235 PASS** |
| Reconstruction source HUNK, ABI, PC16, dispatchers | **615 PASS** |
| Dispatchers source Close, interpréteur et compilé modélisés | 2 |
| Signatures AMOS conservées | 119 |
| Références publiques périmées vers groupe 263 | 0 |
| Dépendances historiques 64 encore bloquantes | 10 |

Les tests P5y vérifient Close avec ID128 actif, IDLE/DIRTY/READY,
refus BUSY, propriétaire étranger, callbacks partiellement remplacés,
double Close sans double libération, End distinct de Close, conservation
des registres/pile et extinction du mode Auto Update après Close seulement.
Le banc conserve les données P5t-b initialisées quand il charge le suffixe :
un ancien essai réécrivait les racines mutables du groupe par erreur ;
la CI verte teste désormais **l'append réel**.

## Restant impératif

**NON INSTALLABLE.** Le public `Aga Screen Open` et le cycle End
ne sont pas encore raccordés automatiquement à P5s/P5t-b ;
P0h/P0i/P0j/B7/B8/P1e/P2d et les dix consommateurs historiques 64
restent à unifier avant une candidate cohérente. Gate A **intégrale**
non réalisée ; Gates B AMOS Runtime, C véritable Compiler, D Amiga
physique et la preuve DMA réelle **NON EXÉCUTÉES**. Les deux placements
du banc CPU ne sont PAS une Gate B ou C.

`dist/AMOSPro_AGA.Lib` alpha.14, `dist/AMOSPro_AGA_LAST_GOOD.Lib`,
`tests/current/`, `tests/passed/`, ASC/ABK et archives inchangés.

**Suite :** relier **l'Open public** au vrai Open AGA déjà source-vérifié,
enchaîner P5s completion -> P5t-b ARM avec rollback transactionnel en cas
d'échec, puis vérifier fermeture/End complets et les autres consommateurs
128, toujours en RAM avant tout binaire installable.
