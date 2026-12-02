"""FinOps de la couche vitesse : mesure ce que Kafka et Flink consomment vraiment (processeur, mémoire).

Outil utilisé : `docker stats`, livré avec Docker (gratuit). Pendant la mesure, lancer le simulateur dans un
autre terminal pour que les jobs Flink travaillent :
  python simulateur_badges.py --cible kafka --nombre 800 --pause 0.05

Usage :
  docker compose up -d
  python mesurer_vitesse.py --duree 120 --pas 5
Résultat : finops_vitesse.csv (une ligne par conteneur + une ligne TOTAL), relu par nb_06_finops pour
dimensionner la machine virtuelle qui ferait tourner la couche vitesse 24 h/24.
"""
import argparse
import csv
import json
import subprocess
import time
from pathlib import Path

PROJET = "rh-couche-vitesse"
SORTIE = Path(__file__).resolve().parent / "finops_vitesse.csv"
UNITES = {"B": 1 / 2**20, "KiB": 1 / 1024, "MiB": 1, "GiB": 1024, "kB": 1 / 1024, "MB": 1, "GB": 1024}


def en_mio(texte: str) -> float:
    """'1.234GiB' → 1263.6 (Mio)."""
    texte = texte.strip()
    for unite in sorted(UNITES, key=len, reverse=True):
        if texte.endswith(unite):
            return float(texte[: -len(unite)]) * UNITES[unite]
    return float(texte)


def releve() -> dict:
    sortie = subprocess.run(["docker", "stats", "--no-stream", "--format", "{{json .}}"],
                            capture_output=True, text=True, check=True).stdout
    mesures = {}
    for ligne in sortie.splitlines():
        d = json.loads(ligne)
        if d["Name"].startswith(PROJET):
            service = d["Name"].removeprefix(PROJET + "-").rsplit("-", 1)[0]
            mesures[service] = (float(d["CPUPerc"].rstrip("%")), en_mio(d["MemUsage"].split("/")[0]))
    return mesures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duree", type=int, default=120, help="durée totale de la mesure, en secondes")
    parser.add_argument("--pas", type=int, default=5, help="secondes entre deux relevés")
    args = parser.parse_args()

    series: dict[str, list] = {}
    fin = time.time() + args.duree
    while time.time() < fin:
        for service, valeurs in releve().items():
            series.setdefault(service, []).append(valeurs)
        time.sleep(args.pas)
    if not series:
        raise SystemExit("Aucun conteneur rh-couche-vitesse : lancer d'abord « docker compose up -d ».")

    lignes = []
    for service, v in sorted(series.items()):
        cpu, mem = [x[0] for x in v], [x[1] for x in v]
        lignes.append({"service": service, "releves": len(v), "cpu_moyen_pct": round(sum(cpu) / len(cpu), 1),
                       "cpu_max_pct": round(max(cpu), 1), "ram_moyenne_mio": round(sum(mem) / len(mem)),
                       "ram_max_mio": round(max(mem))})
    lignes.append({"service": "TOTAL", "releves": max(l["releves"] for l in lignes),
                   **{k: round(sum(l[k] for l in lignes), 1) for k in
                      ("cpu_moyen_pct", "cpu_max_pct", "ram_moyenne_mio", "ram_max_mio")}})
    with open(SORTIE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    for l in lignes:
        print(f"{l['service']:<14} CPU moyen {l['cpu_moyen_pct']:>6} %  max {l['cpu_max_pct']:>6} %   "
              f"RAM moyenne {l['ram_moyenne_mio']:>7} Mio  max {l['ram_max_mio']:>7} Mio")
    print(f"\n100 % = 1 cœur entier. Écrit : {SORTIE}")


if __name__ == "__main__":
    main()
