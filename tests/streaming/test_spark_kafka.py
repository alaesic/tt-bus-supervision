from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("TanTan-Test-Kafka") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

print("===== CONNEXION A KAFKA =====")

df = spark.read \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "hadoop-master:9092") \
    .option("subscribe", "bus_passages") \
    .option("startingOffsets", "earliest") \
    .option("endingOffsets", "latest") \
    .load()

messages = df.selectExpr(
    "CAST(value AS STRING) AS message",
    "partition",
    "offset"
)

messages.show(truncate=False)

print("===== FIN DU TEST =====")

spark.stop()
