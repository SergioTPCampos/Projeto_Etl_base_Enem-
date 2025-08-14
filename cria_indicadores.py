from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, round, col, sum, when, count

print("Iniciando sessão Spark...")

mysql_jar_path = "file:///C:/Spark/jars/mysql-connector-j-9.3.0.jar"

spark = SparkSession.builder \
    .appName("Indicadores ENEM 2020") \
    .config("spark.driver.memory", "8g") \
    .config("spark.executor.memory", "8g") \
    .config("spark.sql.shuffle.partitions", "200") \
    .config("spark.jars", mysql_jar_path) \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

print("Conectando ao MySQL...")

jdbc_url = "jdbc:mysql://127.0.0.1:3306/meubanco"
properties = {
    "user": "root",
    "password": "senha123",
    "driver": "com.mysql.cj.jdbc.Driver",
    "batchsize": "1000",
    "rewriteBatchedStatements": "true"
}

print("Carregando tabelas...")
dim_participante = spark.read.jdbc(url=jdbc_url, table="dim_participante", properties=properties)
dim_escola = spark.read.jdbc(url=jdbc_url, table="dim_escola", properties=properties)
dim_local_prova = spark.read.jdbc(url=jdbc_url, table="dim_local_prova", properties=properties)
fato_nota = spark.read.jdbc(url=jdbc_url, table="fato_nota", properties=properties)
dom_dicionario = spark.read.jdbc(url=jdbc_url, table="dom_dicionario", properties=properties)

print("Calculando: Escola com maior média de notas...")
escola_maior_media = fato_nota.join(dim_escola, "id_escola") \
    .groupBy("no_municipio_esc") \
    .agg(round(avg((col("nu_nota_cn") + col("nu_nota_ch") + col("nu_nota_lc") + col("nu_nota_mt") + col("nu_nota_redacao")) / 5), 1).alias("media_geral")) \
    .orderBy(col("media_geral").desc()) \
    .limit(1)
escola_maior_media.show()

print("Calculando: Aluno com maior média de notas...")
aluno_maior_media = fato_nota.join(dim_participante, "id_participante") \
    .groupBy("nu_inscricao") \
    .agg(round(avg((col("nu_nota_cn") + col("nu_nota_ch") + col("nu_nota_lc") + col("nu_nota_mt") + col("nu_nota_redacao")) / 5), 1).alias("media_aluno")) \
    .orderBy(col("media_aluno").desc()) \
    .limit(1)
aluno_maior_media.show()

print("Calculando: Média geral...")
media_geral = fato_nota \
    .agg(round(avg((col("nu_nota_cn") + col("nu_nota_ch") + col("nu_nota_lc") + col("nu_nota_mt") + col("nu_nota_redacao")) / 5), 1).alias("media_geral"))
media_geral.show()

print("Calculando: Percentual de ausentes...")
percentual_ausentes = fato_nota \
    .agg(round((sum(when((col("tp_presenca_cn") == 0) | (col("tp_presenca_ch") == 0) | (col("tp_presenca_lc") == 0) | (col("tp_presenca_mt") == 0), 1).otherwise(0)) * 100.0 / count("*")), 1).alias("percentual_ausentes"))
percentual_ausentes.show()

print("Calculando: Total de inscritos...")
total_inscritos = dim_participante.agg(count("nu_inscricao").alias("total_inscritos"))
total_inscritos.show()

print("Calculando: Média por disciplina...")
media_por_disciplina = fato_nota \
    .agg(round(avg("nu_nota_cn"), 1).alias("media_cn"),
         round(avg("nu_nota_ch"), 1).alias("media_ch"),
         round(avg("nu_nota_lc"), 1).alias("media_lc"),
         round(avg("nu_nota_mt"), 1).alias("media_mt"))
media_por_disciplina.show()

print("Calculando: Média por sexo...")
media_por_sexo = fato_nota.join(dim_participante, "id_participante") \
    .join(dom_dicionario, (dom_dicionario.nome_variavel == "TP_SEXO") & (dom_dicionario.codigo_valor == dim_participante.tp_sexo)) \
    .groupBy("descricao_valor_2") \
    .agg(round(avg((col("nu_nota_cn") + col("nu_nota_ch") + col("nu_nota_lc") + col("nu_nota_mt") + col("nu_nota_redacao")) / 5), 1).alias("media"))
media_por_sexo.show()

print("Calculando: Média por etnia...")
media_por_etnia = fato_nota.join(dim_participante, "id_participante") \
    .join(dom_dicionario, (dom_dicionario.nome_variavel == "TP_COR_RACA") & (dom_dicionario.codigo_valor == dim_participante.tp_cor_raca)) \
    .groupBy("descricao_valor_2") \
    .agg(round(avg((col("nu_nota_cn") + col("nu_nota_ch") + col("nu_nota_lc") + col("nu_nota_mt") + col("nu_nota_redacao")) / 5), 1).alias("media"))
media_por_etnia.show()

print("Salvando resultados no banco de dados...")

def salvar_no_mysql(df, nome_tabela):
    df.write.jdbc(url=jdbc_url, table=nome_tabela, mode="overwrite", properties=properties)

salvar_no_mysql(escola_maior_media, "resultado_escola_maior_media")
salvar_no_mysql(aluno_maior_media, "resultado_aluno_maior_media")
salvar_no_mysql(media_geral, "resultado_media_geral")
salvar_no_mysql(percentual_ausentes, "resultado_percentual_ausentes")
salvar_no_mysql(total_inscritos, "resultado_total_inscritos")
salvar_no_mysql(media_por_disciplina, "resultado_media_por_disciplina")
salvar_no_mysql(media_por_sexo, "resultado_media_por_sexo")
salvar_no_mysql(media_por_etnia, "resultado_media_por_etnia")

print("Resultados salvos com sucesso.")
spark.stop()

