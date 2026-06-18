from __future__ import annotations

from pathlib import Path
import sys
import os

import pandas as pd
import numpy as np
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.db.conection import connect, get_cursor

SENSOR_COLUMNS = [
    "data_hora",
    "temperatura",
    "umidade",
    "ph_solo",
    "botao_n",
    "botao_p",
    "botao_k",
    "rele_bomba",
]

NUMERIC_COLUMNS = [
    "temperatura",
    "umidade",
    "ph_solo",
    "botao_n",
    "botao_p",
    "botao_k",
    "rele_bomba",
]

# Centralização das colunas que o modelo realmente usará como entrada
FEATURE_COLS = [
    "temperatura",
    "ph_solo",
    "botao_n",
    "botao_p",
    "botao_k",
    "rele_bomba",
    "hora_sin",
    "hora_cos",
    "dia_semana_sin",
    "dia_semana_cos",
    "temp_lag_1",
    "ph_lag_1",
]


SQL_SENSORES = """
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
    ORDER BY data_hora ASC
"""


def _db_credentials() -> tuple[str, str, str]:
    load_dotenv()
    user_name = os.getenv("USER_NAME") or "default_user"
    password = os.getenv("PASSWORD") or "default_password"
    dsn = os.getenv("DSN") or "default_dsn"
    return user_name, password, dsn


def load_from_oracle() -> pd.DataFrame:
    user_name, password, dsn = _db_credentials()
    connection = connect(user_name, password, dsn)

    if connection is None:
        raise RuntimeError(
            "Falha ao conectar ao banco. Verifique .env, Oracle ativo e DSN correto."
        )

    cursor = get_cursor(connection)
    try:
        cursor.execute(SQL_SENSORES)
        rows = cursor.fetchall()
    finally:
        cursor.close()
        connection.close()

    df = pd.DataFrame(rows, columns=SENSOR_COLUMNS)
    return df


def load_from_csv(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    return df


def clean_sensor_data(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()

    data = df.copy()
    data["data_hora"] = pd.to_datetime(data["data_hora"], errors="coerce")

    for col in NUMERIC_COLUMNS:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    data = data.dropna(subset=["data_hora"] + NUMERIC_COLUMNS)
    data = data.drop_duplicates(subset=["data_hora"])

    # Filtro de sanidade para manter dados plausiveis dos sensores.
    data = data[data["umidade"].between(0, 100)]
    data = data[data["temperatura"].between(-20, 80)]
    data = data[data["ph_solo"].between(0, 14)]

    data = data.sort_values("data_hora").reset_index(drop=True)
    return data


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica codificação cíclica para horas e dias da semana."""
    data = df.copy()
    if "data_hora" not in data.columns:
        return data

    dt = pd.to_datetime(data["data_hora"])
    hour = dt.dt.hour
    day = dt.dt.dayofweek

    # Codificação Seno/Cosseno (Preserva a continuidade temporal)
    data["hora_sin"] = np.sin(2 * np.pi * hour / 24)
    data["hora_cos"] = np.cos(2 * np.pi * hour / 24)
    data["dia_semana_sin"] = np.sin(2 * np.pi * day / 7)
    data["dia_semana_cos"] = np.cos(2 * np.pi * day / 7)
    
    return data


def add_lags(df: pd.DataFrame) -> pd.DataFrame:
    """Adiciona atrasos temporais (lags) para capturar tendências."""
    data = df.copy()
    # Temperatura e pH de t-1 ajudam a prever a umidade em t
    data["temp_lag_1"] = data["temperatura"].shift(1)
    data["ph_lag_1"] = data["ph_solo"].shift(1)
    
    # Preenche o primeiro NaN do shift com o valor atual para não perder a linha
    # ou podemos dropar se tivermos dados suficientes.
    return data.dropna().reset_index(drop=True)


def prepare_pipeline_data(df: pd.DataFrame) -> pd.DataFrame:
    """Função centralizada de pré-processamento."""
    df = clean_sensor_data(df)
    df = add_time_features(df)
    df = add_lags(df)
    return df
