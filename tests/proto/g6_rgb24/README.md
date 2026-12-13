# Copper RGB24 · G6 · 13 décembre 2026

Ce modèle Python prépare un changement de palette par position raster dans un tampon privé. Il permet aussi de vérifier un groupe dans une capture matérielle binaire. L’alpha.22 conserve exclusivement son API Copper RGB4. Aucun accès aux registres ni écriture dans une liste AmigaOS.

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

## Avant toute activation

- Mesurer la taille après liaison AP20 et contrôler les relais PC16. Le groupe CORE 145 de l’alpha.22 occupe 64738 octets sur 65534. Les 796 octets disponibles dans ce groupe ne préjugent pas des portées de branchement ni du budget du nouveau chantier.
- Établir le contexte effectif avant chaque groupe et après chaque reconstruction. Vérifier les listes réelles après On et Swap, puis le détachement Off/Close. Ne jamais corriger une liste DMA active en place.
- Vérifier les lignes 255/256 et la fin d’écran en cycle exact, les deux champs si entrelacé, le retour RGB4 et les couleurs Sprite. Les contrôles de hauteur du modèle concernent seulement les WAIT intermédiaires.
- Conserver les protections de l’alpha.22. Un MOVE BPLCON3 est actuellement refusé par la garde RGB4. Aucune bascule de Lib, promotion ou qualification WinUAE RGB24 dans ce lot.
