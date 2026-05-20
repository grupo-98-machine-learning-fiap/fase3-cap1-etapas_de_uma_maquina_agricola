from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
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