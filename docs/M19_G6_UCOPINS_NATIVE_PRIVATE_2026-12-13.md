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

**État :** vérification du source natif par CI en cours au moment de la création de cette note. Le constat final devra inclure la CI exacte, le budget mesuré et la sonde de dérive. La Lib alpha.20, LAST_GOOD, l'ASC V3 et les ABK restent intacts.
