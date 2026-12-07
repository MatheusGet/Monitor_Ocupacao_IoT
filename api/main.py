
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


# ==================================================
# ENDPOINT: CONSULTAR OCUPAÇÃO
# ==================================================

@app.get("/sensores/ocupacao")
def consultar_ocupacao():
    try:
        conexao = conectar_banco()

        with conexao:
            with conexao.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT DISTINCT ON (sensor)
                        sensor,
                        ocupado
                    FROM leituras_sensores
                    ORDER BY sensor, data_hora DESC, id DESC;
                    """
                )

                resultados = cursor.fetchall()

        sensores = []

        for registro in resultados:
            sensores.append({
                "sensor": registro[0],
                "ocupado": registro[1],
                "estado": "OCUPADO" if registro[1] == 1 else "LIVRE"
            })

        total_ocupados = sum(
            sensor["ocupado"] for sensor in sensores
        )

        total_livres = len(sensores) - total_ocupados

        return {
            "sensores": sensores,
            "total_ocupados": total_ocupados,
            "total_livres": total_livres
        }

    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao consultar ocupacao: {str(erro)}"
        )

# ==================================================
# ENDPOINT: CONSULTAR LEITURAS
# ==================================================
    
@app.get("/leituras")
def consultar_leituras(limite: int = 50):
    if limite < 1 or limite > 1000:
        raise HTTPException(
            status_code=400,
            detail="O limite deve estar entre 1 e 1000."
        )

    try:
        conexao = conectar_banco()

        with conexao:
            with conexao.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        id,
                        sensor,
                        distancia_cm,
                        ocupado,
                        data_hora
                    FROM leituras_sensores
                    ORDER BY data_hora DESC, id DESC
                    LIMIT %s;
                    """,
                    (limite,)
                )

                resultados = cursor.fetchall()

        leituras = []

        for registro in resultados:
            leituras.append({
                "id": registro[0],
                "sensor": registro[1],
                "distancia_cm": float(registro[2]),
                "ocupado": registro[3],
                "data_hora": registro[4].isoformat()
            })

        return {
            "leituras": leituras,
            "total": len(leituras)
        }

    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao consultar as leituras: {str(erro)}"
        )

# ==================================================
# ENDPOINT: CONSULTAR ESTATISTICAS 24h
# ==================================================

@app.get("/estatisticas/24h")
def consultar_estatisticas():
    try:
        conexao = conectar_banco()

        with conexao:
            with conexao.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        sensor,
                        COUNT(*) AS total_leituras,
                        AVG(distancia_cm) AS distancia_media_cm,
                        COUNT(*) FILTER (WHERE ocupado = 1)
                            AS leituras_ocupado,
                        COUNT(*) FILTER (WHERE ocupado = 0)
                            AS leituras_livre,
                        ROUND(
                            COUNT(*) FILTER (WHERE ocupado = 1)
                            * 100.0 / NULLIF(COUNT(*), 0),
                            2
                        ) AS percentual_ocupacao
                    FROM leituras_sensores
                    WHERE data_hora >= NOW() - INTERVAL '24 hours'
                    GROUP BY sensor
                    ORDER BY sensor;
                    """
                )

                resultados = cursor.fetchall()

        estatisticas = []

        for registro in resultados:
            estatisticas.append({
                "sensor": registro[0],
                "total_leituras": registro[1],
                "distancia_media_cm": (
                    float(registro[2]) if registro[2] is not None else None
                ),
                "leituras_ocupado": registro[3],
                "leituras_livre": registro[4],
                "percentual_ocupacao": (
                    float(registro[5]) if registro[5] is not None else None
                )
            })

        return {
            "periodo": "ultimas_24_horas",
            "estatisticas": estatisticas
        }

    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao consultar estatisticas: {str(erro)}"
        )

