"""Export the Layer 1 draft to a simple PDF without external dependencies."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import textwrap

DEFAULT_SOURCE = Path("layer1_report_draft.md")
DEFAULT_OUTPUT = Path("layer1_report_draft.pdf")

PAGE_WIDTH = 612
PAGE_HEIGHT = 792
LEFT_MARGIN = 72
TOP_MARGIN = 720
BOTTOM_MARGIN = 72
FOOTER_Y = 40
FONT_SIZE = 12
LINE_HEIGHT = 14
CHARS_PER_LINE = 65


def clean_markdown(text: str) -> list[str]:
    """Convert the markdown draft into plain wrapped lines for the PDF."""
    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u00d7": "x",
        "\u03c9": "w",
        "\u2264": "<=",
        "\u2010": "-",
        "\u00a0": " ",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)

    text = text.replace("```text", "").replace("```", "")
    text = text.replace("`", "")
    text = text.replace("\\[", "").replace("\\]", "")
    text = text.replace("\\(", "").replace("\\)", "")
    text = text.replace("\\text{State}", "State")
    text = text.replace("\\oplus", "XOR")
    text = text.replace("\\cdot", "*")
    text = text.replace("\\begin{bmatrix}", "")
    text = text.replace("\\end{bmatrix}", "")

    raw_lines = text.splitlines()
    output_lines: list[str] = []

    for raw_line in raw_lines:
        line = raw_line.rstrip()
        if line.startswith("#"):
            line = re.sub(r"^#+\s*", "", line).upper()
        line = re.sub(r"^\|", "", line)
        line = re.sub(r"\|$", "", line)
        if line.startswith("|") or ("|" in line and "---" not in line):
            cells = [cell.strip() for cell in line.split("|") if cell.strip()]
            if cells:
                line = " | ".join(cells)
        if set(line.strip()) == {"-"}:
            continue

        if not line.strip():
            output_lines.append("")
            continue

        indent = "  " if raw_line.lstrip().startswith("- ") else ""
        stripped = line.replace("- ", "- ", 1) if raw_line.lstrip().startswith("- ") else line
        wrapped = textwrap.wrap(
            stripped,
            width=CHARS_PER_LINE,
            subsequent_indent=indent,
            break_long_words=False,
            break_on_hyphens=False,
        )
        output_lines.extend(wrapped or [""])

    # Compress large blank runs.
    compact_lines: list[str] = []
    blank_count = 0
    for line in output_lines:
        if line == "":
            blank_count += 1
            if blank_count <= 1:
                compact_lines.append(line)
        else:
            blank_count = 0
            compact_lines.append(line)
    return compact_lines


def paginate(lines: list[str]) -> list[list[str]]:
    """Split lines into pages."""
    lines_per_page = (TOP_MARGIN - BOTTOM_MARGIN) // LINE_HEIGHT
    pages: list[list[str]] = []
    current: list[str] = []
    for line in lines:
        if len(current) >= lines_per_page - 1:
            pages.append(current)
            current = []
        current.append(line)
    if current:
        pages.append(current)
    return pages


def pdf_escape(text: str) -> str:
    """Escape PDF string content."""
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_content_stream(lines: list[str], page_number: int, page_count: int) -> bytes:
    """Build one PDF content stream."""
    content_lines = [
        "BT",
        f"/F1 {FONT_SIZE} Tf",
        f"{LEFT_MARGIN} {TOP_MARGIN} Td",
        f"{LINE_HEIGHT} TL",
    ]
    for line in lines:
        content_lines.append(f"({pdf_escape(line)}) Tj")
        content_lines.append("T*")
    content_lines.append("ET")
    content_lines.extend(
        [
            "BT",
            f"/F1 {FONT_SIZE} Tf",
            f"{PAGE_WIDTH // 2} {FOOTER_Y} Td",
        ]
    )
    footer = f"{page_number}"
    content_lines.append(f"({pdf_escape(footer)}) Tj")
    content_lines.append("ET")
    return "\n".join(content_lines).encode("latin-1", errors="replace")


def build_pdf(pages: list[list[str]]) -> bytes:
    """Build a minimal multi-page PDF document."""
    objects: list[bytes] = []

    def add_object(data: bytes) -> int:
        objects.append(data)
        return len(objects)

    font_id = add_object(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>")

    page_ids: list[int] = []
    content_ids: list[int] = []
    page_count = len(pages)

    # Reserve the Pages object index by inserting a placeholder; replace later.
    pages_id = add_object(b"<<>>")

    for index, lines in enumerate(pages, start=1):
        stream = build_content_stream(lines, index, page_count)
        content_obj = (
            f"<< /Length {len(stream)} >>\nstream\n".encode("latin-1")
            + stream
            + b"\nendstream"
        )
        content_id = add_object(content_obj)
        content_ids.append(content_id)

        page_obj = (
            f"<< /Type /Page /Parent {pages_id} 0 R "
            f"/MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        ).encode("latin-1")
        page_id = add_object(page_obj)
        page_ids.append(page_id)

    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    objects[pages_id - 1] = f"<< /Type /Pages /Count {len(page_ids)} /Kids [{kids}] >>".encode("latin-1")

    catalog_id = add_object(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("latin-1"))

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode("latin-1"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF"
        ).encode("latin-1")
    )
    return bytes(pdf)


def build_parser() -> argparse.ArgumentParser:
    """Create a CLI for exporting markdown drafts to PDF."""
    parser = argparse.ArgumentParser(description="Export a markdown draft to a simple PDF.")
    parser.add_argument("source", nargs="?", default=str(DEFAULT_SOURCE), help="Markdown source file.")
    parser.add_argument("output", nargs="?", default=str(DEFAULT_OUTPUT), help="PDF output file.")
    return parser


def main() -> None:
    """Generate the PDF from the markdown draft."""
    args = build_parser().parse_args()
    source = Path(args.source)
    output = Path(args.output)
    source_text = source.read_text(encoding="utf-8")
    lines = clean_markdown(source_text)
    pages = paginate(lines)
    output.write_bytes(build_pdf(pages))
    print(f"Created {output.resolve()}")


if __name__ == "__main__":
    main()
