from pathlib import Path

from ml_data_utils import clean_sensor_data, load_from_oracle


OUTPUT_PATH = Path(__file__).resolve().parent / "dataset.csv"


def init() -> None:
    df_raw = load_from_oracle()
    df = clean_sensor_data(df_raw)

    if df.empty:
        print("Nenhum dado valido encontrado para gerar dataset.")
        return

    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Dataset gerado com {len(df)} linhas em: {OUTPUT_PATH}")
    print(df.head(10))


if __name__ == "__main__":
    init()