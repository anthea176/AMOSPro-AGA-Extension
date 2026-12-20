# P3B — Quad hybride avec arène Chip réutilisée / alpha.32

20/12/2026 — Accord auteur P3B, main uniquement. Bascule alpha.32 autorisée après CI source 3/3 PASS.
Lib test active alpha.32 ; LAST_GOOD alpha.28 protégée et M21 en pause. Pas de nouvelle API ni de promotion.

## Alpha.31 : résultats 68020 cycle-exact noJIT

Originaux CRLF archivés, lib attendue déclarée dans les logs (pas mesurée
en RAM), configuration A1200 PAL 68020 14 MHz 8+128 Mio Fast indiquée
par l'auteur.
- [Runtime](evidence/LQ_A31_RUNTIME.TXT), 2318 octets,
  SHA256 4c649c8f8febf11d905ed48a5c8a24547d6fc3aeb2fe9247dacdcc5cd9ee7f4f.
- [Compiler](evidence/LQ_A31_COMPILED.TXT), 2319 octets,
  SHA256 bd10d41f71f3ab4973552b26ebd1f642898083d9abec51a6ce433c962af9873c.
- [HWARF P1 Runtime](evidence/HWARF_P1_A31_R.TXT), 1961 octets,
  SHA256 a8f385cf853c5bbf1800458e04686e9ebbd3d9926c2ae6daf688a9d24fbc042b.

B/C fonctionnelles : 576 mots, 4 swaps, deux Close, RESULT 1 ERR 0
VERDICT PASS, 4 et 8 plans. Gate D non testée.

| Phase (360 swaps, 828 faces hors clear) | A30 ticks | A31 ticks | A30 FPS | A31 FPS |
|---|---:|---:|---:|---:|
| Clear | 363 | 363 | 49,58 | 49,58 |
| Direct | 721 | 728 | 24,96 | 24,72 |
| Early | 616 | 660 | 29,22 | 27,27 |
| Fill retries | 782 | 742 | 23,01 | 24,25 |
| Swap retries | 721 | 728 | 24,96 | 24,72 |
| Combined | 606 | 646 | 29,70 | 27,86 |

P3A n'améliore pas le mode combiné (-6,2 % FPS) ; le coût par appel
d'AllocMem/FreeMem est une hypothèse, pas une mesure isolée. P3B retire
ces appels sans changer les mathématiques, le clear DMA, le fill, les
minterms, ni les fences. Pas de sélection par taille/coût ajoutée à ce
jalon : une seule variable principale à mesurer. Pas de compteurs
publics ajoutés ; les tests hôtes comptent les routes DMA et CPU.

## Conception

- Source [owner](../src/native/primitives/P3B_DBSTATE_OWNER_MC68020.s) :
  le CORE AP20 145 initial (65376 octets) contient le bloc exact
  M19_UNIT142_BLOCK_00A80_MC68020.s (286 octets). Le constructeur
  vérifie le SHA du CORE et assemble ce bloc source avant modification.
- Allocation initiale DBState : 52 octets, MEMF_PUBLIC|MEMF_CLEAR
  (48 octets historiques inchangés, nouveau LONG capacité +48 = zéro).
  Après succès des deux ScreenBuffers/ports mais avant publication
  de State+32, tentative MEMF_CHIP|MEMF_PUBLIC|MEMF_NO_EXPUNGE
  d'une arène contiguë 52 + capacité. En cas de succès, copie des 48
  octets historiques, capacité inscrite, FreeVec de l'owner initial,
  puis publication. En cas d'échec, publication de l'owner initial,
  capacité nulle, repli CPU sans refus d'ouverture. Pas d'alloc
  avant les ScreenBuffers : ne pas leur retirer de Chip.
- Capacité = 2*ceil(min(width,1024)/16)*min(height,1024) octets ;
  10240 octets à 320x256 ; maximum 131072 octets. Les plafonds
  concernent uniquement le rectangle DMA historique, pas les dimensions
  légales de l'écran ou la géométrie CPU. Aucune allocation de masque
  à chaque Quad ; la réserve se fait à l'activation du DB (pas lazy au
  premier Quad). Le DBState complet se trouve alors en Chip ; ce coût
  éventuel et la pression Chip supplémentaire sont à mesurer.
- Un seul propriétaire / FreeVec : les chemins existants libèrent
  l'owner et son masque ensemble, pas de pointeur séparé à libérer.
  Toute allocation échouée avant publication garde la voie de nettoyage
  historique. End implicite Runtime demeure une réserve ancienne ;
  fermeture explicite requise et ne pas changer de Lib avec un écran ouvert.
- Les deux patches assemblés sont à CORE+$a9c (2 octets) et +$b40
  (8 octets BSR.L/NOP) ; +$b48 reste intact (entrée idempotente DB).
  Helper append-only à +$ff60 ; 120 octets, CORE final 65496 octets.
- Le bridge privé passe à Quad la capacité DBState+48 et le masque
  DBState+52. Le noyau existant vérifie taille, alignement, TypeOfMem
  des extrémités, alias et limites DMA ; refus -> WaitBlit puis CPU
  P2 générique. Line inchangée. Aucun transfert DMA en suspens à la
  sortie ; pas d'attente supprimée. Les 1–8 plans sont préservés.
- Seuls CORE145, GROUP267 et titre changent. Les 121 noms/122 signatures,
  268 unités AP20, GetP et routes 264/266 sont inchangés. VASM MC68020
  8b85ef6eb7d257bf29a56ddc63cf2be20a317256, -Fbin -no-opt.

## Candidate et validation

206448 octets (+72 par rapport à A31) ;
SHA256 9748e1fad408aaee3e4916934485c21c63f33eb5dae08376e72c10b6a34c293c.
[Builder](../tools/build_primitives_in_memory.py) --p3b : deux constructions
identiques en RAM, A28/A29/A30/A31 exactes, AP20/PC16 vérifiés.
[Bridge Gate A](../tools/test_primitive_p3b_bridge_cpu.py) : 576 appels,
224 Quad DMA, 1..8 plans, deux dispositions AP20 modélisées, deux pages,
zéro allocation/libération par appel, canaris, repli capacité/Chip/alias,
Safe/Disp et Line.
[Owner Gate A](../tools/test_primitive_p3b_owner_cpu.py) : cycle de vie
dans le modèle 68020 : 36 cas, Aga Screen Open, Double Buffer, Screen Close et End natif réels, deux placements simulés, 7 points d'échec injectés par placement, réouverture, refus Safe/Disp puis reprise, canaris et libérations exactes. FreeVec rollback CORE+$b92 et cleanup CORE+$114. Non équivalent à une ROM ou au Compiler réel.
CI source [Gate A PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/50656747616), politique CPU [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/50656747622) et docs [PASS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/50656747626) sur 83bbe1f8, avant autorisation.

## Banc de test actif

La paire de test alpha.32 est dans dist et tests/current. Pour les essais :
redémarrage sans save state, A1200 PAL 68020 cycle-exact noJIT,
même mémoire et profil que A30/A31, nouveau Merge ASCII.

1. [LQ_ALPHA32.asc](../tests/current/LQ_ALPHA32.asc) :
   Runtime, puis nouvelle compilation AMOS Compiler. Attendus 576 mots,
   4 swaps, 2 Close, RESULT 1 ERR 0 VERDICT PASS, mêmes images. Journaux
   SYS:LQ_A32_RUNTIME.TXT et SYS:LQ_A32_COMPILED.TXT.
2. [HWARF_P1_A32.asc](../tests/proto/hwarf_cracktro/HWARF_P1_A32.asc) :
   six phases, 360 swaps chacune, 828 faces (hors clear), sans clic.
   Journal SYS:HWARF_P1_A32_R.TXT. Identité/version seulement modifiées.
   Comparer TICKS, DRAW, GAP avec le tableau A30/A31. Cible première :
   battre les 646 ticks A31, puis les 606 A30. Pas de gain FPS promis.

Gate A source/modèle n'est pas B/C : attendre les vrais journaux. D
physique non testée. LAST_GOOD alpha.28 reste protégée.
