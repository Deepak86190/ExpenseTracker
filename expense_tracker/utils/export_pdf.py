from fpdf import FPDF

def export_to_pdf(expenses):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for e in expenses:
        pdf.cell(200, 10, txt=f"{e['name']} - ₹{e['amount']} ({e['category']})", ln=True)

    path = "expenses.pdf"
    pdf.output(path)
    return path
