# Rôle 4 • Exécution et préparation de la soutenance

## Démonstration individuelle

Depuis la racine du dépôt, lancer dans PowerShell la commande suivante.

    .\scripts\jobs\role4.ps1

Prérequis du poste de développement : Docker Desktop, réseau hadoop, image tantan-dashboard déjà construite avec Streamlit, Plotly, Pandas et requests, conteneur hadoop-master avec Kafka 3.6.1, HDFS, YARN et Spark 3.5.0 actifs, connecteur Spark Kafka Scala 2.12 disponible, et fichier /root/tantan/donnees/flux_jour.jsonl généré par le script du cours. Le programme utilise le compte root de ce laboratoire. Aucune donnée métier ne doit être ajoutée au dépôt.

Le script copie trois fichiers dans /root/tantan/role4. Il lance tantan-role4-direct sur http://localhost:8502 et laisse le tableau de bord initial sur 8501. La nouvelle page lit le résultat commun /projet/resultats/role4/direct.json via WebHDFS. Lancer une seule session à la fois. Au démarrage, une publication précédente peut rester visible. Vérifier que le nom affiché correspond à « Session Kafka » dans le terminal. Le conteneur conserve le montage du premier lancement. Si le dépôt change de place, vérifier le montage avant de le réutiliser.

Le test utilise un sujet Kafka neuf à une partition. Il injecte les messages reçus de 07 h 45 à 09 h 00, puis un repère à 09 h 00. Il ne modifie pas bus_passages. Spark traite le stock disponible par lots de 350 messages au maximum et se termine normalement. Les lots peuvent défiler plus vite que la page. Les sujets de test et les répertoires HDFS subsistent après le test. La rétention des messages de test est réglée à un jour.

La vérification relit le résultat de la session et compare, pour chaque ligne, les passages, les montées, la somme des retards et le nombre de passages ponctuels. Elle contrôle également les montées de L4 sur une heure. Le fichier de référence est lu séparément, en Python. Une seconde exécution crée une nouvelle session, sans cumuler les messages précédents.

## Mode continu

Sur un sujet propre alimenté par le rôle 2, lancer la commande ci-dessous en remplaçant le nom d'exemple par celui retenu.

    .\scripts\jobs\role4.ps1 -Mode live -Topic flux_jour_propre

Le consommateur démarre au premier message disponible, puis reprend aux offsets enregistrés. Ne pas réutiliser un sujet supprimé puis recréé avec le même nom, ni changer le seuil en conservant le même état. Le traitement attend de nouveaux messages. Pour arrêter, interrompre le lancement et vérifier l’état de l’application sur YARN. Si elle tourne toujours, arrêter uniquement son identifiant avec yarn application -kill suivi de cet identifiant. Avec docker exec sans terminal interactif, fermer PowerShell peut laisser le travail en cours.

Sur le cluster final, le script Bash scripts/jobs/submit-streaming.sh accepte les variables BROKER, TOPIC et DATA. Adapter ROLE4_URL et HDFS_USER pour Streamlit et vérifier le routage des DataNodes. Sur la machine du groupe où le dépôt est accessible, exécuter depuis sa racine avec TOPIC défini.

    bash scripts/jobs/submit-streaming.sh live

La page exige une version récente de Streamlit avec st.fragment. Pour tester la logique avec Spark 3.5 hors Kafka et sans HDFS, utiliser bash tests/streaming/verifier_local.sh sur Linux. Le test crée des passages synthétiques et vérifie la reprise du même point de contrôle.

## Cinq réponses à compléter après intégration

1. **Choix.** Spark regroupe les passages et publie des résultats compacts sur HDFS. Streamlit les lit sans charger toute la journée. Une simple lecture locale ne teste pas le parcours Kafka. Une base supplémentaire compliquerait le déploiement sur 8 Go de RAM.
2. **Écart.** La simulation locale du 01/09 donne 8 305 montées connues à 09 h et 8 814 après réception, toutes lignes de 08 h 45 à 09 h. Il manque 509 montées, soit 5,77 % du total consolidé. Reporter séparément la sortie L4 de 08 h à 09 h, puis demander au rôle 3 de recalculer ce même intervalle sur le même flux archivé. L’écart de 509 ne concerne pas L4 seule.
3. **Publication.** Afficher le résultat provisoire daté pour la régulation. Publier le bilan après les contrôles de réception, de doublons et de jointure. Conserver la date de chaque révision.
4. **Stabilité.** Un mois supplémentaire sans correction ni arrivée tardive concernant le mois précédent doit laisser celui-ci inchangé. Comparer les mêmes groupes avant et après ajout. Une correction justifiée peut changer un ancien total. Ce test reste à exécuter avec le rôle 3.
5. **Limites.** L'heure est la dernière réception observée arrondie à la minute inférieure. Sans message, elle reste fixe. Avec plusieurs partitions, une partition peut prendre du retard sur une autre. En démo, le repère final sur une seule partition rend la coupure vérifiable. Le compteur L4 est prévu pour une seule journée. Sa valeur définitive de test est lue à 09 h. Aucun identifiant de passage ne permet de supprimer sans risque toutes les retransmissions. Le contrôle précédent a trouvé 15 600 clés distinctes. Les doublons métier restent comptés. Les points de reprise protègent la reprise des lots, pas la perte du broker unique. La page ne garantit pas de délai maximal de rafraîchissement.

## Traces à conserver

- Captures du sujet affiché à 09 h, du contrôle Python et du statut final YARN. Noter la durée et le numéro du lot.
- Incident observé : « wget: unable to resolve host address 'tarekai.github.io' ». Le téléchargement depuis Windows suivi de docker cp a permis de continuer.
- Incident observé : « java.net.ConnectException: Connection refused » sur le port 9000. Après démarrage de HDFS et YARN, le poste de test a enregistré deux DataNodes et deux NodeManagers.
- Comparer la conception initiale et l’exécution réelle. Le rejeu individuel utilise un sujet isolé. Indiquer les choix effectivement retenus par le groupe et les raisons des changements.
- Pour l’oral, expliquer le réseau et la réplication du rôle 1, puis la différence entre l’ordre de réception et l’heure de passage pour le rôle 2. Refaire la démonstration sur les quatre postes avec les autres membres.


## Résultats du rejeu individuel du 26 décembre 2026

Le contrôle Python indépendant a confirmé les quatre indicateurs du calcul Spark local pour le 1er septembre 2026. Les intervalles incluent leur début et excluent leur fin. Les montées connues à 09 h proviennent des passages dont le message est arrivé au plus tard à 09 h.

| Périmètre | Montées à 09 h | Après réception complète | Manquantes à 09 h | Écart relatif |
|---|---:|---:|---:|---:|
| Réseau, 08 h 45 – 09 h | 8 305 | 8 814 | 509 | 5,77 % |
| L4, 08 h – 09 h | 5 115 | 5 406 | 291 | 5,38 % |

Nous avons divisé les montées manquantes par le total consolidé de chaque période. Entre 08 h 45 et 09 h, les 416 passages connus présentent un retard moyen de 429,0 s et un taux de ponctualité de 5,3 % avec une tolérance de ±60 s. L2 présente le retard moyen le plus élevé (514,4 s). Le seuil d’alerte proposé de 8 minutes est réglable indépendamment de la ponctualité.

### Incident mémoire et reproduction

Le premier essai YARN a renvoyé « Docker failed (137) » après l’arrêt brutal de spark-submit. Le compteur oom_kill du conteneur indiquait 1. Le pilote était devenu inaccessible et YARN a terminé en échec. Après arrêt des interfaces et de YARN, la mémoire disponible est passée de 856 Mio à 1,9 Gio. Nous avons conservé HDFS et Kafka et lancé Spark en mode local avec un seul fil.

Dans hadoop-master, depuis /root/tantan/role4, utiliser bash scripts/jobs/submit-local.sh demo avec le fichier du jour et les services HDFS et Kafka actifs. Après le contrôle, relancer le conteneur tantan-role4-direct depuis PowerShell. La commande role4.ps1 initiale lance toujours la variante YARN.

Les chiffres consolidés proviennent du fichier complet lu en Python. Le rôle 3 doit encore confirmer le total de 5 406 sur le même jour et le même intervalle. Le traitement continu avec le producteur du rôle 2 et la validation sur quatre ordinateurs restent à effectuer.
