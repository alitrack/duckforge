#!/usr/bin/env python3
"""Convert a DuckQuery SQL query into a Shaper .dashboard.sql file."""

import argparse
import re
import sys
from pathlib import Path

# Map of human chart types → Shaper type annotations
CHART_TYPE_MAP = {
    "bar": "BARCHART_STACKED",
    "line": "LINECHART",
    "pie": "PIECHART",
    "gauge": "GAUGE",
    "table": "TABLE",
    "value": "VALUE",
    "boxplot": "BOXPLOT",
}


def infer_annotations(sql: str, chart_type: str) -> str:
    """
    Given raw SQL and a chart type, wrap it in Shaper annotation syntax.
    Strategy:
    - SELECT columns are examined to guess which is the x-axis and which is the value
    - If the query already has ::ANNOTATIONS, leave it alone
    """
    sql = sql.strip().rstrip(";")

    if "::" in sql.upper():
        # Already has some Shaper annotations — don't mess with it
        return sql + ";\n"

    annotation = CHART_TYPE_MAP.get(chart_type, "TABLE")

    # Split into individual SELECT items (rough parsing)
    lines = sql.split("\n")
    output_lines = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            output_lines.append("")
            continue

        # Heuristic: first numeric/aggregate column → annotate as chart type
        # Simple case: single aggregate query
        if re.search(r"\b(count|sum|avg|min|max)\s*\(", stripped.lower()):
            if "::" not in stripped:
                line = re.sub(
                    r"(?i)(\b(?:count|sum|avg|min|max)\s*\([^)]+\))",
                    rf"\1::{annotation}",
                    line,
                )

        output_lines.append(line)

    output = "\n".join(output_lines)
    output = output.strip() + ";\n"
    return output


def main():
    parser = argparse.ArgumentParser(
        description="Convert SQL query to Shaper dashboard format"
    )
    parser.add_argument("--input", required=True, help="Input SQL file path")
    parser.add_argument(
        "--chart-type",
        default="table",
        choices=list(CHART_TYPE_MAP.keys()),
        help="Chart type for the dashboard",
    )
    parser.add_argument("--title", default="Dashboard", help="Dashboard title")
    parser.add_argument("--output", required=True, help="Output .dashboard.sql path")

    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: {args.input} not found", file=sys.stderr)
        sys.exit(1)

    raw_sql = input_path.read_text()
    dashboard_sql = infer_annotations(raw_sql, args.chart_type)

    # Add LABEL annotation for title
    dashboard_sql = f"SELECT '{args.title}'::LABEL;\n\n" + dashboard_sql

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(dashboard_sql)

    print(f"  ✓ Wrote {output_path}")
    print(f"  💡 Tip: For best results, manually adjust the ::ANNOTATIONS")
    print(f"     Common annotations: ::XAXIS ::CATEGORY ::LABEL ::{CHART_TYPE_MAP[args.chart_type]}")


if __name__ == "__main__":
    main()
