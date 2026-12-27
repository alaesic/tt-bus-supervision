# Écran de régulation • Proposition individuelle du 26 décembre 2026

Document préparé avant le développement du traitement continu, après les essais de connexion et la simulation locale. La proposition commune datée et sa validation restent à la charge du groupe. Ce document décrit uniquement le rôle 4.

Le consommateur lit les passages dans Kafka. Pour la répétition individuelle, un test rejoue le fichier dans l’ordre de réception sur une partition dédiée. Ce choix permet de reproduire les retards sans faire intervenir l’horloge du PC. Le producteur du groupe reste indépendant. Avant intégration, convenir du sujet Kafka, de l’ordre entre partitions et du signal de progression du temps simulé.

Spark Structured Streaming traite les messages sur YARN. Pour chaque minute simulée terminée à T, on retient les passages dans [T − 15 min, T[ reçus au plus tard à T. Les sommes et effectifs permettent de calculer le retard signé moyen et le pourcentage de passages à ±60 s. Ce seuil provisoire tolère un petit écart dans les deux sens et doit être harmonisé avec le rôle 3. La fréquentation compte les montées. Une personne peut monter plusieurs fois.

HDFS conserve les résultats et les points de reprise. Streamlit interroge WebHDFS toutes les cinq secondes. Le navigateur ne lit pas directement Kafka, ce qui centralise les règles de calcul et permet de relire un résultat après fermeture du navigateur. L’écran indique l’heure simulée et distingue une absence de mesure d’une valeur nulle.

Une lecture du fichier complet suffit à vérifier les chiffres après coup, mais ne démontre pas la disponibilité progressive. Une base intermédiaire supplémentaire demanderait un service de plus sur une machine déjà limitée en mémoire.

Validation prévue à 09 h 00 pour toutes les lignes et pour L4 entre 08 h et 09 h. Comparer ensuite avec le traitement indépendant du rôle 3 sur le même jour. Consigner les écarts entre cette proposition et le déploiement final, les résultats, les incidents et les décisions de l’équipe.
