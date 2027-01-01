"""Build a printable, cut-out-card study sheet (.docx) from a JSON spec.

Usage (from the repo root, with the tools venv active):
    python tools/study_sheets/build_sheet.py study-sheets/specs/<name>.json

The .docx is written next to the specs folder: study-sheets/<name>.docx
Every font in the document and in the diagrams is 12 pt or larger.
See tools/study_sheets/SCHEMA.md for the spec format.
"""
import hashlib
import json
import logging
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

# ---------------------------------------------------------------- style
MIN_PT = 12
BODY_PT, HEAD_PT, SECTION_PT, TITLE_PT = 12, 12, 16, 22
FONT, MONO = "Calibri", "Consolas"
NAVY = "1F2A44"
INK, QUIET, COMMENT = RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x55, 0x55, 0x55), RGBColor(0x2E, 0x7D, 0x32)
LANG = {  # header color for code cards and language chips
    "python": "2F6EA8", "kotlin": "7B4FD6", "compose": "2E7D32",
    "java": "B5651D", "bash": "444444", "yaml": "6A1B9A", "json": "444444", "xml": "8A5A00",
}
TINT = {"analogy": "FFF8E7", "notes": "FFFBEF", "connect": "E8F3F1", "definition": None}
PAGE_W, MARGIN = 8.5, 0.5
FULL_W = PAGE_W - 2 * MARGIN          # 7.5 in
HALF_W = (FULL_W - 0.15) / 2          # two cards side by side
PAD = 0.12                            # card inner padding (in)

assert min(BODY_PT, HEAD_PT, SECTION_PT, TITLE_PT) >= MIN_PT


# ---------------------------------------------------------------- xml helpers
def _shade(el, fill):
    pr = el.get_or_add_tcPr() if hasattr(el, "get_or_add_tcPr") else el
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    pr.append(shd)


def _borders(table, style="dashed", color="7A7A7A", size=12, inner=False):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        is_inner = edge.startswith("inside")
        if is_inner and not inner:
            e.set(qn("w:val"), "nil")
        else:
            e.set(qn("w:val"), "single" if is_inner else style)
            e.set(qn("w:sz"), str(4 if is_inner else size)); e.set(qn("w:space"), "0")
            e.set(qn("w:color"), "BBBBBB" if is_inner else color)
        b.append(e)
    tblPr.append(b)


def _no_borders(table):
    _borders(table, style="nil")
    for e in table._tbl.tblPr.find(qn("w:tblBorders")):
        e.set(qn("w:val"), "nil")


def _fixed(table, widths_in, cant_split=True):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tblPr = table._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    w = OxmlElement("w:tblW"); w.set(qn("w:w"), str(int(sum(widths_in) * 1440))); w.set(qn("w:type"), "dxa"); tblPr.append(w)
    grid = table._tbl.tblGrid
    for gc, wi in zip(grid.findall(qn("w:gridCol")), widths_in):
        gc.set(qn("w:w"), str(int(wi * 1440)))
    for row in table.rows:
        tr = row._tr.get_or_add_trPr()
        if cant_split:
            tr.append(OxmlElement("w:cantSplit"))
        for cell, wi in zip(row.cells, widths_in):
            cell.width = Inches(wi)


def _margins(cell, top=0.06, bottom=0.06, left=PAD, right=PAD):
    tcPr = cell._tc.get_or_add_tcPr()
    m = OxmlElement("w:tcMar")
    for side, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        e = OxmlElement(f"w:{side}"); e.set(qn("w:w"), str(int(v * 1440))); e.set(qn("w:type"), "dxa"); m.append(e)
    tcPr.append(m)


def _para(container, space_after=3, keep_next=False, align=None):
    p = container.add_paragraph()
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(space_after), 1.0
    pf.keep_with_next = keep_next
    if align is not None:
        p.alignment = align
    return p


def _first_para(cell):
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3); p.paragraph_format.space_before = Pt(0)
    return p


def rich(p, text, size=BODY_PT, color=INK, bold=False, italic=False):
    """Add text with **bold**, *italic* and `code` markup."""
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)", text):
        if not part:
            continue
        b, i, f = bold, italic, FONT
        if part.startswith("**"): part, b = part[2:-2], True
        elif part.startswith("`"): part, f = part[1:-1], MONO
        elif part.startswith("*"): part, i = part[1:-1], True
        r = p.add_run(part)
        r.font.name, r.font.size, r.font.bold, r.font.italic = f, Pt(size), b, i
        r.font.color.rgb = color
        r._element.rPr.rFonts.set(qn("w:eastAsia"), f)
    return p


# ---------------------------------------------------------------- card shell
def _cell_borders(cell, top=True, bottom=True, left=True, right=True, style="dashed"):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for edge, on in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement(f"w:{edge}")
        if on:
            e.set(qn("w:val"), style); e.set(qn("w:sz"), "12"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "7A7A7A")
        else:
            e.set(qn("w:val"), "nil")
        b.append(e)
    tcPr.append(b)


def card_cells(container, widths):
    """Build a row of cut-out cards in ONE table (header row + body row).
    widths like [7.5] for one card or [w, gap, w] for a pair. Returns [(head, body), ...]."""
    t = container.add_table(rows=2, cols=len(widths))
    _no_borders(t)
    _fixed(t, widths)
    out = []
    for i in range(0, len(widths), 2):          # even columns are cards, odd columns are gaps
        head, body = t.rows[0].cells[i], t.rows[1].cells[i]
        _cell_borders(head, bottom=False); _cell_borders(body, top=False)
        _margins(head, 0.05, 0.05); _margins(body, 0.08, 0.06)
        out.append((head, body))
    for i in range(1, len(widths), 2):
        for r in (0, 1):
            g = t.rows[r].cells[i]; _margins(g, 0, 0, 0, 0)
            _cell_borders(g, False, False, False, False)
            _tiny(g.paragraphs[0])
    return out


def card(cells, title, header_fill=NAVY, body_fill=None, subtitle=None):
    head, body = cells
    _shade(head._tc.get_or_add_tcPr(), header_fill)
    p = _first_para(head); p.paragraph_format.keep_with_next = True
    rich(p, title.upper(), HEAD_PT, RGBColor(0xFF, 0xFF, 0xFF), bold=True)
    if subtitle:
        rich(p, "  —  " + subtitle, HEAD_PT, RGBColor(0xFF, 0xFF, 0xFF))
    if body_fill:
        _shade(body._tc.get_or_add_tcPr(), body_fill)
    return body


def _tiny(p):
    f = p.paragraph_format
    f.space_before = f.space_after = Pt(0); f.line_spacing = Pt(2)


def mini_table(cell, header, rows, widths, fill="F2F2F2"):
    lead = cell.paragraphs[0] if len(cell.paragraphs) == 1 and not cell.paragraphs[0].runs else None
    t = cell.add_table(rows=1 + len(rows), cols=len(header))
    if lead is not None:          # table is the first thing in the card: drop the empty line above it
        lead._element.getparent().remove(lead._element)
    _tiny(cell.add_paragraph())   # a cell must end with a paragraph; keep it tiny
    _borders(t, style="single", color="BBBBBB", size=4, inner=True)
    _fixed(t, widths)
    for r, values in enumerate([header] + rows):
        for c, v in enumerate(values):
            ce = t.rows[r].cells[c]
            _margins(ce, 0.03, 0.03, 0.06, 0.06)
            if r == 0: _shade(ce._tc.get_or_add_tcPr(), fill)
            rich(_first_para(ce), v, BODY_PT, bold=(r == 0 or c == 0))
    return t


def bullets(cell, items, first=False):
    for i, it in enumerate(items):
        p = _first_para(cell) if (first and i == 0) else _para(cell)
        p.paragraph_format.left_indent = Inches(0.22)
        p.paragraph_format.first_line_indent = Inches(-0.18)
        rich(p, "•  ", BODY_PT)
        rich(p, it, BODY_PT)


def code_lines(cell, lines):
    for i, line in enumerate(lines):
        p = _first_para(cell) if i == 0 else _para(cell, space_after=0)
        p.paragraph_format.space_after = Pt(0)
        m = re.search(r"(\s#\s|\s//\s|^\s*#|^\s*//)", line)
        code, comment = (line[: m.start()], line[m.start():]) if m else (line, "")
        for txt, color, it in ((code, INK, False), (comment, COMMENT, True)):
            if txt:
                r = p.add_run(txt.replace(" ", "\u00a0"))
                r.font.name, r.font.size, r.font.italic = MONO, Pt(BODY_PT), it
                r.font.color.rgb = color
                r._element.rPr.rFonts.set(qn("w:eastAsia"), MONO)


# ---------------------------------------------------------------- diagrams
def render_diagram(spec, width_in, out_png):
    import matplotlib
    matplotlib.use("Agg")
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    plt.rcParams["font.family"] = ["Calibri", "Carlito", "Arial", "Helvetica", "DejaVu Sans"]
    W, H = width_in, float(spec.get("height", 2.4))
    fig = plt.figure(figsize=(W, H), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    roles = {"core": ("#E0F2EF", "#2A9D8F"), "user": ("#ECEAF8", "#6C5CE7"),
             "error": ("#FDECEC", "#C62828"), None: ("#F4F1EA", "#8A8170")}
    boxes = {}
    for n in spec["nodes"]:
        w, h = float(n.get("w", 1.6)), float(n.get("h", 0.7))
        cx, cy = float(n["x"]) * W, (1 - float(n["y"])) * H
        face, edge = roles.get(n.get("role"), roles[None])
        box = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                             fc=face, ec=edge, lw=1.6)
        ax.add_patch(box); boxes[n["id"]] = box
        if n.get("sub"):
            ax.text(cx, cy + 0.1, n["label"], ha="center", va="center", fontsize=MIN_PT, weight="bold", color="#1A1A1A")
            ax.text(cx, cy - 0.13, n["sub"], ha="center", va="center", fontsize=MIN_PT, style="italic", color="#555555")
        else:
            ax.text(cx, cy, n["label"], ha="center", va="center", fontsize=MIN_PT, weight="bold", color="#1A1A1A")
    for e in spec.get("edges", []):
        a, b = boxes[e["from"]], boxes[e["to"]]
        pa = (a.get_x() + a.get_width() / 2, a.get_y() + a.get_height() / 2)
        pb = (b.get_x() + b.get_width() / 2, b.get_y() + b.get_height() / 2)
        col = "#C62828" if e.get("role") == "error" else "#555555"
        arr = FancyArrowPatch(pa, pb, patchA=a, patchB=b, arrowstyle="<|-|>" if e.get("both") else "-|>",
                              mutation_scale=16, lw=1.6, color=col,
                              linestyle="--" if e.get("style") == "dashed" else "-",
                              connectionstyle=f"arc3,rad={e.get('bend', 0)}")
        ax.add_patch(arr)
        if e.get("label"):
            mx, my = (pa[0] + pb[0]) / 2 + float(e.get("dx", 0)), (pa[1] + pb[1]) / 2 + float(e.get("dy", 0.18))
            ax.text(mx, my, e["label"], ha="center", va="center", fontsize=MIN_PT, color=col,
                    bbox=dict(fc="white", ec="none", pad=1.5))
    fig.savefig(out_png, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------- card types
def add_card(cells, c, width, build_dir):
    t = c["type"]
    inner = width - 2 * PAD - 0.02
    if t == "definition":
        body = card(cells, c.get("title", "Definition"))
        rich(_first_para(body), c["text"])
    elif t == "keywords":
        body = card(cells, c.get("title", "Key words"))
        mini_table(body, ["Word", "What it means"], c["rows"], [inner * 0.34, inner * 0.66])
    elif t == "analogy":
        body = card(cells, "Analogy", body_fill=TINT["analogy"], subtitle=c["name"])
        rich(_first_para(body), c["text"])
        if c.get("mapping"):
            split = 0.38 if width < 5 else 0.42
            mini_table(body, ["In the analogy…", "…in the code"], c["mapping"], [inner * split, inner * (1 - split)])
    elif t == "notes":
        body = card(cells, c.get("title", "Key notes"), body_fill=TINT["notes"])
        bullets(body, c["bullets"], first=True)
    elif t == "connect":
        body = card(cells, c.get("title", "Book definition ↔ my code"), body_fill=TINT["connect"])
        if c.get("intro"):
            rich(_first_para(body), c["intro"])
        mini_table(body, c.get("header", ["Book term", "Where it is in KeepUp"]), c["rows"], [inner * 0.36, inner * 0.64])
    elif t == "comparison":
        body = card(cells, "Comparison", subtitle=c["title"])
        n = len(c["columns"]); first = inner * 0.26
        mini_table(body, c["columns"], c["rows"], [first] + [(inner - first) / (n - 1)] * (n - 1))
    elif t == "code":
        lang = c["lang"]
        body = card(cells, lang, header_fill=LANG.get(lang.lower().split()[0], "444444"),
                    body_fill="F6F8FA", subtitle=c.get("title"))
        code_lines(body, c["code"].rstrip("\n").split("\n"))
        if c.get("source"):
            src = f"From KeepUp: `{c['source']}`" + (f", lines {c['lines']}" if c.get("lines") else "")
            p = _para(body); p.paragraph_format.space_before = Pt(4)
            rich(p, src, BODY_PT, QUIET, italic=True)
        for note in c.get("callouts", []):
            p = _para(body); p.paragraph_format.space_before = Pt(4)
            rich(p, "→ " + note, BODY_PT)
    elif t == "diagram":
        body = card(cells, c.get("title", "Diagram"))
        if c.get("analogy"):
            rich(_first_para(body), "**Analogy:** *" + c["analogy"] + "*")
        png = build_dir / f"diagram_{hashlib.md5(json.dumps(c, sort_keys=True).encode()).hexdigest()[:10]}.png"
        render_diagram(c, inner, png)
        p = _para(body) if c.get("analogy") else _first_para(body)
        p.add_run().add_picture(str(png), width=Inches(inner))
        if c.get("caption"):
            rich(_para(body), "**Connecting it back:** " + c["caption"])
    else:
        raise ValueError(f"Unknown card type: {t}")


def gap(doc, pts=6):
    p = doc.add_paragraph(); f = p.paragraph_format
    f.space_before = f.space_after = Pt(0); f.line_spacing = Pt(pts)
    r = p.add_run(""); r.font.size = Pt(MIN_PT)


def build(spec_path):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text())
    out_dir = spec_path.parent.parent
    build_dir = out_dir / ".build"; build_dir.mkdir(exist_ok=True)

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(PAGE_W), Inches(11)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(MARGIN))
    st = doc.styles["Normal"]; st.font.name, st.font.size = FONT, Pt(BODY_PT)

    p = _para(doc, 2, align=WD_ALIGN_PARAGRAPH.CENTER)
    rich(p, spec["title"], TITLE_PT, RGBColor(0x1F, 0x2A, 0x44), bold=True)
    if spec.get("subtitle"):
        rich(_para(doc, 2, align=WD_ALIGN_PARAGRAPH.CENTER), spec["subtitle"], BODY_PT, QUIET, italic=True)
    meta = " · ".join(x for x in (spec.get("stage"), spec.get("date")) if x)
    if meta or spec.get("note"):
        rich(_para(doc, 6, align=WD_ALIGN_PARAGRAPH.CENTER),
             "✂ Cut along the dashed lines.  " + meta + ("  " + spec["note"] if spec.get("note") else ""),
             BODY_PT, QUIET, italic=True)

    for i, s in enumerate(spec["sections"], 1):
        p = _para(doc, 4, keep_next=True)
        p.paragraph_format.space_before = Pt(6)
        rich(p, f"{i}.  {s['heading']}", SECTION_PT, RGBColor(0x1F, 0x2A, 0x44), bold=True)
        if s.get("tag"):
            rich(p, "   " + s["tag"], BODY_PT, QUIET, italic=True)
        for c in s["cards"]:
            if c["type"] == "pair":
                pair = card_cells(doc, [HALF_W, FULL_W - 2 * HALF_W, HALF_W])
                for cells, sub in zip(pair, c["cards"]):
                    add_card(cells, sub, HALF_W, build_dir)
            else:
                add_card(card_cells(doc, [FULL_W])[0], c, FULL_W, build_dir)
            gap(doc)

    out = out_dir / (spec_path.stem + ".docx")
    doc.save(out)
    print(f"Wrote {out}")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python tools/study_sheets/build_sheet.py study-sheets/specs/<name>.json")
    build(sys.argv[1])
