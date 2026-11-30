import pandas as pd
from pathlib import Path
from schemas import JoinSpec

def load(path: str | Path) -> pd.DataFrame:
    extension = Path(path).suffix

    match extension:
        case ".csv":
            return pd.read_csv(path)
        case ".json":
            return pd.read_json(path) 
    return ValueError(f"Unsupported extension: {extension}")

def join(datasets: list[pd.DataFrame], spec: JoinSpec) -> pd.DataFrame:
    pass


