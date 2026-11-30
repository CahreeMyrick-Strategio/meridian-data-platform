from loader import load, join
from pathlib import Path
from profiler import profile, score
from schemas import FeatureConstraints, JoinSpec

class DataQualityPipeline:
    def run(self, sources: Path | list[Path], constraints: dict[str, FeatureConstraits], join_spec: JoinSpec | None, output_path: str | Path) -> ProfileResult:
        if isinstance(sources, Path):
            sources = [sources]

        datasets = [load(source) for source in sources]

        data = datatsets[0] if len(datasets) == 1 else join(datasets, join_spec)

        result = profile(data, constraints)

        quality_score = score(result)

        return result, quality_score

