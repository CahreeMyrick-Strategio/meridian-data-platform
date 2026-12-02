from __future__ import annotations

import math
import re
from datetime import date, datetime
from numbers import Real
import pandas as pd
from schemas import CheckResult, FeatureConstraints, ProfileResult, QualityScore


def _check_nullability(values: pd.Series) -> pd.Series:
    # Empty and whitespace-only strings count as missing, like None/NaN.
    return values.isna() | values.map(lambda value: isinstance(value, str) and not value.strip())


def _is_number(value: object) -> bool:
    return isinstance(value, Real) and not isinstance(value, bool) and math.isfinite(value)


def _check_dtype(values: pd.Series, dtype: str) -> pd.Series:
    # Validate values without coercion; integral floats accommodate CSV null inference.
    predicates = {
        "string": lambda value: isinstance(value, str),
        "integer": lambda value: _is_number(value) and value % 1 == 0,
        "float": _is_number,
        "boolean": lambda value: isinstance(value, bool),
    }
    return ~values.map(predicates[dtype]).astype(bool)


def _check_range(values: pd.Series, minimum: Real | None, maximum: Real | None) -> pd.Series:
    # Bounds are inclusive; nonnumeric and nonfinite values fail numeric ranges.
    return ~values.map(lambda value: _is_number(value)
        and (minimum is None or value >= minimum)
        and (maximum is None or value <= maximum)
    ).astype(bool)


def _check_membership(values: pd.Series, allowed_values: list) -> pd.Series:
    return ~values.isin(allowed_values)


def _check_uniqueness(values: pd.Series) -> pd.Series:
    # Flag every occurrence of a repeated value, including the first.
    return values.duplicated(keep=False)


def _check_pattern(values: pd.Series, pattern: str) -> pd.Series:
    # Match the entire string; regex checks shape, not calendar validity.
    regex = re.compile(pattern)
    return ~values.map(lambda value: isinstance(value, str) and regex.fullmatch(value) is not None).astype(bool)


def _date_bound(value: str | date) -> date:
    if type(value) is date:
        return value
    if not isinstance(value, str):
        raise ValueError("Date bounds must be ISO dates (YYYY-MM-DD)")
    return date.fromisoformat(value)


def _check_date_range(values: pd.Series, minimum: str | date | None, maximum: str | date | None, formats: list[str]) -> pd.Series:
    """Check inclusive calendar-date bounds; invalid dates fail."""
    lower = _date_bound(minimum) if minimum is not None else None
    upper = _date_bound(maximum) if maximum is not None else None

    def passes(value: object) -> bool:
        parsed = None
        if isinstance(value, datetime):
            parsed = value.date()
        elif isinstance(value, date):
            parsed = value
        elif isinstance(value, str):
            for fmt in formats:
                try:
                    parsed = datetime.strptime(value, fmt).date()
                    break
                except ValueError:
                    continue
        return parsed is not None and (lower is None or parsed >= lower) and (upper is None or parsed <= upper)

    return ~values.map(passes).astype(bool)


def _check_reference(values: pd.Series, keys: pd.Series, reference: pd.DataFrame, reference_key: str, reference_column: str) -> pd.Series:
    """Compare exact values by key, retaining input row positions."""
    lookup = reference.set_index(reference_key)[reference_column]
    expected = keys.loc[values.index].map(lookup)
    return (_check_nullability(expected) | ~values.eq(expected).fillna(False)).astype(bool)


def profile(x: pd.DataFrame, constraints: dict[str, FeatureConstraints | dict], reference: pd.DataFrame | None = None) -> ProfileResult:
    """Run configured checks and collect failures; inputs must be valid."""
    result = ProfileResult(row_count=len(x))
    for column, config in constraints.items():
        rule = FeatureConstraints(**config) 
        values = x[column].reset_index(drop=True)
        missing = _check_nullability(values)
        present = values[~missing]

        def record(name: str, failures: pd.Series, dimension=None) -> None:
            result.checks.append(CheckResult(
                column=column, check=name, checked_count=len(failures),
                failed_rows=failures.index[failures].tolist(),
                dimension=dimension or rule.dimension,
            ))

        if not rule.nullable:
            record("nullable", missing)
        if rule.dtype is not None:
            record("dtype", _check_dtype(present, rule.dtype))
        if rule.min is not None or rule.max is not None:
            record("range", _check_range(present, rule.min, rule.max))
        if rule.allowed_values is not None:
            record("membership", _check_membership(present, rule.allowed_values))
        if rule.unique:
            record("unique", _check_uniqueness(present))
        if rule.pattern is not None:
            record("pattern", _check_pattern(present, rule.pattern))
        if rule.date_min is not None or rule.date_max is not None:
            record("date_range", _check_date_range(present, rule.date_min, rule.date_max, rule.date_formats), "timeliness")
        if rule.reference_column is not None:
            record("reference", _check_reference(
                present, x[rule.source_key].reset_index(drop=True), reference,
                rule.reference_key, rule.reference_column,), "accuracy")
    return result


def score(profile_result: ProfileResult) -> QualityScore:
    """Score evaluated row/check pairs equally, on a 0–1 scale.

    Expected counts include every row for each configured check. Nulls skipped
    by non-nullability checks reduce coverage, not the passing proportion.
    """
    evaluated = sum(check.checked_count for check in profile_result.checks)
    failed = sum(check.failed_count for check in profile_result.checks)
    return QualityScore(passed=evaluated - failed, evaluated=evaluated, expected=profile_result.row_count * len(profile_result.checks))
