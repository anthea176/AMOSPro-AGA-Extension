# G5/0.15 - Col pair + Flip 128: derniers jalons source du 09/12/2026

**Autorite : main uniquement.** Ce document enregistre les jalons passes en CPU cible et les etapes append-only dont les verdicts doivent etre lus dans Actions avant toute promotion. Il ne rend AUCUNE nouvelle API publique installable.

## Derniers recus verts explicitement constates

- [G5 Limit intersection / Planes 128 CI 48417628522 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48417628522) : intersection globale+locale 70 CPU, Planes 128 selecteur prive 136 CPU ; candidate RAM 286776 octets, 340 AP20 ; SHA256 `cbfe533bffd895cec821f4eeda185b9eddaa9819a0edb6af0dd8ec273a739d7f`. AUCUN clipping B7 ni RastPort.Mask public raccorde.
- [G5 Col checked pair CI 48418670924 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48418670924) : 92 MC68020, copie atomique deux records P5d 24+24 octets, controle exact original P0f des banques et empreintes, ID 1..128 ; candidate RAM **287140 octets /340 AP20**, groupe natif339, SHA256 `2748bf1ddc1fe1e8112bdd9b5d7df7c0ac80fbf7017530d129e38f18d5c23c5d`. 653 AP20, 38 dispatchs, 119 signatures AMOS inchangees. Ce n'est PAS une collision rectangle/pixel.

## Source preparee ensuite : statut d'acceptation a relire

- [Flip modes 0..3 CI 48419085540](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48419085540) : `tools/m19_g5_015_bob_flip_128_emit.py` et test ; configuration privee des 128 orientations sur le meme proprietaire P5d et epoch B8, mode0 initial, Bob Off/On persistant dans le meme ecran ; **aucun Chip, masque ni hotspot transforme**.
- [Flip hotspot signe CI 48419678062](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48419678062) : `tools/m19_g5_015_bob_flip_hotspot_128_emit.py` et test ; formule historique P2b `HotX'=W-1-HotX`, `HotY'=H-1-HotY`, origine `X-HotX',Y-HotY'`, controle des debordements MC68020. **L'entree geometrie est fournie par l'appelant et la provenance AGBO de cette entree n'est PAS encore raccordee** ; variante d'image/masque Chip non realisee. La verification des verdicts CI et SHA HUNK exacts reste requise avant de qualifier ces deux etapes.

## Fermeture publique reste 19+1 sur 25

Restent `Aga Bob Priority`, `Aga Limit Bob`, `Aga Bob Col`, `Aga Bob Flip`, `Aga Bob Planes` dans le registre `tools/m19_g5_015_bob_public_closure.py`. Priority doit rejoindre AutoUpdate/End et vrai Open/Close ; Limit doit clipper les **pixels** et non simplement calculer un rectangle ; Planes doit agir sur les **vrais plans** du B7 Safe Blitter ; Flip exige variantes Chip et hotspot verifies; Col exige geometrie exacte + limites + Flip et collision masque au pixel.

**TOUJOURS NON INSTALLABLE** : vraie relocation source AMOS Runtime B, AMOS Compiler C, Open/End, Gate A integrale, DMA Safe/Disp/Blitter reel, et Amiga physique D restent non qualifies. Ne jamais promouvoir `dist/AMOSPro_AGA.Lib`, LAST_GOOD ou remplacer l'unique ASC/ABK. Sprite S3c reste annule. Un seul RAM builder `tools/build_m19_g5_015_bob_single_candidate_ram.py`, plafond definitif **128 Bobs MAX**, aucune autre branche.
