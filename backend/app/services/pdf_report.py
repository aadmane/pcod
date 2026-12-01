from typing import List


def _escape_pdf_text(text: str) -> str:
    ascii_text = text.encode("ascii", "replace").decode("ascii")
    return ascii_text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_simple_pdf(title: str, lines: List[str]) -> bytes:
    """
    Generate a clean, standards-compliant PDF 1.4 document in pure Python
    with automatic line wrapping and multi-page support.
    """
    wrapped_lines: List[str] = [title, "=" * min(len(title), 72), ""]
    for raw in lines:
        if not raw:
            wrapped_lines.append("")
            continue
        words = raw.split()
        current = ""
        for w in words:
            if len(current) + len(w) + 1 <= 82:
                current = f"{current} {w}".strip()
            else:
                wrapped_lines.append(current)
                current = w
        if current:
            wrapped_lines.append(current)

    lines_per_page = 46
    pages_content = []
    for i in range(0, len(wrapped_lines), lines_per_page):
        chunk = wrapped_lines[i : i + lines_per_page]
        ops = ["BT", "/F1 11 Tf", "50 760 Td", "15 TL"]
        for idx, line in enumerate(chunk):
            safe = _escape_pdf_text(line)
            if idx == 0:
                ops.append(f"({safe}) Tj")
            else:
                ops.append(f"T* ({safe}) Tj")
        ops.append("ET")
        pages_content.append("\n".join(ops).encode("latin-1"))

    objects: List[bytes] = []
    # 1: Catalog, 2: Pages, 3: Font
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")

    page_obj_nums = []
    next_id = 4
    page_and_stream_objs = []
    for stream_bytes in pages_content:
        page_id = next_id
        content_id = next_id + 1
        next_id += 2
        page_obj_nums.append(page_id)
        page_and_stream_objs.append(
            f"{page_id} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {content_id} 0 R >>\nendobj\n".encode("latin-1")
        )
        page_and_stream_objs.append(
            f"{content_id} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )

    kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_nums)
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {len(page_obj_nums)} >>\nendobj\n".encode("latin-1"))
    objects.append(b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
    objects.extend(page_and_stream_objs)

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )
    return bytes(pdf)

