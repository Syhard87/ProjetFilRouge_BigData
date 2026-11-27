"""Convertit les notebooks .py (cellules « # %% ») en .ipynb importables dans Microsoft Fabric.

Usage : python outils/py_vers_ipynb.py
Les .py restent la référence (lisibles dans GitHub, exécutables en local) ; les .ipynb sont régénérés.
"""
import json
import re
from pathlib import Path

DOSSIER = Path(__file__).resolve().parents[1] / "06_ETL_Data_Quality" / "notebooks"


def cellules(source: str):
    for bloc in re.split(r"^# %%", source, flags=re.M)[1:]:
        entete, _, corps = bloc.partition("\n")
        if "[markdown]" in entete:
            texte = "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in corps.strip().splitlines())
            yield {"cell_type": "markdown", "metadata": {}, "source": texte.splitlines(keepends=True)}
        else:
            yield {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                   "source": corps.strip("\n").splitlines(keepends=True)}


for py in sorted(DOSSIER.glob("nb_*.py")):
    nb = {"cells": list(cellules(py.read_text(encoding="utf-8"))),
          "metadata": {"kernelspec": {"name": "synapse_pyspark", "display_name": "Synapse PySpark",
                                      "language": "python"},
                       "language_info": {"name": "python"}},
          "nbformat": 4, "nbformat_minor": 5}
    py.with_suffix(".ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{py.with_suffix('.ipynb').name} : {len(nb['cells'])} cellules")
