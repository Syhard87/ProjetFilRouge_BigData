# Contrôles et idempotence

## Les 10 contrôles de `nb_04_controles`

Chaque contrôle compare un **attendu** et un **obtenu** en SQL (même syntaxe qu'un entrepôt Hive). Les 10
doivent afficher OK.

| # | Contrôle | Attendu = obtenu |
|---|---|---|
| 1 | Bronze → Silver : salariés conservés (790 + 10 doublons rejetés) | 800 |
| 2 | Bronze → Silver : absences conservées (gardées + rejetées) | 800 |
| 3 | Bronze → Silver : pointages conservés (gardés + rejetés) | 800 |
| 4 | Bronze → Silver : paie, aucune ligne perdue | 800 |
| 5 | Silver → Gold : paie, aucune ligne perdue | 800 |
| 6 | Silver → Gold : total des salaires bruts identique | 4 464 895 |
| 7 | `dim_salarie` : une seule ligne par matricule | 801 |
| 8 | Intégrité : aucun fait rattaché au salarié « Inconnu » | 0 |
| 9 | Intégrité : toutes les dates des faits existent dans `dim_date` | 0 |
| 10 | Masquage : aucun agrégat publié sous le seuil | 0 |

## L'idempotence, prouvée à chaque exécution

```mermaid
sequenceDiagram
    participant N4 as nb_04_controles
    participant M as bronze_manifeste
    participant H as kpi_historique

    N4->>M: signature SHA-256 des 15 fichiers d'entrée
    N4->>N4: calcule les 16 KPI
    N4->>H: lit le dernier run avec la même signature
    alt mêmes fichiers, mêmes KPI
        N4-->>N4: ✅ Idempotence : KPI identiques au run précédent
    else mêmes fichiers, KPI différents
        N4-->>N4: ❌ la chaîne n'est pas déterministe : on cherche pourquoi
    end
    N4->>H: ajoute les KPI de ce run
```

**Ce que ça change en pratique** : relancer la chaîne ne crée jamais de doublon, et redonne exactement les
mêmes chiffres. Une erreur se corrige en relançant : coût d'une erreur = coût d'une exécution, soit 1 min 51 s
et 0,01 € sur Fabric F2.
