# Copper RGB24 · G6 · 13 décembre 2026

Ce modèle Python prépare un changement de palette par position raster dans un tampon privé. Il permet aussi de vérifier un groupe dans une capture matérielle binaire. La [Lib de test alpha.25](../../../dist/AMOSPro_AGA.Lib) ajoute la fonction RGB24 au chemin RGB4 existant. Le modèle Python ne touche aucun registre ni aucune liste AmigaOS.

## Alpha.25 en test sous WinUAE

**13/12/2026 — B/C fonctionnelles et visuel confirmés.** [Journaux WinUAE normalisés, analyse des six listes Copper, résultat des Gates et limites de preuve](../../../docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md). [CI de vérification des preuves](check_g6_alpha25_field_evidence.py) : six champs D25, quatre WAIT $FFD9FFFE à l'index 582, groupes RGB24 complets et deux refus négatifs injectés. [Endurance mémoire préparée](../../../docs/M19_G6_ALPHA25_MEMORY_ENDURANCE_2026-12-13.md), non exécutée ; Gate D non testée.

[CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49127475459) sur `6ff1aab27231eb12f613de82ae5dd5d10c4fb665`. Image de 199216 octets, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. CORE 65376/65534, marge 158. [Banc actif](../../current/README.md).

Le [relevé Runtime alpha.24](../../../docs/evidence/M19_G6_ALPHA24_RUNTIME_2026-12-13.TXT) contient 596 LONG jusqu’à CEND pour 608 emplacements. Code 38, curseur 2332 après comparaison du LONG 582. Le [lecteur](trace25.py) reconstruit le flux depuis la phase 0 et les six couleurs. Le seul écart est $FFD9FFFE à la place du WAIT $FFDFFFFE. Les douze emplacements après CEND ne sont pas connus.

Le [constructeur](alpha25.py) vérifie les deux parents, retire le diagnostic et applique la [même comparaison exacte](wrap25.s) aux unités 145 et 202 de l’alpha.23. Un seul WAIT de franchissement juste avant le premier groupe à partir de la ligne physique 256. Aucun changement de masque, d’origine, de couleur, de pointeur ou de table AP20. Le [rejeu](test_alpha25.py) reproduit le refus alpha.24, exerce On, Sprite, Swap et Off sur deux implantations, vérifie la révocation après altération et refuse les 32 mutations d’un bit. Les 68 scénarios historiques couvrent aussi $FFDFFFFE et les erreurs de position. Les services OS sont simulés.

## Historique alpha.24 de diagnostic

[CI ciblée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49124142698) sur `9e90e94cdf929b291e4fab966dfadf16ae57d622`. Image de 199336 octets (+140), SHA256 `ef8600ae2475fc6433084aa150355f9613a25960d49d17cd2b65b4ae7a39f460`. CORE 65506/65534, marge 28. Seuls le titre, le CORE et les relais Clear, On et Off changent. Tokens, index, PC16, Sprite, Bob et émetteur RGB24 restent identiques.

Le [relevé Runtime alpha.23](../../../docs/evidence/M19_G6_ALPHA23_RUNTIME_2026-12-13.TXT) contient 559 instructions jusqu’à CEND, dont le WAIT initial $2201FFFE. Origine 44, BPLCON3 $0C40, BPLCON4 $0011. Les six ajouts et End réussissent mais On renvoie 0 puis le ViewPort n’a plus de UCopIns. Impossible d’en déduire le contenu de la liste retirée.

Le [constructeur](alpha24.py) reconstitue exactement l’alpha.23. Le vérificateur garde les tests de l’alpha.23 et enregistre le premier refus. La [copie native](capture24.s) intervient avant Off si la plage de la LOF a passé les contrôles. Taille maximale de 8192 LONG, soit 32768 octets. Arrêt au premier CEND, sinon à la borne vérifiée. Le lecteur ne lit aucun octet au-delà. Seuls les contrôles de début et de fin de plage sont disponibles. La copie est postérieure à la comparaison, sans garantie de stabilité DMA. Aucune modification de la liste OS.

| Offset depuis PIN | Format | Sens |
|---|---|---|
| 0 à 43 | inchangé | Témoin de coexistence, miroir, curseur |
| 44 | LONG | Copie privée ou 0 |
| 48 | LONG | Octets alloués, borne de lecture et taille exacte pour FreeMem |
| 52 | WORD | Code du contrôle |
| 54 | WORD | Position du curseur LOF en octets, parfois déjà avancé par la comparaison |
| 56 | code | Début de On, signature contrôlée par le banc |

Le retrait conserve la copie privée jusqu’au prochain Clear ou On accepté par la garde d’occupation, à la fermeture, à End du programme ou à Init. Le miroir fonctionnel est libéré indépendamment. Un échec d’allocation garde le code et la position, sans copie. Ne pas appeler Clear avant la lecture.

| D24 REASON | Contrôle |
|---|---|
| 0 | Pas de motif enregistré |
| 1 | Échec de capture du miroir |
| 2 à 5 | Adresse LOF différente, longueur nulle, longueur >8192 ou plage invalide |
| 6 | Le chemin On initial n’a pas atteint la capture du miroir |
| 10 à 12 | Longueur minimale, WAIT initial, fin prématurée du préfixe |
| 13 à 16 | Registre trop bas, trop haut, COPJMP1 ou COPJMP2 |
| 17 à 19 | BPLCON4, contexte incomplet, BANK ou LOCT initial |
| 30 à 32 | Suffixe trop court, groupe incomplet, opcode WAIT |
| 33 à 36 | Hauteur, H non nul, ligne physique >511, ordre vertical |
| 37 à 39 | Place manquante pour le WAIT de franchissement, mot différent de $FFDFFFFE, WAIT de ligne différent |
| 40 à 42 | Opcode MOVE, registre fusionné, valeur fusionnée |
| 43 à 46 | Registre BPLCON3, contexte haut, contexte bas, restauration |
| 47 à 52 | Valeur couleur, registre trop bas, trop haut, impair, index Sprite, paire de registres incohérente |
| 53 à 55 | Fin matérielle, en-tête puis dernier mot de CEND intermédiaire |

Le [banc CPU](test_alpha24.py) reprend le préfixe et les paramètres réels, puis simule le suffixe. Il teste les refus avant copie, le manque de mémoire, une fin altérée, le franchissement et la libération. Il ne reproduit pas à lui seul la cause réelle de l’échec. Lire un relevé de refus depuis la racine avec `PYTHONPATH=tools python -B tests/proto/g6_rgb24/bench24.py G6_A24_RUNTIME.TXT`. Le lecteur attend un journal complet pour la copie annoncée.

## Historique alpha.23 avant le diagnostic

[CI intégrée](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49118241501) sur `e27eb787241337acf44683978cf33836d1fad66e`. Le [constructeur](alpha23.py) reconstruit l’alpha.22 à l’octet près, puis assemble et lie en mémoire une image de 199196 octets (+2500), SHA256 `755e4bd57488c0b60c8557743b38245941d120e9475da80460f45c82ef06843e`. 119 noms, 120 signatures, 260 unités AP20. Les anciens index et déplacements PC16 restent identiques, maximum absolu 6390. Le nouveau relais a un déplacement de 6.

| Groupe | Octets | Marge sur 65534 |
|---|---:|---:|
| 145 · CORE | 65366 | 168 |
| 202 · Sprite | 34588 | 30946 |
| 259 · RGB24 | 1304 | 64230 |

Le budget historique de coexistence RGB4 ne couvre pas cette extension RGB24. [Protocole WinUAE](../../current/README.md). La [campagne alpha.22](../../../.github/workflows/m19-g6-alpha21-integrated.yml) reste disponible manuellement. La [campagne alpha.23](../../../.github/workflows/m19-g6-alpha23-integrated.yml) reprend les régressions et reconstruit les deux versions à chaque changement ciblé.

### Contrat testé

- Après Clear et WAIT, la fonction expérimentale `Aga Copper RGB(index,$RRGGBB)` renvoie 1 si elle ajoute le groupe, 0 sur refus. Un succès à ce stade ne garantit pas la fusion. Les versions antérieures ne contiennent pas cette fonction.
- [Ajout](append.s) sur une liste en construction. Contrôle des extrémités des plages par TypeOfMem, sans garantie de continuité interne. La pile réserve 60 octets pour le noyau isolé, avec Count fixé à 2. Il ne peut atteindre que les 58 premiers octets. L’adaptateur transmet les cinq MOVE à graphics.library et rétablit CEND. Les services OS sont simulés.
- [Préfixe](prefix.s) progressif avec WAIT initial $2201FFFE, DIWSTRT, BPLCON4 $0011 et BPLCON3 initial BANK 0, LOCT 0. Une transition par WAIT, H=0, lignes croissantes dans la hauteur du ViewPort, Y + origine ≤ 511 avec un seul franchissement. Cette limite d’encodage ne qualifie aucune hauteur vidéo supplémentaire. Les index 17–19, 21–23, 25–27 et 29–31 restent réservés aux Sprites simples. Le mélange RGB4/RGB24 est hors contrat.
- [On](on.s) contrôle le miroir et [vérifie la fusion](verify.s) après RethinkDisplay avant de publier le témoin de coexistence. Un écart déclenche Off. Le contrôle Sprite relit la liste et invalide le témoin en cas de dérive. Cette vérification a posteriori ne protège pas contre un premier passage DMA avant le retrait.
- [Banc intégré](test_alpha23.py) sur 320×256 avec deux placements et deux origines. Pour chaque placement, quatre transitions aux lignes 20, 80, 140 et 200 sur les index 0, 0, 32 et 255. Le banc compare les deux moitiés de couleur et la restauration de BPLCON3 avant et après Swap avec Sprite 17. Il injecte une insertion, une mauvaise restauration, deux changements de contexte, un échec d’allocation et une dérive. Il contrôle aussi les refus sans mutation, dont une liste RGB4 de même longueur, et la libération des ressources.
- Bilan ciblé de 14 scénarios RGB24, 2 refus de mélange, 16 régressions RGB4 et 43 contrôles de rejeu sur la trace alpha.21. Les deux placements testent les appels machine. AmigaOS, le Compiler AMOS, la fusion réelle et le DMA restent à qualifier sous WinUAE.

### Franchissement vertical en mode progressif

Le banc ajoute 36 scénarios aux 32 précédents. Il ouvre 320×256 et 352×288 à 256 couleurs pour chacun des deux placements. Les origines 44 et 38 des listes simulées placent la frontière physique entre les lignes locales 211 et 212 ou 217 et 218. Le test 352×288 couvre aussi les lignes locales 255 et 256.

Le [vérificateur](verify.s) conserve la ligne physique entière pour contrôler l’ordre. Il compare les huit bits faibles avec le WAIT matériel. Avant la première ligne physique supérieure à 255, même en début de liste, il exige exactement un WAIT de fin de ligne $FFDFFFFE. Le descripteur doit laisser la place à cette instruction en plus du suffixe complet avec CEND. Le code ne l’insère jamais dans la liste DMA. Seul le simulateur de fusion en produit une.

Pour chaque combinaison, deux fusions valides, six rejets au moment de On (WAIT absent, doublé, prématuré, masque altéré, mauvaise ligne ou longueur insuffisante) et une révocation au prochain appel Sprite après modification du WAIT. Le cas nominal passe par Sprite 17, Swap, nouvelle vérification et retrait.

Le format accepté est volontairement strict. Une autre séquence issue de graphics.library peut être refusée. Capturer la LOF réelle sur les deux géométries et contrôler le rendu en cycle exact autour de 255/256 avant de conclure sur la compatibilité AmigaOS.

## Prototype natif privé MC68020

[Émetteur](rgb24_emit.py) et [banc CPU](test_native.py) sur la base `97dd8f32`. L’encodeur du projet `tools/m68k_emit.py` produit 386 octets en RAM, SHA256 `e622fd320228608ba073a916d84fe39f003b40e2c8e6b3670ac85b90b5e3017b`. Aucun fichier machine à installer.

Le banc sélectionne explicitement MC68020 dans Unicorn et décode la routine avec Capstone en mode 020. L’appelant garantit le CPU, une allocation privée et stable de 6160 octets, un préfixe déjà validé, les registres de contexte connus et des Sprites simples. La routine ne prend jamais un pointeur AmigaOS en entrée.

| Entrée | Valeur |
|---|---|
| D0.L, D1.L | Index 0 à 255 et couleur $RRGGBB |
| A0 | Base du tampon privé, adresse paire |
| +0, +2 | Count incluant CEND et MaxCount de 1024, deux WORD |
| +4 | Curseur LONG sur CEND ou juste après |
| +8, +10 | Hauteur positive signée et état privé ouvert avec contexte valide, WORD 1 obligatoire pour l’état |
| +12, +14 | BPLCON3 et BPLCON4, deux WORD |
| +16 | 1024 entrées de 6 octets, toutes en big-endian |

D0.L renvoie 1 ou 0. D1–D7, A0–A6 et la pile sont préservés au retour, hors dépilement du PC. Sur refus, aucune écriture dans le tampon. Sur succès, la routine recopie CEND 30 octets plus loin, écrit cinq MOVE, avance le curseur de 30 octets dans la même convention puis ajoute 5 à Count. Ces écritures successives exigent un accès exclusif.

Le test local donne 3577 succès et 1247 refus attendus à chacune des deux adresses de chargement. Comparaison octet par octet, contrôle des écritures et des registres, 256 index, 256 combinaisons de banques Sprite, 256 valeurs par composante, deux conventions de curseur, limites de capacité et 170 transitions en série. Les WAIT de cette série sont fournis par le banc. Les quatre champs historiques reçoivent uniquement des suffixes synthétiques pour la comparaison.

## Reproduire depuis la racine

```sh
PYTHONPATH=tools python -B tests/proto/g6_rgb24/test_rgb24.py
# Dépendances du banc natif en CI : unicorn==2.1.4 et capstone==5.0.9
PYTHONPATH=tools python -B tests/proto/g6_rgb24/test_native.py
```

Le test relit les quatre champs du [fichier P9D](../../../docs/evidence/M19_S3A3_P9D_COPPER.BIN) avec contrôle SHA256. Leur dernier état connu avant CEND vaut BPLCON3 = $0C40 et BPLCON4 = $0011. Ce sont des valeurs observées. Les transitions ajoutées à chaque champ sont synthétiques. Ces données historiques ne prouvent aucun rendu RGB24 utilisateur.

## Changer une couleur

Le modèle accepte séparément un index 0 à 255 et une couleur $RRGGBB. Par exemple pour l’index 32 et un BPLCON3 initial de $0C40, après le WAIT demandé, le groupe attendu est le suivant.

| Registre | $123456 | $1F3E5D | Effet |
|---|---|---|---|
| BPLCON3 | $2C40 | $2C40 | Banque 1, LOCT 0 |
| COLOR00 | $135 | $135 | Quartets hauts |
| BPLCON3 | $2E40 | $2E40 | Banque 1, LOCT 1 |
| COLOR00 | $246 | $FED | Quartets bas |
| BPLCON3 | $0C40 | $0C40 | Restauration du mot intégral |

La couleur reste modifiée. Revenir à la valeur de palette initiale nécessite une nouvelle transition. Avec 1022 entrées utiles, on dispose au maximum de 170 changements isolés de six entrées chacun, hors contraintes de temps et de fusion. Le modèle refuse tout ajout incomplet et conserve CEND. Il suppose un préfixe déjà validé et une liste privée avant publication. Le curseur et la propriété OS restent à contrôler séparément.

Les huit canaux Sprite simples sont réservés par prudence, pointeur inclus. Avec BPLCON4 = $0011, les index 17–19, 21–23, 25–27 et 29–31 sont exclus. Un autre BPLCON4 peut déplacer ces exclusions. Les Sprites attachés sortent du périmètre.

## Vérifier une capture future

Pour chaque champ actif, extraire les LONG big-endian depuis le début de la liste fusionnée, sans en-tête, jusqu’au premier CEND matériel inclus. Comparer à un contexte connu indépendamment avant reconstruction. Exemple hypothétique avec un WAIT à l’indice 558 en partant de zéro.

```sh
PYTHONPATH=tools python -B tests/proto/g6_rgb24/rgb24.py champ.bin 558 0x4001fffe 0x0c40 0x0011 32 0x123456
```

Les paramètres suivent l’ordre fichier, indice du WAIT, mot LONG du WAIT, BPLCON3 attendu, BPLCON4 attendu, index de palette et RGB24. Relever les valeurs pour chaque configuration. Le contrôle vérifie la position et les cinq MOVE contigus. Il rejette les sauts Copper, SKIP, masques de WAIT non pris en charge, contexte inconnu ou modifié et séquence altérée. Il ne prouve ni l’instant du DMA ni la stabilité entre deux lectures.

## Avant qualification

- Surveiller les 168 octets restants du CORE. Étendre les contrôles à plusieurs géométries, profondeurs, strides et modes vidéo. Vérifier la détection des mélanges dans les deux sens avant toute ouverture de l’API.
- Établir le contexte effectif avant chaque groupe et après chaque reconstruction. Vérifier les listes réelles après On et Swap, puis le détachement Off/Close. Ne jamais corriger une liste DMA active en place.
- Vérifier les lignes 255/256 et la fin d’écran en cycle exact, les deux champs si entrelacé, le retour RGB4 et les couleurs Sprite. Les contrôles de hauteur du modèle concernent seulement les WAIT intermédiaires.
- Conserver les protections de l’alpha.22. Un MOVE BPLCON3 est actuellement refusé par la garde RGB4. La bascule de test ne constitue pas une promotion LAST_GOOD.
