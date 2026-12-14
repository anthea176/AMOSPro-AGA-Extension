# G5/AGBO alpha.26 — BANK SWAP et rebinding explicite (14/12/2026)

## Résultat

**La reprise de 64 Bobs après BANK SWAP fonctionne par réenregistrement explicite dans les tests CPU MC68020 exacts de l'alpha.26, sans changement du moteur.** Les deux stratégies d'affectation sont techniquement possibles ; **aucun rebinding automatique n'est revendiqué**.

Preuve : [CI source/CPU 49363303183 — SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49363303183), [nouveau banc](../tools/test_m19_g5_alpha26_bank_swap_rebind_cpu.py), [workflow](../.github/workflows/m19-g5-p4b-agbo-alpha26.yml). Le banc exécute les **octets réassemblés depuis la source P2e** sous Unicorn **MC68020**, dans deux placements mémoire, avec AMOS/Exec/Gfx/Blitter et dispatcher BankChange **simulés**. Les placements « interpreted » et « compiled » **ne sont pas les véritables Gates B et C**.

**Version figée** : `dist/AMOSPro_AGA.Lib` **0.15.0-alpha.26**, 201184 octets, SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be` ; 260 unités AP20, 120 signatures publiques, **64 Bobs persistants**, BOBS 65310/65534 octets (**224 octets de marge**). Aucun nouveau code natif ni token.

## Pourquoi le dessin est refusé sans rebinding

- [Table des Bobs P0e](../tools/m19_p0e_object_table_emit.py) : chaque objet stocke `bank`, `image`, `x`, `y`, `active`, `reserved` sur **24 octets**. La banque sélectionnée ultérieurement ne change pas la banque mémorisée.
- [Cachet P0f](../tools/m19_p0f_bank_stamp_emit.py), [binding P0f](../tools/m19_p0f_object_identity_emit.py) : le Bob garde une empreinte d'identité **exacte de 16 octets**, composée du **pointeur payload**, de la **génération AGBO**, du **pointeur de la liste de banques AMOS** et de la **taille payload**. `identity_check` vérifie le numéro logique par `Bnk.GetAdr` avant de publier le descripteur.
- [Préflight G5-P0h](../tools/m19_p0h_frame_preflight_emit.py) : vérifie les Bobs actifs **avant tout dessin** ; une identité périmée provoque `Draw RC=0`, état `DIRTY`, **0 nouvelle peinture et Swap refusé**. Le [banc précédent](G5_AGBO_ALPHA26_AMOS_BANK_EVENTS_2026-12-14.md) a confirmé ce refus sur les deux placements CPU.
- [AMOS Professional 365 BANK SWAP](https://github.com/marc365/AMOS-Professional-365/blob/3e8f53196b80cbb2e01342a89a3545d080bf0de4/%2BLib.s#L2207-L2238) échange les **numéros des banques**, pas leurs buffers. La notification `Bnk.Change` ne renseigne pas les Bobs sur la paire échangée.

**Diagnostic :** les anciens cachets ne représentent plus la banque associée au numéro mémorisé. **C'est une invalidation de sécurité attendue** de l'identité P0f ; elle ne doit pas être supprimée pour obtenir artificiellement un Draw PASS.

## Matrice discriminante sur 64 Bobs (nouveau test)

Deux banques AGBO **10** et **11**, 32 Bobs par banque, images différentes ; 64 Bobs actifs. Chaque essai prépare une première frame et un Swap, échange les numéros dans la liste AMOS simulée, appelle le **vrai callback MC68020 `notify_entry`**, puis *réenregistre les 64 Bobs avant le prochain Draw* via les chemins publics natifs déjà présents.

| Politique après BANK SWAP | Définition du réenregistrement | Placement CPU mocké « interpreted » | Placement CPU mocké « compiled » |
| --- | --- | --- | --- |
| **Suivre le numéro logique** | Chaque Bob garde `bank=10` ou `11`, mais acquiert le nouveau cachet de la banque qui porte désormais ce numéro. | **PASS : rendu exact** | **PASS : rendu exact** |
| **Garder l'image physique d'origine** | Chaque Bob change `bank=10 ↔ 11`, puis acquiert le cachet du même payload physique que précédemment. | **PASS : rendu exact** | **PASS : rendu exact** |

**Quatre essais sur les mêmes octets natifs**, soit 4 × 64 réenregistrements et 4 × 64 dessins vérifiés pixel par pixel. Dans chaque cas : `Draw RC=1`, statut `READY`, **64 appels Blitter attendus**, **deux allocations Chip supplémentaires** (une par source utilisée, non 64), sélecteur global non modifié pendant Draw, Swap accepté, `Close` et double `Close` propres, callback `A5+468` désarmé. Le protocole du banc simule explicitement l'acquittement Safe/Disp du dernier Swap avant Close.

L'ancien scénario **sans rebinding** demeure couvert par le [test des événements](../tools/test_m19_g5_aba_alpha26_amos_events_cpu.py) : `RC=0`, `DIRTY`, pas de peinture ni Swap. **Un Draw raté verrouille DIRTY** : ne pas considérer qu'un rebinding *après ce refus* autorise une nouvelle frame sur le même écran. Réenregistrer **avant le premier Draw après BANK SWAP**, ou fermer puis ouvrir un écran AGA neuf après un refus, selon les protections de cycle de vie déjà qualifiées.

## Contrat conservateur recommandé, sans changement d'API

**Rebinding explicite des Bobs par le programme, en cas de BANK SWAP qui touche une banque utilisée.** L'application choisit l'intention :

- Pour suivre les **numéros logiques**, sélectionner les mêmes numéros et réenregistrer les objets concernés.
- Pour conserver les **images d'origine**, sélectionner les nouveaux numéros portant les mêmes charges utiles et réenregistrer les objets.

Ce choix ne modifie pas le contrat natif de `Aga Bob` et ne force pas l'extension à deviner si l'auteur veut conserver un numéro ou une ressource. Il laisse intacts P0f/P0h, le contrôle d'époque `Bnk.Change`, les protections Blitter/Swap, les 64 places et la faible réserve AP20.

**Statut de la proposition :** fonctionnement **démontré en CPU modélisé**, recommandation de contrat utilisateur **non érigée unilatéralement en règle publique définitive**. Aucune modification du binaire `alpha.26`, aucun test AMOS réel `BANK SWAP` exécuté. Gates B Runtime/C vrai Compiler restent PASS **uniquement pour la campagne alpha.26 d'origine** ; le scénario BANK SWAP/rebinding attend une qualification B/C groupée, et D physique demeure séparée. Les extensions tierces non notifiantes et Poke arbitraire restent hors garantie.

## Suivi et garde-fous

- Les runs de mise au point précédant le [run vert 49363303183](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49363303183) comportaient des problèmes **de banc uniquement** : import de module, acquittement Safe/Disp fictif manquant, puis formatage du journal de pixels. **Aucun patch moteur** n'a été appliqué pour ces échecs.
- Le journal final du banc publie une empreinte SHA256 des pixels (au lieu de longues impressions des bitplanes). Les assertions déterministes comparent toujours **la totalité** des pixels/planes.
- Une vérification Runtime et vrai Compiler de **ces deux politiques** pourra être jointe à une future campagne groupée, **sans remplacer l'alpha.26** tant que l'API ne change pas. Ne pas déclencher des essais manuels isolés.
- `dist/AMOSPro_AGA.Lib`, `dist/AMOSPro_AGA_LAST_GOOD.Lib`, `tests/current/*.asc`, ABK, `tests/passed/`, `docs/evidence/` et `src/native/` restent **octet pour octet inchangés**. Aucun passage sur une autre branche, aucune promotion et aucune release.
