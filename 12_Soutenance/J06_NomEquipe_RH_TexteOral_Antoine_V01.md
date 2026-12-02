# Texte de l'oral — Antoine (Data Engineer · Scrum Master)

Présentation de référence : `J06_NomEquipe_RH_Presentation_V03.pptx`. Environ **16 minutes de parole** au total.
Les phrases sont à dire avec vos mots ; les **chiffres en gras** sont ceux à ne pas oublier.

---

## Slide 1 — Titre (30 s)

> « Bonjour. Nous sommes l'équipe du groupe 6, sur les ressources humaines de GlobalTech Industries.
> Nous allons vous montrer notre démarche complète : partir du besoin métier, passer par les données, les
> transformations et l'architecture, chiffrer les coûts, et terminer par une décision Go / No-Go.
> Chacun présentera la partie qui correspond à son métier. Je suis Antoine, Data Engineer et Scrum Master. »

## Slide 2 — Notre démarche (1 min)

> « Vous nous avez demandé de montrer la démarche, pas seulement le résultat. Voici les sept étapes que nous
> avons suivies, et qui les porte.
> Hugo commence par le besoin et l'explication métier. Alexandre présente les données reçues et leur nettoyage.
> Je présente les transformations, l'architecture et les coûts. Et nous concluons ensemble par la décision.
> À chaque étape, nous dirons ce que nous avons fait, le choix retenu, et pourquoi. »

## Slide 3 — La chaîne en 30 secondes (45 s)

*Cliquer sur la vidéo pour la lancer.*

> « Avant d'entrer dans le détail, voici en 30 secondes le parcours des données : les 15 fichiers du client,
> la couche Bronze, la couche Silver où **235 lignes** sont écartées et tracées, le schéma en étoile Gold, les
> **10 contrôles**, les KPI dans Power BI, et la couche temps réel avec Kafka et Flink. »

*Après la vidéo :* « Hugo, à toi pour le besoin métier. »

---

## Slide 16 — Chaque couche a un objectif (2 min)

*Après la slide 15, présentée par Alexandre.*

> « Une fois les données nettoyées, comment sont-elles transformées ? Nous avons choisi une architecture en trois
> couches, et chacune a un objectif précis.
> **Bronze**, c'est la traçabilité : les fichiers du client sont gardés tels quels, et chaque ligne garde son
> fichier et son numéro d'origine. On peut toujours remonter d'un chiffre à sa source.
> **Silver**, c'est la fiabilité : on type les données, on dédoublonne, on applique les règles du client, et ce
> qui est écarté part dans une table de rejets.
> **Gold**, c'est l'analyse : un schéma en étoile, prêt pour Power BI, avec les petits groupes masqués.
> Et **Power BI**, c'est la décision.
> Le tout tient dans **6 notebooks Spark**, et la chaîne complète tourne en **1 minute 51**. Le même code tourne
> dans Fabric, dans Colab et en local, sans réécriture. »

*Transition :* « Suzanne va vous montrer ce que ces données racontent. »

---

## Slide 21 — Temps 3 · Solution et coûts (15 s)

> « Temps 3 : l'architecture retenue, pourquoi, et combien elle coûte. Et nos coûts sont mesurés, pas estimés. »

## Slide 22 — Une architecture à deux vitesses (2 min)

> « Nous avons retenu une architecture Lambda : deux chaînes, à deux rythmes.
> La **chaîne batch**, chaque jour : le Data Lake OneLake joue le rôle du HDFS du cours, Spark transforme les
> données, un point d'accès SQL joue le rôle de Hive, et Power BI affiche les KPI. C'est la référence : complète,
> contrôlée, reproductible. Elle couvre **4 besoins sur 5** identifiés au Temps 1.
> La **chaîne vitesse** : chaque badge passe dans Kafka, et Flink déclenche une alerte quand une journée dépasse
> 12 heures. C'est le seul besoin qui se joue dans la journée. Nous l'avons testée : **800 badges, 20 alertes**,
> exactement le nombre attendu.
> Pourquoi pas tout en temps réel ? Parce que le batch applique toutes les règles et corrige ce que la vitesse
> approxime : par exemple, **215 dates ambiguës** sont invisibles en temps réel. »

## Slide 23 — Des coûts mesurés à chaque exécution (2 min)

> « Pour les coûts, nous n'avons pas voulu deviner. Chaque notebook se mesure lui-même avec **sparkMeasure**, un
> outil open source du CERN : durée, temps processeur, lignes lues. Un script mesure aussi la consommation de
> Kafka et Flink. Un dernier notebook convertit tout en euros avec une grille de prix publique et sourcée, au
> format standard FOCUS de la FinOps Foundation.
> Résultat : une chaîne complète coûte **1 centime** sur Fabric. Kafka et Flink consomment **1,5 Go** de mémoire.
> La solution complète coûte environ **93 euros par mois**. Et le premier poste, à **65 %**, ce ne sont pas les
> serveurs : ce sont les licences Power BI. »

## Slide 24 — Trois leviers FinOps (2 min)

> « Ces mesures nous ont donné trois leviers.
> Un : **éteindre la capacité Fabric** en dehors d'une fenêtre d'une heure par jour. On passe de 226 à 7 euros
> par mois, soit **−97 %**.
> Deux : **mesurer avant d'acheter**. Au jugé, on aurait pris une machine de 8 Go pour Kafka et Flink. La mesure
> montre que 4 Go suffisent : **−50 %**.
> Trois : dans la version simple, **90 %** du coût, ce sont les licences. Le vrai levier, c'est le nombre de
> lecteurs du rapport, pas l'optimisation du code.
> Un point d'honnêteté : Spark n'utilise que 5 % des cœurs sur nos 800 lignes. C'est assumé : Spark est là pour
> tenir la volumétrie réelle de GlobalTech sans réécrire la chaîne. »

## Slide 25 — Colab pour construire, Fabric ensuite (2 min)

> « Pourquoi Colab ? Parce qu'il est gratuit, sans installation, et branché sur notre Drive commun : chacun de
> nous peut exécuter toute la chaîne depuis son navigateur.
> Mais Colab n'est pas fait pour des données RH réelles : ce sont des comptes Google personnels, sans garantie de
> service. La cible de production, c'est **Fabric** : les données restent dans le tenant de l'entreprise.
> Et ce choix ne coûte rien, parce que le même code tourne aux deux endroits.
> Dernier point, important pour nous : notre Data Analyst a perdu tout son travail une fois. Aujourd'hui, le code
> est **versionné sur GitHub** et **idempotent** : relancer redonne exactement les mêmes résultats. Corriger une
> erreur, c'est relancer : **2 minutes et 1 centime**. »

*Transition :* « Hugo va maintenant vous présenter les trois scénarios. »

---

## Slide 29 — Notre recommandation (2 min, vous concluez pour l'équipe)

> « Notre recommandation au PDG est double.
> **GO pour la version simple**, maintenant : la chaîne quotidienne et Power BI. Elle répond à 4 besoins sur 5,
> elle donne au COMEX des chiffres fiables dès le prochain comité, et elle se rembourse en **6 mois**.
> **NO-GO pour le temps réel aujourd'hui** : il coûte **2 564 euros de plus par an**, et dans sa forme actuelle,
> l'alerte arrive quand la journée de 12 heures est déjà faite.
> Il devient un GO en phase 2 si trois conditions sont réunies : un manager désigné pour agir dans la journée,
> des badges reçus en direct, et une alerte dès 10 heures de présence. Le prototype existe déjà. »

## Slide 30 — Toute la démarche est documentée (1 min)

> « Tout ce que nous venons de présenter est documenté et versionné sur GitHub : un document par Temps, le
> compte rendu de la mise en place des données, le journal des décisions, et un site de documentation de
> **14 pages**, où chaque flux et chaque schéma est dessiné. N'importe qui peut reprendre le projet et rejouer
> la chaîne en **2 minutes**. »

## Slide 31 — Avancement par jalon (1 min 30)

> « Côté pilotage : nous suivons les 7 jalons du sujet. J1, J3, J4, J5 et J6 sont faits : le tableau de bord
> est vérifié, les 16 KPI sont identiques. Les user stories du J2 sont à finaliser.
> Nous travaillons en Scrum : un Kanban, un journal où **24 décisions** sont tracées, parce qu'aucune règle ne
> change sans trace, et **11 risques** revus chaque semaine. »

*Transition :* « Hugo conclut avec ce dont nous avons besoin de votre part. »

---

## Questions probables, et que répondre

| Question | Réponse courte |
|---|---|
| Pourquoi Spark pour si peu de données ? | Le pack est un extrait de 800 lignes par fichier. Spark tient la volumétrie réelle sans réécrire la chaîne. On l'a mesuré : 5 % des cœurs utilisés, c'est assumé et chiffré. |
| D'où viennent vos prix ? | Grilles publiques de Microsoft relevées en décembre 2026, chacune avec sa source dans le notebook `nb_06_finops`. Les durées, elles, sont mesurées. |
| Qu'est-ce que l'idempotence ? | Relancer la chaîne redonne exactement les mêmes tables, sans doublon. Le notebook 4 le vérifie à chaque exécution en comparant les KPI au run précédent. |
| Que se passe-t-il si le client change une règle ? | On change une valeur dans la cellule 0 des notebooks, on relance, et le contrôle d'idempotence montre quels KPI ont bougé. |
| Pourquoi pas Eventstream de Fabric au lieu de Kafka ? | Kafka et Flink sont au programme du cours et tournent gratuitement sous Docker. Eventstream reste l'option dans Fabric ; un pont existe, mais il n'est pas encore testé. |
| Le temps réel, ça marche vraiment ? | Oui, en simulation : 800 badges rejoués, 20 alertes, le nombre attendu. Il manque un vrai flux de badges : c'est une condition de la phase 2. |
