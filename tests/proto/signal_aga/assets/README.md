# Visuels Signal AGA

Visuels fournis par HWARF et adaptés à partir des images générées pour la démo. Les masters PNG d'origine sont conservés dans l'archive fournie.

| Fichier | Utilisation |
| --- | --- |
| [SIGNAL_LOGO.IFF](SIGNAL_LOGO.IFF) | Actif V0.1. Les cinq lettres sont isolées, alignées et capturées en Bobs par le programme. |
| [SIGNAL_END.IFF](SIGNAL_END.IFF) | Actif V0.1. Carton chargé avant la musique, mémorisé en AGAPIC puis affiché avec le lien GitHub et les crédits. |
| [SIGNAL_RASTER.IFF](SIGNAL_RASTER.IFF) | Actif V0.3. Deux nuanciers de 128 pens, chargés avant la musique. |
| [raster.png](raster.png) | Référence visuelle pour l'intro reproduite avec le Copper. |
| [SIGNAL_CANAL.IFF](SIGNAL_CANAL.IFF) | Actif V0.11. Canal PAL LowRes 320 × 256, 8 plans. Seuls les reflets situés dans le masque du lit du canal utilisent les pens 128–143, le reste du décor utilise les pens 144–255. |
| [SIGNAL_SHIP.ABK](SIGNAL_SHIP.ABK) | Vaisseau AGSP en banque 34, 16 × 12, 3 couleurs appariées aux pens 21–23 du canal. |
| [canal.png](canal.png) | Source graphique du canal. |
| [SIGNAL_PORTAL.IFF](SIGNAL_PORTAL.IFF) | Actif V0.6. Motif PAL 320 × 256 à 8 plans dans les pens partagés sous 128, converti en chunky avant le MOD. |
| [portal.png](portal.png) | Source graphique du portail. |
| [SIGNAL_SCROLL.IFF](SIGNAL_SCROLL.IFF) | Actif V0.7. Bande de 320 × 16 intégrée à un ILBM PAL 320 × 256, composée à partir de l’atlas. |
| [scroller.png](scroller.png) | Atlas source indexé de 40 glyphes en grille 8 × 5, cellules 16 × 16. |
| [AGA_DEMO_320x256_256c.iff](AGA_DEMO_320x256_256c.iff) | Actif V0.9. Illustration aux deux personnages. Copie byte pour byte du [fichier de référence](../../../../iff-TEST/AGA_DEMO_320x256_256c.iff), chargée après les crédits. |

Le logo et le carton utilisent 8 plans, le mode PAL LowRes `$00021000` et une palette RGB24 commune de 256 entrées. Le pen 0 sert de masque au logo. Les plages 8–63 et 64–127 sont réservées au logo et au carton respectivement. Le raster prolonge cette palette à 256 couleurs distinctes, en préservant les teintes du logo et du carton à deux niveaux maximum sur les doublons. Les légendes et l'adresse sont dessinées par le programme.

[Conditions relatives aux visuels du dépôt](../../../../ASSETS_LICENSE.md)

## Banques préparées pour le démarrage V0.8

Les fichiers `SIGNAL_END.ABK` (27), `SIGNAL_RASTER.ABK` (28), `SIGNAL_CANAL.ABK` (29), `SIGNAL_PORTAL.ABK` (30) et `SIGNAL_SCROLL.ABK` (33) reproduisent pixel pour pixel les ILBM correspondants. Les banques raster et canal incluent la palette RGB24 et le mode PAL en AGAPIC v2. La banque scroller ne contient que les 16 lignes utiles.
