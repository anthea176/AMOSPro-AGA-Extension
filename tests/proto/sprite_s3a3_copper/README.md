# S3a.3 P1 — prototype autonome Copper, 16 px

**Source expérimentale uniquement, non livrée en exécutable tant que la CI ciblée n'a pas passé.** Aucune nouvelle bibliothèque. Ni l'ASC actif ni l'ABK ne changent.

Le probe AmigaDOS possède un écran PAL 320x256x256, non draggable et exclusif via Intuition, une fenêtre privée au pointeur transparent, sept ExtSprites de 16 pixels (GetExtSpriteA 1..7), une huitième image et une UCopList propre à cet écran. Copie uniquement POS/CTL calculés par MoveSprite sur son propre canal1, puis CMOVE SPR0POS/CTL et SPR0PTH/PTL à la ligne relative 32, pointant vers les pixels de l'image privée (après les contrôles). Sprite situé à y=96, tous les huit sur la même rangée. Aucun FreeSprite(0), écriture GfxBase/IntuitionBase, CPU poke de registre custom, patch de liste vivante ou arrêt multitâche permanent. USERCLIP et écran exclusif, pal 16px seulement pour ce premier essai. Les 4 instructions attendues dans la LOF réellement sélectionnée sont contrôlées après activation. Détachement, reconstruction, deux TOF avant libération, retour du pointeur, puis fermeture. Si contexte de vue perdu : arrêt du test et cleanup. Si erreur de cleanup incertaine : garder les données susceptibles d'être référencées. Le modèle CPU ne prouve pas l'affichage.

Protocole prévu : 75 trames à sept sprites, 250 trames à huit, 100 trames à sept avec pointeur visible ; retour Shell/Workbench. Aucune banque ABK, aucun AMOS, aucun fichier à copier manuellement hors synchronisation du dépôt. Le code de retour DOS 0 demande encore confirmation visuelle ; 10 à 21 indique l'étape, 90 à 92 nettoyage incertain. Le programme n'est pas encore qualifié pour la ROM réelle. Ne pas l'utiliser comme API AGA.

Gate ciblée : double assemblage VASM MC68020 du flux plat et de l'exécutable HUNK ; exécution du flux CPU avec appels OS modélisés, deux implantations, modèles V39/40/47, échecs injectés sur allocations, acquisition, construction, focus et fermeture. Aucun transfert des Gates A/B/C de l'alpha.14. Aucun PASS annoncé avant résultat CI.

[Audit et contrat](../../../docs/M19_S3A3_EXCLUSIVE_FEASIBILITY_2026-12-02.md).
