# G5-P5t — fermeture privee 128 avec End P5r arme, seconde unite AP20

**09/12/2026 — MC68020/68EC020 minimum.** Prototype source/CPU/AP20
**strictement en RAM**. Pas de nouvelle Lib, pas de token public,
pas de modification des ASC/ABK actifs, de LAST_GOOD ou des archives.

## Probleme source et provenance

G5-P5s [CI 48281876441](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48281876441)
a qualifie **138 CPU P5s +132 P5r +162 P5q et 15 AP20**, sur un
parent RAM **228104 octets** SHA256
`4babf900d7ce0c8f641425fdeab6d78937c7447793b3feb6509aecba97bdf4f5`,
287 sections, natif groupe263 **32238 octets**, PC16 max32416,
119 signatures AMOS inchangees.

Apres Open P5s, les deux callbacks End A5+$1CC/$1D0 pointent sur
`p5r_end_callback_128_entry`. P5q sait deja fermer avec B5 DIRTY/READY,
mais ne desarme pas ce callback, qui peut rester orphelin apres FreeMem.
P5s est pres de la borne PC16 signee : etendre encore l'unite
263 directement ne serait pas une solution sure.

La source P5s est epinglee a son blob Git
`09c83271fd16463382beb3107c75d659fa0fd2e7`.

## P5t-a : seconde unite, routage prive independant

[Emetteur natif](../tools/m19_g5_p5t_private_close_split_128_emit.py) ·
[Tests CPU MC68020](../tools/test_m19_g5_p5t_private_close_split_128_cpu.py) ·
[Builder AP20 RAM](../tools/build_m19_g5_p5t_private_close_split_128_in_memory.py) ·
[Test AP20/PC16](../tools/test_m19_g5_p5t_private_close_split_128_ap20_link.py) ·
[Workflow](../.github/workflows/m19-g5-p5t-split-private-close-128.yml).

Le builder ne touche pas aux **287 sections P5s** : il leur ajoute
un nouveau **groupe natif 287** (DISPATCH_V2 + MC68020 autonome),
et un **stub prive 288** vers son offset d'entree 0. Tous les
anciens stubs et leurs deplacements PC16 restent identiques. Ce
prototype est non installable et ne teste pas le vrai AMOS Compiler.

La nouvelle entree `p5t_split_checked_close_after_p5r_128_entry`
doit :

1. Authentifier la paire A5+$1CC/$1D0 identique et son
   callback P5r de source (MOVEM d'entree, memoire mappee).
2. Calculer, **depuis ce pointeur en RAM**, les adresses exactes
   des racines P5r, P5k, P5lb et du service P5q. Leurs offsets sont
   tires des **labels de l'emetteur P5s epingle**, et jamais d'une
   adresse absolue inventee ou d'un BSR entre deux groupes AP20.
3. Verifier proprietaire A5, epoch P5r/P5lb, callback B7 source
   avec marqueur/prologue P5i, garde B5 du meme registre et etat
   0/1/2 uniquement. **BUSY=3 ou etat inconnu : refus sans ecriture.**
4. Verifier le State AGA et la signature P0c de l'End d'origine ;
   **desarmer les deux callbacks End** vers cet original avant
   l'appel indirect de la vraie entree **P5q → B7 guarded Close**.
   P5q verifie integralement l'identite B5 DIRTY/READY.
5. Sur succes P5q, donc fermeture OS complete puis liberation des
   **deux snapshots B8 + P5d/P5k**, seulement alors remettre la
   racine proprietaire P5r a zero. Repeated Close doit etre no-op.
6. Si Close echoue et que Screen* reste vivant, rearmer P5r
   exclusivement si les deux callbacks sont toujours AGA End
   et que le proprietaire de la racine est inchange ; ne liberer
   aucune memoire sur timeout Safe/Disp.
7. Si Screen* est mort mais P5lb n'a pas termine son nettoyage,
   conserver l'End AGA authentique et la racine P5r pour la
   recuperation post-End existante, **sans forcer FreeMem**.

## Preuves et limites

Le banc teste dans deux placements CPU modelises : IDLE, DIRTY,
READY, BUSY, statut inconnu, mauvais owner, paire End incoherente,
epoch B8 falsifiee, identite physique B5 perimee, signature
P5r alteree, timeout OS Safe/Disp puis reprise, et absence de
double FreeMem. Le builder verifie HUNK, separation des unites,
invariance des stubs historiques, PC16 et 119 signatures AMOS.
Une seconde [CI 48286170066 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48286170066) sur le banc `ac853c77` (source native inchangée, plafond de 2 millions d'instructions CPU par scénario) confirme **179 CPU P5t et 19 AP20 PASS**, RAM et SHA256 identiques.

**[CI P5t 48285522952 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48285522952)** sur le commit natif exact `fbdf1578` : **179 controles CPU MC68020 P5t PASS**, regressions **138 P5s, 132 P5r et 162 P5q PASS**, **19 controles AP20/HUNK/PC16 PASS**. Candidat RAM **229472 octets**, SHA256 `42c802b5b119f79ac97b667b438c8524c3dea04d9ec19d2787e218e07e744fbb` ; **289 sections**, groupes **263 et 287**, ancien groupe263 **32238 octets octet-exact**, groupe287 **1346 octets**, nouveau stub prive288, PC16 global maximal **32416**, PC16 prive **-1348**, **119 signatures AMOS inchangees**, **10 bloqueurs publics 64** confirmes. Source P5t seule : **1312 octets**, SHA256 `21f77c4219e29416b838f134a362feeecc8bb46325edfd528f9e9c97b564bc52`. La CI valide la separation native et les scenarios Closed IDLE/DIRTY/READY/BUSY, owner/epoch/guard, callback et Safe/Disp via OS modelise, mais **pas** le vrai Compiler ni le DMA physique.

**Bloqueurs restants :** le callback **End** P5r refuse encore
B5 DIRTY/READY ; il doit etre adapte dans un jalon distinct avec
preuve Safe/Disp, sans rendre B5 momentanement IDLE. Le nouveau Close
reste **prive**, aucun token public Close/Open/End n'est rebati ;
les **10 consommateurs historiques 64** restent bloquants.
La connexion des deux unites dans un vrai Compiler C et la
quiescence du DMA physique ne sont **pas demontrees**.
Les Gates A integrale, B AMOS Runtime, C vrai Compiler et D materiel
n'ont pas ete executees sur ce jalon. Ne pas relancer Sprite S3c.
