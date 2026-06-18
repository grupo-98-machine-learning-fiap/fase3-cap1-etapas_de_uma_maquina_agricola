from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from ml_data_utils import FEATURE_COLS, load_from_csv, load_from_oracle, prepare_pipeline_data


PIPELINE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = PIPELINE_DIR / "artifacts"
DATASET_PATH = PIPELINE_DIR / "dataset.csv"

DEFAULT_TARGET = "umidade"


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Treina baseline de regressao linear")
	parser.add_argument("--source", choices=["oracle", "csv"], default="oracle")
	parser.add_argument("--target", default=DEFAULT_TARGET)
	parser.add_argument("--test-size", type=float, default=0.2)
	parser.add_argument("--random-state", type=int, default=42)
	return parser.parse_args()


def load_data(source: str):
	if source == "oracle":
		df_raw = load_from_oracle()
	else:
		df_raw = load_from_csv(DATASET_PATH)

	df = prepare_pipeline_data(df_raw)

	if len(df) < 12:
		raise ValueError("Poucos dados para treino. Colete mais leituras (>= 12 linhas).")

	return df


def train_linear_regression(df, target: str, test_size: float, random_state: int):
	if target not in df.columns:
		raise ValueError(f"Coluna alvo '{target}' nao encontrada no dataset.")

	features = [col for col in FEATURE_COLS if col in df.columns]
	if not features:
		raise ValueError("Nenhuma feature disponivel para treino.")

	X = df[features]
	y = df[target]

	# Nota: Para dados temporais puristas, shuffle deveria ser False.
	# Mas como estamos usando lags, o shuffle=True ainda permite algum aprendizado local.
	X_train, X_test, y_train, y_test = train_test_split(
		X,
		y,
		test_size=test_size,
		random_state=random_state,
		shuffle=True,
	)

	numeric_transformer = Pipeline(
		steps=[
			("imputer", SimpleImputer(strategy="median")),
			("scaler", StandardScaler()),
		]
	)

	preprocessor = ColumnTransformer(
		transformers=[("num", numeric_transformer, features)],
		remainder="drop",
	)

	model = Pipeline(
		steps=[
			("preprocessor", preprocessor),
			("regressor", LinearRegression()),
		]
	)

	model.fit(X_train, y_train)
	y_pred = model.predict(X_test)

	metrics = {
		"target": target,
		"n_samples": int(len(df)),
		"n_train": int(len(X_train)),
		"n_test": int(len(X_test)),
		"mae": float(mean_absolute_error(y_test, y_pred)),
		"rmse": float(np.sqrt(mean_squared_error(y_test, y_pred))),
		"r2": float(r2_score(y_test, y_pred)),
		"features": features,
	}

	return model, metrics


def save_artifacts(model, metrics: dict) -> None:
	ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
	joblib.dump(model, ARTIFACTS_DIR / "linear_regression_pipeline.joblib")
	with (ARTIFACTS_DIR / "metrics.json").open("w", encoding="utf-8") as fp:
		json.dump(metrics, fp, indent=2)


def main() -> None:
	args = parse_args()
	df = load_data(args.source)
	model, metrics = train_linear_regression(
		df=df,
		target=args.target,
		test_size=args.test_size,
		random_state=args.random_state,
	)
	save_artifacts(model, metrics)

	print("Treino finalizado com sucesso.")
	print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
	main()
