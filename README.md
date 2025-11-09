# Factory I/O e OPC UA

Sistema assíncrono em Python que expõe, via OPC UA, o fluxo completo de uma mini fábrica modelada no Factory I/O. O servidor monta o namespace com todas as variáveis de processo (sensores, atuadores e setpoints) e executa quatro máquinas de estados independentes responsáveis por alimentar a linha, inspecionar peças e posicionar nos carrinhos peças azuis e verdes.

<p align="center">
  <img src="docs/assets/factory-logo.png" alt="Factory IO" width="210"/>
  <img src="docs/assets/opcua.png" alt="OPCUA" width="370"/>
</p>

## 🏭 Planta Industrial
![Factory](docs/assets/factory.png)

## 🧩 Tecnologias

- Python 3.11
- OPCUA (asyncua)
- Factory IO

## ⚙️ Estrutura
```
📦 factory-project
├── main.py                  # Inicializa o servidor
├── 📂 src/
│   ├── server.py            # Implementa o servidor OPC UA
│   ├── 📂 application/         # Máquinas de estados por estação
│   │   ├── feed_machine.py  # Estação 1: alimentação e execução da máquina principal
│   │   ├── inspection.py    # Estação 2: inspeção e roteamento por cor
│   │   ├── blue_cart.py     # Estação 3: manipulação das peças azuis
│   │   └── green_cart.py    # Estação 4: manipulação das peças verdes
│   └── 📂 schema/factory.py    # Mapeamento centralizado de todos os nós OPC UA
└── 📂 certificates/            # Certificado/Chave usados pelo servidor OPC UA
└── 📂 docs/                 # Documentação e cena do Factory IO 
```

## ▶️ Como Rodar o Sistema

1. Iniciar o Server OPCUA
2. Conectar o Factory IO no Server

## 1.  Iniciar o Server OPCUA

### ▶️ Via Docker
```
docker compose up --build
```

### ▶️ Sem Docker

### Pré-requisitos
- Python 3.10+ (o projeto foi testado em 3.11).
- Instalação de dependências em requirements.txt.
- Certificados X.509 (`server_cert.pem` e `server_key.pem`) válidos dentro de `certificates/`.

Segue os comando referentes aos certificados:

Para gerar a chave privada:
```
openssl genrsa -out server_key.pem 2048
```

Para gerar o certificado:
```
openssl req -x509 -new -nodes -key server_key.pem -sha256 -days 3650 \
    -out server_cert.pem -subj "/CN=FactoryIO_OPC_Server" \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```
Esses arquivos são usados para:
 1. Ativar o modo seguro (Sign ou SignAndEncrypt) no servidor OPC UA.
 2. Permitir que clientes (como asyncua ou UAExpert) confiem na identidade do servidor.

----

▶️ Após garantir que todos as dependências foram instaladas e os certificados gerados, para rodar o sistema sem docker apenas execute o seguinte comando:

```
python main.py
```

## 2.  Conectar o Factory IO no Server

### Pré-requisitos
- É necessário abrir a cena `ProductionLine` no Factory IO antes de prosseguir para os próximos passos.
- A cena pode ser encontrada em `/docs/scene`.

### 2.1. Selecionar o Driver OPCUA no Factory IO


Conforme imagem a seguir, é necessário realizar os seguintes passos:

1. Selecionar o driver OPCUA;
2. Adicionar o endpoint `opc.tcp://localhost:4840/freeopcua/server/`;
3. Filtrar o nome das variáveis que iniciam com OPC;

![Driver Factory IO](docs/assets/driver.png)
2. Ajuste o cenário no Factory I/O para consumir o endpoint `opc.tcp://127.0.0.1:4840/freeopcua/server/`.

### 2.2. Conectar Sensores e Atuadores

O próximo passo é realizar a conexão de sensores e atuadores. Para facilitar a identificação dos componentes, tanto no server python quanto no Factory IO os componentes possuem o mesmo nome.

Após a conexão de todos os componentes, o resultado deve ser algo semelhante a seguinte imagem:

![Server Factory IO](docs/assets/server.png)

Após a realização dessas etapas o sistema está pronto para ser iniciado.

# Sobre o Server OPCUA

## 🧠 Componentes principais
- **Servidor OPC (`src/server.py`)**  
  - Usa `asyncua` para criar o endpoint, registra o namespace `http://factoryio.local/opcua/` e expõe as variáveis descritas em `FactorySchema`.  
  - Função utilitária `handler_move_axis` coordena movimentos das peças nos eixos X/Z, aguardando os sensores “moving” antes de prosseguir.

- **Schema (`src/schema/factory.py`)**  
  - Todas as variáveis OPC estão em um único lugar, cada uma como tupla `(browse_name, valor_inicial)`.  
  - Facilita manutenção e evita “string literals” espalhados nas máquinas de estados.

- **Máquinas de estados (`src/application/*`)**  
  - *FeedMachineManager*: controla a esteira de entrada, sensores e acionamento da máquina principal; possui timeouts configuráveis para `feeding` e `processing`.

  - *InspectionManager*: liga/desliga a esteira de inspeção, avalia sensores de cor e aciona o seletor pneumático para separar tampas azuis e verdes.  
  - *Blue/GreenCartManager*: cada um gerencia clamps, eixos e atuadores de pega/solta para abastecer os carrinhos específicos.
  - Cada manager roda com `asyncio.create_task` e seu próprio `scan_time`, permitindo ciclos independentes.

## ⚙️ Máquinas de Estados

> Diagramas sobre as máquinas de estados podem ser encontrados em `/docs/diagrams`.

## 🏗️ Arquitetura

Em geral o projeto possui a seguinte estrutura:

![System](docs/diagrams/architecture.png)

## 📖 Referências

- [Factory IO - Driver OPCUA](https://docs.factoryio.com/manual/drivers/opc/)
- [Factory IO - Download Software](https://factoryio.com/)
- [FreeOPCUA - Python Asyncua (GitHub)](https://github.com/FreeOpcUa/opcua-asyncio)
- [UaExpert (Cliente OPC UA para testes)](https://www.unified-automation.com/products/development-tools/uaexpert.html) 


 