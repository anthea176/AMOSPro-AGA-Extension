# M19 S3a.3 — P11 : Enter/Leave du root v15 et propriétaire P5

**06/12/2026 — SOURCE ONLY / qualification CI à constater.** Continuation après [P10](M19_S3A3_P10_RAW_WINUAE_DMA_2026-12-06.md) et [P6](M19_S3A3_FIRST_LOW_P6_ROOT_V15_2026-12-06.md). Base main initiale `66749023b9bd7c803d69bf5a1988089216e0506a`. Ne touche pas aux bibliothèques, ASC, ABK, builders, tests WinUAE ni à la branche courante.

## Risque identifié

Le root v15 proposé réserve **2136 octets**, root à anchor+56, tag `$000f0858`, pointeur de propriétaire P5 à **root+2076**, exactement les quatre derniers octets. L'ancien code de fermeture devait être qualifié jusqu'à la fin de l'allocation pour **ne jamais supprimer le sémaphore et libérer le root lorsqu'une UCL B est encore détenue**.

P6 avait déjà qualifié deux gardes `s3x_tail_zero` et `s3x_slot0_empty` en CPU MC68020, mais **pas l'exécution réelle des deux routines d'entrée/sortie de la mémoire nommée** : `s2b_p2h_enter` / `s2b_p2h_leave`. P11 vérifie cette lacune avant un raccord AP20.

## Source faisant autorité et test réel de machine

- [Émetteur v15](../tools/m19_s3a3_v15_root_source.py) : `transform(v13.ROOT,...)` à partir du source historique [`M19_S2B_PERSIST_ROOT_MC68020.s`](../src/native/m19_s2/M19_S2B_PERSIST_ROOT_MC68020.s), **aucun désassemblage de Lib**. Contrôle du `move.w #506,d0` : la boucle `DBRA` inclusive parcourt **507 longs**, jusqu'au pointeur P5.
- [Banc P11](../tools/test_m19_s3a3_v15_root_lifecycle_cpu.py) : assemble deux fois avec VASM épinglé `-m68020`, exécute les instructions des vraies fonctions Entrer/Sortir dans Unicorn M68020 avec des substitutions **Exec.library** (FindTask, FindSemaphore, AllocVec, AddSemaphore, AttemptSemaphore, TypeOfMem, ReleaseSemaphore, RemSemaphore, FreeVec), sur deux relocations.
- [CI source P4–P11](../.github/workflows/m19-s3a3-first-low-os-bridge.yml) : respecte la même toolchain et vérifie par Git SHA les sources parents.

Les cas testés incluent création propre, lecture sans création, allocation impossible, OS trop ancien, double emprunt, sémaphore occupé/étranger, tag v14, owner P5 à +2076 (valeur ordinaire ou `FFFFFFFF`), slot0 et son dernier long, reserved, session active, refus de TypeOfMem, suppression et FreeVec **uniquement sur root entièrement vide**. Contrôle ABI (D2-D7/A0-A6), pile, absence d'écriture dans les autres allocations, sérialisation des appels simulés sous Forbid/Permit.

## Interprétation et blocages

Le code d'un root **réellement émis** est testé sur CPU simulé ; les LVO Exec sont des **mocks**, pas une ROM AmigaOS exécutée. Le test ne prouve ni le maintien de la sémantique du sémaphore sous contention réelle ni la fiabilité des allocations, et n'est pas une Gate B/C. Le `TypeOfMem` d'une adresse de fin de plage n'établit pas seul l'ownership d'une allocation.

Un root avec le pointeur P5 non nul doit être **conservé** ; même si le propriétaire rapporte `SENT` ou `HELD`, **aucune libération P5/P2 n'est autorisée** sans preuve DMA et protocole complet de retrait. Le banc ne teste pas l'intégration de P11 dans un exécutable ni une nouvelle Lib. B alpha.17 reste **FAIL -206**, C/D non exécutées.

**[CI P4–P11 47645893550 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47645893550/job/146070623763)** sur le code exact `e82b9c4e5dc0a7c045c4937559419df63cc87e65`. P11 **36/36 scénarios MC68020 PASS** (18 conditions × 2 relocations), double assemblage VASM du véritable source émis **658 octets**, SHA256 `6fe88e095e2f208853407c618275f941b760e5947572c794eb6c6e0251a40be6`. Confirme : root occupé par owner P5 root+2076 conservé, sémaphore non supprimé, FreeVec root seulement lorsqu'il est entièrement vide, ABI/stack/Forbid/Permit. Régressions P4 64, P5 60, P6 32, P7 108, P8 152, P9 synthétique 60, P10 synthétique 30, P3c parseur 52 : PASS dans le même workflow. [Politique CPU/chemins PASS 47645893651](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47645893651). Aucune validation WinUAE de P11, aucune Gate A intégrale, pas de publication.

## Suite

P12 de cette voie : audit de cohabitation complète du root v15 avec ses consommateurs/dispatchers et liens AP20, en conservant la mise en quarantaine des générations Copper encore potentiellement DMA-actives. Pas de nouvelle Lib tant que la première publication et la fermeture coopérative ne sont pas prouvées. Le P12 historique DB2 est un workflow distinct dont la garde de diff refuse des sondes P3 antérieures : ne pas masquer cet échec.
