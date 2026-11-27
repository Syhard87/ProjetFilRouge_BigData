"""Affiche en direct ce que produit Flink : les alertes RH et les statistiques par minute.

Usage : python lire_alertes.py                    (Ctrl+C pour arrêter)
        python lire_alertes.py --depuis-le-debut   (relit aussi les messages déjà produits)
Pré-requis : pip install kafka-python, et docker compose up -d dans ce dossier.
"""
import argparse
import json

from kafka import KafkaConsumer

parser = argparse.ArgumentParser()
parser.add_argument("--kafka", default="localhost:9094")
parser.add_argument("--depuis-le-debut", action="store_true")
parser.add_argument("--attente", type=int, default=0, help="arrêt après N secondes sans message (0 = jamais)")
args = parser.parse_args()

consommateur = KafkaConsumer(
    "alertes_rh", "stats_mode_travail", bootstrap_servers=args.kafka,
    auto_offset_reset="earliest" if args.depuis_le_debut else "latest",
    consumer_timeout_ms=args.attente * 1000 if args.attente else float("inf"),
    value_deserializer=lambda v: json.loads(v.decode("utf-8")))

nb = {"alertes_rh": 0, "stats_mode_travail": 0}
for message in consommateur:
    m = message.value
    nb[message.topic] += 1
    if message.topic == "alertes_rh":
        print(f"🚨 {m['horodatage']}  {m['employee_id']}  {m['heures_declarees']:>5} h  {m['motif']}")
    else:
        print(f"📊 {m['fenetre_debut']} → {m['fenetre_fin'][11:]}  {m['mode_travail']:<14} "
              f"{m['nb_pointages']:>3} pointages, {m['heures_moyennes']} h en moyenne")
print(f"\n{nb['alertes_rh']} alertes, {nb['stats_mode_travail']} statistiques reçues")
