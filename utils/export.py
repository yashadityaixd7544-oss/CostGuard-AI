from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.units import cm
import time
import io

def clean(text: str) -> str:
    text = str(text)
    text = text.replace("—", "-").replace("→", "->").replace("₹", "Rs")
    text = text.replace("•", "").replace("&", "and")
    text = text.replace("<", "").replace(">", "")
    lines = [line.strip().lstrip("-").strip() for line in text.split("\n") if line.strip()]
    return "  |  ".join(lines)

def generate_pdf(audit_log: list, roi: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "Title", parent=styles["Heading1"],
        fontSize=20, textColor=colors.HexColor("#1a1a2e"),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "Subtitle", parent=styles["Normal"],
        fontSize=10, textColor=colors.grey,
        spaceAfter=16
    )
    section_style = ParagraphStyle(
        "Section", parent=styles["Heading2"],
        fontSize=13, textColor=colors.white,
        backColor=colors.HexColor("#1a1a2e"),
        spaceBefore=12, spaceAfter=8,
        leftIndent=6
    )
    vendor_style = ParagraphStyle(
        "Vendor", parent=styles["Heading3"],
        fontSize=11, textColor=colors.HexColor("#1a1a2e"),
        spaceBefore=10, spaceAfter=4
    )
    label_style = ParagraphStyle(
        "Label", parent=styles["Normal"],
        fontSize=9, textColor=colors.grey,
        spaceAfter=1
    )
    value_style = ParagraphStyle(
        "Value", parent=styles["Normal"],
        fontSize=10, textColor=colors.HexColor("#2d2d2d"),
        spaceAfter=6
    )

    story = []

    # ── Header ──────────────────────────────────────────
    story.append(Paragraph("Cost Leakage Audit Report", title_style))
    story.append(Paragraph(f"Generated: {time.strftime('%d %b %Y, %H:%M')}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a1a2e")))
    story.append(Spacer(1, 0.4*cm))

    # ── ROI Summary ──────────────────────────────────────
    story.append(Paragraph("ROI Summary", section_style))

    roi_data = [
        ["Metric", "Value"],
        ["Monthly Savings", f"Rs {roi['total_monthly']:,.0f}"],
        ["Annual Savings",  f"Rs {roi['total_annual']:,.0f}"],
        ["Leakages Found",  str(len(audit_log))],
    ]
    roi_table = Table(roi_data, colWidths=[8*cm, 8*cm])
    roi_table.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR",      (0, 0), (-1, 0), colors.white),
        ("FONTNAME",       (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, 0), 10),
        ("FONTNAME",       (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",       (0, 1), (-1, -1), 10),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f5f5f5"), colors.white]),
        ("GRID",           (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
        ("PADDING",        (0, 0), (-1, -1), 8),
        ("ALIGN",          (1, 0), (1, -1), "RIGHT"),
    ]))
    story.append(roi_table)
    story.append(Spacer(1, 0.5*cm))

    # ── Leakage Details ──────────────────────────────────
    story.append(Paragraph("Leakage Details", section_style))

    for i, item in enumerate(audit_log, 1):
        # Item title
        story.append(Paragraph(
            f"{i}.  {clean(item['Type'])}  -  {clean(item['Vendor'])}",
            vendor_style
        ))

        # Key metrics table
        meta_data = [
            ["Saving", "Licenses", "Status"],
            [
                f"Rs {item['Saving (Rs)']:,}",
                str(item.get("Licenses", 0)),
                item["Status"]
            ]
        ]
        meta_table = Table(meta_data, colWidths=[5*cm, 4*cm, 7*cm])
        meta_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8e8e8")),
            ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",   (0, 0), (-1, -1), 9),
            ("FONTNAME",   (0, 1), (-1, 1), "Helvetica"),
            ("GRID",       (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
            ("PADDING",    (0, 0), (-1, -1), 6),
        ]))
        story.append(meta_table)
        story.append(Spacer(1, 0.2*cm))

        # Root Cause
        story.append(Paragraph("Root Cause", label_style))
        story.append(Paragraph(clean(item["Root Cause"]), value_style))

        # Recommended Action
        story.append(Paragraph("Recommended Action", label_style))
        story.append(Paragraph(clean(item["Action"]), value_style))

        # Prediction (optional)
        if item.get("Prediction"):
            story.append(Paragraph("Prediction", label_style))
            story.append(Paragraph(clean(item["Prediction"]), value_style))

        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc")))
        story.append(Spacer(1, 0.3*cm))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()