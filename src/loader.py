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
    """Pair the Meridian CSV and JSON exports, retaining both source schemas.

    These exports preserve trade order. Pair repeated IDs by occurrence so
    colliding IDs do not multiply rows. Keep unmatched trades from either file.
    JSON fields use dotted paths, such as security.securityCode.
    """
    csv_data = csv_data.copy()
    json_data = pd.json_normalize(json_data.to_dict(orient="records"))
    csv_data["_occurrence"] = csv_data.groupby("trade_id", dropna=False).cumcount()
    json_data["_occurrence"] = json_data.groupby("tradeReference", dropna=False).cumcount()
    return csv_data.merge(
        json_data,
        left_on=["trade_id", "_occurrence"],
        right_on=["tradeReference", "_occurrence"],
        how="outer",
        validate="one_to_one",
    ).drop(columns="_occurrence")
