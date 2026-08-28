from pathlib import Path


def build_pdf_bytes() -> bytes:
    lines = [
        "E-Rezept (Beispiel)",
        "Patient: Thomas Fischer",
        "Geburtsdatum: 24.02.1975",
        "Versicherung: Helsana",
        "",
        "Rp.",
        "Dormicum 15 mg",
        "1 Tablette morgens",
        "Dormicum 30 mg",
        "0 - 0 - 2 - 2",
    ]

    content = "BT\n/F1 18 Tf\n50 780 Td\n( ) Tj\n"
    y = 740
    for line in lines:
        escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        content += f"/F1 14 Tf\n50 {y} Td\n({escaped}) Tj\n"
        y -= 24
    content += "ET"

    content_bytes = content.encode("latin-1")
    catalog = "<< /Type /Catalog /Pages 2 0 R >>"
    pages = "<< /Type /Pages /Kids [3 0 R] /Count 1 >>"
    page = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
    font = "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    stream_obj = f"<< /Length {len(content_bytes)} >>\nstream\n{content}\nendstream"

    objects = [catalog, pages, page, font, stream_obj]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n{obj}\nendobj\n".encode("latin-1"))

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1"))
    return bytes(pdf)


def main() -> None:
    folder = Path(__file__).resolve().parents[1] / "local-inbox"
    folder.mkdir(parents=True, exist_ok=True)

    pdf_path = folder / "Thomas_Fischer_24_02_1975_erezept.pdf"
    pdf_path.write_bytes(build_pdf_bytes())

    txt_path = folder / "Thomas_Fischer_24_02_1975_erezept.txt"
    txt_path.write_text(
        "E-Rezept (Beispiel)\n"
        "Patient: Thomas Fischer\n"
        "Geburtsdatum: 24.02.1975\n"
        "Versicherung: Helsana\n\n"
        "Rp.\n"
        "Dormicum 15 mg\n"
        "1 Tablette morgens\n"
        "Dormicum 30 mg\n"
        "0 - 0 - 2 - 2\n",
        encoding="utf-8",
    )

    print(f"Created PDF: {pdf_path}")
    print(f"Created text: {txt_path}")


if __name__ == "__main__":
    main()
