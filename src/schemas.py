from dataclasses import dataclass, field
from datetime import date
from typing import Literal

QualityDimension = Literal["completeness", "consistency", "timeliness", "validity", "accuracy"]
QUALITY_DIMENSIONS = ("completeness", "consistency", "timeliness", "validity", "accuracy")


@dataclass
class FeatureConstraints:
    """Optional column checks; unspecified checks are not evaluated."""

    nullable: bool = True
    dtype: Literal["string", "integer", "float", "boolean"] | None = None
    unique: bool = False
    min: float | None = None
    max: float | None = None
    allowed_values: list[str | int | float] | None = None
    pattern: str | None = None
    dimension: QualityDimension = "validity"
    date_min: str | date | None = None
    date_max: str | date | None = None
    date_formats: list[str] = field(default_factory=lambda: ["%Y-%m-%d"])
    source_key: str | None = None
    reference_key: str | None = None
    reference_column: str | None = None
    fill_value: str | int | float | bool | None = None


@dataclass
class CheckResult:
    column: str
    check: str
    checked_count: int
    failed_rows: list[int] = field(default_factory=list)
    dimension: QualityDimension = "validity"

    @property
    def failed_count(self) -> int:
        return len(self.failed_rows)

    @property
    def passed(self) -> bool:
        return self.failed_count == 0


@dataclass
class JoinSummary:
    """Source-level IDs and counts, before any many-to-many expansion."""

    csv_without_json: list[object] = field(default_factory=list)
    json_without_csv: list[object] = field(default_factory=list)
    duplicate_csv_ids: dict[object, int] = field(default_factory=dict)
    duplicate_json_ids: dict[object, int] = field(default_factory=dict)


@dataclass
class CleaningSummary:
    """Cell changes before deduplication and the number of removed rows."""

    changed_cells: dict[str, int] = field(default_factory=dict)
    filled_cells: dict[str, int] = field(default_factory=dict)
    duplicates_removed: int = 0


@dataclass
class ProfileResult:
    row_count: int
    checks: list[CheckResult] = field(default_factory=list)
    join_summary: JoinSummary | None = None
    cleaning_summary: CleaningSummary | None = None
    original_score: "QualityScore | None" = None

    @property
    def passed(self) -> bool:
        return all(check.passed for check in self.checks)


@dataclass
class QualityScore:
    """Count-based score model preserved from the earlier profiling branch."""

    passed: int = 0
    evaluated: int = 0
    expected: int = 0

    @property
    def score(self) -> float | None:
        return self.passed / self.evaluated if self.evaluated else None

    @property
    def coverage(self) -> float | None:
        return self.evaluated / self.expected if self.expected else None
