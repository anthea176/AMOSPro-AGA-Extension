# M19 : suppression du mode exclusif, retour aux sept sprites classiques

**Decision de l'auteur (6 decembre 2026) : abandon definitif du mode exclusif S3a.3 et de l'objectif de huit sprites materiels.** Ne pas reprendre la publication Copper 0/1, les UCL prives, les tests P18-P25 ou une nouvelle alpha exclusive sans une nouvelle demande explicite.

## Contrat conserve

- **7 sprites simples au maximum** : canaux physiques 2..7, puis 1 en dernier recours **sous conditions** (masque de reservation OS, pointeur Intuition, palette compatible et gardes de contexte). Le canal 0 reste reserve au systeme.
- **3 sprites attaches au maximum**, chacun compose de deux canaux (2/3, 4/5, 6/7), soit 16 couleurs par objet *transparence comprise* (15 couleurs opaques).
- **3 attaches + 1 simple** sur le canal 1 peut etre admis si toutes les conditions de ce dernier sont satisfaites. Les combinaisons et couches sont conditionnelles, pas une promesse de sept canaux independants de l'OS.
- Largeur commune 16/32/64 et regles de palettes/ownership inchangees.

**Source native conservee :** `src/native/m19_s3/M19_S3A2_CHANNEL_PLAN_MC68020.s`, `M19_S3A2_POINTER_GUARD_MC68020.s`, `M19_S3A2_REGISTRY_CHECK_MC68020.s`; builder `tools/build_m19_s3a2_in_memory.py` et ses modules S3a.2. Cible MC68020/68EC020 minimum. La branche unique reste `main`.

## Nettoyage du source

Les modules `src/native/m19_s3/M19_S3A3_*`, les builders/emitters/tests `tools/*m19_s3a3_*` et les workflows `.github/workflows/m19-s3a3-*` sont **supprimes du source actif**. Les prototypes et anciens journaux dans `tests/proto/` et `docs/evidence/` restent des preuves historiques non qualifiantes, recuperables egalement par Git.

**Attention : le fichier `dist/AMOSPro_AGA.Lib` n'est pas modifie.** L'alpha.18 (239100 octets, SHA256 `72e7b8e83c201f9f87fa147775337f6ba7a5adec9d2bd965546fbf765fdce38a`) contient encore le token `Aga Sprite Exclusive`, mais cette fonction est abandonnee et ne doit plus etre utilisee ni integree dans un nouveau build. Le test `tests/current/SPRITE_PUBLIC.asc` conserve les octets de la campagne historique et son scenario exclusif : ne pas le presenter comme un test classique-only. `LAST_GOOD`, ASC et ABK sont preserves.

## Preuves et qualification

Journal Runtime `M19_S3A3_DIAG_RUNTIME.TXT` transmis le 6 decembre 2026, version declaree par l'auteur **AGSP 0.15.0-alpha.18** : `CLASSIC SEVENTH RC 1`, `CLASSIC MOVING FRAMES 100`, `EX LOW ID 7 RC -206`, `FIRST_FAIL STAGE 415`, `EX_LOW_COUNT 0`, `CLEAN_ERR 0`. La **Gate B exclusive alpha.18 est FAIL** ; ce n'est pas une validation des huit sprites. Ancienne alpha.14 S3a.2 : consulter les essais A/B/C et visuels distincts dans `docs/M19_S3A2_NATIVE_BC_2026-12-02.md`. Aucun essai Runtime/Compiler n'a ete execute sur un nouveau binaire apres suppression : **aucun nouveau binaire n'est livre**.

**Reprise eventuelle :** se limiter a la stabilisation classique sept canaux, sans modifier la version installee, les archives ou les fichiers proteges sans instruction expresse.
