from __future__ import annotations

import re
import textwrap
from pathlib import Path


PAGE_WIDTH = 612
PAGE_HEIGHT = 792
LEFT_MARGIN = 50
TOP = 760
LINE_HEIGHT = 14
MAX_LINES = 52
WRAP_WIDTH = 88


def write_text_pdf(markdown: str, path: Path) -> None:
    lines = _markdown_to_lines(markdown)
    pages = [lines[index : index + MAX_LINES] for index in range(0, len(lines), MAX_LINES)]
    if not pages:
        pages = [["MultiRecon AI Reconnaissance Report"]]
    path.write_bytes(_build_pdf(pages))


def _markdown_to_lines(markdown: str) -> list[str]:
    output: list[str] = []
    in_code = False
    for raw_line in markdown.splitlines():
        line = raw_line.rstrip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            line = re.sub(r"^#{1,6}\s*", "", line)
            line = line.replace("`", "")
            line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        if not line:
            output.append("")
            continue
        output.extend(textwrap.wrap(line, width=WRAP_WIDTH) or [""])
    return output


def _build_pdf(pages: list[list[str]]) -> bytes:
    objects: dict[int, bytes] = {}
    catalog_id = 1
    pages_id = 2
    font_id = 3
    objects[font_id] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"

    next_id = 4
    page_ids: list[int] = []
    for page in pages:
        content_id = next_id
        next_id += 1
        page_id = next_id
        next_id += 1
        content = _page_stream(page).encode("latin-1", errors="replace")
        objects[content_id] = (
            f"<< /Length {len(content)} >>\nstream\n".encode("ascii")
            + content
            + b"\nendstream"
        )
        objects[page_id] = (
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        ).encode("ascii")
        page_ids.append(page_id)

    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    objects[pages_id] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii")
    objects[catalog_id] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("ascii")

    output = bytearray(b"%PDF-1.4\n")
    offsets: dict[int, int] = {}
    for object_id in sorted(objects):
        offsets[object_id] = len(output)
        output.extend(f"{object_id} 0 obj\n".encode("ascii"))
        output.extend(objects[object_id])
        output.extend(b"\nendobj\n")

    xref_offset = len(output)
    max_id = max(objects)
    output.extend(f"xref\n0 {max_id + 1}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for object_id in range(1, max_id + 1):
        output.extend(f"{offsets[object_id]:010d} 00000 n \n".encode("ascii"))
    output.extend(
        (
            f"trailer\n<< /Size {max_id + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(output)


def _page_stream(lines: list[str]) -> str:
    commands = ["BT", "/F1 10 Tf", f"{LEFT_MARGIN} {TOP} Td", f"{LINE_HEIGHT} TL"]
    for line in lines:
        commands.append(f"({_escape_pdf_text(line)}) Tj")
        commands.append("T*")
    commands.append("ET")
    return "\n".join(commands)


def _escape_pdf_text(text: str) -> str:
    clean = text.encode("latin-1", errors="replace").decode("latin-1")
    return clean.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
