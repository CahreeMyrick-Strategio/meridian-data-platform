from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import math
import re
import pandas as pd
import yaml
from .schemas import FeatureConstraints

DATE_FORMATS = ("%Y-%m-%d", "%Y.%m.%d", "%d/%m/%Y", "%m-%d-%Y")

DTYPES = {"string": "string", "integer": "Int64", "float": "Float64", "boolean": "boolean"}

AUDIT_COLUMNS = ["row_position", "row_index", "column", "original", "cleaned", "reason"]


def load_constraints(path) -> dict[str, FeatureConstraints]:
    with open(path) as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Expected a YAML mapping of column constraints")

    return {column: FeatureConstraints(**settings) for column, settings in config.items()}


def _is_missing(value) -> bool:
    return (isinstance(value, str) and not value.strip()) or pd.isna(value)


def _clean_date(value, output_format="%Y-%m-%d"):
    if isinstance(value, date):
        return value.strftime(output_format)

    if isinstance(value, str):
        for fmt in DATE_FORMATS:
            try:
                return datetime.strptime(value.strip(), fmt).strftime(output_format)
            except ValueError:
                continue

    return pd.NA

def _is_date(value) -> bool:
    return value in DATE_FORMATS

def _clean_value(value, config: FeatureConstraints):
    """Return the cleaned value and the reason for any failure."""
    if is_missing(value):
        return pd.NA, "missing"

    if _is_date(value):
        value = clean_date(value, config.date_format)
        if is_missing(value):
            return pd.NA, "invalid_date"

    if config.dtype == "string":
        if not isinstance(value, str):
            return pd.NA, "invalid_type"

        value = value.strip()

        if config.allowed_values:
            if value not in config.allowed_values:
                return pd.NA, "unknown_category"

        if config.pattern and not re.fullmatch(config.pattern, value):
            return pd.NA, "invalid_pattern"

    elif config.dtype in ("integer", "float"):
    try:
        number = float(value)
    except (ValueError, TypeError, OverflowError):
        return pd.NA, "invalid_number"

    if not math.isfinite(number):
        return pd.NA, "nonfinite_number"

    if config.min is not None and number < config.min:
        return pd.NA, "below_minimum"

    if config.max is not None and number > config.max:
        return pd.NA, "above_maximum"

    if config.dtype == "integer":
        if not number.is_integer():
            return pd.NA, "invalid_integer"

        value = int(number)
    else:
        value = number

    elif config.dtype == "boolean":
        if isinstance(value, str):
            value = {"true": True, "false": False}.get(value.strip().lower(), pd.NA)
        if not isinstance(value, bool):
            return pd.NA, "invalid_boolean"

    return value, None


def clean(df: pd.DataFrame, constraints: dict[str, FeatureConstraints], date_columns=["trade_date"]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return cleaned data and an audit report without deleting rows."""
    if not df.columns.is_unique:
        raise ValueError("Duplicate column names")

    missing = set(constraints) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    cleaned = df.copy()
    audit = []

    def record(column, position, original, value, reason):
        audit.append(dict(zip(AUDIT_COLUMNS, [position, df.index[position], column, original, value, reason])))

    for column, config in constraints.items():
        if config.dtype not in DTYPES:
            raise ValueError(f"Unsupported dtype for {column}: {config.dtype}")

        if config.pattern is not None:
            re.compile(config.pattern)

        output = []
        for position, original in enumerate(df[column]):
            value, reason = clean_value(original, config, is_date=column in date_columns)
            output.append(value)

            if reason is not None:
                if reason == "missing" and config.nullable:
                    continue
                record(column, position, original, value, reason)
            elif type(original) is not type(value) or original != value:
                record(column, position, original, value, "normalized")

        cleaned[column] = pd.array(output, dtype=DTYPES[config.dtype])

    return cleaned, pd.DataFrame(audit, columns=AUDIT_COLUMNS)
