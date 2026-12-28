#!/usr/bin/env python3
"""Génère un petit jeu de données de test au format JSONL.

Usage:
    python3 scripts/ingestion/generer_donnees_test.py [--sorties data/flux_jour.jsonl] [--nb 200]

Les données ne sont jamais versionnées (data/ est dans .gitignore).
"""

import argparse
import json
import random
from datetime import datetime, timedelta

LIGNES = ["L1", "L2", "L3", "L4", "N1"]
ARRETS = ["A01", "A02", "A03", "A04", "A05", "B01", "B02", "C01"]
METEO = ["beau", "nuageux", "pluvieux", "orageux"]
ETAT_TRAFIC = ["fluide", "dense", "bloque"]

DELAIS = [0, 30, 60, 120, 300, 600, 900, 901, 1800]
RETARDS = [-120, -60, -30, 0, 30, 60, 120, 300]


def generer_message(i, depart):
    horodatage = depart + timedelta(seconds=i * 15)
    delai = random.choice(DELAIS)
    recu_a = horodatage + timedelta(seconds=delai)
    retard = random.choice(RETARDS)
    return {
        "horodatage": horodatage.isoformat(),
        "recu_a": recu_a.isoformat(),
        "code_ligne": random.choice(LIGNES),
        "id_bus": 100 + i,
        "code_arret": random.choice(ARRETS),
        "montees": random.randint(0, 20),
        "descentes": random.randint(0, 10),
        "retard_s": retard,
        "meteo": random.choice(METEO),
        "etat_trafic": random.choice(ETAT_TRAFIC),
    }


def main():
    ap = argparse.ArgumentParser(description="Génère un petit jeu de données de test JSONL.")
    ap.add_argument("--sortie", default="data/flux_jour.jsonl", help="Fichier de sortie JSONL")
    ap.add_argument("--nb", type=int, default=200, help="Nombre de messages à générer")
    ap.add_argument("--depart", default="2026-09-01T07:45:00", help="Horodatage de début (ISO)")
    args = ap.parse_args()

    depart = datetime.fromisoformat(args.depart)

    import os
    os.makedirs(os.path.dirname(args.sortie), exist_ok=True)

    with open(args.sortie, "w", encoding="utf-8") as f:
        for i in range(args.nb):
            f.write(json.dumps(generer_message(i, depart), ensure_ascii=False) + "\n")

    print(f"{args.nb} messages generes dans {args.sortie}")


if __name__ == "__main__":
    main()
