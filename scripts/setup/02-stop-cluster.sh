#!/bin/bash
# Étape 3 — Arrêter le cluster Hadoop (J+2 à J+4)
# Rôle 1 — Infrastructure + Scrum Master
# Arrête HDFS et YARN proprement sur les 4 machines.

set -e

echo "=== Étape 3 : Arrêt du cluster Hadoop ==="

# Arrêter sur chaque worker (DataNode et NodeManager)
hdfs --daemon stop datanode 2>/dev/null || true
yarn --daemon stop nodemanager 2>/dev/null || true

# Arrêter sur le master (NameNode et ResourceManager)
hdfs --daemon stop namenode 2>/dev/null || true
yarn --daemon stop resourcemanager 2>/dev/null || true

echo "=== Cluster Hadoop arrêté ==="
