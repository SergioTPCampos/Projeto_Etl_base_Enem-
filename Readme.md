## 📊 Projeto: ETL e Análise dos Microdados do ENEM 2020

### 📁 Descrição

Este projeto realiza o processo completo de **ETL (Extração, Transformação e Carga)** dos microdados do ENEM 2020, utilizando **PySpark 3.5.1** e **MySQL** em ambiente Docker. Após a carga, os dados são organizados em um modelo dimensional (esquema estrela) para facilitar análises e visualizações.

---

### 🧱 Estrutura do Projeto

.
├── Scripts/                           # Pasta com todos os scripts Python
│   ├── carregar_raw_csv_enem.py
│   ├── cria_tb_dimensao_fato.py
│   ├── carrega_tb_dimensao_fatos.py
│   ├── cria_tb_dominios.py
│   ├── cria_indicadores.py
│   └── indicadores_mysql.sql         # Script SQL com os indicadores
├── DADOS/                             # Arquivo MICRODADOS_ENEM_2020.csv
├── DICIONARIO/                        # Dicionário_Microdados_Enem_2020.xlsx
├── README.md                          # Documentação do projeto

---
###🧮 Modelagem Dimensional
O projeto foi modelado seguindo o padrão de Esquema Estrela, conforme solicitado no desafio. A estrutura inclui:

Tabelas Fato:

fato_prova_objetiva
fato_redacao
fato_socioeconomico
Tabelas Dimensão:

dim_participante
dim_escola
dim_local_prova
Tabela Domínio:

dom_dicionario (valores categóricos extraídos do dicionário oficial do ENEM)
Essa modelagem facilita a análise de dados e a construção de visualizações e indicadores com alto desempenho e clareza.

---
### ⚙️ Tecnologias Utilizadas

- Python 3.10+
- PySpark 3.5.1
- MySQL
- SQLAlchemy
- Docker
- Pandas
- Power BI
- DBeaver (para visualização do banco)

---

### 🧪 Etapas do Projeto

1. **Extração**: Carregamento do CSV para o MySQL (`raw_enem`)
2. **Modelagem Dimensional**: Criação das tabelas fato e dimensão
3. **Domínios**: Carregamento dos valores categóricos do dicionário
4. **Transformação e Carga**: Processamento e inserção nas tabelas finais
5. **Indicadores**: Geração de métricas e análises

---

### 📌 Como Executar

1. Criar e ativar um ambiente virtual no VSCode:
   python -m venv venv
   source venv/bin/activate  # ou venv\\Scripts\\activate no Windows

2. Instalar dependências:
   pip install pyspark==3.5.1 sqlalchemy mysql-connector-python pandas openpyxl

3. Subir o MySQL com Docker:
   docker run --name mysql-enem -e MYSQL_ROOT_PASSWORD=senha123 -p 3306:3306 -d mysql:latest

4. Executar os scripts na ordem correta.

---

### ⚠️ Observações Técnicas

- A opção de carregar os dados do CSV diretamente no MySQL foi adotada por questões de performance em um computador com hardware limitado, só após essa carga conseguimos dar sequencia. A importação do .csv direto para o pyspark demorava muito pelo fato de ser um ambiente local com uma maquina obsoleta.
- O DBeaver foi utilizado para explorar e validar os dados no banco.
- A versão do PySpark utilizada foi a **3.5.1**, por apresentar melhor compatibilidade e desempenho.

---

### 📈 Indicadores Gerados

- Escola com maior média
- Aluno com maior média
- Média geral
- Percentual de ausentes
- Total de inscritos
- Média por disciplina
- Média por sexo
- Média por etnia

---

### 📊 Visualizações

- Correlação entre notas
- Distribuição das notas da redação
- Análise do questionário socioeconômico
- Dashboards interativos com Power BI

---

### 🧠 Conclusões e Insights

O projeto permite extrair insights valiosos sobre o desempenho dos participantes do ENEM 2020, com base em dados objetivos e socioeconômicos.