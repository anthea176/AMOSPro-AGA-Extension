# G5-ABA P1 — notifications AMOS et stratégie d'identité des caches Chip

**13 décembre 2026 — AUDIT SOURCE TERMINÉ, CORRECTION NON AUTORISÉE.**
Relecture des sources AMOS Professional 365 et de l'initialiseur de l'extension AGA active sur `main`.
Ce document **n'est ni un patch ni une Gate A/B/C/D**. Aucun nouveau test WinUAE, binaire ou changement de comportement n'est revendiqué.

## 1. Provenance et périmètre

- Projet : [`anthea176/AMOSPro-AGA-Extension`](https://github.com/anthea176/AMOSPro-AGA-Extension), `main` au HEAD [`5a69ca7`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/5a69ca7a2b9ac05150592815c610403400e91ef4), avant cet audit documentaire.
- Bibliothèque active inchangée : `dist/AMOSPro_AGA.Lib`, **0.15.0-alpha.25**, **199216 octets**, SHA256 `20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12`. `LAST_GOOD`, ASC et ABK inchangés.
- Amorce existante : [audit ABA et Free/Close/End](G5_AGBO_ABA_CHIP_LIFECYCLE_2026-12-13.md). Son [banc CPU](../tools/test_m19_g5_agbo_aba_lifecycle_cpu.py) a reproduit la réutilisation exacte d'adresse, génération, tête et taille, avec contenu différent. **Ce n'est pas une reproduction WinUAE.**
- Sources AMOS de référence en lecture seule : [`marc365/AMOS-Professional-365`](https://github.com/marc365/AMOS-Professional-365/tree/3e8f53196b80cbb2e01342a89a3545d080bf0de4), `+B.s` blob `ab9a438c0a88ea485cfbfe51f2ecea1098f902ad`, `+Lib.s` blob `c37fde6517ce00701779e044308d7ae803015412`, `+Equ.s` blob `c5ac16e3c9cc68d7c6e84c98afb187130fc8242e`. Contrat recoupé avec [`+Music.s`](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BMusic.s) et [`+Compact.s`](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BCompact.s). Ces sources historiques ne constituent pas une preuve d'exécution de notre alpha.25 sur toutes les installations.

## 2. Contrats prouvés par le code AMOS

1. **Existence du callback de banque** : [`+Equ.s` L1153-L1159](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BEqu.s#L1153-L1159) définit `ExtAdr` pour 26 extensions, quatre LONGs par extension. L'[exemple officiel Music](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BMusic.s#L795-L815) installe sa routine `BkCheck` à `ExtAdr+ExtNb*16+12`, quatrième emplacement facultatif.
2. **Dispatcher AMOS** : [`+B.s` L1311-L1337](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BB.s#L1311-L1337) et [`+Lib.s` L8551-L8578](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L8551-L8578) parcourent les 26 slots ; pour chaque pointeur `+12` non nul, ils appellent la routine en passant **A0 = contenu actuel de la tête de liste `Cur_Banks`**. Aucun numéro de banque modifiée, ancien pointeur, ni identifiant monotone d'allocation n'est transmis. L'appel s'effectue **après** la mutation dans les commandes étudiées.
3. **Allocation/destruction AMOS** : [`+B.s` L1190-L1244](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BB.s#L1190-L1244) montre `Lst.Cree` et `Lst.Del`. [`+Lib.s` L8440-L8481](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L8440-L8481) : `Bnk.Reserve` supprime d'abord une banque existante puis alloue la suivante. L'adresse peut donc théoriquement être réutilisée avant la notification publique. L'identité actuelle `Bnk.GetAdr` + taille/génération/tête ne contient aucune époque externe d'allocation.
4. **Extension AGA actuelle** : [`M19_UNIT142_INIT_ENTRY_MC68020.s`](../src/native/m19_p2d/M19_UNIT142_INIT_ENTRY_MC68020.s) installe ses trois adresses `A5+456`, `A5+460`, `A5+464` et **n'installe pas `A5+468`**, soit le quatrième emplacement du même slot d'extension. Contrôle croisé sur le **binaire alpha.25 exact** : séquence d'initialisation `move.l a0,456(a5)`, `460(a5)`, `464(a5)` présente ; aucun `move.l a0,468(a5)` correspondant. **La valeur du slot en RAM n'a pas été mesurée sur AMOS réel** ; ne pas confondre absence d'enregistrement source et observation runtime.
5. Le [source officiel de l'extension Music](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BMusic.s#L956-L1003) exploite bien ce callback pour détecter les banques de musique remplacées : précédent d'usage, mais **pas preuve qu'il suffise à résoudre tous les ABA AGBO**.

### Cartographie des opérations

| Opération | Preuve source AMOS 365 | Conséquence pour un compteur de notifications |
|---|---|---|
| `ERASE`, `ERASE TEMP`, `ERASE ALL` | [`+Lib.s` L2178-L2202](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L2178-L2202) : `Bnk.Change` après effacement | Événement visible, **y compris `ERASE` d'une banque absente**. |
| `RESERVE AS DATA/WORK/CHIP...` | [`+Lib.s` L2400-L2437](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L2400-L2437) : notification après allocation réussie | Sur refus mémoire, ancien objet éventuellement déjà supprimé ; pas de callback garanti sur ce chemin d'échec. Les contrôles existants doivent continuer à refuser une banque absente. |
| `LOAD` standard | [`+Lib.s` L3995-L4018](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L3995-L4018) : notification après chargement et fermeture fichier | Permet une invalidation différée, après mutation. |
| `BANK SWAP` | [`+Lib.s` L2207-L2238](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L2207-L2238) : notification | Ne donne pas la paire de banques échangées au callback. |
| `BGRAB` / `BSEND` | [`+Lib.s` L2278-L2327](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L2278-L2327) | Notification dans le contexte courant ; transitions entre programmes à vérifier séparément. |
| `BANK SHRINK` | [`+Lib.s` L2440-L2448](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L2440-L2448), [`Bnk.Schrink` L8235-L8280](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L8235-L8280) | **Pas de `Bnk.Change`**. Longueur modifiée ; le cachet contenant la taille doit refuser le contexte obsolète. Vérification CPU ciblée à prévoir sur le chemin public final. |
| `PLOAD` | [`+Lib.s` L4252-L4264](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BLib.s#L4252-L4264) | `Bnk.Change` **avant la lecture des données** : un callback ne doit ni examiner le contenu AGBO incomplet, ni restager immédiatement. |
| `PACK/SPACK` de l'extension officielle Compact | [`+Compact.s` L103-L150](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BCompact.s#L103-L150), [L249-L263](https://github.com/marc365/AMOS-Professional-365/blob/master/%2BCompact.s#L249-L263) : `Bnk.Reserve` **sans aucun appel `Bnk.Change` dans le fichier** | **Contre-exemple concret à l'universalité de la notification.** Le format `Pac.Pic.` n'est pas AGBO ; ceci ne reproduit pas en soi un ABA AGBO valide. Les extensions tierces doivent être considérées non garanties sans contrat individuel. |

Les modifications arbitraires de source par `Poke` restent **hors contrat existant** ; une notification AMOS ne peut pas les reconnaître.

## 3. Options techniques — aucune n'est approuvée à ce stade

**Option A — événement global + invalidation différée (piste minimale).** Installer une routine native dans le quatrième slot d'extension. Elle ne ferait qu'incrémenter une **époque par programme** ou marquer un état « dirty », sans allocation, sans `WaitBlit`, sans `Free`, sans lecture de banque et sans nouvel appel `Bnk.Change`. Les chemins P0f/P0c/P0j compareraient ensuite cette époque avant toute exposition d'un cache Chip et auraient à invalider/restager ou refuser les objets concernés. Coût usuel recherché : O(1) par notification et contrôle O(1) sans changement ; **coût du restaging et invalidation collatérale** potentiellement important après toute modification, même d'une banque indépendante. Un simple compteur **ne sait pas quelle banque a changé**.

**Option B — époque par banque et identification différentielle.** Plus précise en fonctionnement normal, mais le seul état fourni après `Bnk.Change` ne distingue pas un remplacement ABA exact d'une banque inchangée. Un simple relevé numéro/pointeur/génération/taille **ne corrige pas** le défaut reproduit. Nécessite une notification plus spécifique et prouvée, ou une revalidation réelle des données. Ne pas l'appeler « corrigée » sans cela.

**Option C — revalidation différée du contenu au premier usage après notification.** Permet de limiter l'effort aux banques réellement accédées, hors boucle normale de dessin. Comparaison exacte ou reconstruction complète, **pas un hash présenté comme preuve de non-collision**. Coût ponctuel à mesurer pour des AGBO jusqu'à **16 Mio** ; préservation des formats source/Chip et des masques à démontrer. Même limite pour les mutations non notifiées.

**Option D — copie/CRC systématique à chaque Draw ou Swap.** Rejetée comme stratégie par défaut : jusqu'à 16 Mio par banque et par opération, coût CPU non borné pour une animation temps réel sur 68020, un hash seul n'est pas une preuve d'identité. Aucun benchmark réel effectué.

**Budget mémoire indicatif, non validé** : un compteur LONG global = **4 o** ; mémoriser en plus un LONG dans chacun des 256 contextes et 64 Bobs exigerait jusqu'à **1280 o supplémentaires** si les champs existants ne sont pas réutilisables. L'emplacement du compteur, les champs réellement libres, les tailles de source et les marges PC16/AP20 doivent être audités : **aucun coût binaire exact n'est connu**. La marge CORE alpha.25 connue est 158 o, pas une autorisation de la consommer.

## 4. Invariants et risques bloquants avant tout code

- **Préserver 64 Bobs persistants** et les banques indépendantes : invalider tous les Bobs à chaque `ERASE` même sans effet, `BANK SWAP` ou `Get AGA Bob` sur une autre banque constituerait une régression fonctionnelle. Une stratégie de reprise sélective et ses contrats doivent être approuvés.
- **Aucune libération Chip dans le callback** : protéger le Blitter/DMA via le chemin déjà qualifié `WaitBlit`, puis `Free`/`Close`/`End`. Une notification peut arriver avant la fin d'un `PLOAD` ; elle doit uniquement enregistrer un événement.
- **Ownership et récursivité** : sauver/restaurer les registres requis, préserver A5 et les autres slots d'extensions, ne pas introduire de réentrance dans `Bnk.Change`, distinguer Runtime/interpréteur/Compiler et changements de programme.
- **Sources non notifiantes** : Compact constitue un témoin réel ; il faut borner explicitement la garantie (commandes standards et commandes AGA réellement auditées), ou définir une réconciliation sur action explicite. Aucun support universel d'extensions tierces ne peut être annoncé sur cette seule base.
- **Compatibilité native** : reconstruire depuis les emitters 68020 et bases exactes de l'alpha.25, protéger AP20/ABI/GetP, tester les callbacks déjà utilisés (`End` et fermeture), garder G6 RGB24/Sprites/Bobs intact et préserver `LAST_GOOD`.

## 5. Matrice de validation pour une étape ultérieure **sur autorisation distincte**

1. Gate A / CPU 68020, deux implantations : callback absent/présent, première initialisation, double événement, rechargement, compteur saturé, mauvaise appartenance A5, callbacks étrangers et registres/pile intacts.
2. Opérations AMOS : `ERASE` d'une banque présente/absente, `RESERVE` même adresse et même génération mais pixels modifiés, `LOAD`, `BANK SWAP`, `BANK SHRINK`, `PLOAD` incomplet et refus d'allocation ; vérifier qu'aucun vieux contenu Chip n'est exposé.
3. Fonctionnalité : 256 banques Chip, 64 Bobs persistants répartis sur plusieurs banques, 4096 images, masques, 16 Mio, `Free`, `WaitBlit`, double `Close`, `End`, réouverture et coexistence Copper RGB24/Sprites.
4. Effets de bord : `Get AGA Bob` d'une autre banque et `ERASE` inexistant **ne doivent pas** faire disparaître arbitrairement des Bobs valides sans contrat approuvé. Mesurer coût par callback, premier Draw après mutation et frame normale, avec CPU/JIT/mode observés ; ne pas annoncer de FPS estimés.
5. Gate B = vrai AMOS Runtime (et 0 interpréteur strict distinct), Gate C = vrai Compiler, Gate D = Amiga physique ; un modèle host/CI ne remplace aucune de ces Gates.

## 6. Verdict et prochaine décision

**AUDIT SOURCE P1 terminé :** le quatrième callback AMOS est une piste réelle et peu intrusive, **non installée dans alpha.25**. Elle fournit des notifications utiles pour les commandes standards, **pas une identité universelle de banque**. Il manque surtout un contrat d'invalidation évitant de casser les Bobs d'autres banques et une définition explicite des opérations tierces non notifiées.

**Avant toute implémentation**, présenter à l'auteur une proposition P2 précise : méthode de conservation/invalidation des 64 Bobs, comportement des banques indépendantes, traitement des extensions non notifiantes, coût code/mémoire/CPU, tests et limites. Attendre son **accord distinct** pour un prototype natif ou une nouvelle Lib. Le correctif séparé du registre des **256 banques/257e refusée** reste source-only. **Ni Lib, ni LAST_GOOD, ni ASC/ABK ne sont modifiés par cet audit.**
