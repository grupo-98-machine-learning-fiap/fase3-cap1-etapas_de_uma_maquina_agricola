from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import TimeSeriesSplit, cross_validate, train_test_split

from ml_data_utils import load_from_csv, load_from_oracle, prepare_pipeline_data


PIPELINE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = PIPELINE_DIR / "artifacts"
DATASET_PATH = PIPELINE_DIR / "dataset.csv"
MODEL_PATH = ARTIFACTS_DIR / "linear_regression_pipeline.joblib"
METRICS_PATH = ARTIFACTS_DIR / "metrics.json"


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Valida baseline de regressao linear")
	parser.add_argument("--source", choices=["oracle", "csv"], default="oracle")
	parser.add_argument("--target", default="umidade")
	parser.add_argument("--folds", type=int, default=5)
	parser.add_argument("--random-state", type=int, default=42)
	return parser.parse_args()


def load_data(source: str):
	if source == "oracle":
		df_raw = load_from_oracle()
	else:
		df_raw = load_from_csv(DATASET_PATH)

	return prepare_pipeline_data(df_raw)


def main() -> None:
	args = parse_args()

	if not MODEL_PATH.exists():
		raise FileNotFoundError("Modelo nao encontrado. Rode 02_treinar_modelo.py primeiro.")

	model = joblib.load(MODEL_PATH)
	with METRICS_PATH.open("r", encoding="utf-8") as fp:
		training_metrics = json.load(fp)

	features = training_metrics["features"]
	df = load_data(args.source)

	if args.target not in df.columns:
		raise ValueError(f"Coluna alvo '{args.target}' nao encontrada.")

	X = df[features]
	y = df[args.target]

	# Holdout simples (Preservando ordem temporal)
	test_size = 0.2
	split_idx = int(len(df) * (1 - test_size))
	X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
	y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]

	y_pred = model.predict(X_test)
	residuals = y_test - y_pred

	holdout = {
		"mae": float(mean_absolute_error(y_test, y_pred)),
		"rmse": float(np.sqrt(mean_squared_error(y_test, y_pred))),
		"r2": float(r2_score(y_test, y_pred)),
		"residual_mean": float(np.mean(residuals)),
		"residual_std": float(np.std(residuals)),
	}

	# Validação Cruzada Temporal (Evita data leakage)
	tscv = TimeSeriesSplit(n_splits=args.folds)
	cv_result = cross_validate(
		model,
		X,
		y,
		cv=tscv,
		scoring={
			"mae": "neg_mean_absolute_error",
			"rmse": "neg_root_mean_squared_error",
			"r2": "r2",
		},
	)

	cv_summary = {
		"mae_mean": float(-np.mean(cv_result["test_mae"])),
		"mae_std": float(np.std(-cv_result["test_mae"])),
		"rmse_mean": float(-np.mean(cv_result["test_rmse"])),
		"rmse_std": float(np.std(-cv_result["test_rmse"])),
		"r2_mean": float(np.mean(cv_result["test_r2"])),
		"r2_std": float(np.std(cv_result["test_r2"])),
	}

	report = {
		"target": args.target,
		"features": features,
		"holdout_temporal": holdout,
		"cross_validation_temporal": cv_summary,
	}

	print("Validacao finalizada.")
	print(json.dumps(report, indent=2))


if __name__ == "__main__":
	main()
