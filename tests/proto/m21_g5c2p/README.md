# G5C2p — projet de qualification OS de la base impaire

**Banc expérimental, non actif, à exécuter uniquement après accord sur
cet essai.** Lib inchangée alpha.62G5C1B. WinUAE AGA 68020+, Gfx V39+ ;
sous session fraîche et hors programme de production, banque 27 libre,
aucun sprite de l'extension et aucune activité graphique concurrente.
Le test ouvre et ferme quatre écrans DPF temporaires sans DB. Il ne
modifie pas le binaire, aucun RGB, aucune adresse custom, aucun DMA sprite.
Il essaie toutefois un VideoControl SET de la base **impaire uniquement**,
avec reconstruction OS, puis restaure 16 et reconstruit avant fermeture.
Ne pas interrompre le test entre changement et restauration.

Faire Runtime 1 puis véritable Compiler -1 sans Include Error Messages.
Bouger la souris et signaler toute corruption ou changement du pointeur.
Résultat attendu : RESULT 1, CASES/CLOSED/RESTORED 4, SAMPLES 24,
CHANGED/LISTBAD/UNSTABLE 0, CANDIDATE 18 ou 33 (à établir),
VERDICT ODD_BASE_OBSERVED_RESTORED. Récupérer les deux logs RAM:
M21_G5C2P_OS_RUNTIME.TXT et M21_G5C2P_OS_COMPILED.TXT.
En cas de RESTORE_NOT_PROVED, ne pas qualifier le banc, relancer une
session propre avant tout autre essai. La fermeture ne vaut pas preuve
de restauration. Vérifier également l'absence de changement visible
du pointeur. Le résultat ne couvre ni Swap ni DMA sprite réel.
