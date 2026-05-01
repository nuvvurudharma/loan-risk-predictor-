def emi(p, t):
    if t == 0:
        return 0
    return p / t


from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from datetime import datetime
import os

def generate_pdf(data, filename="report.pdf"):

    doc = SimpleDocTemplate(filename)
    styles = getSampleStyleSheet()
    content = []

    # 🎯 Custom styles
    company_style = ParagraphStyle(
        'company',
        parent=styles['Title'],
        textColor=colors.darkblue,
        fontSize=22
    )

    subtitle_style = ParagraphStyle(
        'subtitle',
        parent=styles['Normal'],
        textColor=colors.grey,
        fontSize=12
    )

    # 🏦 Logo (optional)
    logo_path = os.path.join(os.getcwd(), "logo.png")
    if os.path.exists(logo_path):
        content.append(Image(logo_path, width=80, height=40))

    # 🏢 Header
    content.append(Paragraph("M&M Loan Predictor", company_style))
    content.append(Paragraph("Smart Loan Intelligence", subtitle_style))
    content.append(Spacer(1, 10))

    # 📅 Date
    content.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        styles["Normal"]
    ))
    content.append(Spacer(1, 10))

    content.append(Paragraph("__________________________________", styles["Normal"]))
    content.append(Spacer(1, 10))

    # 📄 Title
    content.append(Paragraph("AI Loan Analysis Report", styles["Heading1"]))
    content.append(Spacer(1, 10))

    # 💰 Financial Summary
    content.append(Paragraph("Financial Summary", styles["Heading2"]))
    content.append(Paragraph(f"Income: ₹ {data['income']}", styles["Normal"]))
    content.append(Paragraph(f"Loan: ₹ {data['loan']}", styles["Normal"]))
    content.append(Paragraph(f"EMI: ₹ {round(data['emi'], 2)}", styles["Normal"]))
    content.append(Spacer(1, 10))

    # 👤 Applicant Details
    content.append(Paragraph("Applicant Details", styles["Heading2"]))
    content.append(Paragraph(f"Co-Income: ₹ {data.get('co_income', 0)}", styles["Normal"]))
    content.append(Paragraph(f"Savings: ₹ {data.get('savings', 0)}", styles["Normal"]))
    content.append(Paragraph(f"Dependents: {data.get('dependents', 0)}", styles["Normal"]))
    content.append(Spacer(1, 10))

    # 📊 Credit Profile
    content.append(Paragraph("Credit Profile", styles["Heading2"]))
    content.append(Paragraph(f"CIBIL Score: {data['cibil']}", styles["Normal"]))
    content.append(Spacer(1, 10))

    # 🎯 Risk Score
    content.append(Paragraph("Risk Score", styles["Heading2"]))

    score = data["confidence"]
    filled = int(score // 10)
    empty = 10 - filled
    bar = "🟩" * filled + "⬜" * empty

    content.append(Paragraph(f"{bar} {score:.2f}%", styles["Normal"]))

    if score > 80:
        risk_text, color = "LOW RISK", "green"
    elif score > 50:
        risk_text, color = "MEDIUM RISK", "orange"
    else:
        risk_text, color = "HIGH RISK", "red"

    content.append(Paragraph(
        f"<font color='{color}'><b>{risk_text}</b></font>",
        styles["Normal"]
    ))

    content.append(Spacer(1, 10))

    # 🎯 Decision
    content.append(Paragraph("Decision", styles["Heading2"]))

    decision_color = "green" if data["result"] == "APPROVED" else "red"

    content.append(Paragraph(
        f"<font color='{decision_color}' size=14><b>{data['result']}</b></font>",
        styles["Normal"]
    ))

    content.append(Paragraph(
        f"Confidence: {data['confidence']}%",
        styles["Normal"]
    ))

    content.append(Spacer(1, 15))

    # 📌 Reasons
    content.append(Paragraph("Key Decision Factors", styles["Heading2"]))

    for r in data.get("reasons", []):
        content.append(Paragraph(f"• {r}", styles["Normal"]))

    content.append(Spacer(1, 20))

    # 📝 Footer
    content.append(Paragraph(
        "This is an AI-generated report for reference only.",
        styles["Italic"]
    ))

    doc.build(content)