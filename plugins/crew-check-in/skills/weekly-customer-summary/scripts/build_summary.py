#!/usr/bin/env python3
"""Build the weekly customer summary PDF from check-in page data.

Usage: python build_summary.py summary.json out.pdf

summary.json:
{
  "business": "Sky Clean LLC",            # the franchise owner's business name
  "contact": "Maria Lopez · 513-555-0100", # optional, shown in the footer
  "account": "Sample Office",
  "address": "100 Main St, Springfield, OH 45502",
  "week_start": "2026-11-30", "week_end": "2026-12-06",
  "message": "Optional note from the owner to the customer.",
  "visits": [
    {"date": "2026-11-30", "checkIn": "2026-11-30T18:02", "checkOut": "2026-11-30T20:15",
     "note": "optional", "before": ["photos/a.jpg"], "after": ["photos/b.jpg"]}
  ]
}
Photo paths are relative to the JSON file. Times are the local times saved by the page.
"""
import json, os, sys
from datetime import datetime
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image, KeepTogether)
from PIL import Image as PILImage, ImageOps

NAVY, RED, GOLD, INK, MUTED, LINE, SOFT = [colors.HexColor(c) for c in
    ("#002f5d", "#a71930", "#c39e6d", "#212121", "#5a6470", "#dde2e8", "#f3f5f7")]
W, H = letter
M = 0.7 * inch


def dt(s):
    try:
        return datetime.strptime(s[:16], "%Y-%m-%dT%H:%M")
    except Exception:
        return None


def day(s, fmt="%a, %b %-d"):
    try:
        return datetime.strptime(s[:10], "%Y-%m-%d").strftime(fmt)
    except Exception:
        return s or ""


def clock(s):
    d = dt(s or "")
    return d.strftime("%-I:%M %p") if d else "Not recorded"


def onsite(a, b):
    x, y = dt(a or ""), dt(b or "")
    if not x or not y or y < x:
        return ""
    m = int((y - x).total_seconds() // 60)
    return (f"{m // 60}h " if m >= 60 else "") + f"{m % 60}m"


def photo(path, box, tmp):
    """Return a reportlab Image scaled into box x box, honoring phone rotation."""
    im = ImageOps.exif_transpose(PILImage.open(path)).convert("RGB")
    im.thumbnail((900, 900))
    out = os.path.join(tmp, f"p{abs(hash(path))}.jpg")
    im.save(out, "JPEG", quality=82)
    w, h = im.size
    s = min(box / w, box / h)
    return Image(out, w * s, h * s)


def main(src, dst):
    data = json.load(open(src))
    base = os.path.dirname(os.path.abspath(src))
    tmp = os.path.join(base, "_summary_tmp")
    os.makedirs(tmp, exist_ok=True)
    P = lambda name, **k: ParagraphStyle(name, fontName=k.pop("font", "Helvetica"), textColor=k.pop("color", INK), **k)
    body = P("body", fontSize=10.5, leading=14.5)
    small = P("small", fontSize=9, leading=12, color=MUTED)
    h2 = P("h2", font="Helvetica-Bold", fontSize=13, leading=16, color=NAVY, spaceBefore=14, spaceAfter=6)
    cell = P("cell", fontSize=10, leading=13)
    cellb = P("cellb", font="Helvetica-Bold", fontSize=10, leading=13)
    cap = P("cap", font="Helvetica-Bold", fontSize=8.5, leading=11, color=MUTED)

    visits = sorted(data.get("visits") or [], key=lambda v: v.get("date", ""))
    week = f"{day(data.get('week_start', ''), '%B %-d')} to {day(data.get('week_end', ''), '%B %-d, %Y')}"

    def frame(c, doc):
        c.saveState()
        c.setFillColor(NAVY); c.rect(0, H - 1.25 * inch, W, 1.25 * inch, stroke=0, fill=1)
        c.setFillColor(GOLD); c.rect(0, H - 1.25 * inch - 4, W, 4, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#d9c3a3")); c.setFont("Helvetica-Bold", 9)
        c.drawString(M, H - 0.5 * inch, (data.get("business") or "").upper())
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 19)
        c.drawString(M, H - 0.82 * inch, "Weekly service summary")
        c.setFont("Helvetica", 10.5); c.setFillColor(colors.HexColor("#d5dfea"))
        c.drawString(M, H - 1.05 * inch, week)
        c.setFillColor(MUTED); c.setFont("Helvetica", 8.5)
        foot = " · ".join(x for x in (data.get("business"), data.get("contact")) if x)
        c.drawString(M, 0.45 * inch, foot)
        c.drawRightString(W - M, 0.45 * inch, f"Page {doc.page}")
        c.restoreState()

    doc = SimpleDocTemplate(dst, pagesize=letter, leftMargin=M, rightMargin=M,
                            topMargin=1.25 * inch + 22, bottomMargin=0.8 * inch,
                            title=f"Weekly service summary - {data.get('account', '')}",
                            author=data.get("business") or "")
    S = [Paragraph(f"<b>{escape(data.get('account') or '')}</b>", P("acct", font="Helvetica-Bold", fontSize=15, leading=19))]
    if data.get("address"):
        S.append(Paragraph(escape(data["address"]), small))
    if data.get("message"):
        S += [Spacer(1, 10), Paragraph(escape(data["message"]).replace("\n", "<br/>"), body)]

    S.append(Paragraph("Visits this week", h2))
    if visits:
        rows = [[Paragraph(t, cap) for t in ("DAY", "ARRIVED", "LEFT", "TIME ON SITE")]]
        for v in visits:
            rows.append([Paragraph(day(v.get("date", "")), cellb), Paragraph(clock(v.get("checkIn")), cell),
                         Paragraph(clock(v.get("checkOut")), cell), Paragraph(onsite(v.get("checkIn"), v.get("checkOut")) or "-", cell)])
        t = Table(rows, colWidths=[2.0 * inch, 1.7 * inch, 1.7 * inch, 1.7 * inch])
        t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.6, LINE), ("BACKGROUND", (0, 0), (-1, 0), SOFT),
                               ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 6),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        S.append(t)
    else:
        S.append(Paragraph("No visits were recorded this week.", body))

    notes = [v for v in visits if v.get("note")]
    if notes:
        S.append(Paragraph("Notes from the crew", h2))
        for v in notes:
            S.append(Paragraph(f"<b>{day(v['date'])}:</b> {escape(v['note'])}", body))

    box = 1.55 * inch
    shown = False
    for v in visits:
        groups = [(k, [os.path.join(base, p) for p in (v.get(k) or []) if os.path.exists(os.path.join(base, p))])
                  for k in ("before", "after")]
        if not any(g for _, g in groups):
            continue
        if not shown:
            S.append(Paragraph("Before and after", h2)); shown = True
        block = [Paragraph(f"<b>{day(v.get('date', ''), '%A, %B %-d')}</b>", body), Spacer(1, 4)]
        for k, paths in groups:
            if not paths:
                continue
            block.append(Paragraph(k.upper(), cap))
            imgs = [photo(p, box, tmp) for p in paths]
            for i in range(0, len(imgs), 4):
                r = imgs[i:i + 4] + [""] * (4 - len(imgs[i:i + 4]))
                g = Table([r], colWidths=[box + 8] * 4)
                g.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                       ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
                block.append(g)
        block.append(Spacer(1, 8))
        S.append(KeepTogether(block))

    doc.build(S, onFirstPage=frame, onLaterPages=frame)
    print("wrote", dst)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
