# G6 — frontiere Copper On, ownership OS et prefixe fusionne

**Cible :** prototype prive G6 de l'extension AGA, MC68020/68EC020 minimum. **Ref :** `main`, source authentifiee par `tools/m19_g6_rgb4_relative_source.py`. Aucun changement de `dist`, `LAST_GOOD`, ASC/ABK actifs, autres depots ou branche.

## Contrats externes : ce que les sources OS etablissent

| Source | Contrat documente | Ne prouve pas |
| --- | --- | --- |
| [AmigaOS Classic Graphics Primitives — User Copper Lists](https://wiki.amigaos.net/wiki/Classic_Graphics_Primitives) | `ViewPort.UCopIns` pointe sur une liste Copper **intermediaire** initialisee par `CINIT` ; elle peut resider hors Chip RAM. | Ni l'emplacement final des mots dans la LOF fusionnee, ni un prefixe invariable de 558 instructions. |
| [AmigaOS Classic Intuition Screens](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens) | `RethinkDisplay` reconstruit la vue en fusionnant les Copper des ecrans via `MrgCop` et `LoadView` ; `RemakeDisplay` peut reconstruire plus largement. | Ni l'identite durable du pointeur LOF, ni la stabilite de toutes ses allocations entre deux appels. |
| [Autodoc FreeVPortCopLists](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_2._guide/node0444.html) | Libere les listes intermediaires `DspIns`, `SprIns`, `ClrIns`, `UCopIns` et met les champs a NULL. | Aucune acquisition durable par notre simple lecture de leurs pointeurs. |
| [AmigaOS Exec Memory Allocation / TypeOfMem](https://wiki.amigaos.net/wiki/Exec_Memory_Allocation) | Renvoie des attributs de l'adresse, ou 0 pour une adresse invalide. | Ni l'identite d'une allocation, ni une retention, ni l'absence de race/ABA. |
| [Exec AllocMem](https://developer.amigaos3.net/autodocs/exec.library/AllocMem.html) | Les donnees lues par DMA du chipset necessitent une memoire accessible (Chip). | La preuve que l'OS execute effectivement les buffers que le modele simule. |
| [UserCopperExample.c](https://amigadev.elowar.com/read/ADCD_2.1/Libraries_Manual_guide/node059E.html) | `Forbid/Permit` protege localement l'affectation de `UCopIns`, suivie de `RethinkDisplay`. | Ce n'est pas un verrou general sur la duree de vie d'un flux Copper en lecture. |

## Analyse de la source G6

**1. Publication du recu PIN (priorite memoire).** Dans `CORE_TAIL/g6_on`, le corps original Copper On est execute avant la capture du recu PIN de 32 octets. L'ancien prototype lisait directement les pointeurs State, Screen, UCopList, CopList, View, CprList et LOF. Une de ces valeurs devenue invalide juste apres `RethinkDisplay` pouvait etre dereferencee avant le controle natif suivant.

**Action limitee :** [source privee](../tools/m19_g6_alpha21_on_span_source.py) verifiant `TypeOfMem` sur les bornes des structures avant les déréférencements et avant la publication du PIN (dernier store uniquement), avec preservation des registres au retour et refus de publier si la prise d'empreinte echoue. Les adresses impaires sont refusees avant déréférencement. Validation par [13 sondes CPU ciblees](../tools/test_m19_g6_alpha21_on_span_cpu.py) : un cycle positif Copper+Sprites+Bob, 11 injections de pointeurs/liens (dont deux pointeurs pairs rendus impairs) et un decalage du prefixe fusionne. **Preuve : [CI 49037841569 PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49037841569), job 150836846050, source `e6753e9fb607b0ce8ecb6afbdcafb9f61e4fd30b`.**

**2. Prefixe fusionne (limite fonctionnelle).** `relative_sprite_link` valide les groupes de palette et les registres de la fixture progressive et suppose que la sequence Copper de l'application commence apres **558 mots LOF**. Ce comptage provient du modele `Variable.synthesize_merge`, non d'un contrat `MrgCop` ou `RethinkDisplay`. En cas de fusion reordonnee, le comportement exige est le **refus sans action Sprite**. Cela ne transforme pas le decodeur en parseur Copper universel.

**3. Duree de vie OS/DMA (blocage non leve).** Meme avec `TypeOfMem` et comparaison du recu a chaque appel, une allocation peut etre liberee et reutilisee entre deux lectures ; des pointeurs identiques ne prouvent pas la meme generation ni la duree d'utilisation par DMA. Le pilote doit respecter les services graphics/Intuition et un protocole de synchronisation reelement documente. Ni un `Forbid` arbitraire, ni la recopie d'une liste OS privee, ni une intervention dans les registres de la souris ne constituent des raccourcis admissibles.

## Garde de livraison

- Ne produire aucune Lib installable et ne pas annoncer l'alpha.21 comme une version publiee tant que la frontiere OS et la fusion Copper ne sont pas qualifiees.
- Preserver la verification Copper a chaque appel Sprite ; les tests de derives inter-appels interdisent de la remplacer par une cle de cache non prouvee.
- Qualifier une nouvelle candidate exacte en **Gate A**, puis faire **un seul** essai transversal AMOS Runtime **B** et vrai Compiler **C** ; **D** reste l'Amiga physique.
- Les sondes CPU ne qualifient ni les variantes de fusion arbitraire, ni la vitesse, ni la stabilite de la souris/du DMA sur materiel.

## Recu exact de la campagne courte

- Image MC68020 **privee en memoire** : **196 840 octets**, SHA256 `a7bbdc1f8f0a63e90ac2bd98ec7824a353d89dbc2c98a28c585dc9af3677cd25` ; budget natif **1 952/2 048** (CORE +480, dont PIN 32 ; Sprite +1 472), marge **96 octets**.
- AP20 257 unites, tokens inchanges, groupes modifies **36, 38, 40, 145, 202**, PC16 max **6 390** : **PASS**. Bibliotheque alpha.20 et fichiers proteges inchanges.
- **1/1** cycle natif CPU Copper + deux Sprites + Bob masque + Swap/Close : **PASS**.
- **11/11** injections CPU : **9** liens/pointeurs errones au retour de `RethinkDisplay` (dont le lien LOF du `CprList` n'est refuse qu'au premier Sprite, avant toute activite OS), et **2** pointeurs non alignes : **PASS**.
- **1/1** prefixe OS fusionne decale d'un mot : premier appel Sprite refuse, capacite PIN revoquee et restauration des mots sans rehabilitation : **PASS**.
- Nettoyage OS modele/retour de l'ecran et integrite des fichiers proteges : **PASS**.
- La [premiere CI 49036686249](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49036686249) a echoue a l'assemblage (BNE.S trop court) ; la [suivante 49036985722](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49036985722) a passe le cycle positif et echoue sur une assertion de banc visant a tort `GfxBase+456` ; la [CI 49037458318](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49037458318) a valide 7 refus, puis revele que le lien `CprList+4` est verifie au **Sprite** et non par `On`. Ces ecarts ont ete corriges dans le seul prototype/banc prive. Le recu qualifiant est la **CI 49037841569**.

**Statut final : lot de refus fail-closed ciblé PASS en Gate A CPU seulement. Aucune preuve de stabilite temporelle des allocations, d'ownership OS/DMA, de fusion arbitraire, ni de Gate B/C/D pour cette image. La Lib installable alpha.20 et LAST_GOOD restent preservees.**
