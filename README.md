# tt-bus-supervision
 
Supervision du réseau de bus de Tan-Tan — Big Data mini-projet.

## Objectifs du projet

Deux livrables principaux, développés avec Spark sur un cluster Hadoop/YARN de 4 machines :

1. **Bilan mensuel batch** (`src/batch/bilan_mensuel.py`) — passages, fréquentation, retard moyen et part à l'heure par mois et par ligne.
2. **Écran temps réel 15 min** (`src/streaming/ecran_15min.py`) — fenêtre glissante de 15 minutes sur le flux Kafka `passages`, agrégée par ligne.

## Rôles de l'équipe (4 personnes, 4 machines)

| Rôle | Domaine | Responsable | Dossiers principaux |
|------|---------|-------------|---------------------|
| **Rôle 1** — Infrastructure + Scrum Master | Cluster, réseau, Docker, Tailscale, Hadoop config | [@alaesic](https://github.com/alaesic) | `configs/hadoop/`, `configs/spark/`, `scripts/setup/` |
| **Rôle 2** — Données / Ingestion | Génération, chargement HDFS, envoi Kafka | [@Abidine02](https://github.com/Abidine02) | `scripts/ingestion/`, `data/` |
| **Rôle 3** — Bilan mensuel / Batch | Jointure anti-duplication, calculs mensuels, schéma commun | [@abouhafshouda](https://github.com/abouhafshouda) | `src/batch/`, `src/common/`, `scripts/jobs/submit-bilan.sh` |
| **Rôle 4** — Écran temps réel / Streaming | Fenêtre 15 min, comparaison direct vs batch | [@badriyassine](https://github.com/badriyassine) | `src/streaming/`, `scripts/jobs/submit-streaming.sh` |

## Structure du dépôt

| Dossier | Contenu | Qui y touche |
|---------|---------|--------------|
| `README.md` | Vue d'ensemble, rôles, règles Git | Tous |
| `GUIDE_COMPLET.md` | Guide détaillé — 10 étapes du projet | Tous |
| `docs/GUIDE.md` | Guide de travail — comment utiliser chaque dossier | Tous |
| `docs/templates/` | Templates d'issue, de solution et d'annonce | Tous |
| `configs/hadoop/` | 5 fichiers de config Hadoop (XML + workers) | Rôle 1 |
| `configs/spark/` | `spark-defaults.conf` | Rôle 1 |
| `scripts/setup/` | Scripts réseau, démarrage/arrêt du cluster | Rôle 1 |
| `scripts/ingestion/` | Génération, chargement HDFS, envoi Kafka, rechargement | Rôle 2 |
| `scripts/jobs/` | Soumission des jobs Spark (bilan, streaming) | Rôle 3, Rôle 4 |
| `src/batch/` | Code Python batch (jointure, bilan mensuel) | Rôle 3 |
| `src/streaming/` | Code Python streaming (écran 15 min) | Rôle 4 |
| `src/common/` | Schéma commun, seuils, constantes | Rôle 3 |
| `tests/` | Tests unitaires | Tous |
| `data/` | Données générées (VIDE, `.gitkeep` uniquement, **jamais poussé**) | Rôle 2 |
| `PRIVE/` | Guide de l'organisateur (à la racine, **NE PAS POUSSER**) | Rôle 1 seulement |

## Règles Git

- **Jamais de push direct sur `main`** — toujours une PR vers `dev`, merge par le Scrum Master.
- **Format de commit** : `[rôle] action courte`. Exemple : `[infra] ajoute script start-cluster.sh`.
- **Aucun fichier de données** dans les commits : `data/`, `*.log`, sorties Spark, `**/output/`, `**/parquet/`, `**/checkpoint/`.
- **Branches** : `main` (stable), `dev` (intégration), `feat/infra-cluster`, `feat/ingestion`, `feat/batch-bilan`, `feat/streaming-ecran`.

## Flux de travail par étape (résumé)

1. **Étape 0** — Réseau Tailscale (Rôle 1)
2. **Étape 1** — Préparation et rôles (tous)
3. **Étape 2** — Architecture et schéma commun (Rôle 3)
4. **Étape 3** — Cluster Hadoop (Rôle 1)
5. **Étape 4** — Ingestion des données (Rôle 2)
6. **Étape 5** — Jointure et anti-duplication (Rôle 3)
7. **Étape 6** — Bilan mensuel + écran 15 min (Rôles 3 et 4)
8. **Étape 7** — Panne worker et comparaison (Rôle 1)
9. **Étape 8** — Recommencer de zéro (tous)
10. **Étape 9** — Rapport (tous)
11. **Étape 10** — Démo et dépôt (tous)

Le détail de chaque étape se trouve dans [`docs/GUIDE.md`](./docs/GUIDE.md).

---
