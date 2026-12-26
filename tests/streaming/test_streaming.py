from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col
from pyspark.sql.types import (
    StructType, StringType, IntegerType
)

spark = SparkSession.builder \
    .appName("TanTan-Streaming-Test") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

schema = StructType() \
    .add("horodatage", StringType()) \
    .add("recu_a", StringType()) \
    .add("code_ligne", StringType()) \
    .add("code_arret", StringType()) \
    .add("id_bus", IntegerType()) \
    .add("montees", IntegerType()) \
    .add("descentes", IntegerType()) \
    .add("retard_s", IntegerType()) \
    .add("meteo", StringType()) \
    .add("etat_trafic", StringType())

df = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "hadoop-master:9092") \
    .option("subscribe", "bus_passages") \
    .option("startingOffsets", "latest") \
    .load()

messages = df.select(
    from_json(
        col("value").cast("string"),
        schema
    ).alias("data")
).select("data.*")

print("===== EN ATTENTE DES MESSAGES =====")

query = messages.writeStream \
    .format("console") \
    .outputMode("append") \
    .option("truncate", "false") \
    .trigger(processingTime="5 seconds") \
    .start()

query.awaitTermination()
