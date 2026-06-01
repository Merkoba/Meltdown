from __future__ import annotations

# Standard
import re
import textwrap


class TableFormatter:
    @staticmethod
    def calculate_widths(ideal_widths: list[int], available_width: int) -> list[int]:
        num_cols = len(ideal_widths)

        if available_width <= num_cols:
            return [1] * num_cols

        if sum(ideal_widths) <= available_width:
            return ideal_widths

        indices = sorted(range(num_cols), key=lambda i: ideal_widths[i])
        result = [0] * num_cols
        remaining_width = available_width

        for i, idx in enumerate(indices):
            cols_left = num_cols - i
            share = remaining_width // cols_left

            if ideal_widths[idx] <= share:
                result[idx] = ideal_widths[idx]
                remaining_width -= ideal_widths[idx]
            else:
                for j in range(i, num_cols):
                    rem_cols = num_cols - j
                    rem_share = remaining_width // rem_cols
                    result[indices[j]] = rem_share
                    remaining_width -= rem_share
                break

        return result

    @staticmethod
    def format_table(raw_text: str, max_chars: int) -> str:
        raw_lines = raw_text.strip().split("\n")
        rows: list[list[str]] = []
        is_separator_row = []

        for _, raw_row in enumerate(raw_lines):
            r = raw_row.strip()

            if r.startswith("|"):
                r = r[1:]

            if r.endswith("|"):
                r = r[:-1]

            cols = [c.strip() for c in r.split("|")]
            is_sep = True

            for col in cols:
                if not re.match(r"^:?-+:?$", col.strip()):
                    is_sep = False
                    break

            is_separator_row.append(is_sep)
            rows.append(cols)

        num_cols = max((len(r) for r in rows), default=0)

        if num_cols == 0:
            return raw_text

        for row in rows:
            while len(row) < num_cols:
                row.append("")

        ideal_widths = [0] * num_cols

        for r_idx, row in enumerate(rows):
            if is_separator_row[r_idx]:
                continue
            for i, col in enumerate(row):
                ideal_widths[i] = max(ideal_widths[i], len(col))

        overhead = 3 * num_cols + 1
        available_width = max(num_cols, max_chars - overhead)
        final_widths = TableFormatter.calculate_widths(ideal_widths, available_width)
        formatted_lines = []

        for r_idx, row in enumerate(rows):
            if is_separator_row[r_idx]:
                sep_parts = []

                for i, col in enumerate(row):
                    w = final_widths[i]
                    c = col.strip()

                    if c.startswith(":") and c.endswith(":"):
                        sep_parts.append(":" + "-" * max(1, w - 2) + ":")
                    elif c.startswith(":"):
                        sep_parts.append(":" + "-" * max(1, w - 1))
                    elif c.endswith(":"):
                        sep_parts.append("-" * max(1, w - 1) + ":")
                    else:
                        sep_parts.append("-" * w)

                formatted_lines.append("| " + " | ".join(sep_parts) + " |")
                continue

            wrapped_cells = []

            for i, cell in enumerate(row):
                w = final_widths[i]

                if w < 1:
                    w = 1

                lines = textwrap.wrap(cell, width=w, break_long_words=True)

                if not lines:
                    lines = [""]

                wrapped_cells.append(lines)

            num_lines = max((len(lines) for lines in wrapped_cells), default=1)

            for line_idx in range(num_lines):
                line_parts = []

                for i, lines in enumerate(wrapped_cells):
                    w = final_widths[i]

                    if line_idx < len(lines):
                        line_parts.append(lines[line_idx].ljust(w))
                    else:
                        line_parts.append(" " * w)

                formatted_lines.append("| " + " | ".join(line_parts) + " |")

        return "\n".join(formatted_lines)
