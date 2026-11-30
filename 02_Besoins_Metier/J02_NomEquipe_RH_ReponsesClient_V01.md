# Réponses du client et impact sur la transformation des données

Équipe NomEquipe · Ressources humaines · V01 du 30/11/2026

Ce document garde la trace des réponses de l'enseignante (rôle client) aux questions qui concernent la chaîne Spark, de notre interprétation, et de ce qu'elles changent dans les notebooks. **Une règle ne change jamais en silence** : chaque réponse correspond à un réglage de la cellule 0 des notebooks ou à une règle Silver qui la cite.

## 1. Réponses reçues

Les réponses sont recopiées telles qu'elles ont été notées. Notre interprétation est à faire valider au prochain échange.

| # | Question posée | Réponse du client (notes brutes) | Notre interprétation | Dans les notebooks |
|---|---|---|---|---|
| 1 | Comment un départ est-il enregistré (date de sortie, statut, paie de régularisation), et qui le saisit ? | « Signalé via les documents de paie. Il y aura une base de données de tickets pour les contrats (avec les détails). » | La paie fait foi pour signaler un départ. Une paie versée après la date de sortie est une **régularisation**, pas une erreur. Une base de tickets de contrats viendra compléter. | `nb_02` : colonne `paie_regularisation` (56 paies). Les tickets seront ajoutés comme nouvelle source Bronze quand ils seront fournis. |
| 2 | Quels types d'absence compter (le télétravail en fait-il partie ?), en jours ou en heures, sur quel calendrier de jours ouvrés ? | « Forfait jour ou heure. Heure : pas tt. Jour : fait ce qu'il veut. Si un forfait, absent : pour formation, maladie. Notification après 3 jours, sinon absent. » | Deux régimes : horaire et forfait jours. Le télétravail (« tt ») n'est pas une absence. La maladie compte ; au-delà de 3 jours elle est notifiée, en deçà la personne est simplement « absente ». | `nb_02` : `est_absence` exclut le télétravail ; `ABSENCES_COMPTEES` = Maladie, Accident ; `est_maladie_courte` (< 3 jours, 45 absences) ; `regime_deduit` déduit de l'unité saisie. |
| 3 | Dans quelle devise chaque salarié est-il payé, quelle devise de reporting groupe, quel taux de change ? | « Pas de taux de change. Brut, net et prime. » | Aucune conversion : les montants restent en devise locale et ne s'additionnent jamais entre devises. Les composantes attendues sont le brut, le net et la prime. | `CONVERTIR_DEVISES = False`. ⚠️ Le **net n'existe pas** dans `02_Payroll_2025.csv` (seulement brut, bonus, coût employeur) : à signaler au client. |
| 4 | Comment expliquer les trois taux de turnover : 35 %, 22 % et 18 % ? Même formule, même période, même population ? | « Voir la règle générale d'un turnover et chercher s'il y a des anomalies (pas sûr de tout). » | On applique la formule générale et on cherche quels calculs erronés reproduisent les écarts. | `nb_03` : table `analyse_turnover` (voir § 2). |

## 2. Turnover : formule générale et pistes pour 35 %, 22 % et 18 %

**Formule générale retenue :** taux de turnover = ((entrées + sorties) / 2) / effectif au début de la période × 100. Le taux de départ seul (sorties / effectif moyen) est calculé à côté.

| Périmètre | Population | Turnover (formule générale) | Taux de départ | Toutes sorties, toutes années / effectif début | Inactifs / actifs |
|---|---|---|---|---|---|
| Groupe | Référentiel | 3,8 % | 1,0 % | 11,4 % | 11,9 % |
| Sales | Référentiel | 4,8 % | 2,6 % | **20,5 %** | **20,5 %** |
| Sales | Organigramme | 3,1 % | 2,1 % | **17,5 %** | **17,7 %** |

Ce que l'on peut dire au client :
- **Aucune formule correcte ne retrouve les trois chiffres.** Avec la formule générale, le turnover Sales 2025 est d'environ 5 %.
- **18 % et 22 % se rapprochent de deux calculs erronés** : compter toutes les sorties de l'historique (pas seulement celles de la période), ou rapporter le stock d'inactifs aux actifs.
- **La population change selon le fichier** : le référentiel compte 90 personnes en Sales, l'organigramme 112. Le même calcul donne donc 20,5 % ou 17,5 % selon la source.
- **Personne ne reproduit 35 %** avec ces données. Il faut demander la méthode exacte au comité Sales.
- **Limite :** le référentiel ne date que 7 sorties en 2025 et n'a ni motif, ni mobilité, ni historique. La population exacte (CDD, période d'essai, mobilités) fait l'objet de la relance 2.

## 3. Questions de relance (envoyées, en attente)

| # | Question | Réglage concerné | Valeur appliquée en attendant |
|---|---|---|---|
| 1 | Absences : le télétravail et les maladies de moins de 3 jours comptent-ils comme des absences ? | `ABSENCES_COMPTEES`, `MALADIE_COURTE_JOURS` | Télétravail exclu ; maladie courte comptée, mais isolée dans `motif_absenteisme` |
| 2 | Turnover : quelle formule et quelle population (CDD, période d'essai, mobilités) le client utilise-t-il, et à quelle date de référence ? | `DEBUT_PERIODE`, `DATE_ARRETE` | Formule générale ; période du 01/01 au 31/12/2025 ; toute la population |
| 3 | Devise : l'euro est-il la devise de reporting, ou tous les salariés sont-ils payés en euros ? Sinon, peut-on avoir des taux pour la Pologne, la Chine et le Chili ? | `CONVERTIR_DEVISES` | Pas de conversion ; montants par devise locale |
| 4 | Régime et calendrier : comment savoir si un salarié est en forfait jours ou en horaire, et quel calendrier de jours ouvrés utiliser par pays ? | `CALENDRIER_ABSENCES`, `regime_deduit` | Régime déduit de l'unité saisie ; jours ouvrés du lundi au vendredi, sans jours fériés |
| 5 | Départs : qui saisit un départ dans les documents de paie, et quand la base de tickets de contrats sera-t-elle fournie ? | Nouvelle source Bronze | Départ = date de sortie du référentiel ; régularisations isolées |

Quand une réponse arrive : on modifie le réglage dans la cellule 0 **des 4 notebooks**, on ajoute une ligne au journal des décisions, on relance la chaîne, et le contrôle d'idempotence de `nb_04` signale les KPI qui ont changé.

## 4. Points à remonter au client

- **Le net n'est pas dans le fichier de paie**, alors que la réponse 3 le cite comme composante attendue.
- **Aucun type d'absence « formation » n'existe dans `04_Absenteeism.csv`**, alors que la réponse 2 cite la formation comme motif d'absence. Les formations ne sont connues que par leur date de réalisation (`05_Training_History.xlsx`), sans durée.
- **Le régime (forfait jours ou horaire) n'est enregistré nulle part.** Nous le déduisons de l'unité de l'absence, mais 112 salariés sur 485 ont des absences saisies dans les deux unités : la déduction n'est donc pas fiable.
