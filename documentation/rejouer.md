# Rejouer la chaîne

=== "Google Colab (équipe)"

    1. Dans Google Drive, ajouter un **raccourci** vers `Pack_RH_Expert` dans « Mon Drive ».
    2. Ouvrir `nb_01_bronze.ipynb` depuis le dossier `Notebooks_Spark_RH`, ou depuis GitHub.
    3. **Exécution → Tout exécuter**, puis autoriser l'accès au Drive.
    4. Recommencer avec `nb_02`, `nb_03`, `nb_04`, `nb_05`, puis `nb_06`.
    5. Télécharger `Mon Drive/lake_rh/export_powerbi/` pour Power BI Desktop.

    Les tables sont écrites dans `Mon Drive/lake_rh/`.

=== "Microsoft Fabric (cible)"

    1. Créer les lakehouses `lh_rh_bronze`, `lh_rh_silver`, `lh_rh_gold`.
    2. Déposer les 15 fichiers dans `lh_rh_bronze` → `Files/pack_rh/`.
    3. Importer les `.ipynb` et les exécuter dans l'ordre (`nb_05` est inutile : Power BI lit le lakehouse).
    4. Pour la mesure sparkMeasure : ajouter la bibliothèque `sparkmeasure` et le connecteur
       `ch.cern.sparkmeasure:spark-measure_2.12:0.28` dans l'environnement Spark. Sinon, la mesure se fait au
       chronomètre.

=== "Poste local"

    ```bash
    pip install pyspark==3.5.* "pandas<3" openpyxl pyarrow sparkmeasure   # Java 17 requis
    python 06_ETL_Data_Quality/executer_local.py                          # nb_01 → nb_06, environ 2 min
    ```

    Résultat dans `lake_local/` (non versionné).

=== "Couche vitesse (Docker)"

    ```bash
    cd 06_ETL_Data_Quality/couche_vitesse
    docker compose up -d --build
    pip install kafka-python
    python simulateur_badges.py --cible kafka --nombre 800 --pause 0.2
    python lire_alertes.py --depuis-le-debut          # dans un second terminal
    python mesurer_vitesse.py --duree 100 --pas 5     # FinOps : consommation de Kafka + Flink
    docker compose down
    ```

## Ce site

```bash
pip install mkdocs-material
mkdocs serve        # http://127.0.0.1:8000, mis à jour à chaque modification
mkdocs build        # site statique dans site/
```

Les diagrammes sont écrits en **Mermaid**, directement dans les fichiers `.md` du dossier `documentation/`.
GitHub les affiche aussi, sans MkDocs.
