# M19 — essai OS Copper (sans remplacer la Lib AMOS)

**Prototype indépendant 68020 / AmigaOS V39+** destiné à répondre au défaut Runtime `-206` de la première publication exclusive alpha.17. **Ce n'est pas encore une nouvelle version AGA de l'extension.**

**Programme C effectivement compilé avec VBCC et NDK 3.9 : [CI PASS 47657476502](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47657476502).** Exécutable Amiga HUNK **5 736 octets**, SHA256 `464eb996626381f75ef9651fd69d1969aa33385f6375886ef76cbab849b80b21`. Image du compilateur isolé épinglée à `sha256:16b72fcdecd8f7f4da9d9e66695f3f0b5b3eb1a00f05ea46e7f06727188020b9`. Aucun changement de toolchain pour la Lib AGA.

## Statut documentaire : prototype conservé, essai manuel retiré

**Décision explicite de l'auteur (06/12/2026) : NE PLUS proposer ni demander
l'exécution de ce prototype sous WinUAE, ni réclamer de capture, journal,
confirmation ou relance.** Cette instruction remplace les anciennes étapes
manuelles qui figuraient ici. Ne pas les réintroduire sous une autre forme
dans la reprise du projet. Aucune action n'est attendue de l'auteur pour
ce prototype.

La compilation VBCC/NDK39 et les bancs CPU constituent uniquement des
preuves de construction et de simulation. Il n'existe toujours aucune
preuve d'exécution de ce prototype sous WinUAE, aucune Gate B/C/D AMOS
et aucune preuve de sûreté de la retraite DMA.

Le code C et le binaire historique restent conservés à titre de référence
pour l'analyse native. Poursuivre les contrôles automatisables et l'audit
du vrai chemin AMOS/AP20, sans remplacer la Lib de travail, LAST_GOOD,
les ASC/ABK ni les sources validées.

## Périmètre de la livraison

[CI native](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47656686272) : **30 cas CPU PASS**, double VASM épinglé MC68020, checks de fichiers protégés. **La compilation du C est désormais PASS** (CI distincte ci-dessus). Le rendu WinUAE, les Gates B/C/D et la qualification mémoire/DMA restent **non exécutés**.

Aucun nouvel ASC actif, aucune Lib installable, aucun changement de `LAST_GOOD`, aucun artefact de release.
