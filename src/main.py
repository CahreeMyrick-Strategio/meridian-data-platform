import argparse
from pathlib import Path

import yaml

from pipeline import DataQualityPipeline
from reporter import generate_report


def parse_args() -> argparse.Namespace:
    """Parse source paths and optional pipeline settings."""
    parser = argparse.ArgumentParser(
        description="Meridian Data Quality Pipeline"
    )

    parser.add_argument(
        "--input",
        type=Path,
        nargs="+",
        required=True,
        help="One dataset, or a CSV/JSON trade pair joined on trade_id and tradeReference"
    )

    parser.add_argument(
        "--constraints",
        type=Path,
        required=True,
        help="Path to constraint configuration"
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("report.txt"),
        help="Output report path"
    )

    parser.add_argument(
        "--reference", type=Path,
        help="Reference CSV/JSON path; required when reference comparisons are configured",
    )
    parser.add_argument("--clean", action="store_true", help="Clean configured columns before final profiling")
    return parser.parse_args()


def main() -> None:
    """
    Example Usage:
        
    (1) Command Line Drive

    # single source
    main.py --input <path/to/data> --constraints <path/to/constraints> --reference <path/to/reference> --output <path/to/place/output>

    # multi source
    main.py --input <path/to/data-1> <path/to/data-2> --constraints <path/to/constraints> --reference <path/to/reference> --output <path/to/place/output>

    (2) API Driven

    # random_script.py or a notebook cell

    from pipeline import DataQualityPipeline
    from reporter import generate_report
    from pathlib import Path
    import yaml
    
    data_1_path = Path("path/to/data-1")
    data_2_path = Path("path/to/data-2")
    constraints_path = Path("path/to/constraints")
    reference_path = Path("path/to/reference")
    output_path = Path("path/to/put/output")
    constraints = yaml.safe_load(constraints_path.read_text(encoding="utf-8"))

    pipeline = DataQualityPipeline()
    profile_result, quality_score = pipeline.run(
        sources=[data_1_path, data_2_path], constraints=constraints, reference_path=reference_path,
    )
    
    report = generate_report(profile_result, quality_score, output_path=output_path)

    """
    args = parse_args()
    constraints = yaml.safe_load(args.constraints.read_text(encoding="utf-8"))
    if not isinstance(constraints, dict):
        raise ValueError("Constraint configuration must be a mapping of column names to rules")

    pipeline = DataQualityPipeline()

    profile_result, quality_score = pipeline.run(
        sources=args.input, constraints=constraints, reference_path=args.reference, clean=args.clean,
    )

    report = generate_report(profile_result, quality_score, output_path=args.output)

    print(report, end="")
    


if __name__ == "__main__":
    main()
