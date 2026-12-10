# 12_Soutenance

Supports de restitution et de soutenance.

| Fichier | Contenu |
|---|---|
| `J06_NomEquipe_RH_Presentation_V01.pptx` | *Ancienne version, remplacée par la V02.* Présentation de l'équipe (19 slides, une partie par membre, notes de présentation sur chaque slide, vidéo intégrée en slide 4) |
| `J06_NomEquipe_RH_VideoChaine_V01.mp4` | Animation de 34 s : le parcours des données, de Bronze aux KPI et aux alertes Kafka + Flink (image et musique générées par du code) |
| `J07_NomEquipe_RH_Presentation_Temps1a4_V01.pptx` | Version courte de la V02, sans vidéo ni parties individuelles : **séance Temps 1 → Temps 4** (25 slides, trame du mail de Mme Ghaddab : besoin → données → transformations → architecture → coûts → ROI → Go / No-Go), un présentateur par slide, notes de présentation sur chaque slide. Généré par `outils/generer_presentation_temps1a4.js` |
| `J06_NomEquipe_RH_Presentation_V02.pptx` | *Remplacée par la V03.* Présentation de référence (31 slides, environ 45 min) : trame Temps 1 → Temps 4 et parties de chacun (questions d'Hugo, tests d'Alexandre, analyse de Suzanne, pilotage d'Antoine), vidéo de la chaîne en slide 3, notes de présentation sur chaque slide. Générée par `outils/generer_presentation_v02.js` |
| **`J06_NomEquipe_RH_Presentation_V03.pptx`** | **Présentation de référence pour toute l'équipe** (33 slides, environ 47 min, 2,3 Mo) : V02 + capture réelle de la page Vérification de Power BI (slide 20), slide sur la documentation (slide 30), J6 terminé, vidéo allégée. Générée par `outils/generer_presentation_v03.js` (médias dans `medias/`) |
| **`J08_NomEquipe_RH_DossierFinancier_V01.pptx`** | **Oral avec le jury financier** (13 slides, environ 15 min, 0,2 Mo), pour un public métier : décision en 4 chiffres, flux avec le coût de chaque étape, répartition des 93 €/mois, étude des 3 solutions (investissement, fonctionnement, coût total 3 ans), benchmarks avec prix (plateformes, temps réel, licences Power BI Pro / F64), démarche FinOps, sensibilité du ROI, plan de dépense, annexe des prix et sources. Présentateur et notes sur chaque slide. Généré par `outils/generer_dossier_financier.js` |
