# Règles Silver et rejets

Chaque règle porte l'identifiant de l'anomalie qu'elle traite (registre de l'audit : 142 anomalies). Quand elle
repose sur une réponse du client ou une hypothèse, celle-ci est citée dans le code.

```mermaid
flowchart LR
    B["Ligne Bronze"] --> Q{"Respecte<br/>la règle ?"}
    Q -->|"oui"| S["Table Silver<br/>typée, harmonisée"]
    Q -->|"corrigeable<br/>(règle du client)"| C["Corrigée + drapeau<br/>ex. brut_negatif_corrige"] --> S
    Q -->|"non"| R["Table rejets<br/>table, clé, ligne,<br/>règle, motif, contenu"]
```

## Les 235 rejets

| Règle | Source | Lignes | Motif |
|---|---|---:|---|
| A001 | `bronze_employees` | 10 | Matricule en double |
| A047 | `bronze_absences` | 10 | Date de fin avant la date de début |
| A034 | `bronze_time_tracking` | 215 | Date ambiguë : jour et mois inversables |
| A043 | `bronze_time_tracking` | 0 | Pointage en double |

## Corrections appliquées sans rejet

| Règle | Correction | Fondement |
|---|---|---|
| A002 | 10 salariés absents du référentiel reconstitués depuis l'organigramme | Question D01 |
| A004 | Une date de sortie passée à l'arrêté rend le salarié inactif | Question D07 |
| A018 | Les matricules `EXT-n` de la paie correspondent à `EMP-(n+1)` | Question D02, à confirmer |
| A020 | Salaire brut négatif : valeur absolue, avec drapeau | Question D06 |
| A021–A024 | Devise déduite du pays, **sans conversion** | Réponse du client : pas de taux de change |
| A048–A050 | Durées d'absence recalculées en jours ouvrés | Réponse du client : jours ouvrés |

## Règles métier issues des réponses du client

| Paramètre (cellule 0) | Valeur | Réponse du client |
|---|---|---|
| `ABSENCES_COMPTEES` | Maladie, Accident | Le télétravail n'est pas une absence |
| `MALADIE_COURTE_JOURS` | 3 | Maladie notifiée au-delà de 3 jours, sinon « absent » |
| `CALENDRIER_ABSENCES` | ouvrés | Relance 4 en cours |
| `CONVERTIR_DEVISES` | non | Pas de taux de change fourni |
| `SEUIL_MASQUAGE` | 5 | Hypothèse de l'équipe (question 20) |
