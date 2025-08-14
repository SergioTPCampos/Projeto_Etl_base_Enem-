from sqlalchemy import create_engine, MetaData, Table, Column, Integer, BigInteger, String, Text, Float, ForeignKey
from sqlalchemy.sql import text

def criar_tabelas():
    usuario = "root"
    senha = "senha123"
    host = "localhost"
    porta = "3306"
    banco = "meubanco"

    engine = create_engine(f"mysql+mysqlconnector://{usuario}:{senha}@{host}:{porta}", echo=True)
    with engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {banco}"))

    engine = create_engine(f"mysql+mysqlconnector://{usuario}:{senha}@{host}:{porta}/{banco}", echo=True)
    metadata = MetaData()

    # Dimensões
    Table('dim_participante', metadata,
        Column('id_participante', Integer, primary_key=True, autoincrement=True),
        Column('nu_inscricao', BigInteger, unique=True),
        Column('nu_ano', Integer),
        Column('tp_faixa_etaria', Integer),
        Column('tp_sexo', String(1)),
        Column('tp_estado_civil', Integer),
        Column('tp_cor_raca', Integer),
        Column('tp_nacionalidade', Integer),
        Column('tp_st_conclusao', Integer),
        Column('tp_ano_concluiu', Integer),
        Column('tp_escola', Integer),
        Column('tp_ensino', Integer),
        Column('in_treineiro', Integer),
    )

    Table('dim_escola', metadata,
        Column('id_escola', Integer, primary_key=True, autoincrement=True),
        Column('co_municipio_esc', Integer),
        Column('no_municipio_esc', String(255)),
        Column('co_uf_esc', Integer),
        Column('sg_uf_esc', String(2)),
        Column('tp_dependencia_adm_esc', Integer),
        Column('tp_localizacao_esc', Integer),
        Column('tp_sit_func_esc', Integer),
    )

    Table('dim_local_prova', metadata,
        Column('id_local_prova', Integer, primary_key=True, autoincrement=True),
        Column('co_municipio_prova', Integer),
        Column('no_municipio_prova', String(255)),
        Column('co_uf_prova', Integer),
        Column('sg_uf_prova', String(2)),
    )

    # Fatos
    Table('fato_nota', metadata,
        Column('id_prova_objetiva', Integer, primary_key=True, autoincrement=True),
        Column('id_participante', Integer, ForeignKey('dim_participante.id_participante')),
        Column('id_escola', Integer, ForeignKey('dim_escola.id_escola')),
        Column('id_local_prova', Integer, ForeignKey('dim_local_prova.id_local_prova')),
        Column('nu_ano', Integer),
        Column('co_prova_cn', Integer),
        Column('co_prova_ch', Integer),
        Column('co_prova_lc', Integer),
        Column('co_prova_mt', Integer),
        Column('tx_respostas_cn', Text),
        Column('tx_respostas_ch', Text),
        Column('tx_respostas_lc', Text),
        Column('tx_respostas_mt', Text),
        Column('tp_lingua', Integer),
        Column('tx_gabarito_cn', Text),
        Column('tx_gabarito_ch', Text),
        Column('tx_gabarito_lc', Text),
        Column('tx_gabarito_mt', Text),
        Column('tp_presenca_cn', Integer),
        Column('tp_presenca_ch', Integer),
        Column('tp_presenca_lc', Integer),
        Column('tp_presenca_mt', Integer),
        Column('nu_nota_cn', Float),
        Column('nu_nota_ch', Float),
        Column('nu_nota_lc', Float),
        Column('nu_nota_mt', Float),
        Column('tp_status_redacao', Integer),
        Column('nu_nota_comp1', Integer),
        Column('nu_nota_comp2', Integer),
        Column('nu_nota_comp3', Integer),
        Column('nu_nota_comp4', Integer),
        Column('nu_nota_comp5', Integer),
        Column('nu_nota_redacao', Integer),
        
    )

 
    Table('fato_socioeconomico', metadata,
        Column('id_socioeconomico', Integer, primary_key=True, autoincrement=True),
        Column('id_participante', Integer, ForeignKey('dim_participante.id_participante')),
        Column('id_escola', Integer, ForeignKey('dim_escola.id_escola')),
        Column('id_local_prova', Integer, ForeignKey('dim_local_prova.id_local_prova')),
        Column('nu_ano', Integer),
        *[Column(f'q{str(i).zfill(3)}', String(20)) for i in range(1, 26)]
    )


    metadata.create_all(engine)
    print("Todas as tabelas foram criadas com sucesso.")

if __name__ == "__main__":
    criar_tabelas()

