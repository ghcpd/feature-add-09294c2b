from __future__ import annotations

import argparse
import io
import sys

from prettytable import PrettyTable, TableStyle, from_csv
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City name", "Area", "Population", "Annual Rainfall"]
ROWS = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

STYLE_MAP = {style.name.lower(): style for style in TableStyle}

FORMAT_CHOICES = ("text", "html", "csv", "json", "latex", "mediawiki")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prettytable",
        description="Render tabular data as formatted tables.",
    )
    parser.add_argument(
        "--csv",
        action="store_true",
        default=False,
        help="Read CSV data from stdin instead of using the built-in demo data.",
    )
    parser.add_argument(
        "--format",
        dest="out_format",
        choices=FORMAT_CHOICES,
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--style",
        choices=list(STYLE_MAP.keys()),
        default=None,
        help="Table style to apply (e.g. default, markdown, single_border).",
    )
    parser.add_argument(
        "--sortby",
        default=None,
        help="Name of the column to sort by.",
    )
    parser.add_argument(
        "--reversesort",
        action="store_true",
        default=False,
        help="Sort in descending order.",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        default=False,
        help="Hide the header row.",
    )
    parser.add_argument(
        "--align",
        choices=["l", "c", "r"],
        default=None,
        help="Global column alignment (l=left, c=center, r=right).",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        default=False,
        help="Run the built-in demo showing all styles and themes.",
    )
    parser.add_argument(
        "--summary",
        nargs="+",
        metavar="FIELD:FUNC",
        default=None,
        help=(
            "Add summary row with aggregate functions. "
            "Format: FIELD:FUNC where FUNC is sum, avg, min, max, or count. "
            "Example: --summary 'Population:sum' 'Annual Rainfall:avg'"
        ),
    )
    return parser


def _table_from_csv(stream: io.TextIOBase) -> PrettyTable:
    """Read a CSV stream and return a PrettyTable."""
    return from_csv(stream)


def _build_demo_table() -> PrettyTable:
    """Build the demo table with Australian capital city data."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def _apply_summary_functions(table: PrettyTable, specs: list[str]) -> None:
    """Parse 'FIELD:FUNC' specifications and configure summary functions."""
    for spec in specs:
        if ":" not in spec:
            print(
                f"Warning: invalid summary spec {spec!r}, expected FIELD:FUNC",
                file=sys.stderr,
            )
            continue
        field, func_name = spec.rsplit(":", 1)
        table.set_summary_function(field.strip(), func_name.strip())


def _run_demo() -> None:
    """Run the full demo showing all styles and themes."""
    table = _build_demo_table()

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    color_table = ColorTable()
    color_table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            color_table.add_row(row, divider=True)
        else:
            color_table.add_row(row)

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def _run_cli(args: argparse.Namespace) -> None:
    """Run the CLI with the given parsed arguments."""
    if args.csv:
        table = _table_from_csv(sys.stdin)
    else:
        table = _build_demo_table()

    if args.style:
        table.set_style(STYLE_MAP[args.style])

    if args.sortby:
        table.sortby = args.sortby
        table.reversesort = args.reversesort

    if args.no_header:
        table.header = False

    if args.align:
        table.align = args.align

    if args.summary:
        _apply_summary_functions(table, args.summary)

    print(table.get_formatted_string(args.out_format))


if __name__ == "__main__":
    parser = _build_parser()
    args = parser.parse_args()

    if args.demo:
        _run_demo()
    else:
        _run_cli(args)
