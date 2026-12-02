# Temps 4 — Go / No-Go et retour sur investissement

> Projet fil rouge · Groupe 6 Ressources humaines · mission GlobalTech Industries
> Version V01 du 02/12/2026 · rédaction : Antoine, à compléter et valider par Hugo (hypothèses métier) et
> toute l'équipe · Compétence évaluée : **Valeur métier**

---

## La décision en une page (pour le PDG)

> **Recommandation**
>
> ✅ **GO pour la version simple** (chaîne de données quotidienne + tableau de bord Power BI), à lancer maintenant.
>
> ⏸️ **NO-GO pour le temps réel aujourd'hui**, mais **GO conditionnel en phase 2** si trois conditions sont
> réunies (voir § 7).

| | 1. Ne rien faire | **2. Version simple** | 3. Solution complète |
|---|---:|---:|---:|
| Construction | 0 € | **9 000 €** | 15 750 € |
| Exploitation par mois | 1 800 € | **292 €** | 318 € |
| Coût sur 3 ans | 64 800 € | **19 512 €** | 27 203 € |
| Gain net sur 3 ans par rapport à « ne rien faire » | — | **+ 45 288 €** | + 37 597 € |
| Retour sur investissement | — | **6 mois** | 11 mois |
| Chiffres fiables pour le COMEX | ❌ | ✅ | ✅ |
| Alerte « journée de plus de 12 h » | ❌ | Le lendemain matin | À la sortie du salarié |

**Pourquoi la version simple :**
- elle rend fiables les chiffres que le COMEX conteste aujourd'hui (le turnover à 35 % est en réalité de 3,8 %) ;
- elle est remboursée en 6 mois par le seul temps de consolidation manuelle économisé ;
- elle est rentable dès que la consolidation actuelle dépasse **1,2 jour par mois**.

**Pourquoi pas encore le temps réel :** il coûte 2 564 € de plus par an. Dans sa forme actuelle, il prévient
une journée de plus de 12 h **au moment où elle se termine**, pas avant. Son bénéfice reste donc à démontrer.

---

## 1. La démarche, du besoin à la décision

```mermaid
flowchart LR
    B["Besoin métier<br/>(Temps 1)"] --> D["Données<br/>15 sources, 142 anomalies"]
    D --> T["Transformations<br/>Bronze → Silver → Gold"]
    T --> A["Architecture<br/>Lambda (Temps 3)"]
    A --> C["Coûts mesurés<br/>FinOps (Temps 3)"]
    C --> R["ROI<br/>3 scénarios"]
    R --> G{"Go / No-Go"}
```

Les coûts de ce business case ne sont pas estimés au jugé. Ils viennent de la table `finops_scenarios`,
calculée par `nb_06_finops` à partir des **durées et consommations mesurées** (voir
`J04_NomEquipe_RH_FinOps_Temps3_V01.md`).

## 2. Les trois scénarios

| | 1. Ne rien faire | 2. Version simple | 3. Solution complète |
|---|---|---|---|
| **Contenu** | Consolidation Excel manuelle des 15 sources | Chaîne batch quotidienne Bronze → Silver → Gold, contrôles, Power BI | Version simple + couche vitesse Kafka + Flink |
| **Ce que voit la DRH** | Des chiffres contradictoires (turnover à 35 %, 22 % ou 18 % selon qui calcule) | 16 KPI contrôlés, identiques d'un jour à l'autre, avec la qualité de chaque source | La même chose, plus une alerte à la sortie de chaque journée de plus de 12 h |
| **Fraîcheur** | Mensuelle, au mieux | Chaque matin | Chaque matin + à la seconde pour les badges |
| **Dépendance aux personnes** | Forte : une personne, un fichier Excel | Faible : chaîne versionnée, rejouable par n'importe qui | Faible |

## 3. Les coûts

| Poste | 1. Ne rien faire | 2. Version simple | 3. Solution complète | Source |
|---|---:|---:|---:|---|
| Construction (jours × 450 €) | 0 € | 9 000 € (20 j) | 15 750 € (35 j) | Hypothèse de l'équipe |
| Calcul batch (Fabric F2, 1 h par jour ouvré) | — | 6,81 €/mois | 6,81 €/mois | Mesuré + grille Microsoft |
| Licences Power BI (5 lecteurs) | — | 60,20 €/mois | 60,20 €/mois | Grille Microsoft |
| Couche vitesse 24 h/24 (VM 2 vCPU, 4 Go) | — | — | 26,13 €/mois | Mesuré + grille Microsoft |
| Travail manuel restant | 1 800 €/mois (4 j) | 225 €/mois (0,5 j) | 225 €/mois (0,5 j) | Hypothèse, **à valider avec le client** |
| **Exploitation mensuelle** | **1 800 €** | **292 €** | **318 €** | |

Le premier poste de dépense n'est pas la technique (67 à 93 € par mois). Ce sont le **travail humain**,
aujourd'hui, et les **licences Power BI**, demain.

## 4. Les bénéfices

### Chiffrés dans le retour sur investissement (approche prudente)

Le temps de consolidation manuelle économisé, et rien d'autre : **3,5 jours par mois**, soit
**18 900 € par an**.

### Réels mais non chiffrés (marge de sécurité du business case)

| Bénéfice | Constat actuel | Après la solution |
|---|---|---|
| **Décisions sur des chiffres justes** | Le COMEX hésite entre 35 %, 22 % et 18 % de turnover | 3,8 % (groupe), 4,8 % (Sales), formule unique et expliquée. Un plan de rétention lancé sur un faux 35 % coûterait bien plus que la solution |
| **Conformité des formations obligatoires** | 31 % de conformité, 136 formations non conformes, audit en cours (mail d'E. Schneider) | Liste des non-conformes chaque matin, par département |
| **Effectif gouverné** | L'effectif varie de 655 à 800 selon la lecture | 721 présents au 31/12/2025, une seule définition |
| **Protection des données (RGPD)** | Fichiers nominatifs qui circulent | Accès par couche, paie individuelle isolée, groupes de moins de 5 personnes masqués |
| **Continuité** | Le travail d'une personne a déjà été perdu une fois | Chaîne versionnée, reconstruite en 2 minutes |

## 5. Retour sur investissement

| | 2. Version simple | 3. Solution complète |
|---|---:|---:|
| Investissement (construction) | 9 000 € | 15 750 € |
| Gain annuel par rapport à « ne rien faire » | 18 096 € | 17 782 € |
| **Délai de retour sur investissement** | **6 mois** | **10,6 mois** |
| Gain net sur 3 ans | 45 288 € | 37 597 € |
| ROI à 3 ans ((gains − investissement) ÷ investissement) | **503 %** | 239 % |

### Coût cumulé sur 3 ans

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#E76F51, #2A9D8F, #F2A541"}}}}%%
xychart-beta
    title "Coût cumulé (€) selon les mois"
    x-axis "Mois" [0, 6, 12, 18, 24, 30, 36]
    y-axis "Coût cumulé (€)" 0 --> 70000
    line "1. Ne rien faire" [0, 10800, 21600, 32400, 43200, 54000, 64800]
    line "2. Version simple" [9000, 10752, 12504, 14256, 16008, 17760, 19512]
    line "3. Solution complète" [15750, 17659, 19568, 21477, 23386, 25294, 27203]
```

Les courbes « ne rien faire » et « version simple » se croisent **au 6ᵉ mois** : à partir de là, chaque mois
de version simple économise environ 1 500 €.

## 6. Sensibilité : et si nos hypothèses étaient fausses ?

L'hypothèse qui pèse le plus est le **temps de consolidation manuelle actuel**, fixé à 4 jours par mois. Voici
le résultat selon sa vraie valeur :

| Consolidation manuelle actuelle | 2. Version simple : retour | ROI à 3 ans | 3. Solution complète : retour | ROI à 3 ans |
|---|---:|---:|---:|---:|
| 1 jour / mois | 57 mois | −37 % ❌ | 120 mois | −70 % ❌ |
| 1,5 jour / mois | 24 mois | +53 % | 44 mois | −18 % ❌ |
| 2 jours / mois | 15 mois | +143 % | 27 mois | +33 % |
| 3 jours / mois | 8,5 mois | +323 % | 15 mois | +136 % |
| **4 jours / mois (hypothèse)** | **6 mois** | **+503 %** | **11 mois** | **+239 %** |
| 6 jours / mois | 3,7 mois | +863 % | 6,6 mois | +444 % |

**Seuils de rentabilité :**
- version simple : rentable sur 3 ans dès **1,2 jour** de consolidation par mois, et sur 1 an dès 2,3 jours ;
- solution complète : rentable sur 3 ans dès **1,7 jour** par mois, et sur 1 an dès 3,6 jours.

👉 **La question à poser au client** : combien de jours par mois l'équipe RH passe-t-elle aujourd'hui à
consolider ces fichiers ? Au-delà de 1,2 jour, la version simple est rentable.

## 7. Le temps réel vaut-il son surcoût ?

| | |
|---|---|
| Surcoût de la solution complète sur 3 ans | 7 691 €, soit **2 564 € par an** |
| Équivalent en risque juridique évité | Environ **3,4 infractions par an** à la durée maximale du travail. En France, c'est une contravention de 4ᵉ classe, jusqu'à 750 € par salarié concerné : ordre de grandeur à faire confirmer par un juriste, et à adapter pays par pays |
| Ce que fait l'alerte aujourd'hui | Elle se déclenche **quand le salarié badge sa sortie** après plus de 12 h : la journée est déjà dépassée |
| Ce que la version simple fait déjà | La même information **le lendemain matin**, sans surcoût |

**Conclusion : NO-GO aujourd'hui.** Le gain réel du temps réel sur la version simple se limite à quelques
heures d'avance, sur un événement déjà survenu.

**GO conditionnel en phase 2**, si les trois conditions suivantes sont réunies :

1. **Un décideur identifié qui agit dans la journée** : le manager ou le RH du site, avec une consigne claire
   (à confirmer au Temps 1 : qui reçoit l'alerte, et que fait-il ?).
2. **Un vrai flux de badges en direct** : aujourd'hui, nous n'avons que des fichiers. Il faut l'accord du
   fournisseur de badgeuses et du DPO.
3. **Une alerte préventive** : déclencher dès **10 h de présence** (entrée badgée sans sortie), pour que le
   manager puisse encore agir. C'est une évolution simple de la règle Flink.

La couche vitesse existe déjà à l'état de prototype, testé avec 800 badges et 20 alertes. Une partie des
15 jours de construction supplémentaires est donc déjà faite. Le reste porte sur l'intégration au vrai système
de badges et sur l'alerte préventive.

## 8. Les risques

| Risque | Scénario | Probabilité | Impact | Réponse |
|---|---|---|---|---|
| Décisions prises sur des chiffres faux (turnover 35 %) | 1 | **Élevée** (déjà arrivé) | **Élevé** | La version simple le supprime |
| Échec de l'audit des formations obligatoires | 1 | Moyenne | Élevé | Suivi quotidien des non-conformes (scénarios 2 et 3) |
| Perte du travail d'une personne clé | 1 | **Élevée** (déjà arrivé) | Moyen | Code versionné et rejouable |
| Réponses du client qui changent les règles (5 relances ouvertes) | 2, 3 | Élevée | Faible | Règles paramétrées en un seul endroit, chaîne rejouée en 2 minutes |
| Sources de mauvaise qualité (142 anomalies) | 2, 3 | Certaine | Moyen | Rejets tracés, page « Qualité » du rapport, remontée au client |
| Hausse des licences Power BI (+40 % en avril 2025) | 2, 3 | Moyenne | Faible | Limiter les lecteurs aux décideurs ; réévaluer chaque année |
| Capacité Fabric oubliée allumée | 2, 3 | Moyenne | Moyen (226 €/mois au lieu de 7 €) | Arrêt automatique, budget et alerte dans Azure Cost Management |
| Alerte temps réel sans personne pour agir | 3 | Élevée aujourd'hui | Moyen | Conditions du § 7 |
| Données personnelles dans le flux de badges | 3 | Faible | Élevé | Flux sans nom ni salaire ; alertes réservées aux RH et au manager |

## 9. Hypothèses à valider avant la présentation

| Hypothèse | Valeur retenue | Qui valide | Effet si elle change |
|---|---|---|---|
| Temps de consolidation manuelle actuel | 4 jours / mois | Hugo, avec le client | Voir § 6 : le seuil de rentabilité est à 1,2 jour |
| Travail manuel restant après la solution | 0,5 jour / mois | Hugo | Faible |
| Coût d'une journée de travail | 450 € | Équipe | Proportionnel |
| Jours de construction | 20 (simple), 35 (complète) | Antoine, Suzanne | Une erreur de 50 % décale le retour de 3 à 5 mois |
| Lecteurs Power BI | 5 | Client | +12 € par mois et par lecteur |
| Taux de change | 0,86 € pour 1 $ | — | Faible |

Toutes ces valeurs sont des paramètres de la cellule 1 de `nb_06_finops` : une correction se reporte en une
exécution.

## 10. Prochaines étapes si le GO est donné

| Étape | Délai | Responsable |
|---|---|---|
| Valider les hypothèses du § 9 et obtenir les réponses aux 5 relances | 1 semaine | Hugo |
| Déployer la chaîne dans Fabric (capacité F2, arrêt automatique) | 1 semaine | Antoine, Suzanne |
| Publier le rapport Power BI et ouvrir les accès aux lecteurs | 2 jours | Suzanne |
| Mettre en place les droits par couche et le masquage | En parallèle | Alexandre |
| Bilan à 3 mois : temps réellement économisé, coût réel (Azure Cost Management) | 3 mois | Équipe |
| Décision phase 2 (temps réel) selon les 3 conditions du § 7 | Au bilan | COMEX |
