import argparse
from pathlib import Path
import yaml
from .pipeline import DataQualityPipeline
from .reporter import generate_report
from .schemas import FeatureConstraints



def parse_args() -> argparse.Namespace:
    """Parse source paths and optional pipeline settings."""
    parser = argparse.ArgumentParser(
        description="Meridian Data Quality Pipeline"
    )

    parser.add_argument(
        "--input",
        type=Path,
        nargs="+",
        default=[Path("data/meridian_trades_small.csv"), Path("data/meridian_trades_small.json")],
        help="One dataset, or a CSV/JSON trade pair joined on trade ID and trade date"
    )

    parser.add_argument(
        "--constraints",
        type=Path,
        default=Path("configs/constraints.yaml"),
        help="Path to constraint configuration"
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/report.txt"),
        help="Output report path"
    )

    parser.add_argument(
        "--reference", type=Path,
        default=Path("data/data_info/meridian_reference_data.csv"),
        help="Reference CSV/JSON path; required when reference comparisons are configured",
    )
    parser.add_argument("--clean", action="store_true", help="Clean the data.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = yaml.safe_load(args.constraints.read_text(encoding="utf-8"))
   
    constraints = {}
    for feature, spec in config.items():
        try:
            constraints[feature] = FeatureConstraints(**spec)
        except (TypeError, ValueError) as e:
            raise ValueError(
                f"Invalid constraint configuration for feature '{feature}'. "
                f"Constraints must conform to the FeatureConstraints schema "
                f"defined in schemas.py. Details: {e}"
            ) from e

    pipeline = DataQualityPipeline()

    profile_result, quality_score = pipeline.run_quality_assesment(sources=args.input, constraints=constraints, reference_path=args.reference)

    report = generate_report(profile_result, quality_score, output_path=args.output)

    print(f"Report saved to: {args.output}")
    
if __name__ == "__main__":
    main()
