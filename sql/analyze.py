import argparse
from datetime import datetime
import sqlite3
import pandas as pd


QUERIES = {
    "Total Trades": """
        SELECT
            COUNT(*) AS total_trades
        FROM
            trades
    """,

    "Total Traded Value": """
        SELECT
            SUM(quantity * price) AS total_traded_value
        FROM
            trades
    """,
    "Settlement Rate": """
        SELECT
            SUM(CASE WHEN trade_status = 'SETTLED' THEN 1 ELSE 0 END) AS settled_trades,
            100.0 * SUM(CASE WHEN trade_status = 'SETTLED' THEN 1 ELSE 0 END) / COUNT(*)  AS settlement_rate_pct
        FROM
            trades
    """,
    "Unique Counterparties": """
        SELECT
            COUNT(*) AS unique_counterparties
        FROM
            (
                SELECT
                    TRIM(buyer) AS counterparty
                FROM
                    trades
                UNION
                SELECT
                    TRIM(seller) AS counterparty
                FROM
                    trades
            )
        WHERE
            counterparty IS NOT NULL AND counterparty <> ''
    """,
    "Average Trade Value": """
        SELECT
            AVG(quantity * price) AS average_trade_value
        FROM
            trades
    """,
}

FINDING_QUERIES = {
    "Monthly Settled Activity": """
        SELECT
            SUBSTR(normalized_trade_date, 1, 7) AS month,
            COUNT(*) AS settled_trades,
            SUM(quantity * price) AS settled_value
        FROM
            trades
        WHERE
            trade_status = 'SETTLED' AND normalized_trade_date IS NOT NULL
        GROUP BY
            month
        ORDER BY
            month
    """,
    "Activity by Instrument Type": """
        SELECT
            instrument_type,
            COUNT(*) AS trade_count,
            SUM(quantity * price) AS traded_value,
            100.0 * SUM(quantity * price) / NULLIF((
                SELECT
                    SUM(quantity * price)
                FROM
                    trades
            ), 0) AS value_share_pct
        FROM
            trades
        GROUP BY
            instrument_type
        ORDER BY
            traded_value DESC
    """,
    "Most Active Instruments": """
        SELECT
            instrument_id,
            COUNT(*) AS trade_count
        FROM
            trades
        WHERE
            NULLIF(TRIM(instrument_id), '') IS NOT NULL
        GROUP BY
            instrument_id
        ORDER BY
            trade_count DESC,
            instrument_id
        LIMIT
            5
    """,
    "Client Activity": """
        WITH sides AS (
            SELECT
                TRIM(buyer) AS client,
                quantity * price AS value
            FROM
                trades
            UNION ALL
            SELECT
                TRIM(seller),
                quantity * price
            FROM
                trades
        )
        SELECT
            client,
            COUNT(*) AS trade_participations,
            SUM(value) AS participation_value
        FROM
            sides
        WHERE
            NULLIF(client, '') IS NOT NULL
        GROUP BY
            client
        ORDER BY
            trade_participations DESC,
            client
        LIMIT
            5
    """,
    "Buyer Value Concentration": """
        SELECT
            TRIM(buyer) AS buyer,
            COUNT(*) AS trade_count,
            SUM(quantity * price) AS traded_value,
            100.0 * SUM(quantity * price) / NULLIF((
                SELECT
                    SUM(quantity * price)
                FROM
                    trades
            ), 0) AS value_share_pct
        FROM
            trades
        WHERE
            NULLIF(TRIM(buyer), '') IS NOT NULL
        GROUP BY
            TRIM(buyer)
        ORDER BY
            traded_value DESC,
            buyer
        LIMIT
            5
    """,
    "Settlement by Instrument Type": """
        SELECT
            instrument_type,
            COUNT(*) AS total_trades,
            SUM(CASE WHEN trade_status = 'SETTLED' THEN 1 ELSE 0 END) AS settled_trades,
            SUM(CASE WHEN trade_status = 'EXECUTED' THEN 1 ELSE 0 END) AS executed_trades,
            SUM(CASE WHEN trade_status = 'PENDING' THEN 1 ELSE 0 END) AS pending_trades,
            SUM(CASE WHEN trade_status = 'REJECTED' THEN 1 ELSE 0 END) AS rejected_trades,
            SUM(CASE WHEN trade_status = 'CANCELLED' THEN 1 ELSE 0 END) AS cancelled_trades,
            100.0 * SUM(CASE WHEN trade_status = 'SETTLED' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0) AS settlement_rate_pct
        FROM
            trades
        GROUP BY
            instrument_type
        ORDER BY
            settlement_rate_pct,
            instrument_type
    """,
    "Data Exceptions": """
        SELECT
            SUM(CASE WHEN price < 0 THEN 1 ELSE 0 END) AS negative_prices,
            SUM(CASE WHEN NULLIF(TRIM(instrument_id), '') IS NULL THEN 1 ELSE 0 END) AS missing_instruments,
            SUM(CASE WHEN NULLIF(TRIM(buyer), '') IS NULL OR NULLIF(TRIM(seller), '') IS NULL THEN 1 ELSE 0 END) AS missing_counterparties,
            COUNT(trade_id) - COUNT(DISTINCT trade_id) AS repeated_id_occurrences,
            SUM(CASE WHEN normalized_trade_date IS NULL THEN 1 ELSE 0 END) AS unparsed_dates
        FROM
            trades
    """,
    "Largest Trades": """
        SELECT
            trade_id,
            trade_status,
            quantity * price AS trade_value
        FROM
            trades
        ORDER BY
            trade_value DESC,
            trade_id
        LIMIT
            3
    """,
}


def normalize_trade_date(value: object) -> str | None:
    """Parse date formats"""
    if not isinstance(value, str):
        return None
    for date_format in ("%Y-%m-%d", "%Y.%m.%d", "%d/%m/%Y", "%m-%d-%Y"):
        try:
            return datetime.strptime(value.strip(), date_format).date().isoformat()
        except ValueError:
            continue
    return None


def analyze_value_outliers(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    """Flag unusually large positive values using Q3 + 1.5 IQR"""
    trades = pd.read_sql_query(
        """
        SELECT
            trade_id,
            instrument_type,
            trade_status,
            quantity * price AS trade_value
        FROM
            trades
        WHERE
            quantity * price > 0
        """,
        conn,
    )
    q1, q3 = trades["trade_value"].quantile([0.25, 0.75])
    threshold = q3 + 1.5 * (q3 - q1)
    outliers = trades.loc[trades["trade_value"] > threshold].sort_values(["trade_value", "trade_id"], ascending=[False, True])
    summary = pd.DataFrame([{
        "positive_value_records": len(trades), "q1": q1, "q3": q3,
        "upper_threshold": threshold, "outlier_count": len(outliers),
    }])
    return {"Value Outlier Summary": summary, "High Value Outliers": outliers}

def run_findings(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    results = {title: pd.read_sql_query(query, conn) for title, query in FINDING_QUERIES.items()}
    results.update(analyze_value_outliers(conn))
    return results

def load_trades(csv_path: str, conn: sqlite3.Connection) -> None:
    df = pd.read_csv(csv_path)
    df["normalized_trade_date"] = df["trade_date"].map(normalize_trade_date)
    df.to_sql("trades", conn, if_exists="replace", index=False)

def run_queries(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    return {title: pd.read_sql_query(query, conn) for title, query in QUERIES.items()}

def save(results: dict[str, pd.DataFrame], output_path: str = "data/analysis_results.txt") -> None:
    with open(output_path, "w") as output:
        for title, result in results.items():
            output.write(f"\n{title}\n")
            output.write(result.to_string(index=False) + "\n")

def main() -> None:
    # Run from the project root:
    # uv run python sql/analyze.py --data data/meridian_trades_small.csv
    parser = argparse.ArgumentParser(description="Analyze trade data.")
    parser.add_argument("--data", required=True, help="Path to trades CSV")
    parser.add_argument( "--output", default="data/analysis_results.txt", help="Path to output text file (default: data/analysis_results.txt)")
    args = parser.parse_args()

    conn = sqlite3.connect("data/meridian_trades_database.db")
    try:
        load_trades(args.data, conn)
        results = run_queries(conn)
        results.update(run_findings(conn))
        save(results, args.output)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
