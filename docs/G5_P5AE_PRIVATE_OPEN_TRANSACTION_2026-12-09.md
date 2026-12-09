# G5-P5ae — transaction Open/B7/P5aa privée et ABI MC68020

**09/12/2026 — RAM uniquement, MC68020/68EC020 minimum. NON INSTALLABLE.**

- [Émetteur source natif](../tools/m19_g5_p5ae_private_open_transaction_128_emit.py)
- [Builder HUNK/AP20 RAM](../tools/build_m19_g5_p5ae_private_open_transaction_in_memory.py)
- [Tests CPU, ABI et relocation](../tools/test_m19_g5_p5ae_private_open_transaction_cpu_ap20.py)
- [CI ciblée 48360485241 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48360485241)
- [Getter B7 P5ad qualifié](G5_P5AD_B7_RELOCATABLE_CALLBACK_EXPORT_2026-12-09.md)

## Choix architectural

Le véritable **`Aga Screen Open`** est encore la fonction AMOS
index **12**, native groupe **145**, offset RBSR **62656**. Son
contrat source d'appel est **D3 = premier argument, A3 = pointeur
sur les trois LONG suivants** : Open les consomme avec
`MOVE.L (A3)+`. Le séquenceur **n'annule jamais cet avancement**.

Le getter P5ad est dans le groupe B7 **249** ; son
`LEA d16(PC),A0` retourne l'adresse runtime de `P5I!`
(groupe relatif **63346**). Le finaliseur P5aa est co-localisé
dans la racine Bob/Swap/Close **315** après insertion du stub privé.

Le nouvel émetteur ajoute une seule entrée native **430 octets**
à la fin du groupe P5aa source-exact ; les parties P5s/P5z
d'origine ne sont pas modifiées. L'entrée reçoit uniquement des
**pointeurs de confiance A0=Open original et A1=getter B7**
fournis par un appelant **privé**, avec A5=AMOS owner,
D3 et A3 conformes au contrat Open original.

Séquence exécutée :
1. Vérifier les deux pointeurs et leur mémoire, plus le début
   source original Open et l'opcode du getter.
2. **Avant ouverture** appeler le getter B7, vérifier sa réussite
   et le marqueur `P5I!` / prologue. Aucun écran n'est alors
   ouvert et le getter n'a pas d'effet sur le rendu.
3. Appeler exactement l'Open original avec D3 et les trois LONGs
   en A3. Un refus D3=0 empêche toute completion 128.
4. Si Open réussit, transmettre le véritable callback B7 en
   A0 au finaliseur **P5aa dans la même unité native** par
   BSR.W local. P5s/P5z gardent leur propre transaction End,
   ARM et rollback. Un refus final retourne D2=0/D3=0.
5. Conserver les registres AMOS requis et la pile ; laisser
   **A3 avancer de 12 octets seulement si Open a été appelé**.

Le séquenceur n'invente aucune adresse absolue ni stockage A5,
n'utilise pas `Rjsr` et n'active aucun nouveau token public.

## Contrainte AP20 documentée

Le source historique [AMOS Compiler `+APComp.s`](https://github.com/AOZ-Studio/AMOS-Professional-Official/blob/master/compiler/%2BAPComp.s)
(`LRouB`, `GRouB`) et [AMOS `+B.s`](https://github.com/AOZ-Studio/AMOS-Professional-Official/blob/master/%2BB.s)
confirme l'usage des branches `Rbsr` dans une bibliothèque avec
**portée signée PC16**. `Rjsr` a une autre relocation ; les essais
historiques [M16/R50](M16_R50_FNONE_RJSR.md) l'avaient fait échouer
en Runtime. **Ne pas contourner le blocage en chaînant des Rbsr
inter-groupes ou en supposant une résolution `Rjsr` sûre.**

Le builder place le nouveau stub privé **314** juste avant
le groupe natif **315**, recalcule les RBSR ciblant l'ancien
groupe314 et conserve tous les tokens publics. **Les deux pointeurs
A0/A1 doivent encore être fournis par un mécanisme fiable de liaison
de Runtime ET Compiler ; ce mécanisme n'est pas implémenté par P5ae.**

## Reçu exact CI (candidate RAM)

| Preuve | Résultat |
| --- | --- |
| [GitHub Actions 48360485241](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48360485241) | **SUCCESS** |
| Contrôles source/HUNK/AP20/ABI/CPU | **149 PASS** |
| Scénarios transactionnels | **16**, deux placements natifs × huit scénarios |
| Modèles de dispatcher AP20 | **2** |
| Régression P5aa source-native | **132 CPU PASS** |
| Régression P5z | **SUCCESS** (étape CI) |
| Sections AP20 | **316** |
| Image RAM | **273232 octets** |
| SHA256 | `bf455a4f75eda58838b0cd365da7bead53dcfdb75872ec3bcac298a40ceca18d` |
| Natif ajouté à P5aa | **430 octets** |
| Portée signée PC16 maximale | **32416 octets**, sous 32766 |
| Signatures AMOS | **119**, inchangées |
| Fonction Open originale | **index12/groupe145/offset62656**, inchangée |
| Familles historiques à 64 objets | **10 encore bloquantes** |

Le banc exécute **les véritables octets 68020** du getter B7 P5ad
et du nouveau séquenceur, y compris les validations mémoire mockées
et la séquence D3/A3. **La routine Open AmigaOS et le corps du
finaliseur P5aa sont interceptés/simulés** pour tester ordre,
arguments, succès/refus et invariants, sans ouvrir d'écran ni DMA.
Les tests autonomes précédemment qualifiés de P5aa/P5z et le
banc de dépendances64 sont rejoués séparément.

Huit scénarios sur chacun des deux placements :
succès, Open original refuse, finaliseur refuse, marqueur B7
invalide, getter B7 refuse, opcode getter corrompu, pointeur
Open nul et pointeur getter nul. **Un échec d'export B7
interdit l'appel à Open**. Sur refus de Open, celui-ci est bien
appelé et **A3 a avancé de 12**. Sur refus du finaliseur, la
propagation du refus est testée, **mais non l'effet réel du
rollback** (couvert séparément par les bancs P5aa/P5z).

La première tentative CI 48360137784 a échoué sur une
assertion du **banc** qui attendait zéro appel à Open en cas
de retour Open=0 ; le code appelait correctement Open une fois.
L'attente a été corrigée au commit `09b5578d`, puis la
[CI 48360485241](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48360485241)
a passé l'ensemble des étapes.

## Blocage restant — pas de bascule

**G5-P5ae n'est PAS un Open public 128 opérationnel.** Il faut
encore faire fournir de manière source-authentifiée et sûre les
pointeurs Open et getter depuis l'environnement AMOS Runtime et
le véritable Compiler, conserver la cohérence End/Close et la
transaction complète, puis résoudre les **dix consommateurs64**.
Ne pas tenter un simple rebinding du token12, ni dupliquer les
owners P5k/B8/End.

**Gate A intégrale : non passée pour le 128 public. Gates B
(Runtime WinUAE), C (véritable exécutable AMOS Compiler), D
(Amiga physique) et DMA réel : NON EXÉCUTÉS.**

`dist/AMOSPro_AGA.Lib` alpha.14 et
`dist/AMOSPro_AGA_LAST_GOOD.Lib` inchangées ; aucun ASC/ABK,
archive, test passé ou autre branche modifié. Aucune candidate
installée ni aucun test manuel demandé.
