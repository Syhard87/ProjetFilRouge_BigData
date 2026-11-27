-- Couche vitesse RH : deux traitements Flink SQL en continu sur le topic Kafka « badges ».
--   1. alertes_rh         : chaque pointage hors règle, à la seconde (journée > 12 h, sortie avant l'entrée)
--   2. stats_mode_travail : sur site / télétravail, par fenêtre d'une minute
-- Soumis automatiquement par le service « flink-jobs » de docker-compose.yml.

SET 'pipeline.name' = 'rh-couche-vitesse';

-- Source : le flux de badges envoyé par simulateur_badges.py
CREATE TABLE badges (
    event_id          STRING,
    horodatage        STRING,
    employee_id       STRING,
    heure_entree      STRING,
    heure_sortie      STRING,
    heures_declarees  DOUBLE,
    mode_travail      STRING,
    source            STRING,
    ts AS TO_TIMESTAMP(REPLACE(SUBSTRING(horodatage FROM 1 FOR 19), 'T', ' ')),
    WATERMARK FOR ts AS ts - INTERVAL '5' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = 'badges',
    'properties.bootstrap.servers' = 'kafka:9092',
    'properties.group.id' = 'flink-rh',
    'scan.startup.mode' = 'earliest-offset',
    'format' = 'json',
    'json.ignore-parse-errors' = 'true'
);

-- Sortie 1 : une alerte par pointage hors règle
CREATE TABLE alertes_rh (
    event_id          STRING,
    employee_id       STRING,
    horodatage        TIMESTAMP(3),
    heures_declarees  DOUBLE,
    mode_travail      STRING,
    motif             STRING
) WITH (
    'connector' = 'kafka',
    'topic' = 'alertes_rh',
    'properties.bootstrap.servers' = 'kafka:9092',
    'format' = 'json'
);

-- Sortie 2 : agrégat par fenêtre d'une minute
CREATE TABLE stats_mode_travail (
    fenetre_debut     TIMESTAMP(3),
    fenetre_fin       TIMESTAMP(3),
    mode_travail      STRING,
    nb_pointages      BIGINT,
    heures_moyennes   DOUBLE
) WITH (
    'connector' = 'kafka',
    'topic' = 'stats_mode_travail',
    'properties.bootstrap.servers' = 'kafka:9092',
    'format' = 'json'
);

EXECUTE STATEMENT SET
BEGIN
    INSERT INTO alertes_rh
    SELECT event_id, employee_id, ts, heures_declarees, mode_travail,
           CASE WHEN heures_declarees > 12 THEN 'Journée de plus de 12 h'
                ELSE 'Heure de sortie avant l''heure d''entrée' END
    FROM badges
    WHERE heures_declarees > 12
       OR (heure_sortie IS NOT NULL AND heure_sortie < heure_entree);

    INSERT INTO stats_mode_travail
    SELECT window_start, window_end, mode_travail, COUNT(*), ROUND(AVG(heures_declarees), 2)
    FROM TABLE(TUMBLE(TABLE badges, DESCRIPTOR(ts), INTERVAL '1' MINUTE))
    GROUP BY window_start, window_end, mode_travail;
END;
