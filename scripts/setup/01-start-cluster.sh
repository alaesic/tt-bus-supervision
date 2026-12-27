#!/bin/bash
# Étape 3 — Démarrer le cluster Hadoop (J+2 à J+3)
# Rôle 1 — Infrastructure + Scrum Master
# Démarre les conteneurs Docker, HDFS et YARN sur les 4 machines.

set -e

echo "=== Étape 3 : Démarrage du cluster Hadoop ==="

# Sur le master uniquement (R1) : formater le NameNode (PREMIERE FOIS SEULEMENT)
# hdfs namenode -format

# Démarrer le NameNode et le ResourceManager sur le master
hdfs --daemon start namenode
yarn --daemon start resourcemanager

echo "=== Master : NameNode et ResourceManager démarrés ==="
echo "=== Sur chaque worker, lancer : ==="
echo "  hdfs --daemon start datanode"
echo "  yarn --daemon start nodemanager"

echo "=== Vérification (jps sur chaque node) ==="
jps

echo "=== Étape 3 démarrage terminé ==="
echo "Attendu : master affiche NameNode et ResourceManager ;"
echo "          chaque worker affiche DataNode et NodeManager."
