import pandas as pd
from pathlib import Path
from schemas import JoinSummary

def load(path: str | Path) -> pd.DataFrame:
    extension = Path(path).suffix

    match extension:
        case ".csv":
            return pd.read_csv(path)
        case ".json":
            return pd.read_json(path) 
    raise ValueError(f"Unsupported extension: {extension}")

def join(csv_data: pd.DataFrame, json_data: pd.DataFrame) -> tuple[pd.DataFrame, JoinSummary]:
    """Outer-join trade exports and count duplicate IDs in each original source."""
    # Preserve the schema even when the JSON input has no records.
    if not json_data.empty:
        json_data = pd.json_normalize(json_data.to_dict(orient="records"))
    duplicates = []
    for name, data, key in (("CSV", csv_data, "trade_id"), ("JSON", json_data, "tradeReference")):
        if key not in data.columns:
            raise ValueError(f"Missing {key} column in {name} dataset")
        if "_merge" in data.columns:
            raise ValueError(f"Reserved _merge column in {name} dataset")
        counts = data[key].value_counts(dropna=False)
        duplicates.append(counts[counts > 1].to_dict())

    merged = csv_data.merge(
        json_data, left_on="trade_id", right_on="tradeReference",
        how="outer", indicator=True, suffixes=("_csv", "_json"),
    )
    summary = JoinSummary(
        csv_without_json=merged.loc[merged["_merge"] == "left_only", "trade_id"].tolist(),
        json_without_csv=merged.loc[merged["_merge"] == "right_only", "tradeReference"].tolist(),
        duplicate_csv_ids=duplicates[0],
        duplicate_json_ids=duplicates[1],
    )
    return merged, summary
