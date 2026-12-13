# G6 — Faisabilité UCopIns et conflits palette/Sprites

**13 décembre 2026 | main | Étude et tests Python exclusivement | Aucune nouvelle routine native.**

## État de référence

Prototype privé G6 natif inchangé : **196 840 octets**, SHA256 **a7bbdc1f8f0a63e90ac2bd98ec7824a353d89dbc2c98a28c585dc9af3677cd25**. Budget **1 952 / 2 048 octets** (marge **96 octets**) ; reçu PIN de **32 octets**. La [CI 49040025527](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49040025527) a montré que six permutations de la liste OS sont refusées sans activité Sprite. Elle ne démontre pas la compatibilité des fusions Copper arbitraires.

**Question :** peut-on valider le flux Copper produit par l'extension sans consulter la liste LOF à son index fixe 558, tout en diagnostiquant les conflits de couleurs des Sprites ?

**Réponse :** oui pour la syntaxe et la cohérence d'un **instantané de la liste intermédiaire** ; non, à ce stade, pour la sécurité réelle des Sprites, l'ownership et la durée de vie OS/DMA.

## Provenance vérifiée

| Point | Source | Établi |
| --- | --- | --- |
| Producteur AMOS G6 | [R18 : build_m7_copper_raster_r18.py](../tools/build_m7_copper_raster_r18.py) | ViewPort.UCopIns offset 64 ; UCopList First/Current 4/8 ; CopList CopIns/CopPtr/Count/MaxCount 12/16/28/30 ; instructions de 6 octets et CEND. |
| API RGB4 effective | Même R18, emit_append(move), et [G6 relative](../tools/m19_g6_rgb4_relative_source.py) | La commande publique accepte COLOR00–COLOR31, pas de 2, RGB4 limité à 12 bits. Elle ne permet pas directement les écritures BPLCON3/4. |
| Séparation OS | [AmigaOS Classic Graphics Primitives](https://wiki.amigaos.net/wiki/Classic_Graphics_Primitives#User_Copper_Lists) | UCopIns contient des instructions intermédiaires ; MrgCop construit les listes fusionnées LOF et SHF ; les structures intermédiaires peuvent résider hors Chip RAM. |
| Partage couleurs | [AmigaOS Hardware Sprites](https://wiki.amigaos.net/wiki/Hardware_Sprites) et [référence BPLCON4](https://www.ikod.se/references/amiga-aga-guide/registers-by-name/) | Les canaux partagent des couleurs avec le playfield. Les banques Sprite AGA dépendent de BPLCON4 ; les écritures COLOR dépendent de la sélection palette BPLCON3. |
| Risques déjà connus | [Audit Copper On / OS](M19_G6_COPPER_ON_OS_BOUNDARY_2026-12-12.md) | TypeOfMem ne verrouille pas les allocations ; races, reconstructions et DMA restent ouverts. |

Ces offsets décrivent **le producteur de l'extension**, pas une autorisation de lire sans synchronisation toutes les structures appartenant à l'OS.

## Oracle expérimental — code non natif

- [m19_g6_ucopins_palette_oracle.py](../tools/m19_g6_ucopins_palette_oracle.py) valide un **instantané immuable** : identité UCopList, liens First/Current, curseur, Count 2..1023, MaxCount 1024, format des commandes WAIT/MOVE, registre COLOR et RGB4, ordre raster et CEND final. Il ne consulte aucun pointeur LOF.
- Son analyse des couleurs exige un contexte OS explicitement fourni : banque d'écriture BPLCON3, valeur BPLCON4, canaux alloués, paires simples ou attachées. Une paire attachée réserve conservativement 16 couleurs dans le modèle.
- Les verdicts possibles sont **POTENTIAL_COLOR_CONFLICT**, **NO_OVERLAP_IN_SUPPLIED_MODEL** et **UNRESOLVED_OS_STATE**. Le second verdict n'est **jamais** une certification de sécurité matérielle.
- [test_m19_g6_ucopins_palette_oracle.py](../tools/test_m19_g6_ucopins_palette_oracle.py) reprend le format 4 WAIT + 4 MOVE + CEND du producteur, deux implantations fictives, les bornes Count 2/1023, 22 corruptions du flux, trois états OS inconnus et les conflits de pens COLOR00/COLOR21, BPLCON3/4 ou paire attachée.
- La prétendue indépendance du préfixe LOF est **une propriété de l'interface de l'oracle Python** : les octets LOF ne lui sont jamais transmis. Cela ne démontre ni les variantes réelles MrgCop ni une compatibilité native.

### Preuve CI

[**Exécution n°49081054185 : PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49081054185), job 150975936718, commit **dbc77576a43ce14455766ad5ee1addf49a13baff** : **14 tests Python PASS**, **22 cas mal formés refusés**, **3 profils OS inconnus classés indéterminés**, 8 contrôles de frontière du modèle. Tests de politique CPU et de protection des fichiers : **PASS**.

**Aucun CPU 68k natif n'a été exécuté dans cette nouvelle CI** ; aucun essai AmigaOS, WinUAE Runtime B, vrai Compiler C ni matériel D.

## Alternatives et conditions avant modification d'architecture

| Option | Avantage | Limite |
| --- | --- | --- |
| Conserver le garde LOF existant | Refus défensif déjà qualifié en CPU | Dépend du préfixe 558, refuse d'autres fusions OS pourtant structurées. |
| Vérifier seulement UCopIns | Contrat des commandes utilisateur indépendant de la LOF | Ne prouve ni le rendu réellement fusionné ni les couleurs Sprite. Insuffisant pour autoriser le mouvement. |
| UCopIns + profil de palette OS + acquisition/synchronisation documentée | Piste pour lever la dépendance au préfixe | Nécessite une preuve réelle des états BPLCON3/4, canaux, frontières de ViewPort, stabilité DMA et rollback. |

**Coût connu :** marge native **96 octets** seulement ; l'ancien scanner LOF pourrait être remplacé et libérer de l'espace, mais **le delta net, la taille du code, la pile, le coût de chaque mouvement et les ressources OS additionnelles ne sont pas chiffrables sans assembler et mesurer un prototype réel**. Aucun chiffre inventé.

**Périmètre proposé si autorisé :** remplacer la logique qui lie le flux utilisateur à l'index 558, tout en conservant l'ABI, les 32 octets du PIN si possible, les autres gardes Sprite, les 64 Bobs et le contrat API généraliste. Prévoir des refus systématiques quand le profil palette ou l'ownership ne sont pas démontrés. Ne jamais modifier les listes OS privées ni voler un canal.

**Essais nécessaires :** source VASM MC68020 authentifiée, budget AP20/PC16, mutations des CopIns entre appels, jeux de couleurs simples/attachés, BPLCON3/4 changeants, reconstructions LOF/SHF, tailles/profondeurs variables, refus/rollback ; puis **un seul ASC transversal** B Runtime et C Compiler lorsque la candidate sera expressément autorisée. Gate D distincte. Ne pas reproposer le test manuel Copper historiquement refusé.

## Décision de ce lot

**Faisabilité logique d'un contrôle UCopIns : établie dans un oracle source-only. Faisabilité et sécurité d'une refonte native : non démontrées.** Aucune modification du binaire, du builder natif, de l'ASC/ABK actif ou de LAST_GOOD. Les règles du projet imposent **un accord distinct et explicite de l'auteur avant toute modification d'architecture, y compris un prototype natif** ; une simple reprise générale n'en tient pas lieu.
