"""A very small PDF writer for the mission report (GS-REPORT-EXPORT-001).

Why our own: the report needs Turkish letters (ç ğ ı İ ö ş ü). The PDF standard fonts
(Helvetica) have these letters, but the usual Python PDF libraries only reach them with an
extra font file, and we do not want a new dependency or a font file in the repo.
So we write the PDF by hand: Helvetica / Helvetica-Bold with the Windows Turkish code page
(cp1254). The fonts are not embedded; every PDF viewer (Preview, Chrome, Acrobat) has them.

Only what the report needs: A4 pages, text lines in two fonts, gray boxes and lines,
simple word wrap and page numbers. Coordinates are PDF points (1/72 inch), origin
bottom-left, as in the PDF standard.
"""

from __future__ import annotations

PAGE_W, PAGE_H = 595.0, 842.0  # A4

# Glyph widths (1/1000 em) for ASCII 32..126, from the standard Helvetica font metrics.
_ASCII = {
    "F1": [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556,
           556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778,
           722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278,
           278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556,
           556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584],
    "F2": [278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556,
           556, 556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611, 975, 722, 722, 722, 722, 667, 611, 778,
           722, 278, 556, 722, 611, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333,
           278, 333, 584, 556, 333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611,
           611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584],
}
_EXTRA = {
    "F1": {"ç": 500, "Ç": 722, "ğ": 556, "Ğ": 778, "ı": 278, "İ": 278, "ö": 556, "Ö": 778, "ş": 500,
           "Ş": 667, "ü": 556, "Ü": 722, "·": 278, "–": 556, "—": 1000, "°": 400, "±": 584, "²": 333, "×": 584},
    "F2": {"ç": 556, "Ç": 722, "ğ": 611, "Ğ": 778, "ı": 278, "İ": 278, "ö": 611, "Ö": 778, "ş": 556,
           "Ş": 667, "ü": 611, "Ü": 722, "·": 278, "–": 556, "—": 1000, "°": 400, "±": 584, "²": 333, "×": 584},
}
FONTS = {"F1": "Helvetica", "F2": "Helvetica-Bold"}

# cp1254 puts the six Turkish letters where Latin-1 has Ð Ý Þ ð ý þ; the PDF font is told so.
_DIFFERENCES = "[208 /Gbreve 221 /Idotaccent 222 /Scedilla 240 /gbreve 253 /dotlessi 254 /scedilla]"
# Characters cp1254 does not have, written the plain way.
_PLAIN = {"→": "->", "←": "<-", "…": "...", "≈": "~", "≥": ">=", "≤": "<=", "✓": "+", "’": "'", "“": '"', "”": '"'}


def plain(text: str) -> str:
    for old, new in _PLAIN.items():
        text = text.replace(old, new)
    return text


def text_width(text: str, font: str, size: float) -> float:
    table, extra = _ASCII[font], _EXTRA[font]
    total = 0
    for ch in plain(text):
        code = ord(ch)
        total += table[code - 32] if 32 <= code <= 126 else extra.get(ch, 556)
    return total * size / 1000


def wrap(text: str, font: str, size: float, width: float) -> list[str]:
    """Split text into lines that fit `width`; a word longer than a line is cut."""
    lines: list[str] = []
    for paragraph in plain(text).split("\n"):
        line = ""
        for word in paragraph.split(" "):
            candidate = f"{line} {word}" if line else word
            if text_width(candidate, font, size) <= width:
                line = candidate
                continue
            if line:
                lines.append(line)
            while text_width(word, font, size) > width:  # very long ids / paths
                cut = len(word)
                while cut > 1 and text_width(word[:cut], font, size) > width:
                    cut -= 1
                lines.append(word[:cut])
                word = word[cut:]
            line = word
        lines.append(line)
    return lines


def _pdf_string(text: str) -> bytes:
    raw = plain(text).encode("cp1254", errors="replace")
    return b"(" + raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)") + b")"


class Page:
    """One page's drawing commands."""

    def __init__(self) -> None:
        self.ops: list[bytes] = []

    def text(self, x: float, y: float, text: str, font: str = "F1", size: float = 10,
             gray: float = 0.0) -> None:
        self.ops.append(
            f"BT {gray:.2f} g /{font} {size:g} Tf {x:.2f} {y:.2f} Td ".encode() + _pdf_string(text) + b" Tj ET"
        )

    def rect(self, x: float, y: float, w: float, h: float, fill: float | None = None,
             stroke: float | None = None) -> None:
        parts = []
        if fill is not None:
            parts.append(f"{fill:.2f} g")
        if stroke is not None:
            parts.append(f"{stroke:.2f} G 0.6 w")
        op = "B" if fill is not None and stroke is not None else "f" if fill is not None else "S"
        self.ops.append(f"{' '.join(parts)} {x:.2f} {y:.2f} {w:.2f} {h:.2f} re {op}".encode())

    def line(self, x1: float, y1: float, x2: float, y2: float, gray: float = 0.6, width: float = 0.6) -> None:
        self.ops.append(f"{gray:.2f} G {width:g} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S".encode())

    def stream(self) -> bytes:
        return b"\n".join(self.ops)


def build_pdf(pages: list[Page], title: str = "") -> bytes:
    """Objects: 1 catalog, 2 page tree, 3-4 fonts, 5 info, then (page, content) pairs."""
    objects: list[bytes] = []
    first_page = 6
    kids = " ".join(f"{first_page + 2 * i} 0 R" for i in range(len(pages)))
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode())
    for name in ("F1", "F2"):
        objects.append(
            f"<< /Type /Font /Subtype /Type1 /BaseFont /{FONTS[name]} "
            f"/Encoding << /Type /Encoding /BaseEncoding /WinAnsiEncoding /Differences {_DIFFERENCES} >> >>".encode()
        )
    objects.append(b"<< /Title " + _pdf_string(title) + b" /Producer (TURAN Ground GS backend) >>")
    for i, page in enumerate(pages):
        content = page.stream()
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_W:g} {PAGE_H:g}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {first_page + 2 * i + 1} 0 R >>".encode()
        )
        objects.append(f"<< /Length {len(content)} >>\nstream\n".encode() + content + b"\nendstream")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info 5 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)
