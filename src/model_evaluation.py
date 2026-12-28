import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RESULTS_PATH = os.path.join(
    BASE_DIR,
    "results",
    "model_comparison.csv"
)


def get_model_performance():

    if not os.path.exists(RESULTS_PATH):
        return []

    df = pd.read_csv(RESULTS_PATH)

    return df.to_dict(orient="records")