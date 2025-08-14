from pyspark.sql import SparkSession
import os

# Inicializa a sessão Spark
spark = SparkSession.builder \
    .appName("Carrega raw_enem") \
    .config("spark.driver.memory", "8g") \
    .config("spark.executor.memory", "8g") \
    .config("spark.sql.shuffle.partitions", "200") \
    .config("spark.jars", "file:///C:/Users/stcampos/Spark/Jars/mysql-connector-j-9.3.0/mysql-connector-j-9.3.0.jar") \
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

# Caminho do CSV para importação do arquivo para o banco de dados
caminho_csv = r"C:\Users\stcampos\OneDrive - Grupo VR\Área de Trabalho\Teste\DADOS\MICRODADOS_ENEM_2020.csv"

# Colunas utilizadas
colunas_utilizadas = [
    'NU_INSCRICAO', 'NU_ANO', 'TP_FAIXA_ETARIA', 'TP_SEXO', 'TP_ESTADO_CIVIL', 'TP_COR_RACA',
    'TP_NACIONALIDADE', 'TP_ST_CONCLUSAO', 'TP_ANO_CONCLUIU', 'TP_ESCOLA', 'TP_ENSINO', 'IN_TREINEIRO',
    'CO_MUNICIPIO_ESC', 'NO_MUNICIPIO_ESC', 'CO_UF_ESC', 'SG_UF_ESC', 'TP_DEPENDENCIA_ADM_ESC',
    'TP_LOCALIZACAO_ESC', 'TP_SIT_FUNC_ESC',
    'CO_MUNICIPIO_PROVA', 'NO_MUNICIPIO_PROVA', 'CO_UF_PROVA', 'SG_UF_PROVA',
    'CO_PROVA_CN', 'CO_PROVA_CH', 'CO_PROVA_LC', 'CO_PROVA_MT',
    'TX_RESPOSTAS_CN', 'TX_RESPOSTAS_CH', 'TX_RESPOSTAS_LC', 'TX_RESPOSTAS_MT',
    'TP_LINGUA', 'TX_GABARITO_CN', 'TX_GABARITO_CH', 'TX_GABARITO_LC', 'TX_GABARITO_MT',
    'TP_PRESENCA_CN', 'TP_PRESENCA_CH', 'TP_PRESENCA_LC', 'TP_PRESENCA_MT',
    'NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO',
    'TP_STATUS_REDACAO', 'NU_NOTA_COMP1', 'NU_NOTA_COMP2', 'NU_NOTA_COMP3',
    'NU_NOTA_COMP4', 'NU_NOTA_COMP5',
    'Q001', 'Q002', 'Q003', 'Q004', 'Q005', 'Q006', 'Q007', 'Q008', 'Q009', 'Q010',
    'Q011', 'Q012', 'Q013', 'Q014', 'Q015', 'Q016', 'Q017', 'Q018', 'Q019', 'Q020',
    'Q021', 'Q022', 'Q023', 'Q024', 'Q025'
]

# Leitura do CSV
df = spark.read.csv(caminho_csv, sep=';', encoding='latin1', header=True, inferSchema=True)

# Seleciona e padroniza as colunas
df = df.select([col.strip().upper() for col in colunas_utilizadas])
#df = df.withColumn("NU_INSCRICAO", df["NU_INSCRICAO"].cast("string"))

# Reduz o número de partições para evitar excesso de conexões simultâneas
df = df.repartition(4)

# Escreve no banco MySQL
df.write.jdbc(jdbc_url, "raw_enem", mode="append", properties=properties)

print("Tabela raw_enem carregada com sucesso.")
