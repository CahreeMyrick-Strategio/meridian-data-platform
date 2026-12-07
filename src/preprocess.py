import pandas as pd
import re
from datetime import datetime



def _normalize_date(value: str) -> str:
        
    formats = [
        "%Y-%m-%d",
        "%Y.%m.%d",
        "%d/%m/%Y",
        "%m-%d-%Y"
    ]
    
    for fmt in formats:
        try:
            parsed = datetime.strptime(value, fmt)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue

    raise ValueError(f"Unsupported or invalid date: {value}")
    
def clean(x: pd.DataFrame) -> pd.DataFrame:
    """This method is designed to handle the specific problems found in the given dataset
    and is not a comprehensive cleaner for all possible constraint violations"""

    # fill unknown instrument ids with 'UNKN'
    df["instrument_id"] = df["instrument_id"].fillna("UNKN")

    # fix date formats
    df["trade_date"] = df["trade_date"].map(
        lambda value: _normalize_date(value, expected_formats),
        na_action="ignore"
    )

    # fill null values for buyer and seller
    df["buyer"] = df["buyer"].fillna("UNKN")
    df["seller"] = df["seller"].fillna("UNKN")

    # replace negative prices with pd.NA
    mask = df["price"] < 0
    df.loc[mask, "price"] = pd.NA

    return df
    
        