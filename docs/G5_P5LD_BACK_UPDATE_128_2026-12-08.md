# G5-P5l-c2a — P2d Back Update/Clear 128 Bobs sur les deux pages B8

**08/12/2026 — main, MC68020/68EC020+. Code prive lie dans une candidate AP20 en RAM. Aucune commande publique, Lib installee, LAST_GOOD ou ASC/ABK ne change.**

## Sources, architecture et fonctionnalites

- [Emitter MC68020 P5l-c2a](../tools/m19_g5_p5ld_back_update_128_emit.py), [banc CPU deux pages](../tools/test_m19_g5_p5ld_back_update_128_cpu.py), [builder RAM AP20](../tools/build_m19_g5_p5ld_ap20_128_private_in_memory.py), [test HUNK/V2/PC16](../tools/test_m19_g5_p5ld_ap20_private_link.py), [workflow CI](../.github/workflows/m19-g5-p5ld-128-back-update.yml).
- **Provenance :** prefixe P5l-c1 exact (source Git blob **3fbf04147afe10e3720917ff64a8d7cfc24ed055**, refuse en cas de drift). Emission append-only apres P5l-c1, utilisant l'UNIQUE table P5d/P0f de 128 enregistrements (24o/record + 16o/stamp), le vrai AGBO P5h, le vrai painter P5k/P5i/B7 et le B8 Safe/WaitBlit original.
- **Une seule entree privee** P5ld P2d Update Back 128, sans argument AMOS utilisateur et sans nouveau token : scan des 128 Bobs, validation **P5h de toutes les banques/images actives avant tout pixel**, allocation paresseuse des deux snapshots B8 si necessaire.
- Si le fond de la page physique non affichee est inconnu, **capture initiale une seule fois**, sans ecraser un snapshot ancien. Si son fond est deja valide, **restauration Safe** de la page avant tout nouveau dessin, effacant exactement l'ancienne position du Bob.
- Bobs actifs : **Draw complet 128** par le vrai P5i/B7, READY exige sur succes, **aucun Swap implicite**. Plus aucun Bob actif : restauration du fond si valide, sans Draw et B5 IDLE ; le Swap source-pinne original demeure une action separee.
- Erreur lors/apres une restauration potentiellement partielle ou un Draw : recours au callback B7 verifie pour **latcher DIRTY** lorsque le contexte ecran reste valide, et refuser le Swap de cette trame. Ne pas traiter cela comme preuve d'un DMA physique termine.
- Selection DBState/front et geometrie **reelle** des BitMaps avec TypeOfMem debut/fin DB et gardes owner/epoch/Screen/BitMaps et B5. **Aucune nouvelle limite 320×256×8.** Le banc verifie aussi quatre plans/32 lignes/BPR10 sans lancer le painter huit plans sur une image incompatible.

## Validation executee

**[CI G5-P5l-c2a 48141008388 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48141008388)** sur [commit 80aec7a](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/80aec7a59c2bfd7400559a27e19a9a4da4a93d8a) :
- **104 controles natifs MC68020 P5l-c2a PASS**, deux placements (interpreted/compiled **SIMULES**). Bob 128, pixel exact sur les deux pages, deplacement sans trace, Off/retour au decor, snapshots immuables, Swap source original separe, DIRTY sur echec Safe, refus de Swap apres echec, rejet d'une banque invalide AVANT premiere capture, proprietaire etranger et geometrie differente.
- **96 controles P5l-c1 + 106 controles P5l-b PASS**. L'audit des 10 anciens consommateurs 64-only est EXPECTED : **BLOCKED_PUBLIC_128** ; pas de contournement.
- **12 controles AP20/HUNK/V2/PC16 PASS** sur le **binaire en RAM** : **217228 octets SHA256 640e93bf6c168e972448cbd2f81cf710b7797d054a6534f13311fe4e2625285f** ; **272 sections**, groupe natif **263 = 21512 octets**, PC16 maximal **21570**. La section 263 preserve tous les anciens octets source en prefixe, sections 0..262 intactes et anciens stubs prives 264..270 byte-exacts, nouveau stub prive **271** uniquement. **118 noms/119 signatures AMOS inchanges**.
- Lib alpha.14 et LAST_GOOD : identites binaires protegees ; ASC SPRITE_PUBLIC, ABK, tests/passed et archives conserves.
- Correctif ABI requis et teste : le helper interne P5lc reutilise A4 ; P5ld restaure sa trame locale a partir du SP apres ce helper, sans modifier P5lc/B8/B7.

## Limites, securite, suite

- P5l-c2a **n'est PAS une commande Aga Bob Update publique** : la vraie API AMOS Auto Update/Swap/Clear n'est pas redirigee, aucun nouveau hook Close/End public. Le Swap doit rester garde ; les sorties B5 READY/IDLE/DIRTY sont testees mais **la quiescence physique DMA, SafePort OS reel et fermeture sans fuite ne sont pas prouvees**.
- **P1e Bank Edit reste seulement en preflight 128 lecture seule**. Il manque la vraie transaction AMOS (validation du remplacement, node/cache Chip, nouvelle generation et mise a jour atomique des 128 stamps P0f).
- **Suite P5l-c2b :** verifier et migrer l'edition P1e reelle sur P5d/P0f, integrer le mode public P2d Update/Clear avec garde Swap, puis Close/End postquiescence, Gate A integrale et un seul futur ASC Runtime B + vrai Compiler C lorsque l'auteur autorisera une Lib candidate. **Gates A integrale/B/C/D : NON EXECUTEES** pour ce jalon ; pas de campagne manuelle demandee.

Cette candidate RAM n'est pas installable ou promue a ce stade.
