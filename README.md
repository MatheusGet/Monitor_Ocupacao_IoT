# Monitor de Ocupação IoT

Sistema de monitoramento inteligente de ocupação de vagas utilizando **ESP32**, três sensores ultrassônicos **HC-SR04**, comunicação **MQTT**, armazenamento em **PostgreSQL**, disponibilização de dados por uma **API REST com FastAPI** e visualização por meio do **Grafana**.

## Sobre o projeto

O Monitor de Ocupação IoT é um sistema desenvolvido para identificar e acompanhar individualmente a ocupação de três vagas.

O projeto utiliza sensores ultrassônicos HC-SR04 para medir a distância entre cada sensor e os objetos detectados. A ESP32 processa essas medições, identifica o estado de cada vaga e transmite as informações por meio do protocolo MQTT.

Os dados são recebidos por um coletor desenvolvido em Python, responsável por validar as mensagens, identificar novas ocupações e armazenar as informações em um banco de dados PostgreSQL.

Uma API REST desenvolvida com FastAPI permite consultar os dados armazenados, enquanto o Grafana é utilizado para construir dashboards de monitoramento e análise da ocupação.

## Arquitetura do sistema

O sistema utiliza a seguinte arquitetura:

**HC-SR04 → ESP32 → MQTT/Mosquitto → Coletor Python → PostgreSQL → FastAPI → Grafana**

### Fluxo de funcionamento

1. Os três sensores HC-SR04 realizam medições independentes de distância.
2. A ESP32 processa as leituras e determina se cada vaga está ocupada ou livre.
3. As informações são organizadas em uma estrutura JSON.
4. A ESP32 transmite os dados ao broker MQTT Mosquitto por meio de uma conexão Wi-Fi.
5. O coletor Python recebe as mensagens MQTT e realiza a validação dos dados.
6. O coletor identifica transições de livre para ocupado e registra os respectivos eventos.
7. As leituras e os eventos são armazenados no PostgreSQL.
8. A API FastAPI disponibiliza os dados por meio de endpoints REST.
9. O Grafana consulta o PostgreSQL e apresenta indicadores e gráficos de ocupação.

## Funcionalidades

### Monitoramento e aquisição de dados

- Monitoramento individual de três vagas.
- Medição de distância utilizando sensores ultrassônicos HC-SR04.
- Identificação dos estados ocupado e livre.
- Processamento independente das leituras dos sensores.
- Comunicação sem fio por Wi-Fi.
- Publicação de informações em formato JSON por MQTT.
- Filtragem e tratamento das leituras no firmware.

### Comunicação e processamento

- Integração com broker MQTT Mosquitto.
- Coletor MQTT desenvolvido em Python.
- Validação da estrutura e dos valores recebidos.
- Identificação de novas ocupações por transição de estado.
- Registro automático das leituras e dos eventos no banco de dados.

### Armazenamento e disponibilização

- Banco de dados PostgreSQL.
- Armazenamento histórico das medições.
- Registro individual de eventos de ocupação.
- API REST desenvolvida com FastAPI.
- Documentação interativa da API por meio do Swagger UI.

### Visualização

- Indicador da quantidade total de vagas ocupadas.
- Exibição da distância individual de cada sensor.
- Gráfico de entradas por hora.
- Gráfico de entradas por dia, considerando os últimos sete dias.
- Desenvolvimento de mapa visual para representar a ocupação das vagas.

## Hardware utilizado

| Componente | Quantidade | Função |
|---|---:|---|
| ESP32 DevKit V1 | 1 | Processamento e comunicação Wi-Fi |
| HC-SR04 | 3 | Medição de distância |
| Protoboard | 1 | Montagem do circuito |
| Resistores de 1 kΩ | 3 | Divisores de tensão |
| Resistores de 2 kΩ | 3 | Divisores de tensão |
| Jumpers | Conforme necessário | Conexões elétricas |

### Mapeamento dos pinos

| Sensor | TRIG | ECHO |
|---|---:|---:|
| Sensor 1 | GPIO 23 | GPIO 18 |
| Sensor 2 | GPIO 22 | GPIO 19 |
| Sensor 3 | GPIO 21 | GPIO 15 |

**Atenção:** o pino ECHO do HC-SR04 trabalha com sinal de aproximadamente 5 V. Como os GPIOs da ESP32 trabalham com lógica de 3,3 V, é necessário utilizar divisores de tensão ou conversores de nível lógico.

Na montagem utilizada, foram empregados resistores de 1 kΩ e 2 kΩ para adequar o sinal ECHO.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| C++ | Desenvolvimento do firmware |
| Arduino Framework | Desenvolvimento para ESP32 |
| PlatformIO | Compilação e gravação do firmware |
| Wi-Fi | Conectividade da ESP32 |
| MQTT | Comunicação entre dispositivos |
| Mosquitto | Broker MQTT |
| JSON | Formato de transmissão dos dados |
| Python | Desenvolvimento do coletor |
| Paho MQTT | Comunicação MQTT no Python |
| Psycopg | Integração Python com PostgreSQL |
| FastAPI | Desenvolvimento da API REST |
| Uvicorn | Servidor ASGI da API |
| PostgreSQL | Banco de dados relacional |
| SQL | Consultas e manipulação dos dados |
| Grafana | Dashboards e visualização dos dados |
| Git e GitHub | Versionamento e hospedagem do código |

## Estrutura do repositório

A estrutura principal do projeto está organizada da seguinte maneira:

```text
Monitor_Ocupacao_IoT/
│
├── .vscode/
│
├── include/
│   ├── README
│   └── secrets.h
│
├── lib/
│   └── README
│
├── src/
│   └── main.cpp
│
├── test/
│   └── README
│
├── servidor/
│   ├── .venv/
│   ├── .env
│   ├── coletor.py
│   └── teste_banco.py
│
├── api/
│   └── main.py
│
├── .gitignore
└── platformio.ini
```

**Observação:** `.venv`, `.env` e `secrets.h` são arquivos ou diretórios locais e não devem ser versionados no GitHub.

## Firmware ESP32

O firmware é desenvolvido em C++ utilizando o Arduino Framework e o PlatformIO.

Suas principais responsabilidades são:

- Inicializar e controlar os três sensores ultrassônicos.
- Realizar as medições de distância.
- Processar e filtrar as leituras.
- Determinar o estado de ocupação de cada vaga.
- Estabelecer conexão com a rede Wi-Fi.
- Conectar ao broker MQTT.
- Publicar as informações em formato JSON.

### Exemplo de mensagem JSON

A ESP32 transmite os dados dos três sensores em uma única mensagem:

```json
{
  "dispositivo": "esp32",
  "projeto": "ocupacao",
  "sensores": {
    "sensor1": {
      "distancia_cm": 23.65,
      "ocupado": 1
    },
    "sensor2": {
      "distancia_cm": 42.30,
      "ocupado": 0
    },
    "sensor3": {
      "distancia_cm": 18.90,
      "ocupado": 1
    }
  }
}
```

O campo `ocupado` utiliza os seguintes valores:

- `1`: vaga ocupada.
- `0`: vaga livre.

## Comunicação MQTT

A comunicação entre a ESP32 e o coletor Python é realizada utilizando o protocolo MQTT.

### Configuração

| Parâmetro | Configuração |
|---|---|
| Broker | Mosquitto |
| Porta | 1883 |
| Protocolo | MQTT |
| Formato | JSON |
| Transporte | Wi-Fi |

### Tópicos utilizados

| Tópico | Finalidade |
|---|---|
| `inatel/esp32/dados` | Transmissão das leituras dos sensores |
| `inatel/esp32/status` | Informações de conexão e status do dispositivo |

O coletor Python realiza a inscrição no tópico de dados para receber as mensagens publicadas pela ESP32.

As credenciais de conexão MQTT são configuradas localmente por meio do arquivo `.env`, quando a autenticação está habilitada no broker.

## Coletor Python

O coletor MQTT é responsável por receber, validar, processar e armazenar os dados transmitidos pela ESP32.

Foi desenvolvido utilizando Python, Paho MQTT, Psycopg e python-dotenv.

### Principais responsabilidades

1. Conectar ao broker Mosquitto.
2. Inscrever-se no tópico `inatel/esp32/dados`.
3. Receber e decodificar as mensagens JSON.
4. Validar os campos principais e as informações dos sensores.
5. Verificar se as distâncias estão dentro da faixa válida de 2 a 400 cm.
6. Verificar se o estado de ocupação é válido (0 ou 1).
7. Comparar os estados anteriores e atuais dos sensores.
8. Identificar novas ocupações, considerando a transição de livre para ocupado.
9. Armazenar as leituras e os eventos no PostgreSQL.

### Validação dos dados

O coletor verifica:

- Estrutura da mensagem JSON.
- Identificação do dispositivo e do projeto.
- Presença dos três sensores esperados.
- Validade numérica das distâncias.
- Valores finitos e dentro da faixa permitida.
- Estado de ocupação representado por 0 ou 1.

Mensagens inválidas são descartadas antes de serem armazenadas.

## Banco de dados PostgreSQL

O PostgreSQL é utilizado para armazenar o histórico das medições e os eventos de ocupação.

O banco utilizado no desenvolvimento é denominado `monitor_ocupacao`.

### Tabela `leituras_sensores`

Armazena o histórico das medições realizadas pelos três sensores.

| Campo | Descrição |
|---|---|
| `id` | Identificador do registro |
| `dispositivo` | Identificação do dispositivo |
| `projeto` | Identificação do projeto |
| `sensor` | Sensor responsável pela leitura |
| `distancia_cm` | Distância medida em centímetros |
| `ocupado` | Estado da vaga (0 ou 1) |
| `data_hora` | Data e horário da leitura |

Cada mensagem válida recebida pelo coletor gera três registros, um para cada sensor.

### Tabela `eventos_ocupacao`

Armazena os eventos de novas ocupações identificados pelo coletor.

| Campo | Descrição |
|---|---|
| `id` | Identificador do evento |
| `sensor` | Sensor responsável pela ocupação |
| `data_hora` | Data e horário do evento |

Um evento é registrado quando um sensor apresenta uma transição de estado de livre para ocupado.

Dessa forma, o sistema consegue contabilizar as novas ocupações sem considerar cada leitura periódica como uma nova entrada.

### Exemplos de consultas SQL

Consultar as últimas leituras:

```sql
SELECT *
FROM leituras_sensores
ORDER BY id DESC
LIMIT 10;
```

Consultar os eventos registrados:

```sql
SELECT *
FROM eventos_ocupacao
ORDER BY id DESC;
```

Consultar a quantidade de vagas atualmente ocupadas:

```sql
SELECT COUNT(*)
FROM (
    SELECT DISTINCT ON (sensor)
        sensor,
        ocupado
    FROM leituras_sensores
    ORDER BY sensor, data_hora DESC, id DESC
) AS ultimas_leituras
WHERE ocupado = 1;
```

## API REST — FastAPI

A API foi desenvolvida utilizando FastAPI e Uvicorn, permitindo disponibilizar os dados armazenados no PostgreSQL por meio de requisições HTTP.

A API atua como uma camada de consulta entre o banco de dados e aplicações externas.

### Funcionalidades

- Consulta do estado atual dos sensores.
- Consulta da quantidade de vagas ocupadas e livres.
- Consulta do histórico de leituras.
- Consulta de estatísticas de ocupação das últimas 24 horas.

### Documentação interativa

O FastAPI disponibiliza automaticamente uma interface Swagger UI para testar os endpoints.

Após iniciar o servidor, a documentação pode ser acessada em:

```text
http://127.0.0.1:8000/docs
```

Também está disponível a documentação ReDoc:

```text
http://127.0.0.1:8000/redoc
```

### Inicialização da API

Com o ambiente virtual ativo e o terminal posicionado na pasta raiz do projeto:

```powershell
python -m uvicorn api.main:app --reload
```

## Dashboard — Grafana

O Grafana é utilizado para visualizar os dados armazenados no PostgreSQL.

A integração é realizada por meio de uma fonte de dados PostgreSQL, permitindo executar consultas SQL diretamente sobre as tabelas do projeto.

### Painéis desenvolvidos

**1. Situação das vagas**

Apresenta a quantidade total de vagas ocupadas, considerando a última leitura de cada sensor.

**2. Distância dos sensores**

Exibe individualmente a distância entre cada sensor e o objeto detectado, em centímetros.

**3. Entradas por hora**

Apresenta a quantidade de novas ocupações registradas em cada hora do dia, considerando o período de funcionamento entre 07h e 22h.

**4. Entradas por dia — últimos sete dias**

Apresenta a quantidade de eventos de ocupação registrados em cada um dos últimos sete dias.

**5. Mapa de ocupação**

Painel em desenvolvimento para representar visualmente a disposição física das três vagas.

A proposta utiliza indicadores luminosos:

- Azul: vaga ocupada.
- Preto: vaga livre.

Os indicadores serão associados individualmente aos estados dos sensores.

### Atualização dos dados

Os painéis consultam as informações armazenadas no PostgreSQL. A atualização automática do dashboard permite acompanhar as mudanças de ocupação sem precisar atualizar manualmente a página.

## Configuração do ambiente

### Pré-requisitos

- Visual Studio Code.
- Extensão PlatformIO IDE.
- Python 3.12 ou compatível.
- Git.
- Conta no GitHub.
- Placa ESP32 compatível com o PlatformIO.
- Broker MQTT Mosquitto acessível pela rede.
- Servidor PostgreSQL.
- Grafana.

### Configuração do firmware

As credenciais de Wi-Fi e as configurações MQTT são mantidas localmente em `include/secrets.h`.

Exemplo de estrutura:

```cpp
#ifndef SECRETS_H
#define SECRETS_H

#define WIFI_SSID "SEU_WIFI"
#define WIFI_PASSWORD "SUA_SENHA"

#define MQTT_SERVER "IP_DO_BROKER"
#define MQTT_PORT 1883

#endif
```

### Configuração do coletor e da API

As configurações de conexão MQTT e PostgreSQL são mantidas no arquivo `servidor/.env`.

Exemplo:

```dotenv
# MQTT
MQTT_HOST=IP_DO_BROKER
MQTT_PORT=1883
MQTT_TOPIC=inatel/esp32/dados
MQTT_CLIENT_ID=coletor-monitor-ocupacao
MQTT_USER=USUARIO_MQTT
MQTT_PASSWORD=SENHA_MQTT

# POSTGRESQL
DB_HOST=IP_DO_SERVIDOR
DB_PORT=5432
DB_NAME=monitor_ocupacao
DB_USER=coletor_iot
DB_PASSWORD=SENHA_POSTGRESQL
```

Os valores devem ser preenchidos de acordo com a configuração local do ambiente.

**Importante:** os arquivos `secrets.h` e `.env` contêm informações privadas e não devem ser enviados ao GitHub.

### Instalação das dependências Python

Com o terminal posicionado na pasta `servidor`:

```powershell
python -m venv .venv
```

Ativação do ambiente virtual no PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Instalação das bibliotecas:

```powershell
python -m pip install paho-mqtt python-dotenv "psycopg[binary]" "fastapi[standard]"
```

### Execução do coletor

Na pasta raiz do projeto, com o ambiente virtual ativo:

```powershell
python servidor/coletor.py
```

### Execução da API

Na pasta raiz do projeto, com o ambiente virtual ativo:

```powershell
python -m uvicorn api.main:app --reload
```

### Compilação e gravação do firmware

1. Abra o projeto no Visual Studio Code.
2. Verifique a configuração da placa no `platformio.ini`.
3. Confira as credenciais locais em `include/secrets.h`.
4. Conecte a ESP32 ao computador.
5. Utilize o comando Build do PlatformIO.
6. Utilize Upload para gravar o programa na placa.

## Segurança e boas práticas

- Não versionar arquivos com credenciais.
- Manter as configurações privadas em arquivos locais.
- Utilizar autenticação no broker MQTT.
- Restringir o acesso ao banco de dados por meio de usuários e permissões específicas.
- Evitar exposição desnecessária das portas dos serviços.
- Utilizar o `.gitignore` para proteger arquivos e diretórios locais.

## Versionamento

O código-fonte é gerenciado utilizando Git e hospedado no GitHub.

**Repositório:** [Monitor_Ocupacao_IoT](https://github.com/MatheusGet/Monitor_Ocupacao_IoT)

O versionamento utiliza commits para registrar a evolução do projeto e branches para organizar o desenvolvimento de novas funcionalidades.

## Objetivo acadêmico

O projeto tem como objetivo aplicar conceitos de Internet das Coisas (IoT), sistemas embarcados, sensoriamento ultrassônico, protocolos de comunicação, bancos de dados e desenvolvimento de aplicações.

A implementação permite estudar a integração entre hardware e software, comunicação entre dispositivos, processamento e armazenamento de dados, desenvolvimento de APIs REST e construção de dashboards para monitoramento.

O resultado é uma solução integrada de monitoramento de ocupação, que demonstra na prática o funcionamento de uma arquitetura IoT de ponta a ponta.

