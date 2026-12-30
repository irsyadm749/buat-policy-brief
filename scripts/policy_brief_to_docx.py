#!/usr/bin/env python3
"""Konversi naskah policy brief dari Markdown ke .docx.

Ketergantungan: python-docx. Jalankan lewat uv agar tidak memasang apa pun
secara global:

    uv run --with python-docx python scripts/policy_brief_to_docx.py \
        --in naskah.md --out naskah.docx

Skrip ini OPSIONAL. Bila uv atau python-docx tidak tersedia, seluruh alur
penyusunan naskah pada SKILL.md tetap berlaku dan keluaran tetap berupa teks.

Periksa ketersediaan tanpa mengonversi:

    uv run --with python-docx python scripts/policy_brief_to_docx.py --probe

Yang didukung: heading (# sampai ####; H5 dan H6 diturunkan menjadi H4),
paragraf, daftar butir, daftar bernomor (penomoran mulai ulang di setiap
daftar), tabel GFM (boleh tanpa pipa pembuka, pipa di dalam sel ditulis \\|),
tebal (**x**), miring (*x*), tautan [label](url), dan garis --- sebagai
pemisah halaman. Nomor halaman ditambahkan di footer. Frontmatter YAML di awal
berkas (--- ... ---) dilewati dan tidak menjadi pemisah halaman.

Yang tidak didukung: gambar, catatan kaki, sitasi otomatis, blockquote, dan
daftar bertingkat.

Kode keluar: 0 berhasil, 1 dependensi tidak tersedia saat --probe, 2 berkas
atau argumen bermasalah, 3 ada baris berpipa yang tidak terbaca sebagai tabel.
"""

from __future__ import annotations

import argparse
import re
import sys

BULLET = re.compile(r"^\s*[-*+]\s+(.*)$")
ORDERED = re.compile(r"^\s*\d+[.)]\s+(.*)$")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
RULE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")
TABLE_SEP = re.compile(r"^\s*\|?[\s:|-]+\|[\s:|-]*$")

UNESCAPED_PIPE = re.compile(r"(?<!\\)\|")
LINK_INLINE = re.compile(r"\[([^\]\n]+)\]\(([^)\s]+)\)")

# Penekanan dibatasi agar nama berkas dan perkalian tidak berubah menjadi
# miring: "policy_brief_to_docx.py", "5 * 3 = 15 dan 2*3".
EMPHASIS = re.compile(
    r"(?P<bold>\*\*[^\n]+?\*\*|(?<!\w)__[^\n]+?__(?!\w))"
    r"|(?P<italic>(?<![\w*])\*(?![*\s])[^*\n]*?(?<![\s*])\*(?![\w*])"
    r"|(?<!\w)_(?![_\s])[^_\n]*?(?<![\s_])_(?!\w))"
)


def add_hyperlink(par, url, label, bold=False, italic=False):
    """Sisipkan hyperlink biru bergaris bawah ke paragraf."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    part = par.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )

    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), r_id)

    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")

    if bold:
        rpr.append(OxmlElement("w:b"))
    if italic:
        rpr.append(OxmlElement("w:i"))

    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    rpr.append(color)

    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    rpr.append(underline)

    run.append(rpr)

    text = OxmlElement("w:t")
    text.text = label
    text.set(qn("xml:space"), "preserve")
    run.append(text)

    link.append(run)
    par._p.append(link)


def _add_text_run(par, text, bold=False, italic=False):
    if not text:
        return
    run = par.add_run(text)
    if bold:
        run.bold = True
    if italic:
        run.italic = True


def _add_plain(par, text, stats, bold, italic):
    """Tulis potongan tanpa penekanan; tautan tetap dikenali di dalamnya."""
    pos = 0
    for m in LINK_INLINE.finditer(text):
        if m.start() > pos:
            _add_text_run(par, text[pos:m.start()], bold, italic)
        label, url = m.group(1), m.group(2)
        try:
            add_hyperlink(par, url, label, bold=bold, italic=italic)
            if stats is not None:
                stats["link"] = stats.get("link", 0) + 1
        except Exception:
            # URL tidak sah: tulis sebagai teks agar tidak hilang diam-diam
            _add_text_run(par, label + " (" + url + ")", bold, italic)
            if stats is not None:
                stats["link_failed"] = stats.get("link_failed", 0) + 1
        pos = m.end()
    if pos < len(text):
        _add_text_run(par, text[pos:], bold, italic)


def _add_emphasis(par, text, stats, bold=False, italic=False):
    pos = 0
    for m in EMPHASIS.finditer(text):
        if m.start() > pos:
            _add_plain(par, text[pos:m.start()], stats, bold, italic)
        if m.group("bold") is not None:
            inner = m.group("bold")
            _add_emphasis(par, inner[2:-2], stats, True, italic)
        else:
            inner = m.group("italic")
            _add_emphasis(par, inner[1:-1], stats, bold, True)
        pos = m.end()
    if pos < len(text):
        _add_plain(par, text[pos:], stats, bold, italic)


def add_runs(par, text, stats=None):
    """Tulis teks ke paragraf, menangani **tebal**, *miring*, dan [tautan](url)."""
    _add_emphasis(par, text, stats)


def has_unescaped_pipe(line):
    return bool(UNESCAPED_PIPE.search(line))


def split_row(line):
    """Pecah baris tabel pada pipa yang tidak di-escape; \\| menjadi |."""
    parts = UNESCAPED_PIPE.split(line.strip())
    if parts and not parts[0].strip():
        parts = parts[1:]
    if parts and not parts[-1].strip():
        parts = parts[:-1]
    return [p.replace("\\|", "|").strip() for p in parts]


def looks_like_row(line):
    """Baris yang tampak seperti baris tabel GFM, berawalan pipa atau tidak.

    Baris yang dibuka atau ditutup pipa selalu dihitung sebagai calon baris
    tabel. Baris tanpa pipa di tepi hanya dihitung bila memuat sedikitnya dua
    pipa pemisah, sehingga kalimat biasa yang kebetulan memuat satu pipa di
    tengah tetap dibaca sebagai paragraf dan tidak menjadi peringatan.
    """
    s = line.strip()
    if not s or HEADING.match(line) or RULE.match(line) or TABLE_SEP.match(line):
        return False
    pipes = len(UNESCAPED_PIPE.findall(s))
    if pipes == 0:
        return False
    if s.startswith("|") or s.endswith("|"):
        return True
    return pipes >= 2


def is_table_start(lines, idx):
    if idx + 1 >= len(lines):
        return False
    head, sep = lines[idx], lines[idx + 1]
    if HEADING.match(head) or RULE.match(head):
        return False
    if not has_unescaped_pipe(head):
        return False
    return bool(TABLE_SEP.match(sep)) and has_unescaped_pipe(sep)


def strip_frontmatter(md: str) -> str:
    """Buang frontmatter YAML di awal berkas agar tidak menjadi pemisah halaman."""
    lines = md.splitlines()
    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() in ("---", "..."):
                return "\n".join(lines[idx + 1:]).lstrip("\n")
    return md


def _new_num_id(doc):
    """Buat numId baru yang menunjuk abstractNum gaya List Number.

    Satu numId per daftar membuat penomoran mulai lagi dari 1.
    """
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    numbering = doc.part.numbering_part.element
    nums = numbering.findall(qn("w:num"))
    used = [int(n.get(qn("w:numId"))) for n in nums if n.get(qn("w:numId"))]
    new_id = (max(used) + 1) if used else 1

    abstract_id = None
    try:
        style = doc.styles["List Number"]
    except KeyError:
        style = None
    if style is not None:
        ppr = style.element.find(qn("w:pPr"))
        num_pr = ppr.find(qn("w:numPr")) if ppr is not None else None
        num_id_el = num_pr.find(qn("w:numId")) if num_pr is not None else None
        ref = num_id_el.get(qn("w:val")) if num_id_el is not None else None
        if ref is not None:
            for n in nums:
                if n.get(qn("w:numId")) == ref:
                    abstract = n.find(qn("w:abstractNumId"))
                    if abstract is not None:
                        abstract_id = abstract.get(qn("w:val"))
    if abstract_id is None:
        abstracts = numbering.findall(qn("w:abstractNum"))
        if abstracts:
            abstract_id = abstracts[0].get(qn("w:abstractNumId"))
    if abstract_id is None:
        return None

    num = OxmlElement("w:num")
    num.set(qn("w:numId"), str(new_id))
    abstract_el = OxmlElement("w:abstractNumId")
    abstract_el.set(qn("w:val"), abstract_id)
    num.append(abstract_el)

    override = OxmlElement("w:lvlOverride")
    override.set(qn("w:ilvl"), "0")
    start = OxmlElement("w:startOverride")
    start.set(qn("w:val"), "1")
    override.append(start)
    num.append(override)

    numbering.append(num)
    return new_id


def _apply_num(par, num_id, ilvl=0):
    if num_id is None:
        return
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    ppr = par._p.get_or_add_pPr()
    num_pr = ppr.get_or_add_numPr()
    num_id_el = num_pr.find(qn("w:numId"))
    if num_id_el is None:
        num_id_el = OxmlElement("w:numId")
        num_pr.append(num_id_el)
    ilvl_el = num_pr.find(qn("w:ilvl"))
    if ilvl_el is None:
        ilvl_el = OxmlElement("w:ilvl")
        num_pr.insert(0, ilvl_el)
    ilvl_el.set(qn("w:val"), str(ilvl))
    num_id_el.set(qn("w:val"), str(num_id))


def convert(md: str, out_path: str, title: str) -> dict:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    md = strip_frontmatter(md)
    lines = md.splitlines()

    doc = Document()
    stats = {"heading": 0, "paragraph": 0, "bullet": 0, "ordered": 0,
             "table": 0, "table_row": 0, "page_break": 0, "unparsed_table": 0,
             "link": 0, "link_failed": 0}

    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(1.7)
    sec.right_margin = Cm(1.7)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    lead = footer.add_run(title + "  |  halaman ")
    lead.font.size = Pt(8)
    field_run = footer.add_run()
    field_run.font.size = Pt(8)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    field_run._r.append(begin)
    field_run._r.append(instr)
    field_run._r.append(end)

    row_candidates = sum(1 for ln in lines if looks_like_row(ln))
    rows_consumed = 0

    ordered_num_id = None
    last_ordered = False
    i = 0
    while i < len(lines):
        raw = lines[i].rstrip()
        if not raw.strip():
            i += 1
            continue

        m = HEADING.match(raw)
        if m:
            h = doc.add_heading(level=min(len(m.group(1)), 4))
            add_runs(h, m.group(2).strip(), stats)
            stats["heading"] += 1
            last_ordered = False
            i += 1
            continue

        if RULE.match(raw):
            doc.add_page_break()
            stats["page_break"] += 1
            last_ordered = False
            i += 1
            continue

        if is_table_start(lines, i):
            header = split_row(raw)
            i += 2
            body = []
            while (
                i < len(lines)
                and lines[i].strip()
                and has_unescaped_pipe(lines[i])
                and not HEADING.match(lines[i])
                and not RULE.match(lines[i])
            ):
                body.append(split_row(lines[i]))
                i += 1
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Table Grid"
            for c, text in enumerate(header):
                cell = table.rows[0].cells[c]
                cell.text = ""
                add_runs(cell.paragraphs[0], text, stats)
                for run in cell.paragraphs[0].runs:
                    run.bold = True
            for row in body:
                cells = table.add_row().cells
                for c in range(min(len(row), len(header))):
                    cells[c].text = ""
                    add_runs(cells[c].paragraphs[0], row[c], stats)
            stats["table"] += 1
            stats["table_row"] += len(body)
            rows_consumed += 1 + len(body)
            doc.add_paragraph()
            last_ordered = False
            continue

        mb = BULLET.match(raw)
        if mb:
            add_runs(doc.add_paragraph(style="List Bullet"), mb.group(1).strip(), stats)
            stats["bullet"] += 1
            last_ordered = False
            i += 1
            continue

        mo = ORDERED.match(raw)
        if mo:
            if not last_ordered:
                ordered_num_id = _new_num_id(doc)
            par = doc.add_paragraph(style="List Number")
            add_runs(par, mo.group(1).strip(), stats)
            _apply_num(par, ordered_num_id)
            stats["ordered"] += 1
            last_ordered = True
            i += 1
            continue

        buf = [raw.strip()]
        i += 1
        while i < len(lines):
            nxt = lines[i]
            if not nxt.strip():
                i += 1
                break
            if (
                HEADING.match(nxt)
                or BULLET.match(nxt)
                or ORDERED.match(nxt)
                or RULE.match(nxt)
                or is_table_start(lines, i)
            ):
                break
            buf.append(nxt.strip())
            i += 1
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_runs(par, " ".join(buf), stats)
        stats["paragraph"] += 1
        last_ordered = False

    stats["unparsed_table"] = max(0, row_candidates - rows_consumed)
    doc.save(out_path)
    return stats


def probe() -> int:
    try:
        import docx
    except ImportError:
        print("python-docx: TIDAK TERSEDIA")
        print("Jalankan lewat uv: uv run --with python-docx python <skrip> ...")
        return 1
    version = getattr(docx, "__version__", "tidak diketahui")
    print("python-docx: " + str(version))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Markdown policy brief -> .docx")
    ap.add_argument("--in", dest="src", help="berkas Markdown masukan")
    ap.add_argument("--out", dest="out", help="berkas .docx keluaran")
    ap.add_argument("--title", default=None, help="teks footer (default: nama berkas)")
    ap.add_argument("--probe", action="store_true", help="periksa ketergantungan lalu keluar")
    args = ap.parse_args()

    if args.probe:
        return probe()

    if not args.src or not args.out:
        ap.error("--in dan --out wajib, kecuali dengan --probe")
        return 2

    if probe() != 0:
        return 2

    from pathlib import Path

    src = Path(args.src)
    if not src.is_file():
        print("berkas tidak ditemukan: " + str(src), file=sys.stderr)
        return 2

    out = Path(args.out)
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print("folder tujuan tidak dapat dibuat: " + str(out.parent), file=sys.stderr)
        print("  " + str(exc), file=sys.stderr)
        return 2

    md = src.read_text(encoding="utf-8-sig")
    title = args.title or src.stem.replace("-", " ").replace("_", " ").title()
    try:
        stats = convert(md, str(out), title)
    except PermissionError:
        print("berkas tujuan tidak dapat ditulis: " + str(out), file=sys.stderr)
        print("  Kemungkinan berkas itu sedang dibuka di Word. Tutup berkas tersebut, lalu jalankan ulang.",
              file=sys.stderr)
        return 2

    print("selesai: " + str(out))
    print("  heading         : %d" % stats["heading"])
    print("  paragraf        : %d" % stats["paragraph"])
    print("  butir           : %d" % stats["bullet"])
    print("  bernomor        : %d" % stats["ordered"])
    print("  tabel           : %d (%d baris)" % (stats["table"], stats["table_row"]))
    print("  pemisah halaman : %d" % stats["page_break"])
    print("  tautan          : %d" % stats["link"])
    if stats.get("link_failed"):
        print("  PERINGATAN: %d tautan gagal dibuat dan ditulis sebagai teks." % stats["link_failed"], file=sys.stderr)
    if stats["unparsed_table"]:
        print("  PERINGATAN: %d baris berpipa tidak terbaca sebagai tabel; periksa pipa dan baris pemisahnya."
              % stats["unparsed_table"], file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
