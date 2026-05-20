from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from src.db.conection import connect, execute_query, print_results, get_cursor
from dotenv import load_dotenv
import os

app = FastAPI()

load_dotenv()

class TelemetryRegister(BaseModel):
    data_hora: Optional[datetime] = None
    temperatura: float
    umidade: float
    ph_solo: float
    botao_n: int
    botao_p: int
    botao_k: int
    rele_bomba: int

user_name = os.getenv("USER_NAME") or "default_user"
password = os.getenv("PASSWORD") or "default_password"
dsn = os.getenv("DSN") or "default_dsn"

@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}

@app.get("/dashboard", response_class=HTMLResponse)
async def get_dashboard():
    html_content = """
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dashboard Agrícola IoT</title>
        <style>
            :root {
                --primary: #2e7d32;
                --secondary: #388e3c;
                --bg: #f4f7f6;
                --card-bg: #ffffff;
                --text: #333;
                --danger: #d32f2f;
            }
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                background-color: var(--bg); 
                color: var(--text); 
                margin: 0; 
                padding: 20px; 
            }
            .container { max-width: 1200px; margin: 0 auto; }
            header { 
                display: flex; 
                justify-content: space-between; 
                align-items: center; 
                margin-bottom: 30px; 
                border-bottom: 3px solid var(--primary);
                padding-bottom: 10px;
            }
            .grid { 
                display: grid; 
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); 
                gap: 20px; 
                margin-bottom: 30px; 
            }
            .card { 
                background: var(--card-bg); 
                padding: 20px; 
                border-radius: 12px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); 
                text-align: center;
                transition: transform 0.2s;
            }
            .card:hover { transform: translateY(-5px); }
            .card h3 { margin: 0 0 10px 0; color: #666; font-size: 0.9rem; text-transform: uppercase; }
            .card .value { font-size: 2rem; font-weight: bold; color: var(--primary); }
            .card .unit { font-size: 1rem; color: #999; }
            
            .npk-container { display: flex; justify-content: space-around; margin-top: 10px; }
            .badge { 
                padding: 5px 15px; 
                border-radius: 20px; 
                font-weight: bold; 
                background: #eee; 
                color: #999; 
            }
            .badge.active { background: var(--primary); color: white; }
            
            .table-container { 
                background: var(--card-bg); 
                padding: 20px; 
                border-radius: 12px; 
                box-shadow: 0 4px 6px rgba(0,0,0,0.1); 
                overflow-x: auto;
            }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #eee; }
            th { background-color: #f9f9f9; color: var(--primary); }
            
            .status-on { color: var(--primary); font-weight: bold; }
            .status-off { color: var(--danger); font-weight: bold; }
            
            .refresh-timer { font-size: 0.8rem; color: #888; }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>Dashboard Máquina Agrícola</h1>
                <div class="refresh-timer">Atualiza em: <span id="timer">15</span>s</div>
            </header>

            <div class="grid">
                <div class="card">
                    <h3>Temperatura</h3>
                    <div class="value" id="curr-temp">--</div>
                    <div class="unit">°C</div>
                </div>
                <div class="card">
                    <h3>Umidade do Solo</h3>
                    <div class="value" id="curr-umid">--</div>
                    <div class="unit">%</div>
                </div>
                <div class="card">
                    <h3>pH do Solo</h3>
                    <div class="value" id="curr-ph">--</div>
                    <div class="unit">pH</div>
                </div>
                <div class="card">
                    <h3>Status Bomba</h3>
                    <div class="value" id="curr-bomba">--</div>
                    <div class="unit" id="bomba-text">Desligada</div>
                </div>
                <div class="card" style="grid-column: span 1;">
                    <h3>Nutrientes Ativos (NPK)</h3>
                    <div class="npk-container">
                        <span id="badge-n" class="badge">N</span>
                        <span id="badge-p" class="badge">P</span>
                        <span id="badge-k" class="badge">K</span>
                    </div>
                </div>
            </div>

            <div class="table-container">
                <h2>Histórico de Leituras</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Data/Hora</th>
                            <th>Temp (°C)</th>
                            <th>Umid (%)</th>
                            <th>pH</th>
                            <th>N</th>
                            <th>P</th>
                            <th>K</th>
                            <th>Bomba</th>
                        </tr>
                    </thead>
                    <tbody id="history-table">
                        <!-- Dados inseridos via JS -->
                    </tbody>
                </table>
            </div>
        </div>

        <script>
            let countdown = 15;
            const timerEl = document.getElementById('timer');

            async function fetchData() {
                try {
                    const response = await fetch('/api/sensores/telemetria');
                    const data = await response.json();
                    
                    if (data && data.length > 0) {
                        const latest = data[0];
                        
                        // Atualiza Cards
                        document.getElementById('curr-temp').innerText = latest.temperatura.toFixed(1);
                        document.getElementById('curr-umid').innerText = latest.umidade.toFixed(1);
                        document.getElementById('curr-ph').innerText = latest.ph_solo.toFixed(2);
                        
                        const bombaVal = latest.rele_bomba === 1;
                        document.getElementById('curr-bomba').innerText = bombaVal ? "ON" : "OFF";
                        document.getElementById('curr-bomba').className = "value " + (bombaVal ? "status-on" : "status-off");
                        document.getElementById('bomba-text').innerText = bombaVal ? "Irrigando..." : "Aguardando";

                        // NPK Badges
                        document.getElementById('badge-n').className = "badge " + (latest.botao_n ? "active" : "");
                        document.getElementById('badge-p').className = "badge " + (latest.botao_p ? "active" : "");
                        document.getElementById('badge-k').className = "badge " + (latest.botao_k ? "active" : "");

                        // Atualiza Tabela
                        const tableBody = document.getElementById('history-table');
                        tableBody.innerHTML = '';
                        data.slice(0, 15).forEach(row => {
                            const date = new Date(row.data_hora).toLocaleString('pt-BR');
                            const tr = document.createElement('tr');
                            tr.innerHTML = `
                                <td>${date}</td>
                                <td>${row.temperatura}°C</td>
                                <td>${row.umidade}%</td>
                                <td>${row.ph_solo}</td>
                                <td>${row.botao_n ? '✅' : '❌'}</td>
                                <td>${row.botao_p ? '✅' : '❌'}</td>
                                <td>${row.botao_k ? '✅' : '❌'}</td>
                                <td class="${row.rele_bomba ? 'status-on' : 'status-off'}">${row.rele_bomba ? 'LIGADO' : 'DESLIGADO'}</td>
                            `;
                            tableBody.appendChild(tr);
                        });
                    }
                } catch (error) {
                    console.error('Erro ao buscar dados:', error);
                }
            }

            // Timer de atualização
            setInterval(() => {
                countdown--;
                if (countdown <= 0) {
                    countdown = 15;
                    fetchData();
                }
                timerEl.innerText = countdown;
            }, 1000);

            // Carga inicial
            fetchData();
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/api/sensores/telemetria")
async def get_telemetry_history():
    connection = connect(user_name, password, dsn)
    if not connection:
        raise HTTPException(status_code=500, detail="Error connecting to database")

    sql = """
        SELECT 
            data_hora, 
            temperatura, 
            umidade, 
            ph_solo, 
            botao_n, 
            botao_p, 
            botao_k, 
            rele_bomba 
        FROM SENSORES 
        ORDER BY data_hora DESC
    """
    
    cursor = get_cursor(connection)
    try:
        cursor.execute(sql)
        # Transforma os resultados em uma lista de dicionários
        columns = [col[0].lower() for col in cursor.description]
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            results.append(dict(zip(columns, row)))
            
        return results
    except Exception as e:
        print(f"Error fetching data: {e}")
        raise HTTPException(status_code=500, detail="Error fetching telemetry data")
    finally:
        cursor.close()
        connection.close()

@app.post("/api/sensores/telemetria")
async def create_telemetry_register(telemetry_register: TelemetryRegister):
    print(f"Received telemetry register: {telemetry_register}")
    
    # salvar no banco de dados
    connection = connect(user_name, password, dsn)
    if not connection:
        raise HTTPException(status_code=500, detail="Error connecting to database")

    print(f"Database connection established")

    sql = """
        INSERT INTO SENSORES (
            data_hora,
            temperatura,
            umidade,
            ph_solo,
            botao_n,
            botao_p,
            botao_k,
            rele_bomba
        ) VALUES (
            CURRENT_TIMESTAMP,
            :temperatura,
            :umidade,
            :ph_solo,
            :botao_n,
            :botao_p,
            :botao_k,
            :rele_bomba
        )
    """
    params = {
        "temperatura": telemetry_register.temperatura,
        "umidade": telemetry_register.umidade,
        "ph_solo": telemetry_register.ph_solo,
        "botao_n": telemetry_register.botao_n,
        "botao_p": telemetry_register.botao_p,
        "botao_k": telemetry_register.botao_k,
        "rele_bomba": telemetry_register.rele_bomba
    }
    
    cursor = get_cursor(connection)
    result_cursor = execute_query(connection, cursor, sql, params)

    if result_cursor is None:
        connection.close()
        raise HTTPException(status_code=500, detail="Error executing query")

    print(f"Query executed successfully")
    # print_results(result_cursor) # Optional, usually for SELECT
    
    cursor.close()
    connection.close()

    return {"status": 200, "message": "Registro de telemetria criado com sucesso!"}