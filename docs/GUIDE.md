# Guide du dépôt — Projet Tan-Tan

Ce guide est le point d'entrée unique du dépôt. Il explique comment travailler avec chaque dossier et quel template utiliser pour chaque action.

## 1. Vue d'ensemble des dossiers

| Dossier | Contenu | Qui y touche |
|---|---|---|
| `README.md` | Vue d'ensemble, rôles, règles Git | Tous |
| `GUIDE.md` | Ce fichier — comment travailler avec le dépôt | Tous |
| `configs/hadoop/` | 5 fichiers de config Hadoop (XML + workers) | Rôle 1 |
| `configs/spark/` | `spark-defaults.conf` | Rôle 1 |
| `scripts/setup/` | Scripts réseau et démarrage/arrêt du cluster | Rôle 1 |
| `scripts/ingestion/` | Scripts génération, chargement HDFS, envoi Kafka, rechargement | Rôle 2 |
| `scripts/jobs/` | Scripts de soumission des jobs Spark (bilan, streaming) | Rôle 3, Rôle 4 |
| `src/batch/` | Code Python batch (jointure, bilan mensuel) | Rôle 3 |
| `src/streaming/` | Code Python streaming (écran 15 min) | Rôle 4 |
| `src/common/` | Schéma commun, seuils, constantes | Rôle 3 |
| `tests/` | Tests unitaires | Tous |
| `data/` | Données générées (VIDE, `.gitkeep` uniquement, jamais poussé) | Rôle 2 |
| `docs/templates/` | Templates individuels (un par fichier .md) | Tous |
| `.gitignore` | Fichiers exclus du versionnement | Tous |

## 2. Rôles de l'équipe

| Rôle | Domaine | Responsable | Dossiers principaux |
|---|---|---|---|
| 1. Infrastructure + Scrum Master | Cluster, réseau, Docker, Tailscale | [@alaesic](https://github.com/alaesic) | `configs/hadoop/`, `configs/spark/`, `scripts/setup/` |
| 2. Données | Génération, chargement HDFS, envoi Kafka | (à remplir) | `scripts/ingestion/`, `data/` |
| 3. Bilan mensuel | Jointure, calculs mensuels, schéma commun | (à remplir) | `src/batch/`, `src/common/`, `scripts/jobs/submit-bilan.sh` |
| 4. Écran temps réel | Fenêtre 15 min, comparaison direct/batch | (à remplir) | `src/streaming/`, `scripts/jobs/submit-streaming.sh` |

**Scrum Master** : rôle 1. Il tient la cadence, note les blocages, ramène le groupe au sujet. Ce n'est pas le chef.

## 3. Règles Git

- **Jamais de push direct sur `main`** — toujours une PR vers `dev`, merge par le Scrum Master.
- **Format de commit** : `[rôle] action courte`. Exemple : `[infra] ajoute script start-cluster.sh`.
- **Aucun fichier de données** dans les commits : `data/`, `*.log`, sorties Spark, `**/output/`, `**/parquet/`, `**/checkpoint/`.
- **Branches** : `main` (stable), `dev` (intégration), `feat/infra-cluster`, `feat/ingestion`, `feat/batch-bilan`, `feat/streaming-ecran`.

## 4. Quand utiliser chaque template

Les templates sont dans `docs/templates/`, un fichier par template.

| Situation | Template à utiliser | Où le remplir |
|---|---|---|
| Vous ouvrez une issue GitHub | `TEMPLATE_ISSUE_GITHUB.md` | Directement dans GitHub (copier-coller le contenu) |
| Vous avez résolu un problème | `TEMPLATE_SOLUTION.md` | Dans le rapport final (section « ce qui n'a pas marché ») |

## 5. Flux de travail par étape

1. **Étape 0 — Réseau** : Rôle 1 configure Tailscale, `/etc/hosts`, vérifie le ping mutuel.
2. **Étape 1 — Préparation** : Tous se mettent d'accord sur les rôles, créent le tableau Scrum, génèrent les petites données de test.
3. **Étape 2 — Architecture** : Rôle 1 rédige la page d'architecture (datée, signée par les 4), définit le schéma commun.
4. **Étape 3 — Cluster** : Rôle 1 monte les 4 conteneurs, configure Hadoop, formate, démarre, valide (3 DataNodes, Spark sur YARN).
5. **Étape 4 — Ingestion** : Rôle 2 génère l'historique 12 mois, charge dans HDFS, démarre Kafka, envoie le flux.
6. **Étape 5 — Jointure** : Rôle 3 écrit la jointure avec filtre de date (anti-duplication A11), vérifie le comptage.
7. **Étape 6 — Deux demandes** : Rôle 3 fait le bilan mensuel batch, Rôle 4 fait l'écran 15 min streaming.
8. **Étape 7 — Panne** : Rôle 1 provoque la panne d'un worker, observe, redémarre, mesure l'écart direct vs batch.
9. **Étape 8 — Recommencer de zéro** : Tous testent que les scripts relancent le cluster et les données depuis zéro.
10. **Étape 9 — Rapport** : Tous rédigent leur partie du rapport (10 pages max).
11. **Étape 10 — Démo et dépôt** : Démo de 15 min avec panne provoquée, dépôt sur Google Classroom.

## 6. Check-list avant chaque push

- [ ] Aucun fichier de données (`data/`, `*.log`, sorties Spark) n'est inclus
- [ ] Le format de commit respecte `[rôle] action courte`
- [ ] La PR est ouverte vers `dev` (pas vers `main`)
- [ ] Le Scrum Master a validé (si ce n'est pas vous)

## 7. Ce que le dépôt ne contient pas

- Les données réelles (`historique_passages.csv`, `flux_jour.jsonl`) — elles sont générées localement et jamais versionnées.
- Les fichiers personnels de l'organisateur — ils sont dans le dossier `PRIVE/` en dehors de ce dépôt.
- Le rapport PDF final — il est déposé sur Google Classroom, pas dans le dépôt.
