# G5-P5q — Fermeture privée 128 : refus B5 BUSY et garde d'identité

**09/12/2026 — MC68020/68EC020 minimum.** Aucun rebinding
`Aga Screen Open/Close` ni de `End`. Aucune écriture de bibliothèque installable,
de `LAST_GOOD`, d'ASC/ABK actif ou d'archive.

## Constat source exact

Le [P5lo BUSY r2](G5_P5L_C2C8_P5LO_B8_CLEAR_GUARD_RECOVERY_128_2026-12-09.md)
a passé [84 CPU MC68020 +12 AP20](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48261825441).
Image RAM source : **226216o**, SHA256
`3602c7a7b547d97ade04cd512a9dfae1d107e6a12de18ba919c8d51f936d1b5c`,
283 sections, 119 signatures AMOS inchangées.

Le service privé P5lk [source](../tools/m19_g5_p5lk_close_retire_128_emit.py)
contrôle l'owner P5k/P5lb, l'epoch B8 et le pointeur du vrai B7
`guarded_close_entry`. Après fermeture OS effective, il confie à P5lb
la libération des deux snapshots, de la table P5d et de P5k. Mais P5lk
n'interdit pas lui-même un appel tandis que la récupération P5lo
a temporairement positionné B5 en **BUSY=3**.

## Nouveau service privé P5q

[Émetteur natif](../tools/m19_g5_p5q_close_guard_128_emit.py) ·
[Tests CPU](../tools/test_m19_g5_p5q_close_guard_128_cpu.py) ·
[Builder AP20 RAM](../tools/build_m19_g5_p5q_private_close_guard_ap20_in_memory.py) ·
[Test HUNK/PC16](../tools/test_m19_g5_p5q_private_close_ap20_link.py) ·
[Workflow](../.github/workflows/m19-g5-p5q-private-close-guard.yml).

P5q est **append-only** au source P5lo, épinglé par blob Git
`3eb234cdd2da1815b804835401a992d6f675fd1a`. Le nouveau point
`p5q_checked_close_128_entry` :

1. Vérifie la table P5d vivante, l'owner A5, le callback P5i source B7,
   son marqueur/prologue et son adresse `guard_ptr` calculée depuis le
   delta B7. Avant les déréférencements, utilise `TypeOfMem` sur les bornes.
2. Refuse B5 **BUSY=3**, tout autre statut inconnu, une identité B5
   incohérente ou un autre owner **avant tout appel à Close ou FreeMem**.
3. Accepte IDLE seulement si les six longs B5 sont à zéro ; pour
   DIRTY/READY, compare propriétaire, state, db, front et screen avec le
   contexte réel AGA, sans effacer le garde.
4. Appelle alors **le vrai P5lk existant**, donc le B7
   `guarded_close_entry` et le postclose B8/P5d/P5k. Aucun appel
   alternatif à `CloseScreen` et aucune désactivation DMA forcée.
5. Conserve une ABI native D2=0 / D3=1 ou 0 et les autres registres
   AMOS. Les failures avant délégation laissent owner, page et garde en place.

Le builder génère **uniquement en RAM** un groupe privé 263 append-only
et le stub privé 283 ; les sections publiques et les **119 signatures**
restent inchangées. Ce service n'est **pas** le véritable point d'entrée
public `Aga Screen Close`, encore sur un chemin historique 64.

## Preuves et limites

- La CI G5-P5q vérifie deux placements CPU MC68020, répétition Close,
  DIRTY/READY, BUSY, metadata stale, faux `guard_ptr`, owner étranger,
  epoch B8, libération des deux snapshots et no-op après fermeture ;
  puis reproductibilité AP20/HUNK/PC16 et comparaison de tous les tokens.
- **[CI 48274424699 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48274424699)** sur [`d58ed229`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/d58ed229244842025a417e1aa60e116ecc228b32) : **162 contrôles MC68020 P5q PASS**, plus **56 P5lk, 62 P5lm et 84 P5lo CPU PASS**, et **12 contrôles AP20/HUNK/PC16 PASS**. Candidate RAM **226856 octets** SHA256 `22d95c6ac5259c79d846b58e7a3299640d7eca17ab10ff1507492775ec7a62dc`, **284 sections**, groupe privé 263 **31016 octets**, portée PC16 max **31170**. Les **119 signatures AMOS** et tous les stubs publics restent octet pour octet inchangés. La CI confirme toujours **10 consommateurs publics 64 bloquants**.
- Réentrance : vérifier BUSY évite un cas dangereux mais **n'est pas un
  mutex**, et ne prouve pas une sérialisation des appels publics.
- Gates A intégrale publication, B Runtime/interprété AMOS,
  C véritable AMOS Compiler, D Amiga physique : **non exécutées**.
- Open public doit encore appeler **P5lm seulement après succès
  de l'ouverture B7 d'origine**, gérer le rollback, et End doit utiliser
  une sortie OS/propriétaire vérifiée avant tout nettoyage. Les dix
  chemins publics 64 restent des bloqueurs de livraison.

**Conclusion :** P5q durcit le cycle de fermeture 128 privé, sans permettre
pour autant de publier ni d'installer un moteur 128 Bobs partiellement relié.
