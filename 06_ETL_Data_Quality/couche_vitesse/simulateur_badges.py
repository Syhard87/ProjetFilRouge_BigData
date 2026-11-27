"""Couche vitesse (architecture Lambda) : simule le flux des badgeuses.

Les fichiers du client sont des extraits statiques : aucune source n'émet en continu. Ce script rejoue les
pointages de 03_Time_Tracking.csv comme s'ils arrivaient en direct, un événement JSON par pointage.
En production, la source serait le système de badgeuse lui-même.

Usage :
  python simulateur_badges.py --cible essai                         # affiche 5 événements, n'envoie rien
  python simulateur_badges.py --cible kafka --nombre 800 --pause 0.2
  python simulateur_badges.py --cible eventstream --nombre 200      # envoi direct vers Fabric (option)

Cibles :
  kafka        Kafka de docker-compose.yml (pip install kafka-python), adresse modifiable par --kafka
  eventstream  Eventstream Fabric, source « Point de terminaison personnalisé » (pip install azure-eventhub).
               Chaîne de connexion et nom d'entité en variables d'environnement, jamais dans le code :
               EVENTSTREAM_CONNEXION="Endpoint=sb://…"   EVENTSTREAM_ENTITE="es_…"
"""
import argparse
import csv
import json
import os
import random
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / "data" / "raw" / "03_Time_Tracking.csv"
MODES = {"Remote": "Télétravail", "Home": "Télétravail", "Site": "Sur site", "Office": "Sur site"}


def evenements(melanger: bool = True):
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.DictReader(f))
    if melanger:
        random.shuffle(lignes)
    for l in lignes:
        yield {
            "event_id": str(uuid.uuid4()),
            "horodatage": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "employee_id": l["Employee_ID"],
            "heure_entree": l["Clock_In"],
            "heure_sortie": l["Clock_Out"] or None,
            "heures_declarees": float(l["Reported_Hours"]),
            "mode_travail": MODES.get(l["Work_Mode"], "Non renseigné"),
            "source": l["Source"],
        }


def envoyeur_kafka(adresse: str):
    from kafka import KafkaProducer

    producteur = KafkaProducer(bootstrap_servers=adresse,
                               value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
                               key_serializer=lambda k: k.encode("utf-8"))
    return (lambda evt: producteur.send("badges", key=evt["employee_id"], value=evt)), producteur.flush


def envoyeur_eventstream():
    from azure.eventhub import EventData, EventHubProducerClient

    producteur = EventHubProducerClient.from_connection_string(
        os.environ["EVENTSTREAM_CONNEXION"], eventhub_name=os.environ["EVENTSTREAM_ENTITE"])

    def envoyer(evt):
        lot = producteur.create_batch()
        lot.add(EventData(json.dumps(evt, ensure_ascii=False)))
        producteur.send_batch(lot)
    return envoyer, producteur.close


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cible", choices=["essai", "kafka", "eventstream"], default="essai")
    parser.add_argument("--nombre", type=int, default=100, help="nombre d'événements (800 au maximum)")
    parser.add_argument("--pause", type=float, default=0.5, help="secondes entre deux événements")
    parser.add_argument("--kafka", default="localhost:9094", help="adresse du broker Kafka")
    args = parser.parse_args()

    flux = evenements()
    if args.cible == "essai":
        for _ in range(5):
            print(json.dumps(next(flux), ensure_ascii=False))
        return

    envoyer, terminer = envoyeur_kafka(args.kafka) if args.cible == "kafka" else envoyeur_eventstream()
    try:
        for i, evt in zip(range(args.nombre), flux):
            envoyer(evt)
            alerte = "  ⚠️ journée > 12 h" if evt["heures_declarees"] > 12 else ""
            print(f"{i + 1:>4} {evt['employee_id']} {evt['heures_declarees']:>5} h {evt['mode_travail']}{alerte}",
                  flush=True)
            time.sleep(args.pause)
    finally:
        terminer()


if __name__ == "__main__":
    main()
