import os
import subprocess
import logging

# Caminho absoluto para o Python do ambiente virtual
python_venv = r"C:\Users\stcampos\OneDrive - Grupo VR\Área de Trabalho\Teste\venv-pyspark\Scripts\python.exe"

# Configurar o log
logging.basicConfig(filename='execucao_scripts.log', level=logging.INFO, format='%(asctime)s - %(message)s')

# Lista de scripts a serem executados na ordem correta
scripts = [
    'cria_tb_dimensao_fato.py',
    'carregar_raw_csv_enem.py',
    'cria_tb_dominios.py',
    'carrega_tb_dimensao_fatos.py',
    'cria_indicadores.py',
]

# Função para verificar a existência dos arquivos
def verificar_existencia_arquivos(scripts):
    for script in scripts:
        if not os.path.exists(script):
            logging.error(f'Arquivo não encontrado: {script}')
            return False
    return True

# Função para executar os scripts
def executar_scripts(scripts):
    for script in scripts:
        try:
            logging.info(f'Executando {script}...')
            subprocess.run([python_venv, script], check=True)
            logging.info(f'{script} executado com sucesso.')
        except subprocess.CalledProcessError as e:
            logging.error(f'Erro ao executar {script}: {e}')
            break

# Verificar a existência dos arquivos
if verificar_existencia_arquivos(scripts):
    # Executar os scripts na ordem correta
    executar_scripts(scripts)
else:
    logging.error('Execução abortada devido à falta de arquivos.')

print("Execução dos scripts concluída. Verifique o arquivo execucao_scripts.log para detalhes.")
