# Sistema de Monitoramento Agrícola IoT

Este projeto consiste em um sistema completo de telemetria para máquinas agrícolas, integrando sensores físicos (ESP32), banco de dados relacional (Oracle) e uma interface de visualização (Dashboard Web).

## 🚀 Estrutura do Projeto

*   `/src/api`: API em FastAPI que recebe os dados do ESP32 e gerencia a conexão com o Oracle.
*   `/src/db`: Scripts de conexão e persistência de dados.
*   `/src/esp32-http-server.ino`: Código C++ (Arduino/PlatformIO) para o ESP32.
*   `/document`: Documentação complementar do projeto.

---

## 🛠️ Configuração e Execução

### 1. Requisitos Próvios
*   Python 3.10+
*   VS Code com extensões **PlatformIO** e **Python**
*   Banco de Dados Oracle (Local ou Cloud)
*   ESP32 (ou simulador Wokwi)

### 2. Configuração do Banco de Dados
Crie a tabela necessária no seu banco Oracle:
```sql
CREATE TABLE SENSORES (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    temperatura NUMBER(5,2),
    umidade NUMBER(5,2),
    ph_solo NUMBER(5,2),
    botao_n NUMBER(1),
    botao_p NUMBER(1),
    botao_k NUMBER(1),
    rele_bomba NUMBER(1)
);
```

### 3. Configuração do Backend (API)
1.  Crie um arquivo `.env` na raiz do projeto com suas credenciais:
    ```env
    USER_NAME=seu_usuario
    PASSWORD=sua_senha
    DSN=localhost:1521/xe
    ```
2.  Instale as dependências:
    ```bash
    pip install fastapi uvicorn oracledb python-dotenv
    ```
3.  Execute o servidor a partir da raiz do projeto:
    ```bash
    uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
    ```
    *A API estará acessível em: `http://localhost:8000`*

### 4. Configuração do Firmware (ESP32)
1.  Abra o projeto no **PlatformIO**.
2.  No arquivo `src/esp32-http-server.ino`, verifique as configurações de rede:
    ```cpp
    #define WIFI_SSID "Wokwi-GUEST" // Ou seu SSID
    #define WIFI_PASSWORD ""        // Ou sua senha
    String serverName = "http://localhost:8000"; // IP do seu computador (ou localhost se usar simulador no mesmo PC)
    ```
3.  Compile e faça o upload:
    *   Botão **Build** (✔) no PlatformIO.
    *   Botão **Upload** (➡) no PlatformIO.

---

## 📊 Visualização dos Dados

O projeto inclui uma dashboard integrada. Com a API rodando, acesse no seu navegador:

🔗 **[http://localhost:8000/dashboard](http://localhost:8000/dashboard)**

### Funcionalidades da Dashboard:
*   **Cards em Tempo Real:** Visualização imediata de Temp, Umidade e pH.
*   **Status NPK:** Indicadores visuais dos botões de nutrientes.
*   **Histórico:** Tabela com as últimas 15 leituras recuperadas do banco Oracle.
*   **Auto-Refresh:** Atualização automática a cada 15 segundos.

---

## 📝 Endpoints da API

*   `GET /dashboard`: Interface web de visualização.
*   `GET /api/sensores/telemetria`: Retorna o histórico de dados em JSON.
*   `POST /api/sensores/telemetria`: Recebe novos dados do ESP32.
