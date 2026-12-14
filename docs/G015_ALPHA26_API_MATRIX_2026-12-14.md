# Alpha.26 — matrice API exacte, 14 décembre 2026

Inventaire de la Lib active (Git blob `ed7060b0afdd92f74a4be5aa4cce181f7c5baa44`, 201184 octets, SHA256 `3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be`). 119 noms, **120 signatures**, 260 unités AP20. Lecture des tokens et relais RBSR effectifs : entrée, groupe et offset absolu dans le groupe (dispatcher V2 de 34 octets inclus). Aucun code moteur, binaire ou ASC changé.

## Lecture

- **A** : exécution CPU d'une route publique exacte, preuve ciblée PASS. **S** : corps natif source-authentifié identique à la route active, CPU ciblé PASS ; ne pas assimiler à l'exécution intégrale du relais dans tous les cas.
- **P** : matrice lancée, résultat intégral non acquis ; des jobs individuels peuvent être verts. **R** : preuve CPU ciblée résiduelle à consolider, pas un FAIL. **D** : diagnostic historique sans contrat fonctionnel de jeu, à documenter séparément.
- Toutes les preuves CPU utilisent MC68020 et des services AMOS/Exec/Gfx/DOS/Intuition ou SDK modélisés selon le banc. Elles ne constituent ni Gate A globale, ni B/C/D réelles. Un statut A/S ne signifie pas que tous les arguments, profondeurs et interactions sont testés.
- ASC = nom référencé lexicalement (strings/commentaires exclus, 28 noms), **pas** preuve par signature ni par branche exécutée. Voir [B/C existante](M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md). Les deux formes Sprite partagent cette indication de nom.

## Résumé au relevé

| Famille | Noms | Signatures | A | S | P | R | D |
|---|---:|---:|---:|---:|---:|---:|---:|
| G1 | 48 | 48 | 46 | 0 | 0 | 0 | 2 |
| G2 | 8 | 8 | 1 | 7 | 0 | 0 | 0 |
| G3 | 7 | 7 | 1 | 6 | 0 | 0 | 0 |
| G4 | 19 | 20 | 19 | 1 | 0 | 0 | 0 |
| G5 | 30 | 30 | 26 | 4 | 0 | 0 | 0 |
| G6 | 7 | 7 | 7 | 0 | 0 | 0 | 0 |
| Total | 119 | 120 | 100 | 18 | 0 | 0 | 2 |

**118/120 signatures** ont une preuve CPU ciblée recensée (A/S) ; **117/119 noms** avec toutes leurs signatures A/S. Les autres ne sont pas déclarées en échec.

## Références de preuve

- G14 : [CI 49381605848](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49381605848).
- G12 : [CI 49379661286](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49379661286).
- GEO : [CI 49383876222](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49383876222).
- PAL : [CI 49384463050](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49384463050).
- IO : [CI 49388428648](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49388428648).
- IO2 : [CI 49395196467](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49395196467), 6/6 PASS, 762 cas nouveaux Detect/Wait/Pic Info.
- RES : [CI 49394821337](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49394821337), quatre jobs AGBO PASS, Sprite5 runtime PASS, direct PASS.
- G23 : [CI 49377157414](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49377157414).
- IMG : [CI 49391567353](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49391567353).
- MIX : [CI 49388998147](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49388998147).
- P2F : [CI 49237120894](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49237120894).
- SPR : [CI 49384115555](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49384115555) (capture/largeurs vertes ; voir aussi [G14](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49381605848)).
- BANK : [CI 49390977149](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49390977149).
- PLAY : [CI 49388998161](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49388998161).
- COP : [CI 49391922771](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49391922771).

## Détail par signature

### G1

| Commande | Signature brute | Entrée | Groupe + offset | CPU | Preuve | ASC | Remarque |
|---|---|---:|---|---|---|---|---|
| Aga Probe | `I` | 6 | 145+0x2b2 | **D** | — | — | Diagnostic : hors scénario fonctionnel normal. |
| Aga Detect | `0` | 8 | 145+0x2c2 | **A** | IO2 | oui | Deux placements CPU exacts ; aucun nouveau B/C. |
| Aga Demo | `0` | 10 | 145+0x322 | **D** | — | — | Diagnostic : hors scénario fonctionnel normal. |
| Aga Screen Open | `00,0,0,0` | 12 | 145+0xf4e2 | **A** | G14 | oui |  |
| Aga Screen Pattern | `I` | 14 | 145+0x764 | **A** | G12 | — |  |
| Aga Screen Close | `I` | 228 | 248+0x792a | **A** | G14 | oui |  |
| Aga Wait Vbl | `I` | 16 | 145+0xa62 | **A** | IO2 | oui | Deux placements CPU exacts ; aucun nouveau B/C. |
| Aga Double Buffer | `0` | 18 | 145+0xa80 | **A** | G14 | oui |  |
| Aga Swap | `0` | 227 | 248+0xbdb6 | **A** | G14 | oui |  |
| Aga Back Fill | `I0` | 22 | 145+0xc9e | **A** | G12 | oui |  |
| Aga Pic Info | `02,0` | 26 | 145+0x15d8 | **A** | IO2 | — | Deux placements CPU exacts ; aucun nouveau B/C. |
| Aga Key | `0` | 28 | 145+0x1c18 | **A** | IO | — |  |
| Aga Wait Key | `0` | 29 | 145+0x1ec4 | **A** | IO | — |  |
| Aga Blit Copy | `00,0,0,0,0,0` | 31 | 145+0x219c | **A** | G12 | — |  |
| Aga Blit Fill | `00,0,0,0,0` | 33 | 145+0x2360 | **A** | G12 | oui |  |
| Aga Blit Clear | `00,0,0,0` | 35 | 145+0x2584 | **A** | G12 | — |  |
| Aga Mouse X | `0` | 47 | 145+0x2bba | **A** | IO | — |  |
| Aga Mouse Y | `0` | 49 | 145+0x2c2a | **A** | IO | — |  |
| Aga Mouse Buttons | `0` | 51 | 145+0x2c9a | **A** | IO | — |  |
| Aga Mouse Pressed | `0` | 53 | 145+0x2d90 | **A** | IO | — |  |
| Aga Mouse Released | `0` | 55 | 145+0x2dfa | **A** | IO | — |  |
| Aga Hotspot Hit | `00,0,0,0,0,0` | 59 | 145+0x317c | **A** | GEO | — |  |
| Aga Rect Overlap | `00,0,0,0,0,0,0,0` | 61 | 145+0x31e4 | **A** | GEO | — |  |
| Aga Text | `00,0,0,2` | 63 | 145+0x3270 | **A** | IO | — |  |
| Aga Palette Load | `02` | 65 | 145+0x34f4 | **A** | IO | — |  |
| Aga Palette Set | `00,0,0,0` | 67 | 145+0x3a24 | **A** | G12 | oui |  |
| Aga Palette Get | `00` | 69 | 145+0x3b52 | **A** | G12 | — |  |
| Aga Palette Save | `02` | 71 | 145+0x3c46 | **A** | IO | — |  |
| Aga Palette Bank Init | `00,0` | 73 | 145+0x411a | **A** | PAL | — |  |
| Aga Palette Bank Capture | `00,0` | 75 | 145+0x4256 | **A** | PAL | — |  |
| Aga Palette Bank Apply | `00,0` | 77 | 145+0x44ea | **A** | PAL | — |  |
| Aga Fade To Bank | `00,0,0` | 79 | 145+0x479e | **A** | PAL | — |  |
| Aga Fade To Black | `00` | 81 | 145+0x4b40 | **A** | PAL | — |  |
| Aga Fade To White | `00` | 83 | 145+0x4d4c | **A** | PAL | — |  |
| Aga Palette Cycle | `00,0,0` | 85 | 145+0x4f58 | **A** | PAL | — |  |
| Aga Font Select | `02,0` | 87 | 145+0x5150 | **A** | IO | — |  |
| Aga Font Bank Select | `00,0` | 89 | 145+0x530e | **A** | IO | — |  |
| Aga Plot | `00,0,0` | 91 | 145+0x5706 | **A** | G12 | — |  |
| Aga Draw | `00,0,0,0,0` | 93 | 145+0x58c6 | **A** | G12 | — |  |
| Aga Box | `00,0,0,0,0` | 95 | 145+0x5c7a | **A** | G12 | — |  |
| Aga Circle | `00,0,0,0` | 97 | 145+0x609e | **A** | GEO | — |  |
| Aga Mouse Cursor | `00` | 99 | 145+0x652c | **A** | IO | oui |  |
| Aga Image Draw | `00,0,0,0,0` | 101 | 145+0x6678 | **A** | IMG | — | Banc images AGAPIC v1/v2 exact. |
| Aga Bank Font Select | `00` | 107 | 145+0x7878 | **A** | IO | — |  |
| Aga Bank Palette Init | `00,0` | 134 | 145+0xc2c6 | **A** | IO | — |  |
| Aga Bank Palette Capture | `00,0` | 136 | 145+0xc344 | **A** | IO | — |  |
| Aga Bank Palette Apply | `00,0` | 138 | 145+0xc3c2 | **A** | IO + IMG | — | AGAPAL et métadonnées palette AGAPIC v2. |
| Aga Bank Palette Fade | `00,0,0` | 140 | 145+0xc8d8 | **A** | IO + IMG | — | AGAPAL et métadonnées palette AGAPIC v2. |

### G2

| Commande | Signature brute | Entrée | Groupe + offset | CPU | Preuve | ASC | Remarque |
|---|---|---:|---|---|---|---|---|
| Aga F Icon | `00,0,0,0,0` | 111 | 112+0x22 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga F Blit | `00,0,0,0,0` | 114 | 115+0x22 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga F Icon Bank Create | `00,0` | 117 | 145+0x9428 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga F Icon Bank Put | `00,0,0,0` | 119 | 145+0x9564 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga F Chip Bank Create | `00,0` | 121 | 145+0x9930 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga F Chip Stage | `00,0,0` | 123 | 145+0x9a9e | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga F Icon Capture | `00,0,0,0` | 125 | 126+0x22 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga Cache Blit | `00,0,0,0` | 208 | 248+0x1464 | **A** | G12 | — | Cache 8 plans ; refus de profondeurs incompatibles. |

### G3

| Commande | Signature brute | Entrée | Groupe + offset | CPU | Preuve | ASC | Remarque |
|---|---|---:|---|---|---|---|---|
| Aga Iff Load | `02` | 24 | 145+0xd3c | **A** | G23 | — |  |
| Aga C2p Open | `00` | 148 | 149+0x22 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga C2p Convert | `0` | 151 | 152+0x22 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga C2p Close | `0` | 154 | 161+0x94a | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga C2p Blit | `00,0,0,0,0,0,0,0` | 156 | 157+0x22 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga C2p Zoom | `00,0,0,0,0,0,0,0,0,0` | 159 | 160+0x22 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |
| Aga Iff To Chunky | `02,0` | 163 | 164+0x22 | **S** | G23 | — | Corps source authentifié, banc CPU ciblé ; certains appels aussi via relais exact. |

### G4

| Commande | Signature brute | Entrée | Groupe + offset | CPU | Preuve | ASC | Remarque |
|---|---|---:|---|---|---|---|---|
| Aga Bob Col | `00,0,0` | 235 | 248+0xa4e8 | **S** | P2F | — | Corps P2e identique ; source/ABI et tests CPU ciblés. |
| Aga Sprite Bank | `I0` | 167 | 202+0x22 | **A** | SPR | oui |  |
| Get Aga Sprite | `I0,0,0,0,0,0` | 169 | 202+0x2a | **A** | SPR | — |  |
| Aga Sprite | `00,0,0,0` | 171 | 202+0x1902 | **A** | SPR | oui | Forme 4 arguments. |
| Aga Sprite | `00,0,0,0,0` | 177 | 202+0x190e | **A** | RES | oui | Relais public exact, 66 contrôles par placement. |
| Aga Sprite Off | `00` | 173 | 202+0x1906 | **A** | SPR | oui |  |
| Aga Sprite Bank Free | `00` | 175 | 202+0x190a | **A** | BANK | oui | Édition, lecture RGB, rollback et références vivantes ; six jobs PASS, 2748 contrôles au total. |
| Aga Sprite Playfield | `00` | 255 | 256+0x22 | **A** | PLAY | — |  |
| Aga X Sprite | `00` | 179 | 202+0x1912 | **A** | SPR | oui |  |
| Aga Y Sprite | `00` | 181 | 202+0x1916 | **A** | SPR | — |  |
| Aga I Sprite | `00` | 183 | 202+0x191a | **A** | SPR | — |  |
| Aga Sprite Layer | `00` | 185 | 202+0x191e | **A** | SPR | — |  |
| Aga Sprite Hotspot | `00,0,0` | 187 | 202+0x1922 | **A** | BANK | — | Édition, lecture RGB, rollback et références vivantes ; six jobs PASS, 2748 contrôles au total. |
| Aga Del Sprite | `00,0` | 189 | 202+0x705a | **A** | BANK | — | Édition, lecture RGB, rollback et références vivantes ; six jobs PASS, 2748 contrôles au total. |
| Aga Ins Sprite | `00,0,0,0` | 191 | 202+0x705e | **A** | BANK | — | Édition, lecture RGB, rollback et références vivantes ; six jobs PASS, 2748 contrôles au total. |
| Aga Sprite Palette | `00,0` | 193 | 202+0x7062 | **A** | BANK | — | Édition, lecture RGB, rollback et références vivantes ; six jobs PASS, 2748 contrôles au total. |
| Aga Sprite Flip | `00,0` | 195 | 202+0x78ea | **A** | SPR | — |  |
| Aga Limit Sprite | `00,0,0,0,0` | 197 | 202+0x78ee | **A** | SPR | — |  |
| Aga Sprite Col | `00,0,0` | 199 | 202+0x78f2 | **A** | SPR | — |  |
| Aga Sprite Bob Col | `00,0,0` | 201 | 202+0x7fb2 | **A** | MIX | — |  |

### G5

| Commande | Signature brute | Entrée | Groupe + offset | CPU | Preuve | ASC | Remarque |
|---|---|---:|---|---|---|---|---|
| Aga Image Capture | `00,0,0,0,0,0` | 103 | 145+0x700a | **A** | IMG | — | Banc images AGAPIC v1/v2 exact. |
| Aga Bank Image Draw | `00,0,0,0` | 105 | 145+0x77dc | **A** | IMG | — | Banc images AGAPIC v1/v2 exact. |
| Aga Image Region | `00,0,0,0,0,0,0,0` | 109 | 145+0x7b56 | **A** | IMG | — | Banc images AGAPIC v1/v2 exact. |
| Aga C Block Capture | `00,0,0,0,0,0` | 128 | 145+0xa476 | **A** | IMG | — |  |
| Aga C Block Draw | `00,0,0,0` | 130 | 145+0xaf3a | **A** | IMG | — |  |
| Aga C Block Restore | `00,0` | 132 | 145+0xb8fe | **A** | IMG | — |  |
| Aga Bank Image Info | `00,0` | 251 | 249+0x26 | **A** | IMG | — | Banc images AGAPIC v1/v2 exact. |
| Aga Bank Image Capture | `00,0,0,0,0,0,0` | 253 | 249+0x46a | **A** | IMG | — | Banc images AGAPIC v1/v2 exact. |
| Aga Bob Batch | `00,0` | 206 | 248+0x22 | **A** | IMG | — |  |
| Aga Bob Bank | `I0` | 210 | 248+0x7c94 | **A** | MIX | oui |  |
| Get Aga Bob | `I0,0,0,0,0` | 212 | 248+0x20ce | **A** | MIX | oui |  |
| Make Aga Bob Mask | `I0,0` | 214 | 248+0x2d44 | **A** | MIX | — |  |
| No Aga Bob Mask | `I0` | 216 | 248+0x2d52 | **A** | RES | — | Deux placements, pixel/banque exacts, refus, cleanup. |
| Aga Bob Blit | `00,0,0` | 218 | 248+0x58c2 | **A** | RES | — | Deux placements, pixel/banque exacts, refus, cleanup. |
| Aga Bob | `I0,0,0,0` | 220 | 248+0x7c62 | **A** | MIX | oui |  |
| Aga Bob Off | `I0` | 222 | 248+0x5b86 | **A** | MIX | oui |  |
| Aga Bob Draw | `0` | 229 | 248+0x7894 | **S** | P2F | — | Corps P2e identique ; source/ABI et tests CPU ciblés. |
| Aga Bob Clear | `0` | 242 | 248+0xee9c | **A** | MIX | — |  |
| Aga Bob Update | `0` | 243 | 248+0xee38 | **A** | MIX | oui |  |
| Aga Bob Bank Free | `I0` | 244 | 248+0xf004 | **A** | RES | — | Deux placements, pixel/banque exacts, refus, cleanup. |
| Aga X Bob | `00` | 245 | 248+0xf520 | **A** | MIX | oui |  |
| Aga Y Bob | `00` | 246 | 248+0xf550 | **A** | MIX | — |  |
| Aga I Bob | `00` | 247 | 248+0xf580 | **A** | MIX | oui |  |
| Aga Bob Priority | `00` | 224 | 248+0x8320 | **S** | P2F | — | Corps P2e identique ; source/ABI et tests CPU ciblés. |
| Aga Limit Bob | `00,0,0,0,0` | 226 | 248+0x852e | **A** | MIX | — |  |
| Aga Del Bob | `00,0,0` | 231 | 248+0x86b0 | **A** | RES | — | Deux placements, pixel/banque exacts, refus, cleanup. |
| Aga Ins Bob | `00,0,0,0,0` | 233 | 248+0x86de | **A** | RES | — | Deux placements, pixel/banque exacts, refus, cleanup. |
| Aga Bob Flip | `00,0` | 237 | 248+0xa646 | **A** | MIX | — |  |
| Aga Bob Planes | `00,0` | 239 | 248+0xbc74 | **S** | P2F | — | Corps P2e identique ; source/ABI et tests CPU ciblés. |
| Aga Bob Auto Update | `00` | 241 | 248+0xbd3c | **S** | P2F | — | Corps P2e identique ; source/ABI et tests CPU ciblés. |

### G6

| Commande | Signature brute | Entrée | Groupe + offset | CPU | Preuve | ASC | Remarque |
|---|---|---:|---|---|---|---|---|
| Aga Copper Clear | `0` | 36 | 145+0xfc40 | **A** | COP | oui | RGB4/RGB24 séparés ; capacités et intégration OS modélisée. |
| Aga Copper On | `0` | 38 | 145+0xfa56 | **A** | COP | oui | RGB4/RGB24 séparés ; capacités et intégration OS modélisée. |
| Aga Copper Off | `0` | 40 | 145+0xfc5e | **A** | COP | oui | RGB4/RGB24 séparés ; capacités et intégration OS modélisée. |
| Aga Copper Wait | `00,0` | 42 | 145+0x282c | **A** | COP | oui | RGB4/RGB24 séparés ; capacités et intégration OS modélisée. |
| Aga Copper Move | `00,0` | 44 | 145+0x299a | **A** | COP | — | RGB4/RGB24 séparés ; capacités et intégration OS modélisée. |
| Aga Copper End | `0` | 45 | 145+0x2ae2 | **A** | COP | oui | RGB4/RGB24 séparés ; capacités et intégration OS modélisée. |
| Aga Copper Rgb | `00,0` | 258 | 259+0x22 | **A** | COP | oui | RGB4/RGB24 séparés ; capacités et intégration OS modélisée. |

## Dernières voies avant campagne groupée

- Matrice AGSP terminée : six jobs PASS, 2748 contrôles, voir checkpoint §10 du rapport. Aucune nouvelle preuve B/C.
- Routes fonctionnelles : 118/118 A/S (preuve CPU ciblée, pas couverture exhaustive).
- Probe/Demo : ne pas introduire artificiellement un diagnostic sans contrat stable dans une démo utilisateur.
- Consolider le cycle public Close/End avec curseur/police actifs et la portée des appels privés avant de déclarer la qualification complète. Ensuite seulement préparer le programme transversal unique G1–G6 en `tests/design/` ; aucun remplacement de l'ASC actif sans accord.
