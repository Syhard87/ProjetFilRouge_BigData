"""Pont entre la couche vitesse locale (Kafka) et Microsoft Fabric (Eventstream).

Fabric ne peut pas lire un Kafka qui tourne sur un poste. Ce script lit les topics Kafka et renvoie chaque
message vers un Eventstream ; dans Fabric, l'Eventstream répartit ensuite :
  - tous les messages      → Eventhouse (table « flux_rh ») : tableau de bord temps réel ;
  - les messages « badges » → lh_rh_bronze (table « bronze_badges_flux ») : archive relue par le batch.

Usage : pip install kafka-python azure-eventhub
        EVENTSTREAM_CONNEXION="Endpoint=sb://…" EVENTSTREAM_ENTITE="es_…" python pont_fabric.py
⚠️ Non testé contre Fabric : la partie Kafka est testée, l'envoi vers l'Eventstream ne l'est pas.
"""
import argparse
import json
import os

from azure.eventhub import EventData, EventHubProducerClient
from kafka import KafkaConsumer

parser = argparse.ArgumentParser()
parser.add_argument("--kafka", default="localhost:9094")
parser.add_argument("--topics", nargs="+", default=["badges", "alertes_rh", "stats_mode_travail"])
args = parser.parse_args()

consommateur = KafkaConsumer(*args.topics, bootstrap_servers=args.kafka, group_id="pont-fabric",
                             auto_offset_reset="latest",
                             value_deserializer=lambda v: json.loads(v.decode("utf-8")))
producteur = EventHubProducerClient.from_connection_string(
    os.environ["EVENTSTREAM_CONNEXION"], eventhub_name=os.environ["EVENTSTREAM_ENTITE"])

with producteur:
    for n, message in enumerate(consommateur, start=1):
        lot = producteur.create_batch()
        lot.add(EventData(json.dumps({"type": message.topic, **message.value}, ensure_ascii=False)))
        producteur.send_batch(lot)
        print(f"{n:>5} {message.topic:<20} → Eventstream", flush=True)
