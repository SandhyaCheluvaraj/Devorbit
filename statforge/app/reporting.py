import csv
import io
import json
import textwrap

from openpyxl import Workbook
from reportlab.pdfgen.canvas import Canvas


def generate(run, fmt):
    out = io.BytesIO()
    result = run["result"]
    rows = result.get("rows", [])
    entries = [["StatForge", run["params"]["method"]]]
    for k, v in {**run, **result}.items():
        if k in ("result", "rows"):
            continue
        entries.append([k, json.dumps(v, ensure_ascii=False)])
    if rows:
        entries.extend([list(rows[0]), *[list(r.values()) for r in rows]])

    def safe(x):
        if isinstance(x, (float, int)):
            return x
        x = str(x)
        return "'" + x if x.lstrip().startswith(("=", "+", "-", "@")) else x

    if fmt == "csv":
        buf = io.StringIO()
        csv.writer(buf).writerows([safe(x) for x in r] for r in entries)
        return buf.getvalue().encode("utf-8-sig")
    if fmt == "xlsx":
        book = Workbook()
        for row in entries:
            book.active.append([safe(x) for x in row])
        book.save(out)
    else:
        pdf = Canvas(out, pagesize=(612, 792))
        y = 750
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(35, y, "StatForge  /  " + run["params"]["method"])
        y -= 30
        if len(rows) > 1:
            key = next(
                (
                    k
                    for k in rows[0]
                    if all(isinstance(r[k], (float, int)) for r in rows)
                ),
                None,
            )
            if key:
                vals = [r[key] for r in rows[:30]]
                base = min(0, min(vals))
                span = max(0, max(vals)) - base or 1
                pdf.setFont("Helvetica", 10)
                pdf.drawString(35, y, key + " by output row (first 30)")
                y -= 90
                pdf.setFillColorRGB(0.1, 0.35, 0.6)
                for i, v in enumerate(vals):
                    pdf.rect(
                        35 + i * 17,
                        y - base * 80 / span,
                        13,
                        v * 80 / span,
                        fill=1,
                        stroke=0,
                    )
                y -= 20
        pdf.setFillColorRGB(0, 0, 0)
        for row in entries:
            for line in textwrap.wrap(" | ".join(map(str, row)), 108):
                if y < 35:
                    pdf.showPage()
                    y = 750
                pdf.setFont("Courier", 8)
                pdf.drawString(35, y, line)
                y -= 11
        pdf.save()
    return out.getvalue()
