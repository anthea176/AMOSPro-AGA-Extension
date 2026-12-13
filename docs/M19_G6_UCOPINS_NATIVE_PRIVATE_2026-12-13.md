# G6 — Prototype VASM privé de validation UCopIns

**13 décembre 2026 | Cible MC68020/68EC020 | main | Autorisation « gogogo » pour ce seul prototype privé.**

## Périmètre et provenance

La Lib installée alpha.20 est de 194 888 octets, SHA256 24905aa5b62a9468d91ec6f46a674c3b11b8253f820599361595ceaadc68a33d. L'ancien prototype privé occupe 196 840 octets, SHA256 a7bbdc1f8f0a63e90ac2bd98ec7824a353d89dbc2c98a28c585dc9af3677cd25, et consomme 1 952 / 2 048 octets natifs avec 32 octets de receipt PIN.

Le nouveau [constructeur de source MC68020](../tools/m19_g6_alpha21_ucopins_native_source.py) est greffé sur le builder source G6 déjà authentifié, utilisant la chaîne VASM épinglée. Les images sont construites en mémoire privée : **aucun binaire, archive ou Lib installable n'est écrit**. [Banc CPU ciblé](../tools/test_m19_g6_alpha21_ucopins_native_cpu.py) ; [workflow indépendant](../.github/workflows/m19-g6-ucopins-native.yml). Les 53 régressions historiques ne sont pas rejouées.

## Contrat expérimental

Le contrôle du préfixe progressif fixe de **558 mots LOF** est remplacé par un parcours de la liste intermédiaire **CopIns produite par l'extension**. La validation vérifie les relations des pointeurs UCopList/FirstCopList/CurrentCopList, CopIns, CopPtr, Count et MaxCount, les bornes TypeOfMem, les pointeurs pairs et l'identité ViewPort / PIN de 32 octets. Sont contrôlés les comptes 2..1023, MaxCount 1024, une taille de 6 octets par entrée, CEND final, WAIT croissants, COLOR00..COLOR31 et RGB4 12 bits. Les pointeurs OS et les limites sont inspectés ; **le contenu des mots LOF fusionnés n'est plus lu**. Le contrôle n'acquiert aucune propriété de mémoire DMA.

Le constructeur produit deux variantes privées :

- **Profil OS inconnu (défaut) :** refus systématique du Sprite lorsque Copper est actif, même avec une liste CopIns formellement valide. C'est le comportement fail-closed en l'absence de preuve de BPLCON3/BPLCON4 et des canaux.
- **Profil de palette explicitement simulé :** le banc suppose un contexte fictif où seuls COLOR00..COLOR15 sont tolérés. Il peut vérifier l'algorithme de parcours et la non-dépendance à la LOF. **Cette hypothèse n'est pas une acquisition de données AmigaOS et ne doit jamais être proposée comme configuration installable.**

Les appels On, Off, Close, End, les responsabilités OS et les 64 Bobs existants sont conservés sans activation d'un nouveau fichier source de production.

## Tests exacts ciblés

Les tests CPU modélisent deux voies Runtime/direct, chacune avec quatre topologies Copper OS : canonique, BPLCON3 additionnel, WAIT répété et MOVE intercalé. Les profils inconnus doivent toujours refuser et les profils simulés doivent accepter si les seules CopIns sont valides. Une fois Copper Off exécuté, le Sprite sans Copper doit rester fonctionnel.

Sont également exercés quatre refus persistants sur les CopIns : COLOR21, WAIT hors domaine, CEND endommagé et Count trop court. **Sonde bloquante :** après On, une couleur RGB4 valide est modifiée de F00 vers F01, sans reconstruire la LOF. Une commande acceptée dans ce contexte prouverait que la simple validation de format n'est pas une preuve de contenu inchangé depuis la publication.

Le constructeur doit consigner SHA256, longueur, delta natif <=2048, groupes AP20 inchangés hors cinq unités ciblées, PC16, intégrité des fichiers protégés et identité source épinglée.

## Limites / critères d'arrêt

Toute dérive de contenu RGB4 acceptée après publication, toute incertitude sur le profil BPLCON3/BPLCON4, une mémoire OS libérable pendant le contrôle, ou un dépassement du budget **interdit de présenter ce prototype comme intégrable**. Les collisions de hash, les courses ABA, LOF/SHF, ownership Sprite et DMA restent à traiter indépendamment. Les Gates AMOS Runtime B, véritable Compiler C et matériel D ne sont pas couvertes par ce banc.

## Résultat exact — CI privée MC68020

**[CI 49081729230 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49081729230)**, job **150978043127**, commit source testé **2510bb7d3246c9ed67017fa2749ed89c631416b9**. La première tentative [49081496174](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49081496174) a échoué avant test sur une erreur de point d'injection dans le builder : elle avait reconstruit le prototype ancien à l'identique. Le correctif cible le callback de lien source et préserve en plus l'identité ViewPort / PIN et les plages GfxBase/View avant déréférencement.

| Configuration privée | Image en RAM | SHA256 | Budget natif | Marge |
| --- | ---: | --- | ---: | ---: |
| OS/palette inconnus (refus) | 196 360 o | dbffb8ac120ee4f84aabf6f68ee5ca12ce764180ecd49023e4c0ab9fc6dbd3a6 | 1 474/2 048 o | 574 o |
| Profil palette simulé, tests seulement | 196 372 o | 1c14877f9ea26d3205e9637ca59654c0c5a04eb4278ae157a9b0a50f8292da9d | 1 484/2 048 o | 564 o |

Le code du garde réduit le budget utilisé de **478 octets** dans la variante inconnu et **468 octets** dans la variante simulée, par rapport aux 1 952 octets de l'ancien prototype. Ce sont des **octets compilés**, pas une preuve de gain de cycles/FPS. Le reçu PIN reste de 32 octets ; les 257 groupes AP20, les tokens, les groupes modifiés attendus 36/38/40/145/202, PC16/ABI et la politique CPU sont vérifiés en CI.

**Scénarios CPU observés :** 8/8 refus persistants en palette inconnue, 8/8 acceptations en profil de test (canonique + trois topologies OS modifiées, sur deux voies Runtime/direct), 4/4 refus de flux malformés (COLOR21, WAIT, CEND, Count), nettoyage OS du modèle et retour au Sprite sans Copper PASS. Aucune campagne historique n'a été rejouée.

**TÉMOIN BLOQUANT DE NON-SÛRETÉ :** ligne de journal `G6_UCOPINS_NATIVE_VALID_RGB4_DRIFT UNSAFE_ACCEPTED`. Une mutation pourtant valide du contenu CopIns de RGB4 F00 à F01 après Copper On a été **acceptée** par l'appel Sprite dans la variante profil simulé, sans nouvelle publication de liste OS. Le verdict CI SUCCESS signifie uniquement que les sondes d'exploration ont constaté le comportement attendu du banc, **pas** que l'algorithme est sûr. `G6_UCOPINS_NATIVE_SAFETY_BLOCKED` confirme explicitement ce blocage.

**Décision : QUARANTAINE.** Aucun binaire installable alpha.21, pas de promotion LAST_GOOD, aucun changement de lib alpha.20/ASC/ABK ni source native de production. Prochaine hypothèse à vérifier avant toute refonte installable : une identité **exacte** du snapshot de CopIns entre publication et déplacement (copie stable ou autre protocole réellement garanti par l'OS), plus une acquisition authentifiée de l'état palette BPLCON3/4 et une synchronisation DMA. Un hash seul sans contrat d'allocation ne garantit pas la sécurité ni l'absence de collision. Gate B/C/D de la coexistence NON EXÉCUTÉES.
