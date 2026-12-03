import pandas as pd
from pathlib import Path

def load(path: str | Path) -> pd.DataFrame:
    extension = Path(path).suffix

    match extension:
        case ".csv":
            return pd.read_csv(path)
        case ".json":
            return pd.read_json(path) 
    raise ValueError(f"Unsupported extension: {extension}")

def join(csv_data: pd.DataFrame, json_data: pd.DataFrame) -> pd.DataFrame:
    """Normalize JSON columns and outer-join on trade ID and date."""
    json_data = pd.json_normalize(json_data.to_dict(orient="records"))
    json_data = json_data.rename(
        columns={"tradeReference": "trade_id", "executionDate": "trade_date"}
    )
    return pd.merge(csv_data, json_data, how="outer", on=["trade_id", "trade_date"])
