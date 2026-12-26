"""Consommateur Kafka. Un répertoire de reprise par exécution logique."""
import argparse
import json
import re
from datetime import datetime, timezone
from pyspark.sql import SparkSession, functions as F

SCHEMA = """horodatage STRING, recu_a STRING, code_ligne STRING, id_bus LONG,
code_arret STRING, montees LONG, retard_s LONG, _role4 STRING"""
ZERO = [0, 0, 0, 0]


def add(a, b):
    return [x + y for x, y in zip(a, b)]


def timestamp(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M")


def aggregate(batch, tolerance):
    # Les dates sans fuseau sont des heures civiles. UTC évite une conversion locale.
    df = batch.select(F.from_json("value", SCHEMA).alias("v")).select("v.*")
    df = df.withColumn("evt", F.to_timestamp("horodatage")).withColumn("rx", F.to_timestamp("recu_a"))
    tick = F.coalesce(F.col("_role4") == "fin", F.lit(False))
    valid = F.expr("""evt is not null and rx >= evt and code_ligne is not null
        and id_bus is not null and code_arret is not null and montees >= 0 and retard_s is not null""")
    df = df.withColumn("kind", F.when(tick & F.col("rx").isNotNull(), "fin")
                       .when(valid, "bus").otherwise("erreur"))
    # Chaque passage contribue à quinze fins de fenêtre, seulement après réception.
    df = df.withColumn("e", F.col("evt").cast("long")).withColumn("r", F.col("rx").cast("long"))
    df = df.withColumn("m", F.floor(F.col("e") / 60).cast("long") * 60)
    df = df.withColumn("jour", F.date_trunc("day", "evt").cast("long"))
    df = df.withColumn("fin", F.explode(F.when(F.col("kind") == "bus",
        F.sequence(F.col("m")+60, F.col("m")+900, F.lit(60))).otherwise(F.array(F.lit(0).cast("long")))))
    # Garder la première copie même pour un message très tardif afin de suivre l'horloge.
    df = df.where("fin = 0 OR fin = m + 60 OR r <= fin")
    h = F.col("e") - F.col("jour")
    line4 = (F.col("code_ligne") == "L4") & (h >= 28800) & (h < 32400) & (F.col("r") <= F.col("jour")+32400)
    return df.groupBy("kind","fin","code_ligne",(F.col("r") <= F.col("fin")).alias("visible")).agg(
        F.max("r").alias("clock"), F.count("*").alias("n"), F.sum("montees").alias("b"),
        F.sum("retard_s").alias("d"), F.sum((F.abs("retard_s") <= tolerance).cast("long")).alias("p"),
        F.sum(F.when((F.col("fin")==F.col("m")+60) & line4,F.col("montees")).otherwise(0)).alias("l4")
    ).collect()


def update(state, rows, batch_id, tolerance):
    if state.get("batch",-1) >= batch_id:
        return state
    if state.get("tol", tolerance) != tolerance:
        raise ValueError("Changer de répertoire de reprise pour modifier la tolérance.")
    windows = state.setdefault("windows", {})
    clock = state.get("clock",0)
    l4 = state.get("l4",0)
    for row in rows:
        if row.kind == "erreur":
            raise ValueError("Message Kafka invalide. Vérifier le schéma et les dates.")
        clock = max(clock, row.clock)
        if row.kind != "bus":
            continue
        l4 += row.l4
        if row.visible:
            group = windows.setdefault(str(row.fin), {})
            group[row.code_ligne] = add(group.get(row.code_ligne,ZERO),[row.n,row.b,row.d,row.p])
    end = clock // 60 * 60
    for k in list(windows):
        if int(k) < end:
            del windows[k]
    state.update(batch=batch_id, clock=clock, end=end, l4=l4, tol=tolerance)
    return state


def snapshot(state):
    end = state["end"]
    return dict(debut=timestamp(end-900), fin=timestamp(end), lot=state["batch"],
                tolerance=state["tol"], lignes=state["windows"].get(str(end),{}),
                l4=state["l4"], source=state["source"])


class Storage:
    """Renommage atomique sur HDFS. Un seul processus écrit par session."""
    def __init__(self, spark):
        self.jvm = spark._jvm
        self.h = self.jvm.org.apache.hadoop.fs
        self.fs = self.h.FileSystem.get(spark._jsc.hadoopConfiguration())
        self.fc = self.h.FileContext.getFileContext(self.fs.getUri(),spark._jsc.hadoopConfiguration())
        self.opts = spark.sparkContext._gateway.new_array(self.h.Options.Rename,1)
        self.opts[0] = self.h.Options.Rename.OVERWRITE

    def read(self, path):
        p = self.h.Path(path)
        if not self.fs.exists(p):
            return {}
        stream = self.jvm.java.io.BufferedReader(self.jvm.java.io.InputStreamReader(self.fs.open(p),"UTF-8"))
        try:
            return json.loads(stream.readLine())
        finally:
            stream.close()

    def write(self, path, obj):
        p = self.h.Path(path+".tmp")
        out = self.fs.create(p,True)
        try:
            out.writeBytes(json.dumps(obj,ensure_ascii=True))
        finally:
            out.close()
        self.fc.rename(p,self.h.Path(path),self.opts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", required=True)
    ap.add_argument("--broker",default="hadoop-master:9092")
    ap.add_argument("--root",default="/projet/resultats/role4")
    ap.add_argument("--tol", type=int, default=60)
    ap.add_argument("--files",help="Source de contrôle locale, un JSONL par lot")
    ap.add_argument("--once",action="store_true")
    args = ap.parse_args()
    if not re.fullmatch("[a-zA-Z0-9_-]+",args.topic) or args.tol < 0:
        ap.error("Sujet ou tolérance invalide")
    spark = (SparkSession.builder.appName("TanTan-Direct").config("spark.sql.session.timeZone","UTC")
             .config("spark.sql.shuffle.partitions","2").getOrCreate())
    spark.sparkContext.setLogLevel("WARN")
    store = Storage(spark)
    path = args.root+"/"+args.topic
    def publish(df, i):
        s = store.read(path+"/etat.json")
        if s.get("batch",-1) < i:
            rows = aggregate(df,args.tol)
            if not rows:
                return
            s = update(s,rows,i,args.tol)
            s["source"] = args.topic
            store.write(path+"/etat.json",s)
        result = snapshot(s)
        store.write(path+"/direct.json",result)
        store.write(args.root+"/direct.json",result)
        print(json.dumps(result),flush=True)
    if args.files:
        source = spark.readStream.option("maxFilesPerTrigger",1).text(args.files)
    else:
        source = (spark.readStream.format("kafka").option("subscribe",args.topic)
                  .option("kafka.bootstrap.servers",args.broker).option("startingOffsets","earliest")
                  .option("maxOffsetsPerTrigger",350).load().selectExpr("CAST(value AS STRING) AS value"))
    writer = source.writeStream.foreachBatch(publish).option("checkpointLocation",path+"/checkpoint")
    writer = writer.trigger(availableNow=True) if args.once else writer.trigger(processingTime="10 seconds")
    try:
        writer.start().awaitTermination()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
