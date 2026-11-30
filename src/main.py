import argparse
from pathlib import Path
from pipeline import DataQualityPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Meridian Data Quality Pipeline"
    )

    parser.add_argument(
        "--input",
        type=Path,
        nargs="+",
        required=True,
        help="Input dataset paths"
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

    return parser.parse_args()


def main() -> None:
    """
    Example Usage:
        
    (1) Command Line Drive

    # single source
    main.py --input <path/to/data> --constraints <path/to/constraints> --output <path/to/place/output>

    # multi source
    main.py --input <path/to/data-1> <path/to/data-2> --constraints <path/to/constraints> --output <path/to/place/output>

    (2) API Driven

    # random_script.py or a notebook cell

    from pipeline import DataQualityPipeline
    from pathlib import Path
    
    data_1_path = Path("path/to/data-1")
    data_2_path = Path("path/to/data-2")
    constraints_path = Path("path/to/constraints")
    output_path = Path("path/to/put/output")

    pipeline = DataQualityPipeline()
    join_spec = JoinSpec() # default join configuration
    result = pipeline.run(sources=[data_1_path, data_2_path], constraints_path=constraints_path, join_spec=join_spec)
    
    report = generate_report(result, output_path=output_path)

    """
    args = parse_args()

    pipeline = DataQualityPipeline()

    result = pipeline.run(sources=args.input, constraints_path=args.constraints)

    report = generate_report(result, output_path=output_path)

    print(report)
    


if __name__ == "__main__":
    main()
