# G6 — Snapshot exact UCopIns, module MC68020 privé

**13 décembre 2026 | main | Étude dans la continuité du prototype privé G6 | Pas de Lib installable.**

## Objectif et source de référence

Le [prototype G6 précédent](M19_G6_UCOPINS_NATIVE_PRIVATE_2026-12-13.md) accepte en profil palette simulé une modification RGB4 valide **$F00 → $F01** après Copper On : c'est un défaut bloquant. La Lib alpha.20 installée est inchangée (**194888 octets, SHA256 24905aa5b62a9468d91ec6f46a674c3b11b8253f820599361595ceaadc68a33d**).

Le présent lot isole une solution de comparaison **octet pour octet**, sans checksum ni hypothèse de préfixe LOF fixe. Il reste autonome, non lié au builder G6 ou aux stubs AP20.

- [Source VASM MC68020](../tools/m19_g6_ucopins_exact_snapshot_mc68020.s)
- [Banc de tests CPU Unicorn](../tools/test_m19_g6_ucopins_exact_snapshot_cpu.py)
- [Workflow CI autonome](../.github/workflows/m19-g6-ucopins-exact-snapshot.yml)

Les trois entrées capturent une copie exacte, comparent deux fois tous les mots et invalident définitivement le reçu à la première différence, puis libèrent **logiquement** le reçu à Off/Close (sans FreeMem). La publication de la métadonnée live intervient **en dernier** après recopie et relecture.

**Contrat local, pas OS :** A0 = source CopIns, A1 = tampon de copie propre, A2 = métadonnées propres de 12 octets, D0 = Count y compris CEND ; retour D0 = 1 succès ou 0 refus. Tous les autres registres D/A sont préservés. Le propriétaire doit garantir des allocations indépendantes, alignées, vivantes et non modifiables pendant capture et vérification. La routine ne fournit pas cette garantie.

## Mesures et qualification

| Indicateur | Valeur |
| --- | ---: |
| Binaire VASM autonome | **326 octets** |
| SHA256 binaire | ebe0b7e5dad150b99ba46465b33a6a3e072df1001a3399bec934c1ea13cb045c |
| Count supporté | **2 à 1023**, CEND inclus |
| Tampon source dupliqué, maximum | **6138 octets** |
| Métadonnées propres | **12 octets** |
| Coût RAM par liste active hors allocateur, maximum | **6150 octets** |

**[CI 49082906450 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49082906450)**, job **150981734196**, source testé au commit **6e960ba79bab4f5b6cc2b3192c3aaebb716f117a**. VASM épinglé **8b85ef6eb7d257bf29a56ddc63cf2be20a317256** ; machine Unicorn modèle **MC68020** ; test CPU et protection des fichiers PASS. La première CI 49082865485 avait échoué à cause d'une assertion du banc comparant A7 à sa valeur avant RTS, et d'un checkout Git insuffisant pour HEAD^. Ces deux points sont corrigés ; **le source VASM lui-même n'a pas changé**.

**14 scénarios CPU PASS** : 2/9/1023 instructions, 0/1/1024/65536 refusés, snapshot exact, nombre/pointeurs erronés refusés, restauration sans réarmement, recopie et fermeture idempotente, chevauchement source/copie refusé. Deux variations s'annulant dans une somme additive sont néanmoins détectées. **La modification exacte $F00→$F01 après capture est refusée**, contrairement au prototype de contrôle de format précédent. Les sentinelles mémoire et registres sont conservées.

**Limite essentielle confirmée par un témoin NEGATIF :** une mutation juste **après** le retour de la comparaison est possible : le reçu reste vivant jusqu'au prochain contrôle. Le banc consigne G6_EXACT_SNAPSHOT_AFTER_VERIFY_RACE_UNSAFE_WITNESS. Un test marqué SUCCESS ne transforme pas cette observation en preuve de sécurité OS/DMA.

Le module de 326 octets **n'est pas un delta mesuré de la Lib** : les allocations réelles, appels OS, glue AP20, rollback, protection des pointeurs et coût par Sprite s'ajoutent. Les 6150 octets sont une estimation déterministe de stockage brut pour Count=1023, hors frais et fragmentation de l'allocateur. La profondeur, la résolution et les canaux Sprite ne sont pas bornés artificiellement par cette sonde.

## Contrats AmigaOS et verrou restant

- [Classic Graphics Primitives / User Copper Lists](https://wiki.amigaos.net/wiki/Classic_Graphics_Primitives#User_Copper_Lists) : UCopIns et les listes intermédiaires sont gérés selon le propriétaire, puis fusionnés par graphics.library. Le programme doit rendre ses allocations ; FreeVPortCopLists n'est pas un verrou de lecture.
- [UserCopperExample.c](https://amigadev.elowar.com/read/ADCD_2.1/Libraries_Manual_guide/node059E.html) : Forbid/Permit entoure une **affectation** de ViewPort.UCopIns. Cet exemple ne démontre pas qu'on puisse retenir une liste OS pendant un traitement Sprite ou une transaction DMA.
- [Classic Intuition Screens](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens) : RethinkDisplay/RemakeDisplay peuvent reconstruire les ViewPorts et les listes fusionnées.

**Décision : composant de comparaison démontré en CPU, mais intégration G6 toujours BLOQUÉE.** Ni la stabilité des allocations OS, ni la synchronisation entre comparaison et mouvement Sprite, ni le profil BPLCON3/BPLCON4, ni l'ownership DMA n'ont été établis. La Lib alpha.20, LAST_GOOD, l'ASC/ABK actifs, les sources natives de production et les tests passés sont protégés. Gates B/C/D de la coexistence non exécutées.

**Prochaine vérification :** contrat public d'acquisition et de restitution des structures ViewPort/UCopList et des canaux Sprite **pendant toute la transaction**, sans verrouillage global arbitraire. Ne pas proposer une nouvelle Lib tant que cela n'est pas démontré.
