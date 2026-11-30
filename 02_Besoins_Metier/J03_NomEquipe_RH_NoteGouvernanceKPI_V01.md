# Note de gouvernance des KPI RH — jalon 3

Équipe NomEquipe · Ressources humaines · V01 du 30/11/2026 · à présenter au comité de gouvernance des KPI (fin de semaine 5)

## Pourquoi une gouvernance

Aujourd'hui, chaque pays et chaque service produit son propre chiffre. Le dossier client en donne trois exemples :
- quatre valeurs d'effectif circulent (mail de T. Leroy) ;
- trois taux de turnover (35 %, 22 %, 18 %) circulent pour un même périmètre (mail de C. Dubois) ;
- RH et Finance n'ont pas le même total de masse salariale (mail de M. Ruiz).

La politique RH le reconnaît elle-même : « aucune autorité n'est désignée pour arbitrer les définitions groupe et locales ».

Cette note fixe **qui décide, comment une définition change, et quand un chiffre peut être publié**. Elle accompagne le catalogue `J03_NomEquipe_RH_CatalogueKPI_V01` (12 KPI).

## 1. Rôles

| Rôle | Qui | Responsabilité |
|---|---|---|
| **Propriétaire métier** du KPI | Nommé dans le catalogue (T. Leroy, E. Schneider, M. Ruiz, DRH groupe…) | Valide la définition, arbitre les cas particuliers, signe chaque changement |
| **Instance d'arbitrage** | Direction RH groupe (à désigner, question Q08) | Tranche quand une règle locale contredit la règle groupe |
| Responsable de la définition | Hugo (Business Analyst) | Rédige et tient à jour le catalogue, prépare les arbitrages |
| Responsable des données | Antoine (Data Engineer) | Applique les règles dans les notebooks Silver et Gold, garantit la traçabilité jusqu'à la ligne source |
| Responsable de la mesure | Suzanne (BI Developer) | Implémente la mesure dans Power BI ; vérifie qu'elle redonne la valeur de référence |
| Responsable qualité et sécurité | Alexandre | Contrôles qualité, seuil de masquage, droits d'accès |

Tant que l'instance d'arbitrage n'est pas désignée, chaque KPI reste au statut « Hypothèse équipe » ou « Partiellement validé ».

## 2. Cycle de vie d'une définition

1. **Proposition** : le Business Analyst rédige la définition (formule, population, filtres, source), avec un exemple chiffré.
2. **Réponse client** : la règle donnée par le client est recopiée telle quelle dans `J02_NomEquipe_RH_ReponsesClient_V01.md`, avec notre interprétation.
3. **Implémentation** : la règle devient un réglage de la cellule 0 des notebooks, ou une règle Silver qui cite la réponse du client.
4. **Validation** : le propriétaire métier vérifie l'exemple chiffré du catalogue (onglets Validation et Par_pays). Le statut passe à « Validé client ».
5. **Publication** : seuls les KPI validés apparaissent sans réserve sur la page exécutive du tableau de bord.

**Règle d'or : aucune définition ne change en silence.** Tout changement donne lieu à :
- une ligne au journal des décisions ;
- une nouvelle version du catalogue (V02…) ;
- une nouvelle exécution de la chaîne. Le contrôle d'idempotence de `nb_04_controles` affiche alors exactement les KPI dont la valeur a changé.

## 3. Quand un chiffre peut-il être publié ? (réponse proposée à Q11)

| Situation | Décision | Exemple |
|---|---|---|
| Un contrôle de `nb_04` est KO | **Blocage** : rien n'est publié | Lignes perdues entre Bronze et Silver |
| Définition non validée, et l'hypothèse change fortement le chiffre | **Publication avec réserve** visible sur le visuel | Effectif : 721 avec les absences longues, 665 sans |
| Plus de 20 % des lignes sources écartées ou incertaines pour ce KPI | **Publication avec réserve** et taux de couverture affiché | Télétravail : 215 pointages sur 800 rejetés |
| Groupe de moins de 5 personnes | **Masquage** (case vide, pas de zéro) | Engagement d'une équipe de 3 personnes |
| Montants dans des devises différentes | **Jamais additionnés** | Masse salariale EUR et CLP |

Le seuil de 20 % est une proposition de l'équipe, à valider par le comité.

## 4. Points à faire trancher au comité

| # | Décision attendue | KPI concernés | Valeur appliquée en attendant |
|---|---|---|---|
| 1 | Date d'arrêté et population (CDD, période d'essai, mobilités) | K01 à K04 | 31/12/2025, toute la population (relance 2) |
| 2 | Les absences longues comptent-elles dans l'effectif ? | K01 | Oui (721) |
| 3 | Maladies de moins de 3 jours et télétravail | K05, K06 | Télétravail exclu ; maladie courte comptée et isolée (relance 1) |
| 4 | Calendrier de jours ouvrés par pays | K05 | Lundi au vendredi, sans jours fériés (relance 4) |
| 5 | Liste des formations obligatoires par poste et par site | K07 | Safety L1 et Forklift pour tous (Q28) |
| 6 | Devise de reporting et taux de change | K12 | Aucune conversion (relance 3) |
| 7 | Désignation de l'instance d'arbitrage | Tous | Aucune |
| 8 | Seuil de masquage et seuil de réserve | Tous | 5 personnes ; 20 % de lignes incertaines |

## 5. Confidentialité

- Les KPI sont publiés **agrégés**. Aucun visuel exécutif ne descend au niveau d'une personne.
- La paie individuelle (`fait_paie`) et la table de correspondance anonyme ne sont accessibles qu'au binôme data.
- Les groupes de moins de 5 personnes sont masqués dans toutes les vues, y compris quand on combine des filtres.
- Le guide de rémunération interdit toute décision individuelle automatisée : aucun KPI ne sert à évaluer une personne.
