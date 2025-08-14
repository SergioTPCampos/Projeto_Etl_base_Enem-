from sqlalchemy import create_engine, text

def apagar_tabelas():
    usuario = "root"
    senha = "senha123"
    host = "localhost"
    porta = "3306"
    banco = "meubanco"

    engine = create_engine(f"mysql+mysqlconnector://{usuario}:{senha}@{host}:{porta}/{banco}", echo=True)

    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))

        tabelas = [
            "fato_enem",
            "fato_socioeconomico",
            "fato_redacao",
            "fato_prova_objetiva",
            "dim_local_prova",
            "dim_escola",
            "dim_participante",
            "dom_dicionario",
            "resultado_aluno_maior_media",
            "resultado_escola_maior_media",
            "resultado_media_geral",
            "resultado_media_por_disciplina",
            "resultado_media_por_etnia",
            "resultado_media_por_sexo",
            "resultado_percentual_ausentes",
            "resultado_total_inscritos",
            "raw_enem"
        ]

        for tabela in tabelas:
            print(f"Apagando tabela: {tabela}")
            conn.execute(text(f"DROP TABLE IF EXISTS {tabela}"))

        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

    print("Todas as tabelas foram apagadas com sucesso.")

if __name__ == "__main__":
    apagar_tabelas()
