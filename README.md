# tt-bus-supervision

Supervision du réseau de bus de Tan-Tan — Big Data mini-projet (groupe de 4, 4 machines).

---

## Objectif

Concevoir un système d'exploitation des données de passages de bus pour la municipalité de Tan-Tan (7 lignes, 20 arrêts, 60 véhicules), répondant à deux besoins :

| Besoin | Demandeur | Contrainte |
|---|---|---|
| Bilan mensuel fiable (passages, fréquentation, retard moyen, part à l'heure) par ligne | Direction des transports | Livraison le lendemain acceptable |
| Indicateurs sur les **15 dernières minutes**, par ligne | Poste de régulation | Temps réel, marge d'erreur acceptable |

---

## Contrainte technique

- Cluster Hadoop de 4 machines (1 master + 3 workers), monté par l'équipe
- Données fournies telles qu'elles sortent des boîtiers embarqués
- Seulement des outils vus en cours ou documentés dans le rapport
- Le système doit pouvoir être **relancé de zéro** : tout est scripté, rien de manuel

---

## Rôles de l'équipe

| Rôle | Domaine | Responsable | Dossiers principaux |
|---|---|---|---|
| **1. Infrastructure + Scrum Master** | Cluster, réseau, Docker, Tailscale | [@alaesic](https://github.com/alaesic) | `scripts/setup/`, `configs/hadoop/`, `configs/spark/` |
| **2. Données** | Génération, chargement HDFS, envoi Kafka | (à remplir) | `scripts/ingestion/`, `data/` |
| **3. Bilan mensuel** | Jointure, calculs mensuels, schéma commun | (à remplir) | `src/batch/`, `src/common/`, `scripts/jobs/submit-bilan.sh` |
| **4. Écran temps réel** | Fenêtre 15 min, comparaison direct/batch | [@badriyassine](https://github.com/badriyassine) | `src/streaming/`, `scripts/jobs/submit-streaming.sh` |

---

## Templates pour tous les membres (dans `docs/templates/`)

| Situation | Template | Où l'utiliser |
|---|---|---|
| Vous rencontrez un problème | `TEMPLATE_ISSUE_GITHUB.md` | Directement dans GitHub (nouvelle issue) |
| Vous avez résolu un problème | `TEMPLATE_SOLUTION.md` | Dans le rapport final (section « ce qui n'a pas marché ») |

---

## Règles Git

1. **Jamais de push direct sur `main`** — toujours une PR vers `dev`, merge par le Scrum Master.
2. **Format de commit** : `[rôle] action courte`. Exemple : `[infra] ajoute script start-cluster.sh`.
3. **Aucun fichier de données** dans les commits : `data/`, `*.log`, sorties Spark (`**/output/`, `**/parquet/`, `**/checkpoint/`).
4. **Branches** : `main` (stable), `dev` (intégration), `feat/infra-cluster`, `feat/ingestion`, `feat/batch-bilan`, `feat/streaming-ecran`.
5. **Chaque PR** est revue par le Scrum Master avant merge.

---

## Démarrage rapide

1. Lire `GUIDE_COMPLET.md` — manuel de référence du dépôt (10 étapes).
2. Lire `docs/GUIDE.md` — comment travailler avec chaque dossier.
3. Suivre l'étape 0 (réseau Tailscale) avant toute autre chose.
4. Chaque membre travaille sur sa branche `feat/...` et ouvre une PR vers `dev`.
5. Le Scrum Master merge après vérification qu'aucun fichier de données n'est inclus.
