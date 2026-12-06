# M19 S3a.3 — moteur Sprite : propriétaire à deux UCL et liaison OS source-only

**06/12/2026 — CODE MOTEUR EFFECTIF, ASSEMBLAGE MC68020 PASS ; aucune Lib activée.**

## Décision de conception

Reprendre directement le moteur `AGSP_S3A3_OWNER`, non les anciennes sondes de couleurs. La version installée `alpha.17` termine sa première publication bas exclusive en `-206` : après `WaitTOF` elle observe VBeamPos18, alors que le chemin `i2h_irq_late` requiert une écriture dans la LOF avant la ligne6. Cette hypothèse d'ordonnancement ne peut pas être fiabilisée par trois retries.

La voie retenue est **deux User Copper Lists complètes et physiquement indépendantes**, une seule installée, avec **transition par `P4_BIND`/`P4_REQUEST` → `P2_OS` → Intuition `MakeScreen`/`RethinkDisplay`**. Les streams Chip RAM restent tous épinglés. Le code n'écrit plus de nouveaux opérandes dans la LOF active sur ce chemin expérimental.

## Changements réellement livrés

- [Générateur de variante propriétaire](../tools/m19_s3a3_os_owner_source.py) : part des véritables sources `OWNER` et `RETIRE` authentifiées par blobs Git et **laisse intactes les sources de la candidate alpha.17**. Il émet une alternative **opt-in** du même propriétaire, sans nouvelle racine ou token AP20.
- **Allocation de 84 octets** à la place du seul en-tête UCL de 12 octets dans le propriétaire opt-in. Même pointeur racine `S3X_PAIR+32`, mêmes offsets de l'écran/registre et des quatre streams. Répartition : **A 0..11**, **B 12..23**, **contexte OS P2 24..83**. `MEMF_PUBLIC|MEMF_CLEAR`, contrôle de collision sur les **84 octets**, taille cohérente au rollback.
- [Garde natif de retraite du sidecar](../src/native/m19_s3/M19_S3A3_OS_SIDECAR_RETIRE_MC68020.s) : la variante RETIRE refuse de détacher/libérer si un seul LONG de B ou du contexte P2 est non nul. Contrôle du span 84 avant FreeCopList/FreeMem; libération 84 seulement après preuve de détachement, **jamais** sur une transaction P2 encore active. La variante OWNER vérifie aussi la totalité du sidecar **avant toute entrée dans le retrait**, et met l'opération en attente si B/P2 existe : elle ne détache donc pas A dans ce cas. Une liste B initialisée ne peut donc pas être supprimée accidentellement par l'ancien retrait.
- [Action privée 3 : construction du vrai UCL B](../src/native/m19_s3/M19_S3A3_OS_DETACHED_UCL_MC68020.s) : vérifie propriétaire, phase, READY3, l'ancienne UCL attachée, le sidecar vierge et les headers des deux streams B déjà packés. Copie le reçu de 56 octets sur la pile (la racine reste inchangée), emploie les **vrais `CINIT(-594)`, `CWait(-378)`, `CMove(-372)`, `CBump(-366)`** pour WAIT14, quatre MOVE SPR0/1 et CEND. Le validateur `s3f_ucl` de la bonne largeur vérifie les opérandes et la liste. Une incertitude après CINIT marque le journal sticky `-211`, sans libération.
- [Action privée 4 : demande de transition OS](../src/native/m19_s3/M19_S3A3_OS_FIRST_REQUEST_MC68020.s) : revalide le reçu de la liste B et son indépendance, appelle les [véritables P4_BIND/P4_REQUEST](../src/native/m19_s3/M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s) source-authentifiés, avec le contexte P2 situé dans le même sidecar. Un retour 1 signifie **seulement que l'OS accepte la demande**, **pas** que l'API sprite ou le DMA sont qualifiés. Le journal reste volontairement sticky après toute mutation OS pour interdire la libération et les anciens chemins publics incohérents.

Le helper existant P4 fait l'attachement au `Screen.ViewPort.UCopIns` et appelle `MakeScreen` puis `RethinkDisplay` **hors Forbid/Disable**. Aucun appel de `FreeSprite(0)`, écriture directe du chipset, remplacement de la LOF active, élargissement de la garde raster ou promotion de `LAST_GOOD`.

## Validation réelle

[CI moteur opt-in **47660225428 PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47660225428) (VASM épinglé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256`, `-m68020 -no-opt`, source actuelle) :

- **38 cas vrais MC68020** de garde de retraite sous Unicorn 2.1.4 : sidecar vierge admis, chacune des **18 positions LONG** B et P2 rend la retraite impossible, sous deux relocalisations ; registres, pile, ancien header et mémoire inchangés.
- Variantes **16/32/64** du backend réel assemblées chacune deux fois identiquement (10 234 / 10 406 / 10 406 octets) après la transformation stricte du RETIRE.
- **Module moteur complet opt-in 36 124 octets**, comprenant root, allocations, backend16/32/64, owner actions 0..4, construction B, P4 et P2, **double assemblage identique**, SHA256 `ca757fa4fc73d8d857bc1d217a2722ec76b88c8adf5a79d62ad1da1ed8aaeeaf`.
- Politique native MC68020 et protections des binaires et fichiers de tests inchangés.

**Limites précises :** les 38 cas CPU portent sur la garde de retraite du sidecar ; le module complet a été **assemblé, pas exécuté de bout en bout**. Les anciens P3a/P3b/P3c ont déjà démontré visuellement le handoff WinUAE Sprite1 A→B→neutre sur une sonde autonome ; ce résultat n'équivaut pas à une Gate B de ce nouveau code AMOS.

## Suite réellement bloquante avant toute Lib candidate

1. **Raccorder l'action4 aux vrais records publics** et effectuer un contrôle indépendant de la LOF sélectionnée après transition OS, puis la mise à jour atomique des reçus front/génération/READY et witness, **sans traiter l'accusé OS comme une publication DMA prouvée**. Tant que cela manque, le journal doit rester en quarantaine.
2. **Conserver l'ancienne UCL et les anciens streams** jusqu'à une preuve de retraite DMA et du changement de View/CPR, en prenant en compte Double Buffer, masquage/focus, largeur, attaché. Le `P2_RETIRE` historique retourne encore zéro.
3. Qualification Gate A de l'AP20 exact avec le nouveau chemin, **puis** B Runtime WinUAE et visuel, C véritable Compiler, D physique distincte. Ne pas installer alpha.18 ou remplacer LAST_GOOD sur un simple succès d'assemblage.

**Statut :** `installable=false`, `public_p5_integrated=false`, `safe_to_free_any_stream=false`, `P2/P5_RETIRE=0`. L'ancienne alpha.17 reste **B FAIL -206** jusqu'à l'existence d'une candidate fonctionnelle réellement intégrée. Sources du propriétaire, du backend historique, `dist/AMOSPro_AGA.Lib`, `LAST_GOOD`, ASC/ABK inchangés.
