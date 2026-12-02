from datetime import datetime

import pandas as pd

from schemas import CleaningSummary, FeatureConstraints


def _duplicate_key(value: object) -> object:
    """Make nested JSON values hashable for exact-row comparisons."""
    if isinstance(value, dict):
        return frozenset((key, _duplicate_key(item)) for key, item in value.items())
    if isinstance(value, list):
        return tuple(_duplicate_key(item) for item in value)
    return value


def _clean_value(value: object, rule: FeatureConstraints, dates: bool) -> object:
    """Trim text, normalize known labels, and format recognized dates."""
    if not isinstance(value, str):
        return value
    value = value.strip()
    if not value:
        return pd.NA
    matches = {label for label in (rule.allowed_values or [])
               if isinstance(label, str) and label.casefold() == value.casefold()}
    if len(matches) == 1:
        value = next(iter(matches))
    if dates:
        for fmt in rule.date_formats:
            try:
                return datetime.strptime(value, fmt).strftime(rule.date_formats[0])
            except ValueError:
                continue
    return value


def clean(
    data: pd.DataFrame, constraints: dict[str, FeatureConstraints | dict],
    *, drop_duplicates: bool = True,
) -> tuple[pd.DataFrame, CleaningSummary]:
    """Normalize and fill configured columns, then remove exact duplicate rows."""
    cleaned = data.copy(deep=True)
    summary = CleaningSummary()
    for column, config in constraints.items():
        rule = FeatureConstraints(**config) if isinstance(config, dict) else config
        dates = (rule.date_min is not None or rule.date_max is not None
                 or (isinstance(config, dict) and "date_formats" in config)
                 or rule.date_formats != ["%Y-%m-%d"])
        original = data[column]
        values = original.map(lambda value: _clean_value(value, rule, dates))
        if rule.fill_value is not None:
            missing = values.isna()
            count = int(missing.sum())
            if count:
                # Object dtype allows explicit defaults even for all-null columns.
                values = values.astype(object)
                values.loc[missing] = _clean_value(rule.fill_value, rule, dates)
                summary.filled_cells[column] = count
        unchanged = original.eq(values).fillna(False) | (original.isna() & values.isna())
        count = int((~unchanged).sum())
        if count:
            cleaned[column] = values
            summary.changed_cells[column] = count
    if drop_duplicates:
        duplicates = cleaned.map(_duplicate_key).duplicated(keep="first")
        summary.duplicates_removed = int(duplicates.sum())
        cleaned = cleaned.loc[~duplicates].copy()
    return cleaned, summary
