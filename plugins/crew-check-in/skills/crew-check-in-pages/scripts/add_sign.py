#!/usr/bin/env python3
"""Put the crew sign (QR code) on a check-in page, so the sign lives with the page.

Usage: python add_sign.py PAGE.html PAGE_LINK [--pdf SIGN.pdf]

Writes the page's own link and a QR code of that link into the page's settings
block (<script type="application/json" id="cfg">, keys "link" and "qr"). After
this runs, publish PAGE.html again to the SAME page. The page then shows a
"Crew sign" tab with the QR code and a Print button, and adding #sign to the
page link opens straight to it.

--pdf also writes a one-page printable sign. Only make it when the owner asks
for a file, or cannot print from the page.

Needs: pip install segno   (and reportlab for --pdf)
"""
import base64, io, json, re, sys

CFG = re.compile(r'(<script type="application/json" id="cfg">)(.*?)(</script>)', re.S)


def main(argv):
    if len(argv) < 3 or not argv[2].startswith("https://"):
        sys.exit(__doc__)
    page, link = argv[1], argv[2].split("#")[0].strip()
    pdf = argv[argv.index("--pdf") + 1] if "--pdf" in argv else None
    import segno

    qr = segno.make(link, error="m")
    buf = io.BytesIO()
    qr.save(buf, kind="svg", scale=8, border=3, dark="#000000", light="#ffffff", xmldecl=False)
    uri = "data:image/svg+xml;base64," + base64.b64encode(buf.getvalue()).decode()

    html = open(page, encoding="utf-8").read()
    m = CFG.search(html)
    if not m:
        sys.exit("No settings block found in " + page)
    cfg = json.loads(m.group(2))
    cfg["link"], cfg["qr"] = link, uri
    out = json.dumps(cfg, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = html[:m.start(2)] + out + html[m.end(2):]
    open(page, "w", encoding="utf-8").write(html)
    print("sign added to", page)

    if pdf:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        W, H = letter
        c = canvas.Canvas(pdf, pagesize=letter)
        c.setTitle("Crew sign - " + str(cfg.get("account", "")))
        c.setFont("Helvetica-Bold", 40); c.drawCentredString(W / 2, H - 120, "Scan to check in")
        c.setFont("Helvetica-Bold", 24); c.drawCentredString(W / 2, H - 165, str(cfg.get("account", ""))[:48])
        if cfg.get("address"):
            c.setFont("Helvetica", 13); c.drawCentredString(W / 2, H - 188, str(cfg["address"])[:80])
        rows = [list(r) for r in qr.matrix_iter(scale=1, border=3)]
        size = 340.0
        cell = size / len(rows)
        x0, y0 = (W - size) / 2, H - 230 - size
        c.setFillColorRGB(0, 0, 0)
        for y, row in enumerate(rows):
            for x, dark in enumerate(row):
                if dark:
                    c.rect(x0 + x * cell, y0 + size - (y + 1) * cell, cell + 0.2, cell + 0.2, stroke=0, fill=1)
        c.setFont("Helvetica", 10); c.drawCentredString(W / 2, y0 - 22, link)
        if cfg.get("business"):
            c.setFont("Helvetica", 11); c.drawCentredString(W / 2, 50, str(cfg["business"]))
        c.save()
        print("wrote", pdf)


if __name__ == "__main__":
    main(sys.argv)
