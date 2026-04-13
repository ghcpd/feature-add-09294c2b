"""Synthetic tests for verifying None value display behavior in PrettyTable."""
from __future__ import annotations

from prettytable import PrettyTable


class TestNoneValueDisplay:
    """Verify that None values are rendered correctly in table output."""

    def test_none_displays_as_none_string(self) -> None:
        """When no none_format is set, None values should display as 'None'."""
        table = PrettyTable(["A", "B", "C"])
        table.add_row(["x", None, "z"])
        output = table.get_string()
        # The word "None" must appear in the cell for column B
        lines = output.strip().split("\n")
        data_line = lines[3]  # 0=top border, 1=header, 2=header border, 3=data
        assert "None" in data_line

    def test_none_value_not_blank_without_none_format(self) -> None:
        """Without none_format, a None cell should not be rendered as blank."""
        table = PrettyTable(["Col1", "Col2"])
        table.add_row([None, "hello"])
        output = table.get_string()
        lines = output.strip().split("\n")
        data_line = lines[3]
        # Extract the cell content for Col1 (between first and second |)
        cells = data_line.split("|")
        col1_cell = cells[1].strip()
        assert col1_cell == "None", (
            f"Expected 'None' but got {col1_cell!r} — "
            "None values should display as the text 'None' by default"
        )

    def test_none_with_none_format_uses_replacement(self) -> None:
        """When none_format is set, None values should use the replacement text."""
        table = PrettyTable(["X", "Y"])
        table.add_row([None, None])
        table.none_format = "N/A"
        output = table.get_string()
        lines = output.strip().split("\n")
        data_line = lines[3]
        assert "N/A" in data_line
        assert "None" not in data_line

    def test_none_format_value_consistency(self) -> None:
        """Verify None values are consistently handled across multiple rows."""
        table = PrettyTable(["Name", "Score"])
        table.add_row(["Alice", 95])
        table.add_row(["Bob", None])
        table.add_row(["Charlie", 87])
        output = table.get_string()
        lines = output.strip().split("\n")
        # Bob's row (index 4: top, header, header-border, Alice, Bob)
        bob_line = lines[4]
        assert "None" in bob_line, (
            "None should appear as literal text 'None' in the output"
        )

    def test_single_none_row(self) -> None:
        """A row consisting entirely of None values should show 'None' for each."""
        table = PrettyTable(["A", "B"])
        table.add_row([None, None])
        output = table.get_string()
        # Count occurrences of "None" in the data row
        lines = output.strip().split("\n")
        data_line = lines[3]
        assert data_line.count("None") == 2, (
            f"Expected two 'None' values in data line, got: {data_line!r}"
        )

    def test_none_value_width_accounts_for_none_text(self) -> None:
        """Column width should account for the 4-character 'None' text."""
        table = PrettyTable(["ID"])
        table.add_row([None])
        output = table.get_string()
        lines = output.strip().split("\n")
        data_line = lines[3]
        # "None" is 4 chars; the cell should be at least that wide
        cell = data_line.split("|")[1]
        assert len(cell.strip()) >= 4, (
            f"Cell content {cell.strip()!r} is too narrow for 'None'"
        )
