from pathlib import Path

from profiler import score as calculate_score
from schemas import QUALITY_DIMENSIONS, ProfileResult, QualityScore


def generate_report(
    profile_result: ProfileResult,
    quality_score: QualityScore,
    output_path: str | Path,
) -> str:
    """Write a plain-text quality report and return its contents."""
    score = quality_score.score
    coverage = quality_score.coverage
    failed_checks = [check for check in profile_result.checks if not check.passed]
    lines = [
        "Meridian Data Quality Report",
        f"Rows: {profile_result.row_count:,}",
        f"Checks: {len(profile_result.checks)}",
        f"Failed checks: {len(failed_checks)}",
        f"Quality score: {f'{score:.2%}' if score is not None else 'N/A'}",
        f"Coverage: {f'{coverage:.2%}' if coverage is not None else 'N/A'}",
        f"Passed row/check pairs: {quality_score.passed:,} / {quality_score.evaluated:,} evaluated",
        f"Expected row/check pairs: {quality_score.expected:,}",
        "",
        "Quality by dimension:",
    ]
    for dimension in QUALITY_DIMENSIONS:
        checks = [check for check in profile_result.checks if check.dimension == dimension]
        if not checks:
            lines.append(f"- {dimension}: N/A (no configured checks)")
            continue
        summary = calculate_score(ProfileResult(row_count=profile_result.row_count, checks=checks))
        dimension_score = f"{summary.score:.2%}" if summary.score is not None else "N/A"
        dimension_coverage = f"{summary.coverage:.2%}" if summary.coverage is not None else "N/A"
        lines.append(
            f"- {dimension}: score {dimension_score}, coverage {dimension_coverage}; "
            f"{sum(not check.passed for check in checks)} / {len(checks)} failed checks; "
            f"{summary.passed:,} / {summary.evaluated:,} passed row/check pairs"
        )
    lines.extend(["", "Failed checks:"])
    for check in failed_checks:
        lines.append(
            f"- [{check.dimension}] {check.column} / {check.check}: "
            f"{check.failed_count:,} failed / {check.checked_count:,} evaluated rows"
        )
    if not failed_checks:
        lines.append("None.")
    if profile_result.join_summary is not None:
        summary = profile_result.join_summary
        lines.extend(["", "CSV/JSON trade reconciliation:"])
        for label, ids in (
            ("CSV trades with no JSON match", summary.csv_without_json),
            ("JSON trades with no CSV match", summary.json_without_csv),
        ):
            lines.append(f"{label}: {len(ids):,} source rows")
            lines.append(f"  Trade IDs (one per source row): {ids!r}")
        for label, duplicates in (
            ("CSV", summary.duplicate_csv_ids),
            ("JSON", summary.duplicate_json_ids),
        ):
            lines.append(f"Duplicate IDs in {label}: {len(duplicates):,} IDs, {sum(duplicates.values()):,} source rows")
            for trade_id, count in duplicates.items():
                lines.append(f"  {trade_id!r}: {count:,} occurrences")
    if profile_result.cleaning_summary is not None:
        cleaning = profile_result.cleaning_summary
        lines.extend(["", "Cleaning (after loading/joining):"])
        lines.append(f"Duplicate rows removed: {cleaning.duplicates_removed:,}")
        lines.append("Cell counts before duplicate removal:")
        for column, count in cleaning.changed_cells.items():
            lines.append(f"- {column}: {count:,} changed cells")
        for column, count in cleaning.filled_cells.items():
            lines.append(f"- {column}: {count:,} missing values filled")
        if not cleaning.changed_cells:
            lines.append("No cells changed.")
        for label, summary in (("Before", profile_result.original_score), ("After", quality_score)):
            if summary is not None:
                value = f"{summary.score:.2%}" if summary.score is not None else "N/A"
                coverage = f"{summary.coverage:.2%}" if summary.coverage is not None else "N/A"
                lines.append(f"{label} cleaning: score {value}, coverage {coverage}")
    report = "\n".join(lines) + "\n"
    Path(output_path).write_text(report, encoding="utf-8")
    return report
