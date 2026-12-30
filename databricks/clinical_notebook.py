# Databricks notebook source
# Use a dedicated sandbox catalog and a new schema. Full-refresh demo only.
from pyspark.sql import functions as F
import random, re
# COMMAND ----------
dbutils.widgets.text('catalog','')
catalog=dbutils.widgets.get('catalog')
assert re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',catalog), 'Enter an existing sandbox catalog'
base=f'{catalog}.clinical_demo'
spark.sql(f'CREATE SCHEMA IF NOT EXISTS {base}')
# COMMAND ----------
rng=random.Random(42)
rows=[(f'R{i:06}',f'T{1+i%8:02}',['US','UK','IN','DE'][i%4],['A','B'][(i//4)%2],-1 if i<44 else rng.randint(18,85),['completed','active','withdrawn'][rng.randrange(3)]) for i in range(37002)]
bronze=spark.createDataFrame(rows,'record_id string, trial_id string, country string, arm string, age int, status string')
def save(df,name):
    df.write.format('delta').mode('overwrite').option('overwriteSchema','true').saveAsTable(f'{base}.{name}')
save(bronze,'bronze')
# COMMAND ----------
bronze=spark.table(f'{base}.bronze')
valid=F.coalesce(F.col('record_id').isNotNull() & F.col('trial_id').isNotNull() & F.col('country').isin('US','UK','IN','DE') & F.col('arm').isin('A','B') & F.col('age').between(18,85) & F.col('status').isin('completed','active','withdrawn'),F.lit(False))
save(bronze.filter(valid),'silver')
save(bronze.filter(~valid).withColumn('reason',F.lit('validation_failed')),'quarantine')
# COMMAND ----------
silver=spark.table(f'{base}.silver')
save(silver.groupBy('trial_id','country','arm').agg(F.count('*').alias('records'),F.sum(F.when(F.col('status')=='completed',1).otherwise(0)).alias('completed')),'gold')
counts=(bronze.count(),silver.count(),spark.table(f'{base}.quarantine').count())
assert counts==(37002,36958,44),counts
assert silver.select('record_id').distinct().count()==counts[1]
save(spark.createDataFrame([counts],'total long, accepted long, rejected long'),'quality')
display(spark.table(f'{base}.quality'))
