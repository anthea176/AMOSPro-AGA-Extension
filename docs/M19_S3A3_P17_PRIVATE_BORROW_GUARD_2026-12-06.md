# M19 S3a.3 — P17 : garde privée de cohérence d'emprunt root v15

**06/12/2026 — SOURCE ONLY / qualification CI à établir.** Départ `main` `146ecd4c20e7481e34586b67558c76b79f0292f2`. Baseline P16 : [CI PASS 47652169970](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47652169970), AP20 privé **219332 octets**, SHA256 `4f926a6d787d375f5ffa540f6ce4f6c0dc506407655c51510ceb115ca8320a47`. P16 reste source-only et non installable.

## Problème ciblé

P16 vérifie seulement signature `AGSP`, tag root `$000f0858` et compteur de sémaphore à 1. Ce témoin n'établit pas à lui seul la cohérence de la tâche qui détient le verrou et l'emprunt ; un contrôle plus strict est nécessaire **avant même d'envisager** le raccordement des helpers P5. P17 contrôle cette cohérence sans agir sur les flux DMA.

## Contrat natif MC68020

- [Garde P17](../src/native/m19_s3/M19_S3A3_P17_PRIVATE_BORROW_GUARD_MC68020.s) : `P17_BORROW_GUARD(A0=root, A1=current_Task)`, D0=1 si tous les champs concordent, sinon 0. Conserve D1–D7/A0–A6 et la pile. Vérifie : pointeurs non nuls/pairs, signature `AGSP` `root-8`, tag v15 `root-4`, un seul emprunt `root-42`, pas d'attenteur `root-12`, tâche emprunteuse `root+16` et propriétaire OS du sémaphore `root-16` identiques à A1.
- `A0` doit provenir d'un **Enter v15 réellement réussi** dans le contrat de l'appelant. `A1` doit désigner la tâche courante obtenue du même contexte ; les comparaisons de pointeurs **ne constituent pas une preuve OS autonome**, et ne rendent pas un pointeur arbitraire sûr.
- Pas de syscall, écriture, allocation, modification Intuition/Copper, activation, GetSprite, FreeVec ou FreeCopList. Aucun appel vers les helpers privés P2/P4/P5/P7/P8. `P2/P5_RETIRE=0` reste inchangé.

## Liaison en mémoire

- [Builder P17](../tools/build_m19_s3a3_p17_private_borrow_ap20_in_memory.py) dérive du [builder P16](../tools/build_m19_s3a3_p16_private_entry_ap20_in_memory.py), depuis le vrai checkpoint v14 réauthentifié et la même chaîne AP20/VASM verrouillée MC68020.
- Conserve exactement les 249 entrées AP20, les tokens, le titre et les unités publiques. Ajoute **8 octets** à la fin de CORE après la sortie P16 déjà privée ; `RBSR + group143 + offset + RTS` pointe sur une garde LIFE native ajoutée après P16. P16 CORE/LIFE doit demeurer octet pour octet le préfixe de P17 ; aucune branche publique supplémentaire.
- Contrôles de provenance blob source P17 `eba9dd73701fe2e7b2dd195a2e734c329587c6f3`, SHA P16 exact, double assemblage VASM indépendant de la garde, suffixe LIFE identique, audits AP20/PC16, taille et identités des binaires protégés.

## Banc de test

- [Banc P17 CPU](../tools/test_m19_s3a3_p17_private_borrow_cpu.py) : exécute **les véritables instructions MC68020 de la source v15 Enter/Leave** reconstituées par P11, sous Exec 39+ simulé dans Unicorn, puis la garde P17 **dans la même machine**. 16 cas sur 2 bases (32 attendus) : emprunt valide, owner P5 retenu, pas d'Enter, root/tâche nuls ou impairs, tâche appelante étrangère, tâche de borrow corrompue, propriétaire OS discordant, compteur différent de 1, attenteur étranger, tag v14, signature incorrecte, après Leave avec root encore réservé. Trois mutations de source doivent être refusées.
- Vérification des registres, de la pile, des 2136 octets du root et du code ; aucune instruction Exec appelée pendant P17. Les routines P11 utilisent des **mocks LVO**, pas l'OS réel. Le `RBSR` AP20 n'est pas exécuté par Unicorn : il est vérifié comme liaison AP20 par le builder.
- [CI P14–P17](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47653639963) : résultat **à constater**, ne pas déclarer PASS avant la fin.

## Barrières et état actif

`helper_not_public=true`, `public_p5_integrated=false`, `safe_to_free_any_stream=false`, `safe_to_link_public_ap20=false`, `installable=false`, `gate_A_complete=false`. Aucune image alternative ne doit être publiée ni livrée comme installation.

L'alpha.17 demeure la bibliothèque de test active (**B FAIL -206**), C Compiler et D matériel non exécutées. Aucun remplacement de `dist/AMOSPro_AGA.Lib`, `LAST_GOOD`, `tests/current/*.asc`, ABK, archives ou branches.
