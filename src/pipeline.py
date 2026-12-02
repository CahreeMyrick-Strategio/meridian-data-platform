from loader import load, join
from pathlib import Path
from profiler import profile, score
from schemas import FeatureConstraints, ProfileResult, QualityScore
from cleaner import clean as clean_data

class DataQualityPipeline:
    """Load, optionally clean, and assess trade data."""

    def run(self, sources: str | Path | list[str | Path], constraints: dict[str, FeatureConstraints | dict], reference_path: str | Path | None = None, *, clean: bool = False) -> tuple[ProfileResult, QualityScore]:
        """Profile inputs, retaining the original score when cleaning is enabled."""
        if isinstance(sources, (str, Path)):
            sources = [sources]

        if not sources:
            raise ValueError("At least one source is required")
        join_summary = None
        if len(sources) == 1:
            data = load(sources[0])
        elif len(sources) == 2 and {Path(source).suffix for source in sources} == {".csv", ".json"}:
            paths = {Path(source).suffix: source for source in sources}
            data, join_summary = join(load(paths[".csv"]), load(paths[".json"]))
        else:
            raise ValueError("Provide one source or a Meridian CSV/JSON pair")

        reference = load(reference_path) if reference_path is not None else None
        result = profile(data, constraints, reference=reference)
        if clean:
            original_score = score(result)
            data, changes = clean_data(data, constraints)
            result = profile(data, constraints, reference=reference)
            result.cleaning_summary = changes
            result.original_score = original_score
        result.join_summary = join_summary

        quality_score = score(result)

        return result, quality_score
