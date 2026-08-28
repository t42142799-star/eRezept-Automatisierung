from pathlib import Path


def qr_matrix() -> list[str]:
    return [
        "1111111111111111111111111",
        "1000000000000000000000001",
        "1011110101111110101111101",
        "1010000101000000101000101",
        "1011110101011110101011101",
        "1010000101010000101010001",
        "1011110101011110101011101",
        "1010000101000000101000101",
        "1011110101111110101111101",
        "1010000000000000000000101",
        "1011110111110111110111101",
        "1000101000101000101000101",
        "1110101010101010101011101",
        "1000001000001000001000001",
        "1110101011101011101011101",
        "1010000100010100010000101",
        "1011110101111110101111101",
        "1010000100000000101000101",
        "1011110101111110101111101",
        "1000000000000000000000001",
        "1111111111111111111111111",
    ]


def build_pdf_bytes(lines: list[str]) -> bytes:
    matrix = qr_matrix()
    qr_size = len(matrix)
    cell = 5
    qr_w = qr_size * cell
    qr_x = 430
    qr_y = 540

    objects = []
    objects.append("<< /Type /Catalog /Pages 2 0 R >>")
    objects.append("<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objects.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>")
    objects.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    content = []
    content.append("BT")
    content.append("/F2 20 Tf")
    content.append("50 780 Td")
    content.append("(E-Rezept Demo) Tj")
    content.append("ET")

    y = 735
    for i, line in enumerate(lines):
        content.append("BT")
        content.append("/F1 12 Tf")
        content.append(f"50 {y} Td")
        content.append(f"({line.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')}) Tj")
        content.append("ET")
        y -= 22

    content.append("q")
    content.append(f"{cell} 0 0 {cell} {qr_x} {qr_y} cm")
    for row_index, row in enumerate(matrix):
        for col_index, ch in enumerate(row):
            if ch == "1":
                content.append(f"{col_index} {-(row_index + 1)} 1 rg")
                content.append(f"0 0 {cell} {cell} re")
                content.append("B")
    content.append("Q")

    page_stream = "\n".join(content)
    objects.append(f"<< /Length {len(page_stream.encode('latin-1'))} >>\nstream\n{page_stream}\nendstream")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n{obj}\nendobj\n".encode("latin-1"))

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1"))

    return bytes(pdf)


def main():
    base = Path(__file__).resolve().parents[1]
    inbox = base / "local-inbox"
    inbox.mkdir(parents=True, exist_ok=True)

    lines = [
        "Patient: Thomas Fischer",
        "Geburtsdatum: 24.02.1975",
        "Apotheke: Apotheke Zürich City",
        "Medikament: Dormicum 15 mg",
        "Dosierung: 1x 10 Tabletten",
        "Status: demo / gültig für Test",
        "QR-Code: Platzhalter für Apotheke Zürich",
    ]

    txt_path = inbox / "Thomas_Fischer_24_02_1975_zuerich_erezept.txt"
    txt_path.write_text("E-Rezept Demo\n" + "\n".join(lines) + "\n", encoding="utf-8")

    pdf_path = inbox / "Thomas_Fischer_24_02_1975_zuerich_erezept.pdf"
    pdf_path.write_bytes(build_pdf_bytes(["E-Rezept Demo"] + lines))

    svg_path = inbox / "Thomas_Fischer_24_02_1975_zuerich_erezept_qr.svg"
    svg_path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">'
        '<rect width="100%" height="100%" fill="white"/>'
        + ''.join(
            f'<rect x="{x * 11}" y="{y * 11}" width="11" height="11" fill="black"/>'
            for y, row in enumerate(qr_matrix())
            for x, ch in enumerate(row)
            if ch == '1'
        )
        + '</svg>',
        encoding="utf-8",
    )

    print(f"Created: {txt_path}")
    print(f"Created: {pdf_path}")
    print(f"Created: {svg_path}")
    print(f"PDF size: {pdf_path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
