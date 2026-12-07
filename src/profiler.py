import math
import re
from datetime import date, datetime
import pandas as pd
from .schemas import CheckResult, FeatureConstraints, ProfileResult, QualityScore



def _check_nullability(values: pd.Series) -> pd.Series:
    return values.isna() | values.map(lambda value: isinstance(value, str) and not value.strip())


def _is_number(value: object) -> bool:
    return (isinstance(value, int) or isinstance(value, float)) and not isinstance(value, bool) and math.isfinite(value)


def _check_dtype(values: pd.Series, dtype: str) -> pd.Series:
    predicates = {
        "string": lambda value: isinstance(value, str),
        "integer": lambda value: isinstance(value, int) and not isinstance(value, bool),
        "float": lambda value: isinstance(value, float),
        "boolean": lambda value: isinstance(value, bool)
    }
    return ~values.map(predicates[dtype])


def _check_range(values: pd.Series, minimum: float | int | None, maximum: float | int | None) -> pd.Series:
    return ~values.map(lambda value: _is_number(value)
        and (minimum is None or value >= minimum)
        and (maximum is None or value <= maximum)
    ).astype(bool)


def _check_membership(values: pd.Series, allowed_values: list) -> pd.Series:
    return ~values.isin(allowed_values)


def _check_uniqueness(values: pd.Series) -> pd.Series:
    return values.duplicated(keep=False)


def _check_pattern(values: pd.Series, pattern: str) -> pd.Series:
    regex = re.compile(pattern)
    return ~values.map(lambda value: isinstance(value, str) and regex.fullmatch(value) is not None).astype(bool)


def _date_bound(value: str | date) -> date:
    if type(value) is date:
        return value
    if not isinstance(value, str):
        raise ValueError("Date bounds must be ISO dates (YYYY-MM-DD)")
    return date.fromisoformat(value)


def _check_date_range(values: pd.Series, minimum: str | date | None, maximum: str | date | None, date_format: str) -> pd.Series:
    """Check inclusive calendar-date bounds; invalid dates fail."""
    lower = _date_bound(minimum) if minimum is not None else None
    upper = _date_bound(maximum) if maximum is not None else None

    def passes(value) -> bool:
        parsed = None
        if isinstance(value, datetime):
            parsed = value.date()
        elif isinstance(value, date):
            parsed = value
        elif isinstance(value, str):
            try:
                parsed = datetime.strptime(value, date_format).date()
            except ValueError:
                return False
        return parsed is not None and (lower is None or parsed >= lower) and (upper is None or parsed <= upper)

    return ~values.map(passes)


def _check_reference(values: pd.Series, keys: pd.Series, reference: pd.DataFrame, reference_key: str, reference_column: str) -> pd.Series:
    """Compare exact values by key, retaining input row positions."""
    lookup = reference.set_index(reference_key)[reference_column]
    expected = keys.loc[values.index].map(lookup)
    return (_check_nullability(expected) | ~values.eq(expected).fillna(False))


def profile(x: pd.DataFrame, constraints: dict[str, FeatureConstraints], reference: pd.DataFrame | None = None) -> ProfileResult:
    """Run configured checks and collect failures"""
    result = ProfileResult(row_count=len(x))
    for column, config in constraints.items(): 
        values = x[column]
        missing = _check_nullability(values)
        present = values[~missing]

        def record(name: str, failures: pd.Series, dimension=None) -> None:
            result.checks.append(CheckResult(
                column=column, check=name, checked_count=len(failures),
                failed_rows=failures.index[failures].tolist(),
                dimension=dimension or config.dimension)
            )

        if not config.nullable:
            record("nullable", missing)
        if config.dtype is not None:
            record("dtype", _check_dtype(present, config.dtype))
        if config.min is not None or config.max is not None:
            record("range", _check_range(present, config.min, config.max))
        if config.allowed_values is not None:
            record("membership", _check_membership(present, config.allowed_values))
        if config.unique:
            record("unique", _check_uniqueness(present))
        if config.pattern is not None:
            record("pattern", _check_pattern(present, config.pattern))
        if config.date_min is not None or config.date_max is not None:
            record("date_range", _check_date_range(present, config.date_min, config.date_max, config.date_format), "timeliness")
        if config.reference_column is not None:
            record("reference", _check_reference(
                present, x[config.source_key].reset_index(drop=True), reference,
                config.reference_key, config.reference_column,), "accuracy")
    return result


def score(profile_result: ProfileResult) -> QualityScore:
    """Score evaluated row/check pairs on a 0–1 scale."""
    evaluated = sum(check.checked_count for check in profile_result.checks)
    failed = sum(check.failed_count for check in profile_result.checks)
    return QualityScore(passed=evaluated - failed, evaluated=evaluated, expected=profile_result.row_count * len(profile_result.checks))
