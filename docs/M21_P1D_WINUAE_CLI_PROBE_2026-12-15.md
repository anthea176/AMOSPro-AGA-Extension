# M21-P1d — sondes AmigaOS CLI pour WinUAE : scan et mire Dual Playfield

**Reçu de build P1d :** [CI MC68020 PASS — 49619512310](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49619512310) · [télécharger M21SCAN + M21VIEW](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49619512310/artifacts/16917763369) (artefact de CI conservé 14 jours). **M21SCAN 1 928 octets**, SHA256 `e7e2a2e78a349119ced49fdca4f8a3de6216c54ba705c61609db78aee271398d` ; **M21VIEW 5 416 octets**, SHA256 `cd9053d7d330cda26c9a2fbca84e4c91a8e76264f50064adde3dae09248be48e`. Deux constructions VASM identiques par variante. Code/test GitHub conservés après expiration de l'artefact ; **WinUAE réel non exécuté dans la CI**.

**15/12/2026 — deux exécutables HUNK de test construits en CI, runtime AmigaOS/WinUAE à effectuer.** Autorisation auteur « ok allons y » après M21-P1c. Dépôt `anthea176/AMOSPro-AGA-Extension`, branche **`main` uniquement**. Aucune nouvelle commande AMOS, aucun AP20, aucun changement de `dist/`, `LAST_GOOD`, `tests/current/` ou banque. Ce ne sont **pas des bibliothèques**, mais des programmes CLI indépendants.

## 1. Livrables et provenance

- Source maître [`src/native/m21/M21_P1D_OS_CLI_MC68020.s`](../src/native/m21/M21_P1D_OS_CLI_MC68020.s), marqueur `AGA_NATIVE_MIN_CPU: MC68020`.
- Variantes **M21SCAN** (scan lecture seule) et **M21VIEW** (essai visuel volontaire), construites par la [CI source/CPU M21](../.github/workflows/m21-p1a-native-gate-a.yml) depuis les trois modules natives autoritatives déjà testées : [P1a](../src/native/m21/M21_P1A_DPF_MODE_SCAN_MC68020.s), [P1b](../src/native/m21/M21_P1B_DPF_PREPARE_MC68020.s), [P1c](../src/native/m21/M21_P1C_DPF_ATTACH_MC68020.s).
- Même VASM épinglé `8b85ef6eb7d257bf29a56ddc63cf2be20a317256` que les Gates précédentes ; `-m68020 -no-opt -nosym -Fhunkexe`. Deux assemblages de chaque variante sont comparés octet par octet. La CI analyse les en-têtes et marqueurs HUNK, puis publie les **deux seuls exécutables CLI** comme artefact GitHub Actions `m21-amigaos-cli-hunk-probes` (sans `.Lib`, `.ASC`, ZIP de distribution ni installation).
- Le binaire historique `0.15.0-alpha.28` reste identique à `LAST_GOOD` : 203680 octets, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`, Git blob `99d6dd029f828e66bc14088e746a89d5f2405015`. ASC actif : Git blob `d034ca90b18a6f3ba3dcc37462818ca7974086b1`.

**Preuve obtenue :** VASM produit des fichiers HUNK au format directement exécutable par AmigaOS. C'est une preuve de compilation et de packaging, **pas** une preuve de fonctionnement sous une véritable ROM AmigaOS, d'affichage, de DMA, de WinUAE, de Gates B/C AMOS ou de matériel.

## 2. Cible d'essai contrôlée

- **WinUAE** avec configuration de test jetable ou snapshot : machine A1200/AGA, **CPU 68020**, JIT désactivé ; ROM/Workbench/AmigaOS 3.1 ou 3.2 ; mémoire Chip au moins 2 Mio. Noter version de WinUAE, ROM, RAM Chip/Fast, PAL/NTSC, CPU et statut JIT dans le rapport.
- **Cli/Shell AmigaDOS**, pas un double-clic Workbench : ces HUNK n'ont pas de démarrage Workbench ni d'interface de fenêtres.
- Le test visuel est une expérience native utilisant des champs `ViewPort/RasInfo` en mode historique. **Utiliser une configuration de test sauvegardée, pas un environnement de production non sauvegardé**. Ne pas interrompre le programme visuel avec CTRL-C, Break ou Kill pendant que l'écran est possédé par M21.

## 3. Lancement pas à pas

1. Télécharger l'artefact `m21-amigaos-cli-hunk-probes` dans le dernier run **PASS** de la [CI native M21](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/workflows/m21-p1a-native-gate-a.yml). Extraire les fichiers **`M21SCAN`** et **`M21VIEW`** ; les placer dans un dossier hôte monté par WinUAE, exemple `DH1:M21/`. Ce dossier est un exemple : adapter à votre configuration sans remplacer de Lib.
2. Ouvrir un Shell. Si nécessaire, autoriser l'exécution :
   
   ```amigados
   Protect DH1:M21/M21SCAN +e
   Protect DH1:M21/M21VIEW +e
   ```

3. **Premier essai : inventaire uniquement.** Aucun écran supplémentaire n'est créé :
   
   ```amigados
   DH1:M21/M21SCAN >RAM:M21_SCAN.TXT
   Type RAM:M21_SCAN.TXT
   ```

   Journal attendu (valeurs illustratives **non observées**) :
   
   ```text
   M21-P1d AmigaOS CLI native 68020; P1a ModeID inventory
   SCAN COUNT=$00000001 VISITED=$00000024 STATUS=$00000000
   MODE=$00000400 FLAGS=$00000002 MAXDEPTH=$00000006
   ```

   Les valeurs réelles dépendent de la Display Database. `STATUS=00000000` = inventaire achevé ; `00000001` = table de 64 pleine ; `00000002` = limite de 1024 IDs ; `FFFFFFFF/FFFFFFFE` = refus d'arguments/de graphics.library. Le programme conserve les ModeID complets **32 bits**, y compris les modes AGA dont le mot haut n'est pas nul.

4. **Second essai (volontaire)** : après avoir sauvegardé la configuration WinUAE et vérifié que `M21SCAN` a réellement listé **`MODE=$00000400`** avec `MAXDEPTH` au moins 2, lancer :
   
   ```amigados
   DH1:M21/M21VIEW >RAM:M21_VIEW.TXT
   Type RAM:M21_VIEW.TXT
   ```

   `M21VIEW` vérifie encore lui-même l'existence de ce mode. Si absent, il affiche `NO LEGACY $00000400 MODE: visual test SKIPPED` et n'ouvre aucun écran.

5. Sur succès, une fenêtre vidéo de **320×200 pixels** (PF1, 1 plan) et un second bitmap alloué **352×224 pixels** (PF2, 1 plan, stride propre) doivent être présentés pendant **10 s** : bandes binaires `$55` sur PF1 et `$F0` sur PF2. Les deux couleurs attendues **si la ColorMap le permet** sont PF1 magenta, PF2 cyan, avec transparence du pen 0 de PF2. Observer la superposition, le comportement de la souris, la stabilité et le retour au Workbench.
6. Relever les messages `PREPARE`, `ATTACH`, `VISUAL`, `DETACH`, `CLOSE`, `CLEAN`. Le résultat de chaque étape est écrit `RESULT=$XXXXXXXX REASON=$XXXXXXXX`. `RESULT=$00000001` indique l'acceptation de l'étape par la routine, **pas** une preuve visuelle. Vérifier après fermeture que l'écran a disparu, que le Shell fonctionne et, via la commande `Avail` si disponible, l'absence de fuite Chip/Fast évidente. Répéter 3 fois **seulement après une première fermeture propre**.

### Protection de la ColorMap

`M21VIEW` lit `ViewPort.ColorMap` et son `ColorMap.Count` ; il ne charge les pens 0,1,8,9 via `LoadRGB32` que si **Count ≥ 10**. Sinon, message `PALETTE SKIP` : les deux motifs restent construits mais les couleurs de PF2 **ne sont pas garanties**, et ce test ne peut pas qualifier la palette. Le programme ne remplace jamais la `ColorMap` possédée par Intuition.

### Arrêt d'urgence après reconstruction incertaine

En cas de `RESULT=$FFFFFF2D` (−211), d'échec de rollback ou du message **`UNSAFE RETIRE`**, M21VIEW **conserve le processus et ses données chargés** dans une boucle `DOS.Delay`, sans libérer écran, bitmap ou bibliothèque. **Ne pas CTRL-C/Break/Kill : réinitialiser WinUAE depuis le snapshot**. Cette conservation est délibérée pour ne pas rendre pendants les pointeurs Copper/OS vers des données déchargées. Ne pas conclure à une fermeture normale.

## 4. Ce que ce test doit trancher

| Question | Critère favorable | Si échec |
| --- | --- | --- |
| AmigaOS annonce un DPF legacy | `MODE=$00000400` dans M21SCAN | Aucun DPF forcé : fournir la liste des ModeID et stopper l'essai visuel |
| Préparation des deux BitMaps | `PREPARE RESULT=$00000001` avec PF2 effectivement indépendant | Conserver journal/code d'erreur, ne pas rattacher |
| Liaison d'écran coopérative | `ATTACH RESULT=$00000001` **et deux motifs réellement visibles** | Ne pas assimiler `RESULT=1` à un succès matériel |
| Couleurs/transparence | PF1 et PF2 distinguables, pen0 de PF2 transparent, absence de scintillement | Examiner ColorMap/VideoControl/ordre PF avant tout 4+4 |
| Retrait/fermeture | `DETACH` et `CLOSE RESULT=1`, `CLEAN`, retour normal Shell/Workbench | Garder ressources et analyse OS, ne pas libérer à chaud |
| Répétitions | Trois ouvertures/fermetures sans Guru ni fuite Chip/Fast manifeste | Échec Gate natif ; ne pas intégrer AP20 |

**Désactivé intentionnellement** : modes AGA étendus, 4+4 plans, double buffering, sprites, Bobs, IFF, C2P, ouverture AMOS, palette PFBA configurée, allocation de canaux matériels, takeover Copper. L'objectif actuel est **d'obtenir un premier résultat réel OS sur un mode DPF historique** avec retour sûr.

## 5. Références primaires et limites

- [Manuel Intuition — exemple officiel de conversion Dual Playfield](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens) : exige un mode DPF compatible, conserve un écran Intuition et refuse dans l'exemple les ModeID avec mot haut non nul. **Ne démontre pas** les modes AGA 4+4.
- [NDK `graphics/view.h` V39 — `ViewPort`, `ColorMap.Count`, `RasInfo`](https://d0.se/include/graphics/view.h), [GetBitMapAttr V39](https://d0.se/autodocs/graphics.library/GetBitMapAttr), [LoadRGB32 V39](https://d0.se/autodocs/graphics.library/LoadRGB32) : attributs, nombre de pens et registres de couleur. L'ownership exact reste à vérifier sur la ROM d'essai.
- [AmigaDOS LVO/Delay](https://d0.se/autodocs/dos.library) : `Write` −48 (D1/D2/D3), `Output` −60, `Delay` −198 (D1 ticks, 50 Hz).
- [VASM — HUNK executable](https://sun.hasenbraten.de/vasm/index.php?view=tutorial) : `-Fhunkexe`, outil existant du dépôt ; pas de nouveau linker ni changement de toolchain.

## 6. Informations à retourner pour trancher P1e

Fournir le contenu **complet** de `RAM:M21_SCAN.TXT` et `RAM:M21_VIEW.TXT` si exécuté, ainsi qu'une capture du motif visible. Ajouter les paramètres WinUAE/ROM/CPU/AGA/JIT. Le journal de M21SCAN est utile même lorsque aucun DPF historique n'est disponible. **Aucune preuve de WinUAE n'est annoncée avant réception/examen de ces traces et observations.**
