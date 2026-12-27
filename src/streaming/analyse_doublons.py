import json
from collections import Counter

fichier = "donnees/flux_jour.jsonl"

cles = Counter()
contenus = Counter()

with open(fichier, encoding="utf-8") as f:
    for ligne in f:
        message = json.loads(ligne)

        cle = (
            message["id_bus"],
            message["code_ligne"],
            message["code_arret"],
            message["horodatage"]
        )

        cles[cle] += 1

        message.pop("recu_a", None)
        contenu = json.dumps(message, sort_keys=True)
        contenus[contenu] += 1

potentiels = sum(n - 1 for n in cles.values())
repetitions = sum(n - 1 for n in contenus.values())

print("===== ANALYSE DES DOUBLONS =====")
print("Total messages :", sum(cles.values()))
print("Cles distinctes :", len(cles))
print("Doublons potentiels :", potentiels)
print("Repetitions hors recu_a :", repetitions)

print("\nExemples de cles repetees :")

for cle, nombre in cles.most_common(10):
    if nombre > 1:
        print(cle, "->", nombre, "occurrences")
