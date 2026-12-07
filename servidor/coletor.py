
# ==================================================
# PROJETO: MONITOR DE OCUPACAO
# MODULO: COLETOR MQTT
# ==================================================


# ==================================================
# IMPORTACAO DAS BIBLIOTECAS
# ==================================================


import os
import json
import math
from datetime import datetime
from pathlib import Path

import psycopg
import paho.mqtt.client as mqtt

from dotenv import load_dotenv


# ==================================================
# CARREGAMENTO DAS CONFIGURACOES
# ==================================================

pasta = Path(__file__).resolve().parent
caminho_env = pasta / ".env"

load_dotenv(dotenv_path=caminho_env)

# Configuracoes MQTT
MQTT_HOST = os.getenv("MQTT_HOST")
MQTT_PORT = int(os.getenv("MQTT_PORT"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC")
MQTT_CLIENT_ID = os.getenv("MQTT_CLIENT_ID")
MQTT_USER = os.getenv("MQTT_USER")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

# Configuracoes PostgreSQL
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# ==================================================
# CONTROLE DOS ESTADOS DOS SENSORES
# ==================================================

estados_sensores = {
    "sensor1": None,
    "sensor2": None,
    "sensor3": None
}

# ==================================================
# FUNCAO PARA VALIDAR OS DADOS RECEBIDOS
# ==================================================

def validar(dados):

    # Verifica se a mensagem possui um dicionario
    if not isinstance(dados, dict):
        print("Erro: estrutura JSON invalida!")
        return False

    # Verifica os campos principais
    if dados.get("dispositivo") != "esp32":
        print("Erro: dispositivo invalido!")
        return False

    if dados.get("projeto") != "ocupacao":
        print("Erro: projeto invalido!")
        return False

    # Verifica a existencia dos sensores
    sensores = dados.get("sensores")

    if not isinstance(sensores, dict):
        print("Erro: estrutura dos sensores invalida!")
        return False

    sensores_esperados = {"sensor1", "sensor2", "sensor3"}

    if set(sensores.keys()) != sensores_esperados:
        print("Erro: sensores ausentes ou nao reconhecidos!")
        return False

    # Valida individualmente cada sensor
    for nome_sensor, informacoes in sensores.items():

        if not isinstance(informacoes, dict):
            print(f"Erro: estrutura invalida em {nome_sensor}!")
            return False

        # Verifica a distancia
        distancia = informacoes.get("distancia_cm")

        if type(distancia) not in (int, float):
            print(f"Erro: distancia invalida em {nome_sensor}!")
            return False

        if not math.isfinite(distancia):
            print(f"Erro: distancia nao finita em {nome_sensor}!")
            return False

        if not 2 <= distancia <= 400:
            print(f"Erro: distancia fora da faixa em {nome_sensor}!")
            return False

        # Verifica o estado de ocupacao
        ocupado = informacoes.get("ocupado")

        if type(ocupado) is not int or ocupado not in (0, 1):
            print(f"Erro: estado de ocupacao invalido em {nome_sensor}!")
            return False

    print("Dados validados com sucesso!")
    return True


# ==================================================
# FUNCAO PARA PREPARAR OS REGISTROS
# ==================================================

def preparar_registros(dados):

    registros = []

    sensores = dados["sensores"]

    # Registra o momento de recebimento da mensagem
    data_hora = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    # Percorre os tres sensores
    for nome_sensor, informacoes in sensores.items():

        registro = {
            "dispositivo": dados["dispositivo"],
            "projeto": dados["projeto"],
            "sensor": nome_sensor,
            "distancia_cm": informacoes["distancia_cm"],
            "ocupado": informacoes["ocupado"],
            "data_hora": data_hora
        }

        registros.append(registro)

    return registros

# ==================================================
# FUNCAO PARA CARREGAR OS ESTADOS DOS SENSORES
# ==================================================

def carregar_estados_sensores(conexao):

    try:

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

        for sensor, ocupado in resultados:

            estados_sensores[sensor] = ocupado

        print("Estados anteriores recuperados do PostgreSQL!")

        for sensor, estado in estados_sensores.items():

            print(f"{sensor}: {estado}")

    except Exception as erro:

        print("Erro ao recuperar estados dos sensores:")
        print(erro)

        raise


# ==================================================
# FUNCAO PARA ARMAZENAR LEITURAS E EVENTOS
# ==================================================

def salvar_registros(conexao, registros, eventos):

    try:

        with conexao.cursor() as cursor:

            # Armazena as leituras dos tres sensores
            cursor.executemany(
                """
                INSERT INTO leituras_sensores
                (dispositivo, projeto, sensor, distancia_cm, ocupado, data_hora)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                [
                    (
                        registro["dispositivo"],
                        registro["projeto"],
                        registro["sensor"],
                        registro["distancia_cm"],
                        registro["ocupado"],
                        registro["data_hora"]
                    )
                    for registro in registros
                ]
            )

            # Registra somente as novas ocupacoes
            if eventos:

                cursor.executemany(
                    """
                    INSERT INTO eventos_ocupacao
                    (sensor, data_hora)
                    VALUES (%s, %s)
                    """,
                    [
                        (
                            evento["sensor"],
                            evento["data_hora"]
                        )
                        for evento in eventos
                    ]
                )

        conexao.commit()

        print("Leituras armazenadas no PostgreSQL!")

        if eventos:
            print(f"Novas ocupacoes registradas: {len(eventos)}")

        return True

    except Exception as erro:

        conexao.rollback()

        print("Erro ao armazenar dados no PostgreSQL:")
        print(erro)

        return False


# ==================================================
# CALLBACK DE CONEXAO
# ==================================================

def on_connect(client, userdata, flags, reason_code, properties):

    if reason_code == 0:

        print("Conectado ao broker MQTT!")

        client.subscribe(MQTT_TOPIC)

        print(f"Inscrito no topico: {MQTT_TOPIC}")

    else:

        print(f"Falha na conexao MQTT. Codigo: {reason_code}")


# ==================================================
# CALLBACK DE RECEBIMENTO DE MENSAGENS
# ==================================================


def on_message(client, userdata, message):

    # Converte os bytes recebidos em texto
    try:
        payload = message.payload.decode("utf-8")

    except UnicodeDecodeError:
        print("Erro: mensagem recebida nao possui texto UTF-8 valido!")
        return

    # Converte o texto JSON em dicionario Python
    try:
        dados = json.loads(payload)

    except json.JSONDecodeError:
        print("Erro: mensagem recebida nao possui JSON valido!")
        return

    # Verifica se os dados recebidos sao validos
    if not validar(dados):
        print("Mensagem descartada!")
        return

    # Prepara os dados para armazenamento no PostgreSQL
    registros = preparar_registros(dados)

    # Lista de novas ocupacoes detectadas
    eventos = []

    # Compara o estado anterior com o estado atual
    for registro in registros:

        sensor = registro["sensor"]

        estado_anterior = estados_sensores[sensor]
        estado_atual = registro["ocupado"]

        # Detecta a transicao de livre para ocupado
        if estado_anterior == 0 and estado_atual == 1:

            evento = {
                "sensor": sensor,
                "data_hora": registro["data_hora"]
            }

            eventos.append(evento)

            print(f"Nova ocupacao detectada em {sensor}!")

    # Armazena leituras e eventos no PostgreSQL
    sucesso = salvar_registros(conexao, registros, eventos)

    # Atualiza os estados somente se o banco confirmou a gravacao
    if sucesso:

        for registro in registros:

            sensor = registro["sensor"]

            estados_sensores[sensor] = registro["ocupado"]

        # Exibe informacoes gerais
        print("\n===================================")
        print("        MENSAGEM RECEBIDA")
        print("===================================")

        print(f"Topico: {message.topic}")
        print(f"Dispositivo: {dados['dispositivo']}")
        print(f"Projeto: {dados['projeto']}")

        # Acessa os dados dos tres sensores
        sensores = dados["sensores"]

        for nome_sensor, informacoes in sensores.items():

            distancia = informacoes["distancia_cm"]
            ocupado = informacoes["ocupado"]

            if ocupado == 1:
                estado = "OCUPADO"
            else:
                estado = "LIVRE"

            print(f"\n{nome_sensor.upper()}")
            print(f"Distancia: {distancia} cm")
            print(f"Estado: {estado}")

        print("===================================")


# ==================================================
# CALLBACK DE DESCONEXAO
# ==================================================

def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):

    print(f"Desconectado do broker MQTT. Codigo: {reason_code}")


# ==================================================
# CONEXAO COM O POSTGRESQL
# ==================================================

print("Conectando ao PostgreSQL...")

conexao = psycopg.connect(
    host=DB_HOST,
    port=DB_PORT,
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    connect_timeout=10
)

print("Conectado ao PostgreSQL com sucesso!")

# Recupera os ultimos estados conhecidos dos sensores
carregar_estados_sensores(conexao)

# ==================================================
# CONFIGURACAO DO CLIENTE MQTT
# ==================================================

cliente = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id=MQTT_CLIENT_ID,
    protocol=mqtt.MQTTv311
)

# Configura autenticacao MQTT
cliente.username_pw_set(
    username=MQTT_USER,
    password=MQTT_PASSWORD
)

cliente.on_connect = on_connect
cliente.on_message = on_message
cliente.on_disconnect = on_disconnect



# ==================================================
# INICIALIZACAO DO COLETOR
# ==================================================

print("Iniciando coletor MQTT...")

try:

    cliente.connect(MQTT_HOST, MQTT_PORT, 60)

    cliente.loop_forever()

except KeyboardInterrupt:

    print("\nEncerrando coletor...")

finally:

    if cliente.is_connected():
        cliente.disconnect()

    if not conexao.closed:
        conexao.close()

    print("Conexao com PostgreSQL encerrada!")
