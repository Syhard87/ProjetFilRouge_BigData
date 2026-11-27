# Journal des décisions

Équipe NomEquipe · Ressources humaines · tenu par le Scrum Master en poste

Une ligne par décision. Une décision n'est jamais modifiée : si elle change, une nouvelle ligne la remplace et cite la précédente. Les décisions du 16/10/2026 sont **proposées** et deviennent effectives après validation au prochain point d'équipe.

| # | Date | Décision | Raison | Responsable | Impact | Statut |
|---|---|---|---|---|---|---|
| D01 | 05/10/2026 | L'analyse des fichiers est confiée au binôme data (Antoine, Suzanne) ; la liste des questions client au binôme métier (Hugo, Alexandre). | Répartir le travail selon les rôles | Équipe | Organisation du jalon 1 | Validée |
| D02 | 05/10/2026 | Point d'équipe quotidien le matin : fait, à faire, blocages. | Garder le Kanban à jour | Équipe | Rituels | Validée |
| D03 | 14/10/2026 | L'architecture en couches (de type médaillon) est retenue comme **hypothèse** ; elle sera comparée à au moins un autre scénario aux semaines 7 et 8. | Le sujet impose de comparer des scénarios avant de choisir | Antoine | Note de compréhension (H11) | Validée |
| D04 | 16/10/2026 | Le dépôt GitHub sert d'espace de référence pour les livrables, en complément du Drive. | Historique des versions, scripts rejouables | Antoine | Fiche d'équipe | Proposée |
| D05 | 16/10/2026 | Les 15 fichiers clients sont conservés tels quels dans `data/raw` et `docs`, avec leur empreinte SHA-256 ; aucune correction n'est faite sans règle validée par le client. | Traçabilité ; le client demande de ne pas supprimer les écarts | Antoine | Tous les jalons | Proposée |
| D06 | 16/10/2026 | L'audit est refait de zéro par un script rejouable (V01). Il remplace la V03 du Drive, dont 4 chiffres étaient erronés ou mal interprétés. | Fiabilité des constats | Antoine | Analyse initiale ; questions client | Proposée |
| D07 | 16/10/2026 | Barème de criticité : Haute (bloque un indicateur demandé ou risque RGPD), Moyenne (fausse un indicateur, contournement possible), Basse (mineur). | Prioriser les questions et les corrections | Antoine | Registre d'anomalies | Proposée |
| D08 | 16/10/2026 | Les hypothèses de lecture (formats de date par colonne, statuts synonymes, doublons ignorés) servent à mesurer, jamais à corriger. | Ne pas modifier une règle en silence | Antoine | Registre d'anomalies | Proposée |
| D09 | 16/10/2026 | Chaque question client propose une hypothèse de travail, appliquée si le client ne répond pas avant le jalon concerné. | Ne pas rester bloqués | Hugo | Questions client | Proposée |
| D10 | 16/10/2026 | « NomEquipe » sert de nom provisoire dans les noms de fichiers. | Nom d'équipe non choisi | Équipe | Convention de nommage | Proposée |
| D11 | 16/10/2026 | Rotation proposée du rôle de Scrum Master ; ordre et durée à fixer. | La fiche initiale attribue le rôle aux 4 membres | Équipe | Fiche d'équipe | Proposée |
| D12 | 27/11/2026 | La chaîne Bronze → Silver → Gold est reconstruite sous forme de notebooks versionnés dans GitHub (`06_ETL_Data_Quality/`), exécutables dans Fabric ou en local. | Le travail fait directement dans Fabric a été perdu ; le code doit vivre dans Git | Antoine, Suzanne | Jalons 5 et 6 | Proposée |
| D13 | 27/11/2026 | Architecture retenue comme hypothèse : schéma Lambda transposé dans Fabric (Eventstream / Eventhouse pour la vitesse, lakehouses OneLake pour le stockage, Spark, point de terminaison SQL, Power BI). Elle reste à comparer avec un autre scénario en semaine 8. | Choix de l'équipe ; le sujet n'impose aucune technologie | Suzanne | Architecture, jalon 4 | Proposée |
| D14 | 27/11/2026 | Deux chaînes : batch quotidien (Spark dans Fabric, chiffres officiels) et vitesse (Kafka + Flink sous Docker, alertes à la seconde sur les badges). Remplace la partie vitesse de D13 (Eventstream / Eventhouse ne servent plus qu'à la restitution). | Kafka et Flink sont au programme du cours ; la règle des 12 h demande une alerte en cours de journée | Équipe | Architecture (semaines 7–8), démonstration finale | Proposée |
