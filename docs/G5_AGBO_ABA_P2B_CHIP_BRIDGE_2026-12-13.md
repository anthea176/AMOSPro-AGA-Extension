# G5-ABA P2b — pont d'époque Chip / Bob, source MC68020 privé

**13 décembre 2026 — expérimentation SOURCE ONLY sur `main`.** Ni la bibliothèque installable `0.15.0-alpha.25`, ni `LAST_GOOD`, ni le banc AMOS actif ne sont modifiés.

## Constat et objectif

[Le défaut ABA](G5_AGBO_ABA_CHIP_LIFECYCLE_2026-12-13.md) est une réutilisation imposée de la **même adresse, taille, génération et tête de banque** avec des pixels différents : le cache Chip précédent est à tort considéré valide. [P2a](G5_AGBO_ABA_P2A_EVENT_EPOCH_2026-12-13.md) a qualifié le callback AMOS `Bnk.Change`, l'époque et sa protection contre le débordement (42 contrôles MC68020 + 5 modèles HOST), mais sans liaison au moteur de rendu.

**P2b** relie ce callback aux *sources natives existantes* P0c/P0j sans toucher aux anciens émetteurs :
- [Pont source MC68020](../tools/m19_g5_aba_p2b_chip_bridge_emit.py) : reprend `extended_p0j_pair()`, c'est-à-dire la vraie chaîne P0j `explicit_bank_stage` **avec** la correction G5 des 256 nœuds, puis ajoute exactement les 444 octets P2a et ses nouveaux points d'entrée.
- [Banc MC68020](../tools/test_m19_g5_aba_p2b_chip_bridge_cpu.py) : exécute les vraies instructions émises sous Unicorn dans deux positions, avec services AMOS/Exec/Gfx *mockés*. Le changement d'adresse de banque ABA est **forcé par le banc**, pas attribué à un comportement réel d'AmigaOS.
- [Workflow ciblé](../.github/workflows/m19-g5-agbo-aba-lifecycle.yml) : source, préflight CPU/delivery, modèle P2a, pont P2b, et suites de régression P0f/P0c/P0j historiques.

## Contrat natif proposé

Le nœud de registre P0c a **32 octets** : chaînage +0, numéro +4, contexte Chip +8…+27 et **LONG réservé +28**. P2b réutilise **ce LONG +28 comme `stage_epoch`** : pas d'allocation de registre supplémentaire et aucun changement au format des banques AMOS AGBO.

Les entrées privées sont :

| Entrée | Contrat |
|---|---|
| `p2b_lookup_entry` | `D3=bank, A1=descripteur privé 28 o, A5=owner` : compare l'époque **après** résolution P0j et contrôle du contenu de banque. **Refus sans écriture de sortie** si cache périmé. Aucun transfert Chip. |
| `p2b_resolve_entry` | `D3=bank, A1=sortie privée, A4=GfxBase, A5=owner` : si même banque mais époque différente, saute le raccourci historique par identité, appelle `explicit_checked_stage_entry` (validation AGBO et reconstruction Chip transactionnelle), puis publie l'époque dans le nœud. Un échec conserve l'ancien buffer **non exposable**. |
| `p2b_bob_guard_entry` | `D0=Bob 1..64, A4=GfxBase, A5=owner` : lit le Bob persistant via le **relais BOBS→AGA déjà qualifié** `relay_checked_read_entry`, retrouve sa banque d'origine et utilise P2b Resolve. N'effectue **aucun dessin** ni validation complète des images avant Blitter. |
| `p2b_close_entry` | `A4=GfxBase, A5=owner` : appelle `registry_close_entry` (**WaitBlit avant FreeVec**) puis désarme le callback P2a s'il appartient à l'extension. Double Close acceptable. |

Tous les appels préservent les registres de l'ABI AMOS à l'exception des retours `D2=0, D3=1/0`. L'unité BOBS ne peut **pas** appeler directement `identity_check_entry` : cette entrée réside dans l'unité AGA. Le premier essai CI a été rejeté à juste titre par l'assertion de provenance ; le pont utilise désormais `relay_checked_read_entry` dont les octets et l'ABI sont qualifiés dans les sources P0g.

**BANK SHRINK sans callback :** l'ancien P0j ne compare que adresse/génération pour son cache. P2b contrôle désormais la **taille réelle** de la banque AMOS (`payload[-20]-16`) contre la taille annoncée par AGBO (`payload[20]`) et l'accessibilité mémoire des extrémités, y compris sans changement d'époque. Une substitution non notifiée à **taille identique** reste indétectable.

## Tests discriminants

- Capture d'un Bob et stage Chip, armement P2a, puis reprise normale : pas de nouvelle allocation par frame tant que l'époque reste stable.
- Remplacement ABA exact d'une banque avec pixels changés : le P0j historique accepte, P2b Lookup **refuse**, P2b Resolve doit recopier les nouveaux pixels.
- Allocation Chip forcée en échec : aucun ancien pointeur exposé, cache privé préservé en attente de reprise.
- Deux banques et deux Bobs persistants : après notification globale, seul un **premier accès** déclenche une recopie pour chaque banque, aucun Bob étranger désactivé et aucune écriture du sélecteur global.
- `BANK SHRINK` sans notification, `ERASE` puis `Close`, double fermeture, registre mémoire libéré, callback désarmé.
- Vérification sur les deux emplacements natifs de simulation ; les différences de placement ne **valent pas** une Gate B Runtime / Gate C Compiler.

## Réserves et prochaine étape

1. **PAS ENCORE RACCORDE AU DRAW PUBLIC.** Avant toute activation, insérer le garde P2b **avant chaque consommation du pointeur Chip**, puis conserver le *frame image preflight* P0j (existence de l'image, profondeur, géométrie) et les protections B7 Blitter/Safe/Swap. Le garde Bob seul ne remplace **pas** ces validations.
2. **Pas de promesse universelle de détection.** Les modifications `Poke` et les extensions tierces comme Compact qui n'appellent pas `Bnk.Change` peuvent échapper à l'époque lorsque la longueur ne change pas. `PLOAD` notifie avant la copie : aucun restaging ne doit se produire dans le callback.
3. **Performance et liens AP20 non encore qualifiés.** La taille de la seule unité privée ne prouve pas qu'on puisse ajouter tous les hooks dans le groupe BOBS alpha.25 proche de 64 Kio ; vérifier les marges, les relocations PC16, les CPU cycles et les protections DMA. L'ancien `LAST_GOOD` est intouchable.
4. **Gate A native ≠ vrai WinUAE.** Le banc ne teste pas le programme public en Runtime/Compiler ni l'Amiga physique. Aucune nouvelle bibliothèque de test n'est prête à installer.

**Suite :** réaliser le raccordement des chemins Draw/Free/Close/End et les Gate A intégrales sur une candidate exact SHA, sous décision de bascule distincte. Préserver alpha.25, l'ASC/ABK et les résultats antérieurs.
