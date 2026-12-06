# M19 S3a.3 — P9 : contrat et vérificateur de traces Copper/DMA

**06/12/2026 — SOURCE ONLY : préparation autonome, aucune exécution WinUAE P9 ni retrait mémoire.** Reprise après [P8 lecture LOF CPU](M19_S3A3_FIRST_LOW_P8_CPU_LOF_WITNESS_2026-12-06.md) et les véritables témoins P3a/P3b/P3c existants. Base `main` à l'ouverture : `54df586cc0886272808c61ada44ea7909d4268fd`. Aucun changement de branche, builders, API AP20, `dist/AMOSPro_AGA.Lib`, LAST_GOOD, ASC, ABK, tests/proto.

## Cause et objectif

La LOF CPU reconstruite n'est **pas** le programme Copper démontré comme exécuté ; `COP1LC` est une adresse de démarrage et le **PC Copper est interne**. Une lecture CPU d'un registre de destination ou une photo d'un sprite n'est pas un relevé de bus. Les documents [Hardware Manual — Copper](https://amigadev.elowar.com/read/ADCD_2.1/Hardware_Manual_guide/node0050.html) et [Copper restart](https://amigadev.elowar.com/read/ADCD_2.1/Hardware_Manual_guide/node0056.html) décrivent la distinction. Il ne faut **pas** lire naïvement `$DFF080` comme si c'était un PC de programme.

Le débogueur WinUAE documente `c` (custom), `o` (Copper), `v <vpos> <hpos> <lines>` (cycles DMA en **mode cycle-exact**) et `sp` (sprites). Référence [commandes WinUAE](https://wickedgame.info/winuae-debugger/) ; les versions/modèles pouvant changer, P9 n'interprète pas aveuglément un texte brut à format non garanti. Ne pas modifier le chipset, les COPJMP ou les DMA dans une sonde coopérative Intuition.

Le [reçu P3c réel existant](M19_S3A3_HANDOFF_P3C_NEUTRAL_DMA_2026-12-06.md) contient 320 octets : trois UCL A/B/C et trois streams Chip A/B/neutre C, deux demandes Intuition ACCEPTED. Son analyse réussie et le visuel rapporté ne donnaient pas de preuve DMA. **Particularité à préserver : LOF C peut réutiliser l'adresse LOF A** sans être le même programme. Le nombre de VBL écoulés n'est jamais une autorisation `FreeMem`.

## Livraison de l'outillage

- [Validateur source `m19_s3a3_p9_dma_evidence.py`](../tools/m19_s3a3_p9_dma_evidence.py) : vérifie la cohérence d'un **reçu P3c** avec trois phases A/B/C d'événements DMA **normalisés**, sans prétendre décoder automatiquement les logs WinUAE non standardisés. L'étiquette `normalized-winuae-debugger` est une **déclaration du producteur**, pas une certification.
- [Autotests P9](../tools/test_m19_s3a3_p9_dma_evidence.py) : génèrent uniquement une trace **SYNTHÉTIQUE**, jamais qualifiée comme un vrai log WinUAE. Vérifient l'absence de preuve de retrait, les identités, l'ordre des cycles et des trames, la paire `SPR1PTH/PTL`, les fetch DMA dans la **bonne région Chip 4 Kio** de chaque phase, l'absence de preuves quand des events manquent, les collisions de phases, provenance et modifications malveillantes.
- [Banc P3c existant](../tools/test_m19_s3a3_handoff_p3c_trace.py) : constitue l'unique contrat de décodage du reçu 320 octets. On le réutilise tel quel ; pas de copie divergent du format.
- [Workflow source P4–P9](../.github/workflows/m19-s3a3-first-low-os-bridge.yml) : contrôle `P3c --self-test`, P9 et les précédents P4–P8. La politique CPU reste contrôlée.

## Format JSON des observations normalisées

Top-level **exact** : `format`, `provenance`, `identity`, `phases`. Le `format` vaut `M19_S3A3_P9_DMA_EVIDENCE_V1`. Une `provenance` comporte `producer` (`normalized-winuae-debugger` ou `synthetic-fixture`), `session_id` unique, `chipset=AGA`, `cycle_exact=true`, `jit=false`, `raw_log_sha256` exact du fichier brut indépendant. L'`identity` contient ce même `session_id` et le `receipt_sha256` des 320 octets **de la même session**.

Chaque phase contient exactement `phase` (A/B/C), `ucl`, `cpu_lof`, `cop1lc`, `events`. Les pointeurs `0xXXXXXXXX` sont lus dans le reçu courant ; le modèle conservateur exige `COP1LC == cpu_lof` et **refuse** les situations d'indirection non modélisées. `events` est une liste chronologique, au plus 2048 entrées, avec les clés exactes `cycle`, `frame`, `source`, `kind`, `reg`, `value`, `pc`, `address`, `channel`.

`kind=copper_move` : `source=v`, `reg=SPR1PTH` ou `SPR1PTL`, `pc` dans le programme LOF (adresse rapportée par le **débogueur**, pas lue par le CPU). `kind=sprite_fetch` : `source=v`, `channel=1`, `address` de la transaction DMA. Le parseur exige que les écritures précèdent le fetch et reconstituent le bon pointeur du sprite pour A/B/C. A et B nécessitent au moins un fetch ; C peut présenter un fetch vers le stream neutre **ou aucun fetch dans la fenêtre échantillonnée**. Une absence ponctuelle de fetch en C **ne démontre jamais la fin de toutes les références futures**.

Le fichier brut est conservé inchangé ; P9 vérifie son SHA256 mais **ne prouve pas** que les événements normalisés sont réellement extraits de ses lignes. Une validation manuelle indépendante et des traces WinUAE originales restent nécessaires. `raw_log_bound_by_sha256=true` ne doit pas être lu comme une preuve physique.

## Invocation après acquisition réelle (aucun lancement requis aujourd'hui)

```bash
python tools/m19_s3a3_p9_dma_evidence.py \
  --receipt M19_P3C_RETIRE.BIN \
  --raw-log P3C_WINUAE_DEBUGGER_BRUT.txt \
  --trace P3C_P9_NORMALISE.json
```

Le validateur rejette les couples de sessions différents, le cycle-exact désactivé, le JIT actif, les fetch avant chargement du pointeur, les accès DMA à l'autre stream et les faux CEND indirects. Même lorsque la structure est cohérente, son verdict est **`NORMALIZED_TRACE_COHERENT_NOT_DMA_RETIREMENT`** et **`safe_to_free_any_stream=false`**. Les sorties ne constituent pas une Gate B/C/D.

Pour l'instant, les sources et tests CI n'ont pas accès au nouveau relevé du débogueur. **Ne pas réexécuter P3c simplement pour remplir ce dossier sans une campagne instrumentée décidée** : son visuel et son reçu CPU ont déjà été vérifiés. La vraie capture sera un jalon distinct, associée à un hash et à la version exacte de WinUAE, AGA PAL, JIT OFF et cycle-exact.


## CI réellement obtenue (06/12/2026)

[**Run 47644898865 — PASS**](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47644898865/job/146067459173) sur source `c2fff85f0a1329460593d51b13f066c6e83e80c9`. Le validateur P9 est validé par **60/60 cas de source SYNTHÉTIQUE**, en complément des **52/52 autotests P3c** du parseur canonique 320 octets. Non-régression sur même commit : P4 64/64, P5 60/60, P6 32/32, P7 108/108, P8 152/152, double VASM MC68020 identique. [Politique CPU et chemins PASS 47644898920](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/47644898920). Aucune trace WinUAE de DMA n'a été fournie ni exécutée pour P9 ; la réussite CI ne change pas `safe_to_free_any_stream=false`. La CI historique P12 distincte ne fait pas partie de cette preuve et conserve son blocage connu sur la garde de diff des sondes P3 antérieures.

## Limites et prochaine action sans intervention utilisateur

Le validateur borne et compare des **déclarations** de traces normalisées ; il ne sait pas certifier un fetch matériel réel sans l'original brut et ne saurait garantir un retrait DMA. Côté sources, un contrôleur strict et reproductible peut déjà être qualifié en CI. **P2_RETIRE et P5_RETIRE restent =0** ; aucune source P9 ne les active.

Suite technique : déterminer comment obtenir une trace brute reproductible/horodatée en conservant une session identifiée, puis rapprocher l'affichage OS et la lecture DMA effective avant de préparer la Gate A de la prochaine intégration. Le refus Runtime alpha.17 `-206` et les Gates C/D non exécutées restent inchangés.
