# G5-ABA P2a — callback AMOS d'époque, prototype privé MC68020

**13 décembre 2026 — PROTOTYPE SOURCE ONLY. PAS DE CORRECTIF PUBLIC, PAS DE NOUVELLE LIB.**

## Objectif et provenance

Suite de l'[audit de notifications P1](G5_AGBO_ABA_AMOS_NOTIFICATION_AUDIT_2026-12-13.md) et du [défaut ABA reproductible](G5_AGBO_ABA_CHIP_LIFECYCLE_2026-12-13.md).
L'autorisation utilisateur « ok » lance **P2a privé** : établir la mécanique native et les oracles, **sans basculer** `dist/AMOSPro_AGA.Lib`.

Base active : **0.15.0-alpha.25** de 199216 octets, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`.
Cible **MC68020 / 68EC020 minimum**. Contrats AMOS Professional 365 : [`+Equ.s` ExtAdr](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BEqu.s#L1153-L1159), [`+B.s` Bnk.Change](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BB.s#L1311-L1337), [exemple `+Music.s`](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BMusic.s#L795-L815). Source d'initialisation AGA vérifiée : [`UNIT142_INIT_ENTRY`](../src/native/m19_p2d/M19_UNIT142_INIT_ENTRY_MC68020.s) ; le quatrième callback `A5+468` est libre de tout enregistrement dans cette source, **sa valeur Runtime reste à observer**.

## Sources livrées sur `main`

- [Émetteur `m19_g5_aba_epoch_emit.py`](../tools/m19_g5_aba_epoch_emit.py) : **444 octets** de code et données dans une unité hypothétique BOBS, dont **12 octets statiques** (`owner`, `epoch`, `poison`). Les quatre entrées privées sont `arm`, `notify`, `read` et `disarm` ; aucune modification d'un ancien émetteur.
- [Banc `test_m19_g5_aba_epoch_native.py`](../tools/test_m19_g5_aba_epoch_native.py) : source compilée par l'émetteur et exécutée sous **Unicorn MC68020**, deux adresses de liaison. Vérifie la pile, tous les registres du callback, D3/D2 pour les commandes privées, propriétaire A5, refus du callback étranger, refus du CPU inférieur selon `AFF_68020`, double armement, lecture transactionnelle et débordement.
- [Modèle `test_m19_g5_aba_epoch_policy.py`](../tools/test_m19_g5_aba_epoch_policy.py) : **5 scénarios HOST**. La politique prudente choisie pour l'étape suivante est la *reconstruction différée du cache de la banque réellement utilisée après tout événement*, sans désactiver son Bob : l'ancien Chip reste non publiable tant que la reconstruction n'a pas réussi.

**Important :** le modèle prend des sources AGBO **déjà vérifiées**, il ne remplace ni `parse_payload` ni la validation native du répertoire, des tailles, masques et pixels. Il démontre la logique d'invalidation, pas le raccordement des 64 Bobs.

## Invariants et limites

1. **Avant installation :** l'entrée `arm` n'accepte qu'un slot `A5+468` nul, ou son propre callback déjà armé pour le même propriétaire. CPU020 contrôlé avant activation ; publication du pointeur **en dernier**.
2. **Pendant `Bnk.Change` :** `notify` sauvegarde/restitue les 15 registres D0–D7/A0–A6, incrémente un compteur global et n'effectue **aucune** allocation, libération, revalidation AGBO ou synchronisation Blitter. L'événement n'indique pas la banque modifiée. À l'enroulement 32 bits, `poison` devient collant ; les futurs accès doivent refuser le cache.
3. **Lecture :** `read` n'écrit les huit octets de résultat qu'après validation du propriétaire et du callback actif. Le pointeur de sortie est explicitement **privé, aligné et déjà valide** ; l'appel public ne doit pas transmettre un pointeur arbitraire.
4. **Désarmement :** `disarm` ne remet le slot à zéro que s'il contient encore **son** callback. Toute collision étrangère est refusée sans mutation. L'intégration future doit désarmer dans **tous** les chemins Close/End avant retrait des unités natives.
5. **ABA exact :** un pointeur, une génération, une tête et une longueur identiques ne valent plus identité après notification. Une comparaison rapide du cachet historique reste insuffisante ; chaque cache concerné doit être reconstruisible transactionnellement ou refuser tout rendu. Avec un événement global, **les banques non modifiées peuvent aussi devoir être recopiées une fois**, puis le dessin normal revient au contrôle O(1). Coût de copie exact non mesuré.
6. **Limites du contrat :** l'extension officielle Compact peut appeler `Bnk.Reserve` sans `Bnk.Change` ; `BANK SHRINK` n'émet pas de notification mais modifie la taille contrôlée par le cachet. Une écriture `Poke` non contractualisée ne sera pas détectée. Aucune garantie universelle de détection des extensions tierces n'est acquise.
7. **`PLOAD` :** notification **avant** le transfert ; la reconstruction est autorisée seulement après retour au programme, pas dans le callback.

## Budget et validation

- Sur la base source-auditée P0c, le groupe BOBS fait **63342 octets**, limite AP20 de **65534** : marge théorique **2192 octets** avant ce prototype et **1748 octets** après insertion de ses 444 octets. **Ce n'est pas un budget d'intégration validé** (liaisons, modifications d'appel, déplacements PC16, secteur réel alpha.25 à recalculer).
- L'UNIT142/CORE alpha.25 garde sa marge documentée **158 octets** ; le prototype ne l'emploie pas.
- **5/5 scénarios HOST PASS** et **banc natif MC68020 en deux placements PASS** pour le composant privé : [workflow G5 P2a](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49144179052), étape `Probe P2a notification epoch and conservative lazy-restage policy`. L'émetteur produit **444 octets**, SHA256 `769803f4a9407f02960fe43dbf49e2760cbfaa75230f9225bc0d9e39bd58b494`. La CI globale comprend aussi les anciens bancs P0f/P0c/P0j ; son résultat complet doit être lu séparément. Aucun test WinUAE, véritable AMOS Compiler, vrai Amiga ou benchmark CPU en cycles n'est revendiqué.
- `LAST_GOOD`, `dist/`, `tests/current/`, `tests/passed/`, ASC/ABK et routines historiques source-pinnées doivent rester bit-identiques. Aucun remplacement de la Lib active autorisé par P2a.

## Étape suivante — P2b, non intégrée

Le connecteur `read` doit être raccordé **avant toute consommation des pointeurs Chip** dans P0c/P0j et dans le chemin de vérification des Bobs P0f. Sur écart d'époque, reconstruire uniquement les banques rencontrées et préserver les objets/buffers précédents tant que l'allocation est en échec ; aucun ancien pixel ne doit être publié. Les opérations Free, Close, End, double-buffer, Blitter, G6 Copper/Sprite et les 256 banques doivent être revérifiées sur les vrais octets de la candidate.

Avant bascule future : Gate A intégrale **sur la candidate exacte**, puis Gates B Runtime et C Compiler réelles, D séparée. **P2a ne corrige pas encore le fail-open ABA de l'alpha.25.**
