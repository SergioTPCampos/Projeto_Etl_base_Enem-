import pandas as pd
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Text

# Caminho do arquivo Excel
file_path = r"C:\Users\stcampos\OneDrive - Grupo VR\Área de Trabalho\Teste\DICIONÁRIO\Dicionário_Microdados_Enem_2020.xlsx"

# Carregar o arquivo
df = pd.read_excel(file_path, engine='openpyxl')

# Extrair os dados categóricos
domain_data = []
nome_variavel = None
descricao_valor_1 = None

for i in range(len(df)):
    if pd.notna(df.iloc[i, 0]):
        nome_variavel = df.iloc[i, 0]
        descricao_valor_1 = df.iloc[i, 1]
    if pd.notna(df.iloc[i, 2]):
        codigo_valor = str(df.iloc[i, 2])
        descricao_valor_2 = str(df.iloc[i, 3]) if pd.notna(df.iloc[i, 3]) else ""
        if codigo_valor.lower() not in ["categoria", "variáveis categóricas"]:
            domain_data.append({
                "nome_variavel": str(nome_variavel) if pd.notna(nome_variavel) else "",
                "descricao_valor_1": str(descricao_valor_1) if pd.notna(descricao_valor_1) else "",
                "codigo_valor": codigo_valor,
                "descricao_valor_2": descricao_valor_2
            })

df_dominio = pd.DataFrame(domain_data)

# Limpeza de espaços e substituição de NaN por string vazia
df_dominio.fillna("", inplace=True)
for col in df_dominio.select_dtypes(include='object').columns:
    df_dominio[col] = df_dominio[col].str.strip()

# Verificar os dados extraídos
print(df_dominio.head())
print(f"Total de registros a inserir: {len(df_dominio)}")

# Conectar ao banco de dados MySQL
usuario = "root"
senha = "senha123"
host = "localhost"
porta = "3306"
banco = "meubanco"

engine = create_engine(f"mysql+mysqlconnector://{usuario}:{senha}@{host}:{porta}/{banco}")
metadata = MetaData()

# Definir a tabela
dom_dicionario = Table('dom_dicionario', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('nome_variavel', String(100)),
    Column('descricao_valor_1', Text),
    Column('codigo_valor', String(255)),
    Column('descricao_valor_2', Text)
)

# Criar a tabela se não existir
metadata.create_all(engine)

# Recarregar os dados com tratamento de erro
try:
    with engine.begin() as conn:
        conn.execute(dom_dicionario.delete())
        conn.execute(dom_dicionario.insert(), df_dominio.to_dict(orient='records'))
    print("Tabela dom_dicionario recarregada com sucesso.")
except Exception as e:
    print("Erro ao inserir dados:", e)
