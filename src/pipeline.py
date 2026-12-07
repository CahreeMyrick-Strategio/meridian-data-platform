from pathlib import Path
import math
import pandas as pd
from .loader import load, join
from .profiler import profile, score
from .schemas import FeatureConstraints, ProfileResult, QualityScore


class DataQualityPipeline:
    """Load, optionally clean, and assess trade data."""

    def run_quality_assesment(self, sources: str | Path | list[str | Path], constraints: dict[str, FeatureConstraints | dict], reference_path: str | Path | None = None) -> tuple[ProfileResult, QualityScore]:
        """Profile inputs, retaining the original score when cleaning is enabled."""
        if isinstance(sources, (str, Path)):
            sources = [sources]

        if not sources:
            raise ValueError("At least one source is required")
        if len(sources) == 1:
            data = load(sources[0])
        elif len(sources) == 2:
            data = join(load(sources[0]), load(sources[1]))
        else:
            raise ValueError("Provide one source or a Meridian CSV/JSON pair")

        reference = load(reference_path) if reference_path is not None else None
        result = profile(data, constraints, reference=reference)
            
        quality_score = score(result)

        return result, quality_score

    def clean_data(self, data: pd.DataFrame, reference: pd.DataFrame) -> pd.DataFrame:
        pass
