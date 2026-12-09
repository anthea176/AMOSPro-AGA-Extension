# G5-P5r — callback End B7 privé, cycle de retraite 128 (stage)

**09/12/2026 — MC68020/68EC020 minimum.** Aucun binaire installable,
aucun jeton public End/Open/Close/BOB 128 modifié, aucun test manuel requis.
À distinguer de la Lib alpha.14 et de LAST_GOOD conservées.

## Ancestralité vérifiée

[Parent G5-P5q](G5_P5Q_PRIVATE_CLOSE_B5_GUARD_128_2026-12-09.md) :
[CI 48274424699 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48274424699),
**162 cas CPU P5q et 12 AP20 PASS**. Candidate RAM **226856o**,
SHA256 `22d95c6ac5259c79d846b58e7a3299640d7eca17ab10ff1507492775ec7a62dc`,
284 sections AP20, groupe natif 263 **31016o**, PC16 max31170 et
119 signatures AMOS byte-exact. Source P5q blob Git
`3fab7b69a3429caa7c821f62413ff6b150ce8236`.

Le callback B7 `b7_end_entry` est dans **une autre unité AP20**.
[Source B7 historique](../tools/m19_p0j_end_lifecycle_emit.py) :
il appelle son vrai pont P0c End, lequel conserve le protocole AmigaOS
Safe/Disp et l'ordre de fermeture ; en cas de timeout, B7 réarme son
callback et ne détruit pas les allocations. [Source B8 B7 historique](../tools/m19_b8_b7_hook_emit.py)
montre le même principe de restauration temporaire du callback B7.
Le moteur privé P5k/P5lm 128 **n'arme pas automatiquement** ce callback.
Le comportement de la vraie tâche AMOS, la sérialisation et le DMA
physique ne sont pas prouvés par ces fichiers.

## Nouveau travail P5r en RAM seulement

[Émetteur privé](../tools/m19_g5_p5r_end_callback_128_emit.py) ·
[Tests CPU MC68020](../tools/test_m19_g5_p5r_end_callback_128_cpu.py) ·
[Builder AP20 RAM](../tools/build_m19_g5_p5r_end_callback_128_private_in_memory.py) ·
[Test AP20/PC16](../tools/test_m19_g5_p5r_end_callback_128_ap20_link.py) ·
[Workflow](../.github/workflows/m19-g5-p5r-end-callback-128.yml).

L'émetteur reste append-only à la source P5q **exacte**. Le builder
reconstitue l'image P5q depuis les sources P4b et ajoute deux stubs
**strictement privés** pour le registrar et une récupération post-End.
La routine End elle-même n'est accessible que par les deux callbacks
AMOS A5+$1CC / A5+$1D0, jamais par un token public.

1. **`p5r_end_hook_arm_128_entry`** : exige un owner P5d/P5k/B8
   identique, un garde B5 totalement IDLE et deux callbacks AMOS déjà
   égaux à l'entrée **B7 End d'origine**. Ce pointeur doit provenir du
   delta exact `p5i_b7_callback_entry - b7_end_entry` et posséder le
   prologue original en mémoire vérifiée. Aucune prise de contrôle d'un
   callback étranger, ni d'une paire incohérente.
2. **`p5r_end_callback_128_entry`** : revérifie owner, epoch B8, garde
   B5 IDLE et paire installée. Restaure les deux callbacks B7 puis
   **appelle réellement la routine B7 End d'origine**, qui seule décide
   si l'écran peut être fermé. Aucun `FreeMem` avant son retour.
3. Appelle ensuite `p5lb_b8_retire_after_close_entry` : vérifie que
   Screen* est NULL, puis retire exactement **deux snapshots B8, une
   table P5d/P0f et l'enregistrement P5k**. L'état registrar est remis
   à zéro uniquement si cette retraite a effectivement réussi.
4. Si l'OS refuse End (Screen* encore actif), ne détruit pas B8 ;
   réarme P5r uniquement si **les deux callbacks restent B7** ET si
   l'AGA State source vérifié indique un Screen toujours vivant. Jamais
   de réarmement après un End déjà réussi ni sur une paire étrangère.
5. **`p5r_post_end_recover_128_entry`** est réservé à la récupération
   après End **déjà réussi** ; il n'appelle pas End une seconde fois.
   Avant P5lb/FreeMem, il exige que **les deux callbacks AMOS aient été
   restaurés au véritable AGA End**, adresse calculée depuis
   `A5+0x1c8-0x168`, pointeurs mappés et signature native issue du source
   P0c épinglé. Une paire P5r encore armée, incohérente ou étrangère
   est refusée, même si Screen* est NULL. P5lb vérifie ensuite
   Screen* NULL avant tout FreeMem.

## Limites explicitement bloquantes

Cette phase **n'installe PAS le hook depuis Open**, et n'accepte **pas
B5 DIRTY/READY lors du callback End**, contrairement à la fermeture
explicite P5q ; il reste un risque de ressources non nettoyées si
End survient hors IDLE ou si un callback est altéré. Donc ne jamais
rendre ce montage public sans résoudre ces deux conditions.

Le passage d'un pointeur B7 à l'autre n'est **pas un mutex**. Conserver
la tâche AMOS et ses callbacks sérialisés ; le modèle Unicorn ne valide
pas le DMA réel. La vérification d'adresse TypeOfMem n'est pas une
garantie générale de durée de vie de la mémoire.

**À clôturer :** établir un enregistrement correct depuis P5lm Open,
gérer DIRTY/READY avec le même contrat source que P5q, résoudre les
dix consommateurs historiques 64, puis Gate A complète, B AMOS
Runtime, C vrai Compiler et D matériel. Prévoir un seul test manuel
transversal une fois la candidate groupée prête.

## État des preuves

- **[CI P5r 48280019101 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48280019101)** sur le commit exact `c5906691` : **132 contrôles CPU P5r PASS**, **162 contrôles P5q PASS**, **23 contrôles AP20/HUNK/PC16 et modèle de dispatch PASS**. Candidate RAM **227608 octets**, SHA256 `cdbdfc4cf5c843eee69f140ffc19a9f14454676223dc9202f013e53a1200c5d1`, **286 sections**, native group263 **31750 octets**, PC16 max **31920**, deux nouveaux stubs privés 284/285, callback offset31244, les **119 signatures AMOS inchangées**. Dix chemins publics 64 bloquants.
- Scénario renforcé : la vraie voie B7/P0c/AGA End doit fermer le Screen et restaurer l'ancien callback AGA. Sur Safe/Disp en attente, test de la boucle WaitTOF **via un modèle OS ajouté au seul banc P5r**, puis seconde tentative réussie, deux snapshots B8 et P5d/P5k libérés une seule fois. La récupération post-End refuse une paire P5r toujours armée ou à moitié rétablie. **Services OS, DMA et deux placements CPU modélisés, pas de test physique.**
- Régression historique P5q : PASS [48274424699](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48274424699).
- Alpha.14, LAST_GOOD, ASC/ABK actifs : ne pas modifier.
