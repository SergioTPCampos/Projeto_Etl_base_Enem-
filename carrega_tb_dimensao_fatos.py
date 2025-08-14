from pyspark.sql import SparkSession
from pyspark.sql.functions import col, trim
import logging

# Configuração de logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
logger.info("Iniciando a aplicação Spark")

mysql_jar_path = "file:///C:/Spark/jars/mysql-connector-j-9.3.0.jar"

# Inicializa a sessão Spark
spark = SparkSession.builder \
    .appName("Conexao com MySQL") \
    .config("spark.driver.memory", "8g") \
    .config("spark.executor.memory", "8g") \
    .config("spark.sql.shuffle.partitions", "200") \
    .config("spark.jars", mysql_jar_path) \
    .getOrCreate()

# Configurações JDBC para acessar o banco de dados
jdbc_url = "jdbc:mysql://127.0.0.1:3306/meubanco"
properties = {
    "user": "root",
    "password": "senha123",
    "driver": "com.mysql.cj.jdbc.Driver",
    "batchsize": "1000",
    "rewriteBatchedStatements": "true"
}

def read_partitioned_data(table, column, lower_bound, upper_bound, num_partitions):
    logger.info(f"Lendo dados particionados da tabela {table}")
    return spark.read.jdbc(
        url=jdbc_url,
        table=table,
        properties=properties,
        column=column,
        lowerBound=lower_bound,
        upperBound=upper_bound,
        numPartitions=num_partitions
    )

def trim_string_columns(df):
    for col_name in df.columns:
        if dict(df.dtypes)[col_name] == "string":
            df = df.withColumn(col_name, trim(col(col_name)))
    return df

def write_to_jdbc(df, table_name):
    if df.count() > 0:
        logger.info(f"Escrevendo dados na tabela {table_name}")
        df.repartition(4).write.jdbc(jdbc_url, table_name, mode="append", properties=properties)
    else:
        logger.info(f"Nenhum dado para escrever na tabela {table_name}")

# ========== 1. PARTICIPANTE ==========
raw = read_partitioned_data("raw_enem", "NU_INSCRICAO", 1, 8000000, 100)

dim_part = spark.read.jdbc(
    jdbc_url, "(SELECT NU_INSCRICAO, NU_ANO FROM dim_participante) AS sub", properties=properties)

df_part = raw.select("NU_INSCRICAO", "NU_ANO", "TP_FAIXA_ETARIA", "TP_SEXO", "TP_ESTADO_CIVIL", "TP_COR_RACA",
                     "TP_NACIONALIDADE", "TP_ST_CONCLUSAO", "TP_ANO_CONCLUIU", "TP_ESCOLA", "TP_ENSINO", "IN_TREINEIRO") \
    .dropDuplicates(["NU_INSCRICAO", "NU_ANO"]) \
    .join(dim_part, ["NU_INSCRICAO", "NU_ANO"], "left_anti")

df_part = trim_string_columns(df_part)
write_to_jdbc(df_part, "dim_participante")

# ========== 2. ESCOLA ==========
df_esc = raw.select("CO_MUNICIPIO_ESC", "NO_MUNICIPIO_ESC", "CO_UF_ESC", "SG_UF_ESC",
                    "TP_DEPENDENCIA_ADM_ESC", "TP_LOCALIZACAO_ESC", "TP_SIT_FUNC_ESC") \
    .dropna(subset=["CO_MUNICIPIO_ESC"]) \
    .dropDuplicates(["CO_MUNICIPIO_ESC"])

df_esc = trim_string_columns(df_esc)
write_to_jdbc(df_esc, "dim_escola")

# ========== 3. LOCAL PROVA ==========
df_local = raw.select("CO_MUNICIPIO_PROVA", "NO_MUNICIPIO_PROVA", "CO_UF_PROVA", "SG_UF_PROVA") \
    .dropna(subset=["CO_MUNICIPIO_PROVA"]) \
    .dropDuplicates(["CO_MUNICIPIO_PROVA"])

df_local = trim_string_columns(df_local)
write_to_jdbc(df_local, "dim_local_prova")

# ========== 4. Carregar dimensões ==========
dim_ids = spark.read.jdbc(jdbc_url, "dim_participante", properties=properties) \
    .select("ID_PARTICIPANTE", "NU_INSCRICAO", "NU_ANO")

dim_escola = spark.read.jdbc(jdbc_url, "dim_escola", properties=properties) \
    .select("ID_ESCOLA", "CO_MUNICIPIO_ESC")

dim_local = spark.read.jdbc(jdbc_url, "dim_local_prova", properties=properties) \
    .select("ID_LOCAL_PROVA", "CO_MUNICIPIO_PROVA")

# ========== 5. PROVA OBJETIVA ==========
df_prova = raw.select("NU_INSCRICAO", "NU_ANO", "CO_MUNICIPIO_ESC", "CO_MUNICIPIO_PROVA",
                      "CO_PROVA_CN", "CO_PROVA_CH", "CO_PROVA_LC", "CO_PROVA_MT",
                      "TX_RESPOSTAS_CN", "TX_RESPOSTAS_CH", "TX_RESPOSTAS_LC", "TX_RESPOSTAS_MT", "TP_LINGUA",
                      "TX_GABARITO_CN", "TX_GABARITO_CH", "TX_GABARITO_LC", "TX_GABARITO_MT",
                      "TP_PRESENCA_CN", "TP_PRESENCA_CH", "TP_PRESENCA_LC", "TP_PRESENCA_MT",
                      "NU_NOTA_CN", "NU_NOTA_CH", "NU_NOTA_LC", "NU_NOTA_MT","TP_STATUS_REDACAO", "NU_NOTA_COMP1", "NU_NOTA_COMP2",
                    "NU_NOTA_COMP3", "NU_NOTA_COMP4", "NU_NOTA_COMP5", "NU_NOTA_REDACAO") \
    .dropDuplicates(["NU_INSCRICAO", "NU_ANO"]) \
    .join(dim_ids, ["NU_INSCRICAO", "NU_ANO"], "left") \
    .join(dim_escola, raw.CO_MUNICIPIO_ESC == dim_escola.CO_MUNICIPIO_ESC, "left") \
    .join(dim_local, raw.CO_MUNICIPIO_PROVA == dim_local.CO_MUNICIPIO_PROVA, "left") \
    .select("ID_PARTICIPANTE", "ID_ESCOLA", "ID_LOCAL_PROVA", "NU_ANO",
            "CO_PROVA_CN", "CO_PROVA_CH", "CO_PROVA_LC", "CO_PROVA_MT",
            "TX_RESPOSTAS_CN", "TX_RESPOSTAS_CH", "TX_RESPOSTAS_LC", "TX_RESPOSTAS_MT", "TP_LINGUA",
            "TX_GABARITO_CN", "TX_GABARITO_CH", "TX_GABARITO_LC", "TX_GABARITO_MT",
            "TP_PRESENCA_CN", "TP_PRESENCA_CH", "TP_PRESENCA_LC", "TP_PRESENCA_MT",
            "NU_NOTA_CN", "NU_NOTA_CH", "NU_NOTA_LC", "NU_NOTA_MT","TP_STATUS_REDACAO", "NU_NOTA_COMP1", "NU_NOTA_COMP2",
            "NU_NOTA_COMP3", "NU_NOTA_COMP4", "NU_NOTA_COMP5", "NU_NOTA_REDACAO") \
    .filter("ID_PARTICIPANTE IS NOT NULL")

df_prova = trim_string_columns(df_prova)
write_to_jdbc(df_prova, "fato_nota")

# ========== 7. SOCIOECONÔMICO ==========
q_columns = [f"Q{str(i).zfill(3)}" for i in range(1, 26)]

df_socio = raw.select(["NU_INSCRICAO", "NU_ANO", "CO_MUNICIPIO_ESC", "CO_MUNICIPIO_PROVA"] + q_columns) \
    .dropDuplicates(["NU_INSCRICAO", "NU_ANO"]) \
    .join(dim_ids, ["NU_INSCRICAO", "NU_ANO"], "left") \
    .join(dim_escola, raw.CO_MUNICIPIO_ESC == dim_escola.CO_MUNICIPIO_ESC, "left") \
    .join(dim_local, raw.CO_MUNICIPIO_PROVA == dim_local.CO_MUNICIPIO_PROVA, "left") \
    .select("ID_PARTICIPANTE", "ID_ESCOLA", "ID_LOCAL_PROVA", "NU_ANO", *q_columns) \
    .filter("ID_PARTICIPANTE IS NOT NULL")

df_socio = trim_string_columns(df_socio)
write_to_jdbc(df_socio, "fato_socioeconomico")

logger.info("Todas as tabelas foram carregadas com sucesso.")
