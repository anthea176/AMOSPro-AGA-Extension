# M19 S3a.3 — P8 : lecture stricte de la LOF fusionnée (CPU seulement)

**06/12/2026 — SOURCE ONLY / CI à constater.** Travail après [P7](M19_S3A3_FIRST_LOW_P7_DETACHED_CANCEL_2026-12-06.md), autorisé par « continu ». Base main `6013d6b34d05bb612a03fd36d7e52a1f6da65f7d`. **Aucun nouveau binaire AP20, ASC ni LAST_GOOD.** L'alpha.17 reste en Gate B FAIL `-206`.

## Question discriminante

`P2_OS=1` signifie seulement que `MakeScreen` puis `RethinkDisplay` ont accepté la demande Intuition. `P2_OBSERVE` valide des témoins fournis de l'extérieur mais **ne lit pas** la liste Copper fusionnée. P8 ajoute un contrôle déterministe et strict sur les **dernières écritures** SPR0PTH/PTL et SPR1PTH/PTL d'une *capture CPU* du programme brut `LOF`. Il ne prend aucun risque DMA.

## Sources de la structure et du modèle

- NDK39 [`graphics/gfxbase.h`](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node0612.html) : `GfxBase->ActiView` à +34, `LOFlist` à +50 et `SHFlist` à +54. `LOFlist` est `UWORD*` vers le **programme matériel brut**, ce n'est pas `struct cprlist*`.
- NDK39 [`graphics/view.h`](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_3._guide/node05ED.html) : `View.LOFCprList` à +4 (pointeur vers structure), `View.SHFCprList` à +8, `ViewPort.UCopIns` à +20.
- NDK39 [`graphics/copper.i`](https://amigadev.elowar.com/read/ADCD_2.1/Includes_and_Autodocs_2._guide/node00B1.html) : `cprlist.Next` à +0, `start` à +4 et `MaxCount` à +8 (nombre de commandes, `WORD`). Distinction `CopList`, `UCopList`, `cprlist` obligatoire.
- [Intuition Classic Screens](https://wiki.amigaos.net/wiki/Classic_Intuition_Screens) : `MakeScreen` puis `RethinkDisplay` passe par `MrgCop` et `LoadView`. [Classic Graphics Primitives](https://wiki.amigaos.net/wiki/Classic_Graphics_Primitives#User_Copper_Lists) : les commandes `UCopIns` sont fusionnées aux instructions du display. Ces opérations ne constituent pas une barrière prouvée du **dernier fetch DMA** d'une génération antérieure.
- Source locale inchangée [P2](../src/native/m19_s3/M19_S3A3_HANDOFF_P2_MC68020.s) blob `9f832fdec3d25b79dd1e5baf8c0f9981cdd88ed6`, [P7](../src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s) blob `cffe141671baef6ae2ee16d6f959a6061d1eb490`. Assemblage VASM cible MC68020, sans mutation du builder de production.

## Ce que P8 vérifie

[Source native P8](../src/native/m19_s3/M19_S3A3_FIRST_LOW_LOF_WITNESS_MC68020.s), enveloppe exacte P7/P5/P4/P2, entrée privée `P8_VERIFY(A0=root,A1=capture)` +0 ; les autres entrées se décalent : P7 +4, P5_PREPARE +8, P5_REQUEST +12, P5_RETIRE +16.

1. Un root v15 correctement identifié, un reçu P5 `SENT` et un contexte P2 `REQUESTED`, toujours `HELD=1`. Une génération `HELD` ou `QUARANTINE` ne peut pas devenir valide.
2. Les identités `Screen/ViewPort`, `UCopIns=B` dans le ViewPort, `ActiView`, la nouvelle `GfxBase.LOFLIST` distincte de l'ancienne, `View.LOFCprList->start = GfxBase.LOFLIST`. Pour **ce prototype non entrelacé**, `SHF=0` et `cprlist.Next=0` ; une chaîne ou l'entrelacement ne sont pas déclarés compatibles par défaut.
3. Une capture contiguë explicitement apportée par le caller, en mémoire, avec en-tête de 48 octets (magie `P8LF`, epoch, identité, LOF, SHF, paire BACK, longueur, origine, réservé) et au plus **2048 paires de mots Copper**. Le contrôle `TypeOfMem` sur les bornes n'est pas une preuve d'allocation ou de non-concurrence.
4. Un terminator `$FFFF,$FFFE` **exactement en fin de copie**. Les quatre dernières valeurs écrites par des `MOVE` Copper réels vers `$0120/$0122/$0124/$0126` doivent correspondre à la nouvelle paire CHIP `BACK`. Les valeurs système placées avant sont acceptées ; tout override ultérieur rend le verdict 0. Un `WAIT/SKIP` ou des MOVEs vers d'autres registres ne sont pas pris comme preuve.

| Verdict P8 | Interprétation et effet |
|---|---|
| `1` | Contenu LOF CPU cohérent avec la paire B, **sans effet de publication**, pas de FreeMem |
| `0` | Pas encore de contenu observable, LOF inchangée ou quatre MOVEs absents/différents ; garder les deux générations |
| `-211` | Capture/identités incohérentes après demande : P5 `HELD`, contexte P2 `QUARANTINE`, aucune libération |

**Limitation fondamentale :** la copie est *fournie* par l'appelant. Un fichier arbitraire reproduisant les valeurs attendues peut obtenir 1. P8 ne prouve **pas** que le programme venait d'un snapshot effectivement pris sur l'Amiga ni que le Copper l'a exécuté. La vérification matérielle est indépendante (même session, Copper PC, registres effectifs, fetch sprite, retrait après bascule). Le changement du pointeur LOF côté CPU n'est pas une barrière DMA.

## Tests

[Banc CPU P8](../tools/test_m19_s3a3_first_low_lof_witness_cpu.py) : deux relocations, deux fronts, succès, attente avant demande, snapshots falsifiés ou incohérents, compte invalide, CEND anticipé ou absent, absence d'un MOVE, override ultérieur, View/LOF/SHF/VP inadéquats. Contrôles de stack/ABI, aucune écriture LOF ou Chip, pas de libération, hard-stop P5_RETIRE=0. [Workflow](../.github/workflows/m19-s3a3-first-low-os-bridge.yml) épingle VASM et les sources parents.

**[CI P4–P8 47643248884 — PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47643248884/job/146062215938)** sur source `8e2c63ac476762d375c4771aa31443c37bad4023`. Le même VASM épinglé MC68020 a produit **deux assemblages plats identiques** : 3486 octets, SHA256 `34afa392d7976411a926a95c4f7c1b40018a0e70da81051c9ebc8d2b35b2a116`. **152/152 scénarios CPU P8 PASS** (38 situations × 2 relocations × 2 fronts), dont programme absent, neuf erreurs d'en-tête, surécriture tardive, erreur CEND, GfxBase/LOF/SHF, chaîne et dépassements de compte. Les régressions P4 64/64, P5 60/60, P6 32/32, P7 108/108 PASS sur le même commit. [Politique CPU/chemins PASS 47643248861](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47643248861) et [docs/API PASS 47643248890](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47643248890). Le workflow historique P12 [47643248950 FAIL](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47643248950) reste bloqué par la garde de diff des sondes P3 antérieures ; aucune modification de tests/proto dans P8. Ceci ne valide aucune exécution WinUAE de P8, ni le matériel Copper/DMA. P4 CPU64, P5 CPU60, P6 CPU32, P7 CPU108 PASS historiques. Gate B alpha.17 FAIL `-206`; Gates C/D non faites ; aucune alpha.18.

## Suite

P9 : construire un **témoin d'acquisition** réplicable sur WinUAE / Amiga (même session, timestamps et captures brutes de `ActiView`, LOF/SHF, `View.LOFCprList`, `COP1LC`, Copper PC, `SPR1PT` et éventuelle DMA fetch trace). Corréler un programme généré et un programme réellement exécuté avant de discuter du retrait DMA, puis seulement intégration source AP20 et Gate A intégrale. Aucune hypothèse de retraite après un ou deux VBL, aucun appel matériel risquant la mainmise Intuition, aucun nouveau test WinUAE imposé à ce stade.
