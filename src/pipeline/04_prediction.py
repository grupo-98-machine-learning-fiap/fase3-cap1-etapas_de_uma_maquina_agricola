from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd

from ml_data_utils import load_from_csv, load_from_oracle, prepare_pipeline_data


PIPELINE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = PIPELINE_DIR / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "linear_regression_pipeline.joblib"
METRICS_PATH = ARTIFACTS_DIR / "metrics.json"
DATASET_PATH = PIPELINE_DIR / "dataset.csv"
PREDICTIONS_PATH = ARTIFACTS_DIR / "predictions.csv"


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Gera predicoes com modelo treinado")
	parser.add_argument("--source", choices=["oracle", "csv", "manual"], default="oracle")
	parser.add_argument("--csv-path", default=str(DATASET_PATH))
	parser.add_argument("--all", action="store_true", help="Prediz todas as linhas da fonte")

	# Entradas do modo manual.
	parser.add_argument("--data-hora", default=datetime.now().isoformat())
	parser.add_argument("--temperatura", type=float)
	parser.add_argument("--umidade", type=float, default=0.0)
	parser.add_argument("--ph-solo", type=float)
	parser.add_argument("--botao-n", type=int, default=0)
	parser.add_argument("--botao-p", type=int, default=0)
	parser.add_argument("--botao-k", type=int, default=0)
	parser.add_argument("--rele-bomba", type=int, default=0)

	return parser.parse_args()


def ensure_artifacts() -> tuple[object, dict]:
	if not MODEL_PATH.exists() or not METRICS_PATH.exists():
		raise FileNotFoundError(
			"Artefatos nao encontrados. Rode 02_treinar_modelo.py antes de predizer."
		)

	model = joblib.load(MODEL_PATH)
	with METRICS_PATH.open("r", encoding="utf-8") as fp:
		metrics = json.load(fp)
	return model, metrics


def _build_manual_df(args: argparse.Namespace) -> pd.DataFrame:
	if args.temperatura is None or args.ph_solo is None:
		raise ValueError("No modo manual, informe pelo menos --temperatura e --ph-solo.")

	row = {
		"data_hora": args.data_hora,
		"temperatura": args.temperatura,
		"umidade": args.umidade,
		"ph_solo": args.ph_solo,
		"botao_n": args.botao_n,
		"botao_p": args.botao_p,
		"botao_k": args.botao_k,
		"rele_bomba": args.rele_bomba,
	}
	# Para manual, como precisamos de lag, idealmente deveriamos carregar o ultimo ponto do CSV/Banco
	# como referencia. Por agora, vamos apenas simular ou avisar.
	return pd.DataFrame([row])


def load_prediction_input(args: argparse.Namespace) -> pd.DataFrame:
	if args.source == "oracle":
		df_raw = load_from_oracle()
	elif args.source == "csv":
		df_raw = load_from_csv(Path(args.csv_path))
	else:
		# No modo manual puro, o lag será nulo e a linha descartada pelo prepare_pipeline_data.
		# Vamos anexar o manual ao final do CSV para ter contexto de lag.
		df_manual = _build_manual_df(args)
		try:
			df_hist = load_from_csv(DATASET_PATH).tail(5)
			df_raw = pd.concat([df_hist, df_manual], ignore_index=True)
		except:
			df_raw = df_manual

	df = prepare_pipeline_data(df_raw)

	if df.empty:
		raise ValueError("Nenhum dado valido para predicao apos limpeza (verifique se ha historico para o LAG).")

	if args.all:
		return df

	return df.tail(1).copy()


def save_predictions(df_predictions: pd.DataFrame) -> None:
	ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
	if PREDICTIONS_PATH.exists():
		historical = pd.read_csv(PREDICTIONS_PATH)
		merged = pd.concat([historical, df_predictions], ignore_index=True)
	else:
		merged = df_predictions
	merged.to_csv(PREDICTIONS_PATH, index=False)


def main() -> None:
	args = parse_args()
	model, metrics = ensure_artifacts()
	target = metrics.get("target", "target")
	features = metrics.get("features", [])

	data = load_prediction_input(args)

	missing = [col for col in features if col not in data.columns]
	if missing:
		raise ValueError(f"Features ausentes para predicao: {missing}")

	X = data[features]
	y_pred = model.predict(X)

	result = data[["data_hora"]].copy()
	result[f"pred_{target}"] = y_pred
	result["source"] = args.source
	result["generated_at"] = datetime.now().isoformat()

	save_predictions(result)

	print("Predicao concluida.")
	print(result.to_string(index=False))
	print(f"Arquivo atualizado: {PREDICTIONS_PATH}")


if __name__ == "__main__":
	main()
