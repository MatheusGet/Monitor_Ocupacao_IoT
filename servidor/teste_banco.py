
import psycopg
import os
from pathlib import Path
from dotenv import load_dotenv

# ==========================================
# 1. CARREGAR CONFIGURACOES DO .ENV
# ==========================================

pasta = Path(__file__).resolve().parent
caminho_env = pasta / ".env"

load_dotenv(dotenv_path=caminho_env)

# ==========================================
# 2. RECUPERAR CONFIGURACOES
# ==========================================

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# ==========================================
# 3. TESTAR CONEXAO
# ==========================================

try:

    print("Conectando ao PostgreSQL...")

    conexao = psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=10
    )

    print("Conexao estabelecida com sucesso!")

    # Executar consulta SQL
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM leituras_sensores;"
    )

    resultado = cursor.fetchone()

    print("Total de registros:", resultado[0])

    # Encerrar conexao
    cursor.close()
    conexao.close()

    print("Conexao encerrada corretamente!")

except Exception as erro:

    print("\nErro durante a operacao:")
    print(erro)

