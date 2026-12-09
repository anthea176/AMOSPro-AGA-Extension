# G5-P5af — Open AGA dérivé du State source, sans adresse absolue (privé)

**09/12/2026 — MC68020/68EC020 minimum. RAM ONLY / NON INSTALLABLE.**

- [Émetteur natif](../tools/m19_g5_p5af_state_anchored_open_128_emit.py)
- [Builder AP20 RAM](../tools/build_m19_g5_p5af_state_anchored_open_in_memory.py)
- [Banc CPU MC68020 et liaison](../tools/test_m19_g5_p5af_state_anchored_open_cpu_ap20.py)
- [Workflow CI](../.github/workflows/m19-g5-p5af-state-anchored-open.yml)
- [Parent G5-P5ae](G5_P5AE_PRIVATE_OPEN_TRANSACTION_2026-12-09.md)

## Décision de conception — une seule adresse externe à fournir

La source **`src/native/m19_p2d/M19_UNIT142_INIT_ENTRY_MC68020.s`**
authentifie l'initialiseur AGA qui stocke dans **`A5+$1C8`** le
pointeur relocalisé de son `State`. Le `State`, le vrai End et
l'Open AGA original sont dans **la même unité native V2 groupe145**.
La différence de positions au sein de ce même groupe reste donc
invariante quand Runtime ou Compiler déplacent cette unité.

Il faut distinguer **deux conventions d'offset**, comme le contrôle
source a permis de le constater :

| Symbole | Convention | Offset décimal |
| --- | --- | ---: |
| État AGA | Relatif au groupe *avec* dispatcher V2 | `0x1C2` = **450** |
| End AGA | Relatif au même groupe | `0x05A` = **90** |
| Open AGA, cible du RBSR | Relatif au natif *sans* le dispatcher | **62656** |
| Open AGA, dans le groupe | 34 octets V2 + 62656 | **62690** |
| Open - State | 62690 - 450 | **62240** |

**Adresse runtime Open = valeur de `A5+$1C8` + 62240**.

Le premier audit utilisait à tort un ajout supplémentaire de
34 octets pour `State` et End. Le builder fail-closed a correctement
refusé cette interprétation, puis le calcul a été corrigé à partir
des labels de l'initialiseur et des octets sources de l'unité
native active. Aucun contrôle de signature n'a été désactivé.

Le relais vérifie par `Exec TypeOfMem` les adresses et limites avant
lecture, puis authentifie le prologue End source
`48e7fffe246d01c860000978` et celui d'Open
`4ebb0170`. L'adresse A0 de l'Open original ne vient donc
plus d'un appelant privé : elle est reconstruite et vérifiée.

**Le getter B7/P5ad reste la seule adresse externe attendue en
`A1`, et n'est PAS fournie automatiquement à ce stade.** P5af
enchaîne par un `BSR.W` local vers P5ae qui conserve la
vérification du callback B7 avant Open, l'ABI D3 + trois LONGs sur A3,
puis la completion P5aa et ses chemins End/rollback. Aucun
`Rjsr`, PC16 inter-groupes, nouveau champ A5 ou adresse fixe
de bibliothèque n'est introduit.

## Modification du HUNK AP20

À partir du parent P5ae exact
SHA256 `bf455a4f75eda58838b0cd365da7bead53dcfdb75872ec3bcac298a40ceca18d` :

- Code natif **append-only +284 octets** à l'unique groupe P5aa
  **315**. L'ancien code P5ae/P5aa reste octet-identique.
- Seul le **relais AP20 privé 314** change de cible pour l'entrée P5af
  dans le même groupe315. Aucun groupe ou token public ne change.
- **316 sections AP20**, 119 signatures AMOS inchangées,
  Open public index12/groupe145/offset62656 **inchangé**.
- Six routes Bob/Off/Draw/Auto Update/Swap/Close toujours sur
  un **seul owner groupe315**.
- Portée PC16 maximum **32416**, sans nouveau dépassement.
- Image candidate **RAM 273520 octets**,
  SHA256 **`34bc4f2fa033bbd9d023306e0528c9ca56bf6bc2a3b0ce6b0207df059a26e78b`**.

## Preuves réellement exécutées

Le banc reconstruit l'image source depuis P4b/P5ae puis exécute
les **vrais octets MC68020** de P5af, P5ae et du getter B7/P5ad.
Il place indépendamment l'unité AGA, le B7 et P5aa à deux
implantations non adjacentes, avec **15 scénarios** chacune :
succès, Open refuse, completion refuse, pointeur State nul,
impair, trop bas, mauvais, proche du dépassement,
signature End corrompue, prologue Open corrompu, marqueur B7
corrompu, refus du getter, opcode getter corrompu,
getter nul et owner A5 nul.

**[CI 48365850167](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48365850167) :
255/255 contrôles G5-P5af PASS, dont 30 scénarios CPU et deux modèles
de dispatch AP20**, relevés dans le journal du job.
Ce run a **échoué globalement après ce PASS ciblé**, car l'étape de
régression parent P5ae était lancée depuis le dépôt courant,
sans les fichiers historiques de référence que son builder exige.
L'étape a été corrigée pour réutiliser le même bac de test
isolé et les mêmes artefacts, sans modifier P5ae.
**[CI corrective 48366386062 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48366386062)** :
**255 contrôles G5-P5af PASS** (30 scénarios/2 placements),
**149 contrôles parent P5ae PASS** (16 scénarios/2 placements),
audit des dix consommateurs historiques 64 objets toujours **BLOCKED**,
contrôles CPU/source/AP20 et artefacts protégés **PASS**.
L'étape parent est exécutée dans le **même sandbox historique épinglé**
que le nouveau relais. Ce verdict est ciblé, pas Gate A intégrale
et ne représente pas un véritable Runtime ou AMOS Compiler.

**Limites du modèle CPU :** le corps de la véritable ouverture
AmigaOS, le corps de la completion P5aa et `TypeOfMem` sont
interceptés avec résultats contrôlés ; ils ne sont **pas exécutés
réellement** dans le banc de séquence. La régression P5ae
est une vérification autonome différente. Aucun accès DMA réel,
aucun WinUAE Runtime B ou exécutable AMOS Compiler C n'est testé.

## Blocages et protections

1. **Raccorder l'adresse relocatable du getter B7 en A1** dans
   le vrai contrat AP20 Runtime/Compiler, sans `Rjsr`
   présumé fonctionnel ni branche inter-unités hors PC16.
2. Unifier complètement le public Open et End/Close après
   qualification. Aucun rebinding de la fonction Open n'est accepté
   à ce jalon.
3. Corriger les **dix consommateurs historiques 64 objets**
   avant Gate A intégrale et publication générale 128.
4. Gates **A intégrale / B / C / D et DMA physique non exécutées**.

`dist/AMOSPro_AGA.Lib` alpha.14 et
`dist/AMOSPro_AGA_LAST_GOOD.Lib` restent inchangées ; aucun
`tests/current` ASC/ABK, `tests/passed`, archive, autre dépôt,
autre branche ou binaire installable touché.
