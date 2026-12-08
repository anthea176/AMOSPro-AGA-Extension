# G5-P5d-b — 128 signatures P0f reliées au modèle privé P0e (source uniquement)

**8 décembre 2026 — SOURCE/STRUCTURE/PC16 interne P0f PASS**, branche `main`.

- [Émetteur privé](../tools/m19_g5_object_identity_128_source.py) et [test de structure](../tools/test_m19_g5_object_identity_128_source.py)
- [CI GitHub Actions 48067512232 SUCCESS](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/48067512232), commit de workflow [`7c8fc8ba`](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/7c8fc8bab42b83535e50eab760698daf5d772f34)
- [Cycle de vie P5d-a](G5_OBJECT_LIFECYCLE_2026-12-08.md) : 86 contrôles CPU d'ownership/AllocMem/FreeMem PASS.

## Ce qui a réellement été produit

Le P0f historique est lu par sa source Python exacte, dont le blob Git est contrôlé à `3e629b3478c36e72277d054fa0c230c5eb66fb5f`. Sa dépendance P0e est remplacée **uniquement en mémoire** par l'émetteur P5d-a de 1446 octets (SHA256 `8cf9e89cc05df10289353a752450314debcec5710df3314f9d234535d250301c`). Aucun module historique n'est réécrit.

| Grandeur | Résultat |
| --- | --- |
| Nombre de signatures d'identité | **128** |
| Taille d'une signature | 16 octets |
| Table de signatures P0f | **2048 octets** |
| Nouveau module P0f isolé | **3246 octets** |
| SHA256 P0f | `d364885582da7309f05af6b9355ca68a5b8cf13186a0c6ec9c6c9aa5c7a6910a` |
| Instructions MC68020 décodées par Capstone | **316** |
| Cibles P0e de Bind et Check | Labels des **nouvelles entrées gardées** P5d-a, offsets négatifs PC16 contrôlés |
| Composition complète AP20 | **NON EFFECTUÉE** |

Le code préexistant de capture/vérification d'identité de banque est conservé ; seuls les immédiats de capacité du parcours et de Clear sont réémis, avec la table agrandie. Les déplacements PC16 internes à cet émetteur ont passé la résolution du générateur source, mais **les PC16 de la Lib entière, les groupes, les relais et le Compiler V2 restent à requalifier**.

## Estimation de groupe, non qualification de candidate

Groupe CORE145 G5-P4b effectivement mesuré : 64042 octets.

Remplacement projeté : P0e 2332 → P5d-a 1446 et table P0f de 64×16 → 128×16, soit +1024.

```text
64042 - 2332 + 1446 + 1024 = 64180 octets
Limite de groupe Compiler V2  = 65534 octets
Marge théorique restante       =  1354 octets
```

**Cette estimation ne comptabilise pas** tous les raccords nécessaires pour remplacer les chemins P0e/P0f/P1e/P2d/B8 et Close/End. Ne pas la présenter comme un succès de liaison ou un binaire utilisable.

## Prochain raccordement à vérifier

1. Relier P0f Bind/Check/Clear aux vraies entrées de groupe AP20, sans détour par l'ancien P0e 64. Vérifier le propriétaire et les plages de la table P0f sur toute la session.
2. Adapter **P1e Bank Edit** et **P2d Bob Update/Swap** à la table externe et à 128 slots ; ne plus accéder à l'ancien tableau inline P0e ni au balayage de 64 objets.
3. Vérifier **B8** : capture, invalidation, restauration effective des deux fonds, puis seulement permettre le `FreeMem` privé en Close/End. Tester les refus, les banques absentes et les échecs tardifs sans Swap.
4. Reconstruire la candidate **en RAM seulement** depuis la chaîne G5-P4b authentifiée, auditer CORE145/PC16/AP20/ABI et exécuter des transactions CPU publiques sur 64, 65, 127, 128, 129.

**Validation réellement disponible :** source et structure MC68020, résolution interne des branches, plus CPU P5d-a avec OS simulé et régressions P5c. **Non exécutés :** fonctionnel P0f Bind/Check dans un moteur public 128, Gate A intégrale, Runtime/WinUAE B, AMOS Compiler C, matériel physique D et DMA réel.

**Aucun fichier** `dist/AMOSPro_AGA.Lib`, `LAST_GOOD`, `tests/current/`, `tests/passed/` ou archive n'a été changé. Le plafond 128 demeure **provisoire**, et non la limite cible de l'API généralisée 0.15.
