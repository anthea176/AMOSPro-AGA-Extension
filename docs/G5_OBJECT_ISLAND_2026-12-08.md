# G5-P5c — Prototype natif P0e avec table 128 Bobs externalisée

**8 décembre 2026 — SOURCE + CPU ciblé PASS**, commit [ea0047e5](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/ea0047e5d05ecd8c177cd2cf06433a08ce5b26cb), [CI 48034744000](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48034744000), [politique native 48034744108](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48034744108).

**Statut strict : prototype privé ISOLÉ uniquement. Aucun routage public, aucune nouvelle Lib candidate 128, aucune modification de l'alpha.14.**

## Ce qui a été codé

L'émetteur source authentifié [m19_g5_object_table_island_probe.py](../tools/m19_g5_object_table_island_probe.py) repart de `m19_p0e_object_table_emit.py`, blob Git `04ad69c389e5115ef91402e1f151d60405e48b47`. Il émet une nouvelle routine privée MC68020 : les **128 slots × 24 octets** sont dans une **allocation externe de 3072 octets**, et non dans la même unité native. `object_root+4` (LONG précédemment réservé) sert de **pointeur privé**. Les routines Put/Off/Read/Reset emploient ce pointeur et refusent les valeurs nulles ou impaires.

Le reset conserve désormais `root+4`, contrairement au reset historique qui effaçait le champ réservé : cette interaction a été découverte lors du premier run et corrigée avant qualification. Le reset nettoie les 128 enregistrements, pas le pointeur d'allocation. La future fermeture devra, elle, désarmer ce pointeur et libérer l'allocation de façon sûre.

| Propriété | P5a 128 inline | P5c 128 externalisé |
| --- | ---: | ---: |
| Taille native P0e | **3868 octets** | **876 octets** |
| Tables de records dans l'unité P0e | **3072 octets** | **0** |
| Allocation externe requise | 0 | **3072 octets** |
| Records/slots | 128 × 24 | 128 × 24 |
| SHA256 routine native P5c | — | **b42c2f2c0d1c18a30205cc33ed9e4587d6533f0932e21640a5ce3b0d6f6677b3** |

**Budget théorique** basé sur la candidate P4b reconstruite en P5b : CORE145 64042 − ancien P0e 2332 + nouveau P0e 876 + extension des signatures de 1024 = **63610 octets**, soit **1924 octets sous 65534** (**rectification arithmétique du 08/12/2026** : 64042 - 2332 + 876 + 1024 = 63610, sans nouveau test ni octet binaire). Ce chiffre est une estimation **sans** relocations, hooks d'alloc/libération, adaptations des consommateurs ni code de validation supplémentaire ; il **ne prouve pas** qu'une unité finale soit assez petite.

## Gate A ciblée exécutée

Le banc [test_m19_g5_object_table_island_cpu.py](../tools/test_m19_g5_object_table_island_cpu.py) exécute les **instructions natives MC68020 réelles** émises, dans deux placements différents avec une allocation externe à deux adresses distinctes, services Exec modélisés.

**562 contrôles P5c PASS** :
- Put/Read des **128 IDs**, données banque/image/coordonnées exactes ;
- Off, réactivation de l'ID 128 et reset complet ;
- refus IDs 0/129/65536/−1, propriétaire étranger et CPU sans AFF_68020 ;
- refus sans modification si le pointeur externe est **nul ou impair** ;
- gardes mémoire avant/après les **3072 octets** et absence de modification sur les chemins de refus.

Régressions exécutées dans la même CI : **316 tests 64 slots** et **542 tests P5a 128 slots**, tous PASS. Les octets de l'alpha.14 sont confirmés.

## Limites de sécurité : ne pas connecter tel quel

- La variante suppose qu'un **appelant privé de confiance** ait déjà réservé une région de **3072 octets contigus**, initialisé `root+4` et maintienne l'allocation vivante. Elle ne contient pas encore le véritable code Exec **AllocMem/FreeMem**.
- Le contrôle du pointeur se limite au cas nul et à l'alignement : **pas encore de TypeOfMem sur début/fin**, ni de preuve d'ownership/allocation pour un pointeur arbitraire. Il serait **dangereux** de la raccorder directement à l'API AMOS.
- Les estampilles d'identité 128 × 16, P1e Bank Edit, P2d Update/Swap, les sauvegardes des deux fonds B8 et Close/End restent au contrat **64**. Aucun cycle AMOS, vraie compilation, DMA ou machine physique.
- La candidate qualifiée précédente **G5-P4b** reste **194956 octets**, SHA256 `f7390a306a685eb0d032ebb345ebeff4aedf6af8680a2d6d49a7cc7f3659ded1`, avec 257 entrées AP20 / 118 commandes / 119 signatures.

## Étape suivante : G5-P5d

Intégrer un propriétaire d'allocation sûr, allouer/valider/libérer les 3072 octets dans le cycle d'ouverture/fermeture, remettre à jour P0f signatures, P1e edits, P2d balayage, Close/End et B8 double-page. Relier ensuite une **candidate AP20 en RAM**, contrôler taille V2, appels PC16 et destinations par groupe, puis exécuter des scénarios CPU publics sur les IDs **64/65/127/128/129**, y compris les échecs d'allocation et les deux fonds. Gates B/C/D seulement après une Gate A complète.

**Aucune livraison de Lib, aucun changement de branche et aucune modification de LAST_GOOD, ASC, ABK, tests passés ou archives.**
