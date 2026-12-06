# M19 S3a.3 — P10 : lecture directe du relevé WinUAE `v`

**06/12/2026 — SOURCE ONLY / qualification CI à constater.** Continuation après [P9](M19_S3A3_P9_DMA_EVIDENCE_CONTRACT_2026-12-06.md), base `main` `fc4f1c4cd21c517b5ccac3e1c0b001aeaebbb7d4`. Pas d'activation, de modification des builders, de nouveau HUNK, d'alpha.18 ni d'écriture sur `dist/AMOSPro_AGA.Lib`, LAST_GOOD, l'ASC ou l'ABK.

## Pourquoi P10

P9 compare un reçu P3c à des événements JSON **transcrits manuellement**. Le SHA256 du journal brut, vérifié par P9, ne prouve pas l'authenticité de cette transcription. Le format réel de la commande **`v`** n'est pas ce JSON : il s'agit d'une matrice de colonnes qui affiche chaque cycle DMA avec libellé, donnée et adresse. P10 exploite cette structure pour extraire les lectures **SPR1** de l'affichage brut, sans déclarer que ces lectures ont été effectuées sur une machine réelle.

### Autorité de format

Source publique WinUAE `debug.cpp`, consultée le 06/12/2026 : [source WinUAE](https://github.com/tonioni/WinUAE/blob/master/debug.cpp), fonctions `get_record_dma_info` (~lignes 2450–2810), `decode_dma_record` (~lignes 3025–3165), commande `v` (~lignes 7430–7545).

- `decode_dma_record` écrit `Line: %03X/%03X (...) HPOS ...`, suivi de groupes de **huit lignes**. Pour chaque cycle affiché, une colonne fait **17 caractères** (`%15s` + deux espaces). Les lignes du groupe `l2`, `l3`, `l4` (indices 3/4/5) contiennent **source DMA, donnée, adresse**.
- `get_record_dma_info` étiquette les fetch sprite `SPR0`...`SPR7` avec un numéro de registre. L'adresse affichée dans `l4` est `dr->addr & 0x00ffffff`, soit **une adresse DMA de 24 bits**, pas un PC Copper. Les événements Copper (`COP-M` etc.) sont distincts.
- La commande `v` annonce elle-même **« accurate only in cycle-exact mode »**. WinUAE 6.0 a également introduit la distinction `v` (lignes Agnus) / `vv` (lignes virtuelles) ; P10 conserve les deux numéros affichés sans les interpréter comme une chronologie absolue des trames.

Ces propriétés viennent du source WinUAE. **Aucune capture concrète récente de `v` n'a été exécutée avec P10 ; la compatibilité effective du parseur avec la version WinUAE installée reste à mesurer**. Les fixtures de CI sont synthétiques, bien que conformes au format documenté.

## Livrables

- [Lecteur `tools/m19_s3a3_p10_winuae_v_dma.py`](../tools/m19_s3a3_p10_winuae_v_dma.py) : lecture des blocs `Line:` et des matrices, refus des troncatures, des colonnes ambiguës ou d'un libellé SPR1 invalide, extraction des adresses et valeurs SPR1 directement de la ligne brute. Bornes : 2 Mo de texte, 100000 lignes, 64 colonnes et huit lignes par groupe.
- [Autotests `tools/test_m19_s3a3_p10_winuae_v_dma.py`](../tools/test_m19_s3a3_p10_winuae_v_dma.py) : matrices générées uniquement en Python, cas positifs et mutations d'adresse, de source, de séparateur, de champ, de quantité et de session P3c. **Jamais présentées comme des captures WinUAE**.
- [CI P4–P10](../.github/workflows/m19-s3a3-first-low-os-bridge.yml) : contrôle Python, comparaisons SHA de source P3c/P9, régressions P4–P9 et politiques CPU/chemins.

`analyze(receipt,raws)` exige **le reçu P3c de 320 octets** déjà couvert par son validateur canonique et trois extraits bruts A/B/C. Pour chaque phase, il compare toutes les lectures DMA `SPR1` vues aux plages CHIP attendues : A rouge, B jaune et C neutre (4 Kio chacune, adresses dérivées du reçu exact, jamais codées en dur). Une lecture extérieure à la plage est **REFUSÉE**, même si une autre est conforme ; une absence de fetch pour A/B est **REFUSÉE**. Une absence de fetch en C est acceptée uniquement comme **absence dans l'échantillon**.

Le classement retourné est `P10_RAW_WINUAE_V_MATRIX_COHERENT_NOT_RETIREMENT` ; les drapeaux `safe_to_free_any_stream`, `old_stream_dma_retirement_proven`, `cycle_exact_configuration_verified`, `cross_phase_same_session_verified` et `copper_execution_verified_by_hardware` restent **false**.

### Invocation après une véritable capture instrumentée (non demandée ici)

```bash
PYTHONPATH=tools python tools/m19_s3a3_p10_winuae_v_dma.py \
  --receipt M19_P3C_RETIRE.BIN \
  --phase-a PHASE_A_WINUAE_V.txt \
  --phase-b PHASE_B_WINUAE_V.txt \
  --phase-c PHASE_C_WINUAE_V.txt
```

Le parseur ne déduit pas la version de WinUAE, JIT OFF, cycle-exact, le numéro de trame, la session, les COP1LC/Copper PC, ni la provenance véritable du texte. Il n'essaie pas de les fabriquer : ces témoins restent indispensables lors d'une campagne réelle. **Une capture `v` du débogueur est un échantillon de cycles déjà enregistrés, pas une barrière garantissant l'absence de futures lectures DMA.** Par conséquent `P2_RETIRE` reste toujours 0. Si la sortie ne correspond pas au parseur dans la version WinUAE de test, conserver le texte réel et adapter le lecteur à partir du format observé, sans changer l'extension.

## Qualification CI du 06/12/2026

[**Run 47645529864 — PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47645529864/job/146069468725), commit exact source `66749023b9bd7c803d69bf5a1988089216e0506a`. P10 **30/30** matrices synthétiques et mutations PASS ; régressions P4 64, P5 60, P6 32, P7 108, P8 152, P9 60 et P3c parseur 52 toutes PASS. Double VASM MC68020 reproductible et policy d'origine conservée. Le test ne contient **aucune acquisition WinUAE réelle P10**, aucune preuve de sûreté DMA et n'autorise aucune libération des anciens streams.

## Suite

Faire passer P10 en CI, puis préparer les garde-fous du raccord P4–P8 au root v15 et au dispatcher de production **sans intégrer une nouvelle Lib** tant que le cycle de vie Intuition/DMA, le `-206` et les Gates A/B/C correspondantes restent non qualifiés. P3a/P3b/P3c WinUAE visuels et reçus CPU PASS historiques, inutile de les refaire pour le plaisir. L'alpha.17 demeure Gate B FAIL `-206`, C/D non exécutées.
