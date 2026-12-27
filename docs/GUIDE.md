# Guide du dépôt — Projet Tan-Tan

Ce guide est le point d'entrée unique du dépôt. Il explique comment travailler avec chaque dossier, quel template utiliser pour chaque action, et le flux de travail par étape.

---

## 1. Vue d'ensemble des dossiers

| Dossier | Contenu | Qui y touche |
|---------|---------|--------------|
| `README.md` | Vue d'ensemble, rôles, règles Git | Tous |
| `GUIDE_COMPLET.md` | Guide détaillé — 10 étapes du projet | Tous |
| `docs/GUIDE.md` | Ce fichier — comment travailler avec le dépôt | Tous |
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
| `.gitignore` | Fichiers exclus du versionnement | Tous |

---

## 2. Rôles de l'équipe

| Rôle | Domaine | Responsable | Dossiers principaux |
|------|---------|-------------|---------------------|
| **Rôle 1** | Infrastructure + Scrum Master | (@alaesic)[https://github.com/alaesic] | `configs/hadoop/`, `configs/spark/`, `scripts/setup/` |
| **Rôle 2** | Données / Ingestion | (@Abidine02)[https://github.com/Abidine02] | `scripts/ingestion/`, `data/` |
| **Rôle 3** | Bilan mensuel / Batch | (@abouhafshouda)[https://github.com/abouhafshouda] | `src/batch/`, `src/common/`, `scripts/jobs/submit-bilan.sh` |
| **Rôle 4** | Écran temps réel / Streaming | (@badriyassine)[https://github.com/badriyassine] | `src/streaming/`, `scripts/jobs/submit-streaming.sh` |

**Scrum Master** : le Rôle 1. Il tient la cadence, note les blocages, ramène le groupe au sujet. Ce n'est pas le chef — il ne distribue pas le travail et ne décide pas de l'architecture.

---

## 3. Règles Git

- **Jamais de push direct sur `main`** — toujours une PR vers `dev`, merge par le Scrum Master.
- **Format de commit** : `[rôle] action courte`. Exemple : `[infra] ajoute script start-cluster.sh`.
- **Aucun fichier de données** dans les commits : `data/`, `*.log`, sorties Spark, `**/output/`, `**/parquet/`, `**/checkpoint/`.
- **Branches** : `main` (stable), `dev` (intégration), `feat/infra-cluster`, `feat/ingestion`, `feat/batch-bilan`, `feat/streaming-ecran`.

---

## 4. Quand utiliser chaque template

Les templates sont dans `docs/templates/`, un fichier par template.

| Situation | Template à utiliser | Où le remplir |
|-----------|---------------------|---------------|
| Vous ouvrez une issue GitHub | `TEMPLATE_ISSUE_GITHUB.md` | Directement dans GitHub (copier-coller le contenu) |
| Vous avez résolu un problème | `TEMPLATE_SOLUTION.md` | Dans le rapport final (section « ce qui n'a pas marché ») |
| Vous annoncez une étape | `TEMPLATE_ANNONCE_ETAPE.md` | Dans le groupe de discussion (WhatsApp/Discord/Slack) |

---

## 5. Flux de travail par étape

| Étape | Nom | Responsable | Branche | Fichiers principaux |
|-------|-----|-------------|---------|---------------------|
| 0 | Réseau Tailscale | Rôle 1 | `feat/infra-cluster` | `scripts/setup/00-tailscale-hosts.sh` |
| 1 | Préparation | Tous | `feat/infra-cluster` | `README.md` |
| 2 | Architecture | Rôle 3 | `feat/batch-bilan` | `src/common/schema.py` |
| 3 | Cluster Hadoop | Rôle 1 | `feat/infra-cluster` | `configs/hadoop/*`, `configs/spark/*`, `scripts/setup/01-start-cluster.sh`, `scripts/setup/02-stop-cluster.sh` |
| 4 | Ingestion | Rôle 2 | `feat/ingestion` | `scripts/ingestion/generate-data.sh`, `scripts/ingestion/load-historique.sh`, `scripts/ingestion/send-flux-kafka.sh`, `scripts/ingestion/reload_all.sh` |
| 5 | Jointure | Rôle 3 | `feat/batch-bilan` | `src/batch/jointure.py`, `src/batch/bilan_mensuel.py`, `tests/test_jointure.py` |
| 6 | Deux demandes | Rôles 3 & 4 | `feat/batch-bilan`, `feat/streaming-ecran` | `scripts/jobs/submit-bilan.sh`, `src/streaming/ecran_15min.py`, `scripts/jobs/submit-streaming.sh` |
| 7 | Panne worker | Rôle 1 | `feat/infra-cluster` | `docs/GUIDE.md` (section panne) |
| 8 | Recommencer de zéro | Tous | `feat/infra-cluster`, `feat/ingestion` | `scripts/setup/01-start-cluster.sh` (MAJ), `scripts/ingestion/reload_all.sh` (MAJ) |
| 9 | Rapport | Tous | `main` (via PR vers `dev`) | `README.md` (MAJ finale) |
| 10 | Démo et dépôt | Tous | `main` | `README.md` (version finale) |

### Détail des étapes

1. **Étape 0 — Réseau** : Rôle 1 configure Tailscale, `/etc/hosts`, vérifie le ping mutuel sur les 4 machines.
2. **Étape 1 — Préparation** : Tous se mettent d'accord sur les rôles, créent le tableau Scrum, génèrent les petites données de test.
3. **Étape 2 — Architecture** : Rôle 3 rédige la page d'architecture (datée, signée par les 4), définit le schéma commun dans `src/common/schema.py`.
4. **Étape 3 — Cluster** : Rôle 1 monte les 4 conteneurs, configure Hadoop, formate le NameNode (une seule fois), démarre HDFS et YARN, valide (3 DataNodes, Spark sur YARN).
5. **Étape 4 — Ingestion** : Rôle 2 génère l'historique 12 mois, charge dans HDFS, démarre Kafka, crée le topic `passages`, envoie le flux.
6. **Étape 5 — Jointure** : Rôle 3 écrit la jointure avec filtre de date (anti-duplication A11), vérifie le comptage avant/après jointure.
7. **Étape 6 — Deux demandes** : Rôle 3 fait le bilan mensuel batch, Rôle 4 fait l'écran 15 min streaming.
8. **Étape 7 — Panne** : Rôle 1 provoque la panne d'un worker, observe la réaction HDFS, redémarre, mesure l'écart direct vs batch.
9. **Étape 8 — Recommencer de zéro** : Tous testent que les scripts relancent le cluster et les données depuis zéro, qu'une autre personne obtient les mêmes résultats.
10. **Étape 9 — Rapport** : Tous rédigent leur partie du rapport (10 pages max, 5 questions avec chiffres, section « ce qui n'a pas marché »).
11. **Étape 10 — Démo et dépôt** : Démo de 15 min avec panne worker provoquée, dépôt sur Google Classroom.

---

## 6. Check-list avant chaque push

- [ ] Aucun fichier de données (`data/`, `*.log`, sorties Spark) n'est inclus
- [ ] Le format de commit respecte `[rôle] action courte`
- [ ] La PR est ouverte vers `dev` (pas vers `main`)
- [ ] Le Scrum Master a validé (si ce n'est pas vous)

---

## 7. Ce que le dépôt ne contient pas

- Les données réelles (`historique_passages.csv`, `flux_jour.jsonl`) — elles sont générées localement et jamais versionnées.
- Les fichiers personnels de l'organisateur — ils sont dans le dossier `PRIVE/` en dehors de ce dépôt.
- Le rapport PDF final — il est déposé sur Google Classroom, pas dans le dépôt.
