# make_pdf.py
from reportlab.pdfgen import canvas

def create_pdf(path="original.pdf"):
    c = canvas.Canvas(path)
    c.setFont("Helvetica", 12)
    c.drawString(72, 800, "Bài tập an toàn và bảo mật thông tin ")
    c.showPage()
    c.save()
    print("Created:", path)

if __name__ == "__main__":
    create_pdf()