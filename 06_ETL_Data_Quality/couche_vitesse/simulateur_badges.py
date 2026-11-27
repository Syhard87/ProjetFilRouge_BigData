"""Couche vitesse (architecture Lambda) : simule un flux de badges vers un Eventstream Fabric.

Les fichiers du client sont des extraits statiques : aucune source n'émet en continu. Ce script rejoue les
pointages de 03_Time_Tracking.csv comme s'ils arrivaient en direct, un événement JSON par pointage.

Usage :
  python simulateur_badges.py --essai              # affiche 5 événements, n'envoie rien
  python simulateur_badges.py --nombre 200 --pause 0.5

Pour l'envoi réel (pip install azure-eventhub), récupérer dans l'Eventstream, source « Point de terminaison
personnalisé » (Custom endpoint), onglet Event Hub : la chaîne de connexion et le nom de l'entité.
Les passer en variables d'environnement, jamais dans le code ni dans Git :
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


def evenements():
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.DictReader(f))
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--essai", action="store_true", help="affiche des événements sans rien envoyer")
    parser.add_argument("--nombre", type=int, default=100)
    parser.add_argument("--pause", type=float, default=1.0, help="secondes entre deux événements")
    args = parser.parse_args()

    flux = evenements()
    if args.essai:
        for _ in range(5):
            print(json.dumps(next(flux), ensure_ascii=False))
        return

    from azure.eventhub import EventData, EventHubProducerClient

    producteur = EventHubProducerClient.from_connection_string(
        os.environ["EVENTSTREAM_CONNEXION"], eventhub_name=os.environ["EVENTSTREAM_ENTITE"])
    with producteur:
        for i in range(args.nombre):
            evt = next(flux)
            lot = producteur.create_batch()
            lot.add(EventData(json.dumps(evt, ensure_ascii=False)))
            producteur.send_batch(lot)
            alerte = "  ⚠️ journée > 12 h" if evt["heures_declarees"] > 12 else ""
            print(f"{i + 1:>4} {evt['employee_id']} {evt['heures_declarees']:>5} h {evt['mode_travail']}{alerte}")
            time.sleep(args.pause)


if __name__ == "__main__":
    main()
