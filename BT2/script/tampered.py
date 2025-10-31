# tamper_pdf_custom_v3.py
# -*- coding: utf-8 -*-
"""
Tạo bản PDF bị sửa đổi nhẹ để kiểm thử tính toàn vẹn chữ ký.
(Chỉ thêm một dòng text overlay, không phá cấu trúc gốc.)
Yêu cầu: pip install pikepdf reportlab
"""

import os
import sys
from datetime import datetime
from pathlib import Path

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from pikepdf import Pdf

# ========================= CẤU HÌNH =========================
SIGNED_PDF = Path(r"D:\BT2\pdf\signed.pdf")        # File PDF đã được ký
TAMPERED_PDF = Path(r"D:\BT2\pdf\tampered.pdf") # File đầu ra sau khi bị chỉnh sửa
OVERLAY_PDF = Path("overlay_temp_v3.pdf")  # File overlay tạm thời
LOG_FILE = Path("tamper_log.txt")       # Log kết quả

# ========================= HÀM HỖ TRỢ =========================

def safe_print(text: str):
    """In ra console (chống lỗi font)"""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("utf-8", errors="ignore").decode("utf-8"))

def log(text: str):
    """Ghi log ra file + in ra console"""
    safe_print(text)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(text + "\n")

# ========================= CHƯƠNG TRÌNH CHÍNH =========================

def main():
    # reset log cũ
    if LOG_FILE.exists():
        LOG_FILE.unlink()

    log("=== BẮT ĐẦU QUÁ TRÌNH TẠO FILE PDF BỊ SỬA ===")
    log(f"🕒 Thời gian thực hiện: {datetime.now()}")
    log(f"📄 File nguồn: {SIGNED_PDF}")
    log(f"📂 File kết quả: {TAMPERED_PDF}")
    log("=" * 65)

    # Kiểm tra file nguồn
    if not SIGNED_PDF.exists():
        log(f"❌ Không tìm thấy file PDF nguồn tại: {SIGNED_PDF}")
        sys.exit(1)

    # Chuẩn bị font
    font_path = Path("C:/Windows/Fonts/arial.ttf")
    font_name = "ArialUnicode"
    if font_path.exists():
        try:
            pdfmetrics.registerFont(TTFont(font_name, str(font_path)))
        except Exception:
            font_name = "Helvetica"
    else:
        font_name = "Helvetica"

    # Lấy kích thước trang đầu để overlay khớp kích thước
    try:
        with Pdf.open(str(SIGNED_PDF)) as base:
            if len(base.pages) == 0:
                log("❌ File PDF không có trang nào để xử lý.")
                sys.exit(1)
            mb = base.pages[0].MediaBox
            llx, lly, urx, ury = [float(x) for x in mb]
            page_w = urx - llx
            page_h = ury - lly
            log(f"🔍 Kích thước trang đầu: {page_w:.0f} x {page_h:.0f} pt")
    except Exception as e:
        log(f"💥 Lỗi khi đọc kích thước PDF: {e}")
        sys.exit(1)

    # Tạo overlay PDF tạm
    try:
        c = canvas.Canvas(str(OVERLAY_PDF), pagesize=(page_w, page_h))
        c.setFont(font_name, 14)
        try:
            c.setFillAlpha(1.0)
        except Exception:
            pass
        c.setFillColorRGB(1, 0, 0)  # màu đỏ cho dễ thấy
        c.drawString(100, page_h - 100, "Đây là vùng nội dung đã được chèn thêm!")
        c.setFont(font_name, 9)
        ts = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        c.drawRightString(page_w - 15*mm, 8*mm, f"Thay đổi lúc: {ts}")
        c.save()
        log(f"✅ Đã tạo file overlay tạm: {OVERLAY_PDF}")
    except Exception as e:
        log(f"💥 Lỗi khi tạo overlay: {e}")
        sys.exit(1)

    # Áp dụng overlay lên từng trang PDF gốc
    try:
        with Pdf.open(str(SIGNED_PDF)) as base, Pdf.open(str(OVERLAY_PDF)) as overlay:
            for i, page in enumerate(base.pages):
                page.add_overlay(overlay.pages[0])
                log(f"   → Đã chèn overlay vào trang {i+1}")
            base.save(str(TAMPERED_PDF))
        log(f"💀 Đã lưu file PDF bị chỉnh sửa: {TAMPERED_PDF}")
    except Exception as e:
        log(f"💥 Lỗi khi ghép overlay: {e}")
        sys.exit(1)

    # Dọn file tạm
    try:
        OVERLAY_PDF.unlink(missing_ok=True)
        log("🧹 Đã xóa file overlay tạm.")
    except Exception:
        pass

    log("\n--- HOÀN THÀNH QUÁ TRÌNH ---")
    log(f"📘 Nhật ký lưu tại: {LOG_FILE.resolve()}")

if __name__ == "__main__":
    main()
