import re
from fpdf import FPDF


def clean_text(text):
    text = text.encode("latin-1", errors="ignore").decode("latin-1")
    return text


class PDF(FPDF):
    def header(self):
        self.set_font("Arial", "B", 10)
        self.cell(0, 10, "YouTube Article Generator", ln=True)

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def generate_pdf(article, title):
    try:
        pdf = PDF()
        pdf.add_page()

        lines = article.split("\n")

        for line in lines:
            line = clean_text(line)

            if line.startswith("##"):
                pdf.set_font("Arial", "B", 14)
                pdf.ln(4)
                pdf.multi_cell(0, 8, line.replace("##", "").strip())
            else:
                pdf.set_font("Arial", "", 11)
                pdf.multi_cell(0, 6, line)

        pdf_bytes = pdf.output(dest="S").encode("latin-1")
        return pdf_bytes, None

    except Exception as e:
        return b"", str(e)