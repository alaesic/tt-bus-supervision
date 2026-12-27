import json
from datetime import datetime
from statistics import mean

fichier = "donnees/flux_jour.jsonl"

delais = []
messages_uniques = set()
doublons = 0

with open(fichier, "r", encoding="utf-8") as f:
    for ligne in f:
        message = json.loads(ligne)

        horodatage = datetime.fromisoformat(
            message["horodatage"]
        )

        recu_a = datetime.fromisoformat(
            message["recu_a"]
        )

        delai = (recu_a - horodatage).total_seconds()
        delais.append(delai)

        cle = json.dumps(message, sort_keys=True)

        if cle in messages_uniques:
            doublons += 1
        else:
            messages_uniques.add(cle)

total = len(delais)

plus_1_min = sum(d > 60 for d in delais)
plus_15_min = sum(d > 900 for d in delais)

print("====== ANALYSE DU FLUX TAN-TAN ======")
print("Nombre de messages :", total)
print("Delai minimum :", min(delais), "secondes")
print("Delai maximum :", max(delais), "secondes")
print("Delai moyen :", round(mean(delais), 2), "secondes")
print("Retard > 1 minute :", plus_1_min)
print("Retard > 15 minutes :", plus_15_min)
print("Doublons exacts :", doublons)
print("=====================================")
