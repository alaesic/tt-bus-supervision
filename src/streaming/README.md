# Supervision du réseau de bus en temps réel

## Objectif

Cette partie du projet concerne le poste de régulation.
Elle permet de suivre les passages des bus et de calculer
les indicateurs sur une fenêtre de 15 minutes.

## Technologies utilisées

- Python 3.10
- Apache Kafka 3.6.1
- Apache Spark 3.5.0
- Spark Structured Streaming
- Hadoop HDFS 3.3.6
- YARN
- Streamlit
- Pandas
- Plotly
- Docker

## Organisation des fichiers

| Fichier | Description |
|---|---|
| analyse_flux.py | Analyse des délais de transmission |
| analyse_doublons.py | Recherche des doublons potentiels |
| dashboard/app.py | Analyse du flux et simulation sur 15 minutes |
| dashboard/Dockerfile | Environnement du tableau de bord |
| dashboard/pages/1_Test_HDFS.py | Test de lecture automatique depuis HDFS |

Les tests de connexion Spark et Kafka sont disponibles
dans le dossier tests/streaming à la racine du dépôt.

## Analyse des données

Les résultats obtenus sur le fichier flux_jour.jsonl sont les suivants.

| Indicateur | Résultat |
|---|---:|
| Nombre de messages | 15 600 |
| Délai moyen de transmission | 387,91 s |
| Délai maximal | 14 384 s |
| Messages reçus après plus de 1 minute | 768 |
| Messages reçus après plus de 15 minutes | 757 |
| Doublons exacts | 0 |
| Doublons potentiels | 0 |

## Gestion du temps

Le champ horodatage représente le moment réel du passage.
Le champ recu_a représente le moment de réception du message.

Les indicateurs sont calculés selon l'heure du passage,
en tenant compte des messages disponibles au moment étudié.

## Indicateurs

- Nombre de passages
- Nombre de voyageurs montés
- Retard moyen en secondes
- Taux de ponctualité

La tolérance de ponctualité proposée est de plus ou moins
60 secondes. Elle reste à valider avec l'équipe.

## Résultat de la simulation

Pour la période du 01/09/2026 entre 08h45 et 09h00,
la simulation locale a donné les résultats suivants.

| Indicateur | Résultat |
|---|---:|
| Montées connues à 09h00 | 8 305 |
| Montées après toutes les réceptions | 8 814 |
| Écart | 509 |
| Écart relatif | 5,77 % |

Cette expérience montre l'influence des messages tardifs
sur les résultats disponibles en temps réel.

## État d'avancement

- [x] Analyse des délais de transmission
- [x] Vérification des doublons
- [x] Test de consommation Kafka
- [x] Test de connexion Spark et Kafka
- [x] Test de lecture Kafka sur YARN
- [x] Simulation locale sur 15 minutes
- [x] Lecture et actualisation automatique depuis WebHDFS
- [ ] Calcul continu des indicateurs avec Spark
- [ ] Intégration complète du tableau de bord
- [ ] Comparaison avec le traitement batch du rôle 3
- [ ] Validation sur le cluster des quatre machines

## Limites

Le tableau de bord principal utilise actuellement une copie
locale du fichier flux_jour.jsonl.

La page de test HDFS utilise un fichier JSON de démonstration.

Les données générées ne sont pas versionnées dans le dépôt.
