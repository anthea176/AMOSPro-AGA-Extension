# G5-P5t-b — End natif prive avec garde B5 DIRTY/READY

**09/12/2026 — MC68020/68EC020 minimum ; aucun binaire installable.**
Base : [G5-P5t-a](G5_P5T_SPLIT_PRIVATE_CLOSE_128_2026-12-09.md),
[CI 48286170066](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48286170066).
Parent RAM **229472 octets**, SHA256
`42c802b5b119f79ac97b667b438c8524c3dea04d9ec19d2787e218e07e744fbb` ;
289 sections AP20, groupes natifs 263 et 287, 119 signatures AMOS
inchangees. Parent code source P5t-a **epingle** par blob Git
`f9d8b2687fb86a777a45b3c3331efda2ec291d6b`.

## Cause verifiee dans les sources

Le callback prive `p5r_end_callback_128_entry` appelle
`p5lc_consumer_guard`, qui refuse B5 DIRTY/READY avant toute
delegation au callback B7 originel. En revanche `b7_end_entry` appelle
`program_end_bridge_entry` (source P0c) puis le vrai AGA End
et ne remet B5 a zero **qu'apres fermeture effective Screen*=NULL**.
En cas de Safe/Disp non quiescent, le B7 historique garde le contexte
et le rend reessayable. Ainsi, appeler directement P5q Close a la place
de End **ne serait pas equivalent** : cela omettrait le chemin
historique de nettoyage de fin de programme P0c.

## Solution source privee et trois groupes AP20

[Emetteur P5t-b](../tools/m19_g5_p5tb_dirty_ready_end_128_emit.py) ·
[Banc CPU MC68020](../tools/test_m19_g5_p5tb_dirty_ready_end_128_cpu.py) ·
[Builder AP20 RAM](../tools/build_m19_g5_p5tb_dirty_ready_end_128_in_memory.py) ·
[Test HUNK/PC16](../tools/test_m19_g5_p5tb_dirty_ready_end_128_ap20_link.py) ·
[Workflow](../.github/workflows/m19-g5-p5tb-dirty-ready-end-128.yml).

Une **troisieme unite AP20 native** est ajoutee apres P5t-a :
groupe289, sans changer les 289 sections precedentes. Elle reprend
en prefixe le code natif P5t-a octet-exact (1 312 octets) pour eviter
toute bifurcation de la fermeture explicite ; elle ajoute des entrees
ARM, callback End, Close-adapter, recuperation post-End et un petit
registre propre (owner, callback P5r original, epoch B8). Ce registre
n'est pas une nouvelle allocation Bobs ni un cache de pages.

Transactions :

1. **ARM prive apres Open P5s :** uniquement sur une paire AMOS End
   exactement P5r, un P5r/P5k/P5lb/B8 meme proprietaire/epoch, B5
   integralement IDLE et un original AGA End authentique. Installer
   la paire End de la nouvelle unite.
2. **End vrai callback AMOS :** sauvegarde complete des registres,
   valide TypeOfMem, pointeurs source depuis P5r, vrai callback B7,
   AGA Screen/DB/front et les cinq champs de B5 si DIRTY/READY.
   BUSY=3, inconnu, identite ancienne, paire etrangere ou proprietaire
   incorrect => refus, **sans aucun effacement de B5**.
3. **Delegation obligatoire :** reinstaller temporairement la paire
   End B7 source et appeler `b7_end_entry` (vrai
   B7 → P0c → AGA End) ; B7 est responsable des notifications
   Safe/Disp et du vrai OS Screen Close. Ne pas substituer P5q.
4. **Apres End reussi et Screen*=NULL :** verifier le retour de la
   paire AGA End historique, appeler le vrai
   `p5lb_b8_retire_after_close_entry` en source groupe263,
   supprimer les deux snapshots B8, l'unique P5d/P5k puis remettre
   les deux registres P5r et P5t-b a zero.
5. **Si End refuse et Screen toujours vivant :** les deux callbacks
   doivent encore etre B7 avant de rearmer la nouvelle paire.
   B5 DIRTY/READY reste intact, snapshots et proprietaire inchanges.
   Une seconde notification Safe/Disp peut permettre de terminer.
6. **Si Screen est deja ferme mais P5lb refuse :** ne pas rearmer sur
   un ecran mort, conserver les registres et la paire AGA originale.
   Un service post-End prive delegue a la recuperation P5r, qui
   exige la paire AGA, puis nettoie une seule fois.
7. **Close explicite sous la nouvelle paire End :** remettre
   provisoirement la paire P5r, deleguer au code P5t-a ferme et
   qualifie en prefixe ; si fermeture refusee et Screen vivant,
   restaurer la nouvelle paire seulement apres verification.

Aucune modification de la syntaxe AMOS, des tokens, du binaire alpha.14,
de LAST_GOOD, des tests/current ASC/ABK, des archives ou des depots
Oracle/Fer & Flamme.

## Validation et decisions

**[CI P5t-b 48288547538 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48288547538)** sur le commit source/test `de83c4a7` :
**235 controles CPU MC68020 P5t-b PASS**, regressions **179 P5t-a +
138 P5s + 132 P5r + 162 P5q PASS**, **38 AP20/HUNK/PC16 PASS**.
Candidate RAM **233828 octets**, SHA256
`36dca779f7db0dee537ec20137ff5ab0639bf6e8fe12bf9b85bdcdad3592084b`,
**293 sections AP20**, groupes **263 / 287 / 289**, groupe289
**4328 octets** (4294 octets natifs source), stubs prives **290 ARM,
291 Close et 292 Recovery**, callback End prive offset natif **3104**,
PC16 global max **32416**, PC16 nouveaux **-4330/-4338/-4346**,
**119 signatures AMOS inchangees**, **10 bloqueurs publics 64** confirmes.

Le banc execute sur deux placements le vrai code MC68020 : traces
d'instructions aux trois entrees **B7 End, pont P0c et AGA End
historique**, fermeture B5 IDLE/DIRTY/READY, refus BUSY/unknown,
identite B5/owner falsifiee, End callback tiers, Safe/Disp/WaitTOF
en attente puis nouvel End, Close explicite sous la nouvelle paire
et post-End Recovery sans double FreeMem. Les 289 anciennes sections
sont octet-exactes ; aucune candidate n'a ete installee. 
**TypeOfMem/OS/Blitter/DMA restent modelises, pas de qualification
WinUAE Runtime B, vrai Compiler C ni Amiga physique D.**

**Reste NON INSTALABLE tant que** le routage public des commandes
Open/Bob/Off/Draw/P1e/P2d/B8/Close/End n'est pas complet ; les dix
consommateurs publics 64 sont toujours bloquants. Gate A integrale,
B Runtime AMOS, C vrai AMOS Compiler, D Amiga physique, DMA et
reentrance materielle non prouves. Une seule campagne B/C groupee
est prevue apres resolution de ces dependances ; pas de nouveaux tests
manuels Sprite/Copper.
