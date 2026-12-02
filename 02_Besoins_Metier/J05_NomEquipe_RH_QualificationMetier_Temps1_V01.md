# Temps 1 — Qualification métier

> Projet fil rouge · Groupe 6 Ressources humaines · mission GlobalTech Industries
> Version V01 du 02/12/2026 · brouillon préparé pour Hugo (Business Analyst), à relire et compléter par lui
> Compétence évaluée : **Analyse du besoin**

Trois questions guident ce document :
1. **Quel est le problème ?**
2. **Qui prend la décision, et dans quel délai ?**
3. **Que veut dire « temps réel » pour ce métier ?**

---

## 1. Le problème, reformulé

> **La direction de GlobalTech ne peut pas piloter ses ressources humaines, parce que chaque pays et chaque
> service calcule les mêmes indicateurs à sa façon, à partir de fichiers qui se contredisent.**

Ce n'est pas d'abord un problème technique. C'est un problème de **définitions** : personne ne dit ce qu'est un
effectif ou un départ. Ces définitions s'appliquent ensuite à des **données incomplètes**.

Les quatre mails du client, tous datés du 13/01/2025, en sont les symptômes :

| Qui | Ce qu'il dit | Le vrai problème |
|---|---|---|
| **Thomas Leroy**, direction RH (pour le COMEX) | « J'ai reçu quatre valeurs d'effectif » | Aucune définition gouvernée de l'effectif. Selon la lecture, il va de 655 à 800 |
| **Claire Dubois**, Sales | « Le turnover est à 35 %, 22 % ou 18 % » | Aucune formule commune, aucune population commune. La formule générale donne 4,8 % pour Sales |
| **Marco Ruiz**, opérations RH | « Notre masse salariale ne correspond pas à celle de Finance » | Des salariés payés hors référentiel, des identifiants écrasés, des devises différentes sans taux de change |
| **Eva Schneider**, formation | « Qui est réellement non conforme ? » | Aucune règle par site et par poste, aucune date de référence |

Et un cinquième, qui vient de la politique RH du groupe : **« une journée supérieure à 12 heures doit être
contrôlée, mais aucune procédure groupe n'est décrite »**.

La politique RH dit aussi : *« aucune autorité n'est désignée pour arbitrer les définitions groupe et
locales »*. C'est la cause commune des cinq problèmes.

## 2. Qui décide, et dans quel délai

| Décision à prendre | Qui décide | Qui prépare | À quel rythme | Délai acceptable pour l'information |
|---|---|---|---|---|
| Quel effectif présenter au COMEX | **COMEX**, sur proposition de la DRH (T. Leroy) | RH analytique | À chaque comité (mensuel) | Chiffre arrêté **à la date du comité**, quelques jours avant |
| Quel turnover publier, et quel plan de rétention lancer | **Comité Sales** et DRH (C. Dubois) | RH analytique | Mensuel ou trimestriel | « Dès le prochain comité » : **quelques semaines** |
| Valider la masse salariale avec la Finance | **DRH et Direction financière** (M. Ruiz) | Opérations RH, paie | À chaque clôture de paie (mensuelle) | **Quelques jours** après la clôture |
| Qui doit repasser une certification obligatoire | **Responsable formation** (E. Schneider) et responsables de site | Formation (LMS) | En continu, avant l'audit | **Au jour près** : une certification expire un jour donné |
| Réagir à une journée de plus de 12 h | **Manager de proximité**, avec le RH du site | Système de badges | Chaque jour | **Dans la journée**, idéalement avant la 12ᵉ heure |
| Arbitrer une définition (effectif, départ, absence) | **À désigner** : comité de gouvernance des KPI, présidé par la DRH groupe | Équipe data | À la demande, puis une fois par trimestre | Avant toute publication du KPI concerné |

**Ce que montre ce tableau** :
- **5 décisions sur 6 se prennent au rythme d'un comité ou d'une clôture**, c'est-à-dire en jours ou en
  semaines. Une information mise à jour **chaque matin** leur suffit largement.
- **Une seule décision** se joue dans la journée : la journée de plus de 12 heures.
- **La décision la plus urgente n'est pas technique** : il faut désigner qui arbitre les définitions. Sans
  arbitre, aucun chiffre ne sera défendable, même calculé à la seconde.

## 3. Ce que « temps réel » veut dire pour les RH

Pour ce métier, « temps réel » ne veut pas dire « à la seconde ». Cela veut dire **« à temps pour agir »**.

| Usage | Temps réel = | Fraîcheur suffisante | Notre réponse |
|---|---|---|---|
| Effectif, turnover, masse salariale | Le chiffre est juste **le jour du comité** | Mensuelle | Chaîne quotidienne (batch) |
| Absentéisme, télétravail | Voir une tendance **avant qu'elle ne s'installe** | Hebdomadaire | Chaîne quotidienne |
| Conformité des formations | Savoir **avant la date d'expiration** | Quotidienne | Chaîne quotidienne + liste des non-conformes |
| Recrutement (postes ouverts, délais) | Suivre l'avancement des postes | Hebdomadaire | Chaîne quotidienne |
| **Journée de plus de 12 h** | Prévenir le manager **pendant qu'il peut encore agir** | **Quelques minutes, en cours de journée** | Couche vitesse Kafka + Flink : **alerte dès 10 h de présence** en phase 2 |

**Conclusion du Temps 1** :
- une **chaîne quotidienne** couvre les 4 premiers besoins ;
- le **temps réel au sens strict** ne se justifie que pour la règle des 12 heures ;
- encore faut-il qu'il prévienne **avant** la 12ᵉ heure, et qu'un manager soit désigné pour agir.

C'est ce qui fonde la recommandation du Temps 4 : GO pour la version simple, temps réel en phase 2 sous
conditions.

## 4. Ce qu'il faut faire valider par le client

| # | Question | À qui | Pourquoi c'est important |
|---|---|---|---|
| 1 | Qui arbitre les définitions groupe et locales ? | DRH groupe | Sans arbitre, aucun KPI n'est défendable |
| 2 | Qui reçoit l'alerte « 12 h », et que doit-il faire ? | DRH, managers, représentants du personnel | Sans destinataire ni consigne, le temps réel ne sert à rien |
| 3 | Combien de jours par mois l'équipe RH passe-t-elle aujourd'hui à consolider ces fichiers ? | Opérations RH | Toute la rentabilité de la solution en dépend (seuil : 1,2 jour par mois) |
| 4 | Les 5 relances en attente : absences, turnover, devise, régime, départs | Client | Elles fixent les règles de calcul |
| 5 | Peut-on recevoir les badges en direct, et pas seulement en fichier ? | Fournisseur des badgeuses, DPO | Condition de la phase 2 |

## Sources

- Les 4 mails du client : `docs/mails/10` à `13`.
- La politique RH : `docs/referentiels/14_HR_Policy_GlobalTech.pdf`.
- Les réponses du client : `02_Besoins_Metier/J02_NomEquipe_RH_ReponsesClient_V01.md`.
- La note de gouvernance des KPI : `02_Besoins_Metier/J03_NomEquipe_RH_NoteGouvernanceKPI_V01.md`.
