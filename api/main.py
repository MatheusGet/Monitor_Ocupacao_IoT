
# ==================================================
# PROJETO: MONITOR DE OCUPACAO
# MODULO: API REST
# ==================================================

import os
from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv


# ==================================================
# CARREGAMENTO DAS CONFIGURACOES
# ==================================================

# Localizar a pasta principal do projeto
pasta_projeto = Path(__file__).resolve().parent.parent

# Localizar o .env dentro de servidor
caminho_env = pasta_projeto / "servidor" / ".env"

# Carregar as configuracoes
load_dotenv(dotenv_path=caminho_env)

# Configuracoes PostgreSQL
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# ==================================================
# CRIACAO DA APLICACAO
# ==================================================

app = FastAPI(
    title="Monitor de Ocupacao IoT",
    description="API para consulta dos sensores de ocupacao",
    version="1.0.0"
)


# ==================================================
# PRIMEIRO ENDPOINT
# ==================================================

@app.get("/")
def inicio():

    return {
        "mensagem": "API do Monitor de Ocupacao funcionando!"
    }

# =================================================
# CONECTAR AO BANCO DE DADOS POSGRESQL
# =================================================

def conectar_banco():
    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=10
    )
# ==================================================
# ENDPOINT: CONSULTAR SENSORES
# ==================================================

@app.get("/sensores")
def consultar_sensores():

    try:

        # Conectar ao PostgreSQL
        conexao = conectar_banco()

        with conexao:

            with conexao.cursor() as cursor:

                # Buscar a leitura mais recente de cada sensor
                cursor.execute(
                    """
                    SELECT DISTINCT ON (sensor)
                        sensor,
                        distancia_cm,
                        ocupado,
                        data_hora
                    FROM leituras_sensores
                    ORDER BY sensor, data_hora DESC, id DESC;
                    """
                )

                resultados = cursor.fetchall()

        # Organizar os resultados
        sensores = []

        for registro in resultados:

            sensores.append({
                "sensor": registro[0],
                "distancia_cm": float(registro[1]),
                "ocupado": registro[2],
                "data_hora": registro[3].isoformat()
            })

        return {
            "sensores": sensores
        }

    except Exception as erro:

        raise HTTPException(
            status_code=500,
            detail=f"Erro ao consultar os sensores: {str(erro)}"
        )

