# Alpha.35 — correction de l'AP20 sans messages d'erreur

Statut : candidate TEST active sur main, correctif Guru confirmé par l’auteur le 22/12/2026. Base alpha.34 B/C Mixed Depth
(e5c1b837), LAST_GOOD alpha.28 et M21 suspendu conservés. Branche main uniquement.

## Cause et preuve

Le test auteur Test.Asc ouvre un écran 320x256x16 couleurs, active le double
buffer, dessine un Quad (100,100)-(120,120), pen 9, puis Swap.
A (Include Error Messages = Yes) fonctionne ; B (No) donne Guru 80000003.
Les deux HUNK contiennent le même JSR à l'offset fichier 0xbb8 :
`4eb980021582`, référence AMOS relative à la bibliothèque compilée.
Le HUNK de bibliothèque débute à 0xcc4 dans les deux fichiers. Ainsi la
destination relative 0x21582 correspond à 0x22246.

| Fichier auteur | Taille | SHA256 |
| --- | ---: | --- |
| A | 194588 | 241f9e8a71b2eb2f6baa83d3e742b51f3d586a93f6d88d5ad77eb0c5478d2ba4 |
| B | 190396 | bd4e013e3f164eeb0c3d4cb10776b97088f89b9e96f3def4500c0f2f99f2c8d8 |
| Test.Asc | 342 | 9976cee4a30d71571af97f02ab17903c237f2549d4d745bf2f802338ab953235 |

A : à 0x22246, les 8 octets `6100000600044e75` appellent le dispatcher
à 0x2224e, avec sélecteur 4 puis RTS. B : à 0x22246, le dispatcher commence
directement par `598f48e78080206f`. Les 1934 octets du dispatcher et du
noyau sont identiques dans A, B et alpha.34. L'appel B ne fournit pas le
sélecteur attendu, le dispatcher lit alors le code du caller comme sélecteur.

Explication indépendante : le source
[+APComp.s, Lib_Extension](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BAPComp.s#L1893-L1905)
sélectionne l'ultime routine à la place de l'avant-dernière lorsque
Flag_Errors est nul. Le manuel embarqué dans
[+Music.s](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BMusic.s#L4784-L4797)
exige deux entrées vides même sans erreurs spécifiques ;
[Lib_Empty](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BEqu.s#L2201-L2204)
n'émet aucun octet de code. Cette règle concorde exactement avec A/B.
PC du Guru non capturé, pas de prétention à une trace réelle du crash.

## Correctif et qualification

Alpha.34 possède 270 unités : Quad = 268, dispatcher = 269.
Alpha.35 ajoute deux unités vides 270/271, réservées au compilateur. Les
270 anciennes unités, tokens, signatures, GetP, liens Rbsr et tous les
octets de code restent identiques. Aucun changement de noyau ni coût
d'exécution supplémentaire. Le titre passe de alpha.34 à alpha.35.
La taille augmente uniquement de 4 octets (table des tailles).

- Alpha.35 : 216308 octets, SHA256
  `b509a8e53f55f59dd9b7260f961d7efc4fc4faeecf36f80fcf9f07925b1f0208`.
- Reconstruction exacte alpha.34 via toolchain existante, double
  reconstruction alpha.35 identique, audits AP20 et sélection simulée
  des 270 unités dans les deux modes : PASS local.
- Gate A ciblée : 218 appels MC68020, profondeurs 1 à 8, deux layouts
  runtime/direct simulés, ABI, pixels, Safe fence et refus : PASS local.
- B/C transversales non établies pour alpha.35 ; matériel et DMA cycle-exact non
  testés. Banc Mixed Depth et LAST_GOOD inchangés. A/B/Test.Asc restent des fichiers auteur privés.

Autorisation auteur reçue. Installer
alpha.35 et relancer **le même Test.Asc**, avec Create Default Screen = No
et Include Error Messages = No ; vérifier dessin, Swap et sortie normale.
Puis recompiler avec messages = Yes et relancer Mixed Depth et HWARF
V8 en profil 68020 cycle-exact noJIT. Pas de nouvelle source AMOS nécessaire.

Pour les futurs builders AP20, préserver systématiquement les deux
dernières entrées réservées (ne pas les réutiliser pour un token ou helper).
Les anciennes alpha restent immuables.

CI préalable exacte (9b620e47) : [Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51160967790), [politique native/livraison PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51160967911). Blob actif alpha.35 : `b95c90a26d40a543c057ec0909aea292bb73b3a3`. B/C transversales et D alpha.35 en attente.

## Validation auteur — 22/12/2026

Après installation et invitation à relancer Test.Asc en compilation sans messages d’erreur, l’auteur confirme : « ca a bien reglé le probleme ! ». Correctif Guru 80000003 : C ciblée PASS sur déclaration auteur. Aucun journal, réglage exact, mesure de performance ni nouvelle qualification transversale fournis ; aucune généralisation à toutes les commandes. LAST_GOOD alpha.28 et ASC inchangés ; M21 suspendu.

CI de la bascule 8ba1fdd6 : [primitives PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51162848455), [Lib/LAST_GOOD PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51162848380), [native PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51162848258), [préflight PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51162848230). [Documentation FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/51162850009) uniquement sur SHA actif obsolète dans ROADMAP.md, synchronisé dans cette clôture ; garde inchangée.
