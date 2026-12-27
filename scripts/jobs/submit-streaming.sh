#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
mode=${1:-demo}
broker=${BROKER:-hadoop-master:9092}
data=${DATA:-/root/tantan/donnees/flux_jour.jsonl}
k=/usr/local/kafka/bin
ctrl=tests/streaming/controle_role4.py
extra=()
case "$mode" in
 demo)
    test -s "$data" || { echo "Fichier absent : $data"; exit 1; }
    topic=role4_demo_$(date +%s)_$$
    "$k/kafka-topics.sh" --bootstrap-server "$broker" --create --topic "$topic" --partitions 1 --replication-factor 1 --config retention.ms=86400000
    python3 "$ctrl" emit "$data" | "$k/kafka-console-producer.sh" --bootstrap-server "$broker" --topic "$topic" --sync --producer-property linger.ms=0
    extra+=(--once)
    ;;
 live) topic=${TOPIC:?Indiquer TOPIC, exclusivement pour le flux du jour sans messages de test} ;;
 *) echo 'Modes : demo ou live'; exit 1 ;;
esac
echo "Session Kafka : $topic"
spark-submit --master yarn --deploy-mode client --num-executors 1 --executor-cores 1 \
 --executor-memory 512m --driver-memory 512m --conf spark.yarn.am.memory=512m \
 --conf spark.dynamicAllocation.enabled=false --repositories https://repo.maven.apache.org/maven2/ \
 --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 src/streaming/direct.py \
 --broker "$broker" --topic "$topic" "${extra[@]}"
if [[ "$mode" == demo ]]; then
    hdfs dfs -cat "/projet/resultats/role4/$topic/direct.json" | python3 "$ctrl" check "$data"
fi
