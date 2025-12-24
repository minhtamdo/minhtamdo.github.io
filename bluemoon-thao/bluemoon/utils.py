from io import BytesIO
from django.core.mail import EmailMessage
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_RIGHT
from django.utils.timezone import localtime
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from django.conf import settings
import os

from core.models import Payment

FONT_PATH = os.path.join(settings.BASE_DIR, 'fonts', 'DejaVuSans.ttf')

pdfmetrics.registerFont(TTFont('DejaVu', FONT_PATH))

# =========================
# PDF GENERATOR
# =========================
def generate_invoice_pdf(payment: Payment) -> bytes:
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # --- Header ---
    c.setFont("DejaVu", 18)
    c.drawString(30 * mm, height - 30 * mm, "HÓA ĐƠN THANH TOÁN")

    c.setFont("DejaVu", 10)
    c.drawString(30 * mm, height - 38 * mm, f"Mã hóa đơn: {payment.id}")
    c.drawString(30 * mm, height - 44 * mm, f"Ngày thanh toán: {payment.paid_at.strftime('%d/%m/%Y %H:%M')}")

    # --- Household info ---
    c.setFont("DejaVu", 12)
    c.drawString(30 * mm, height - 60 * mm, "Thông tin hộ gia đình")

    c.setFont("DejaVu", 11)
    c.drawString(30 * mm, height - 68 * mm, f"Số hộ: {payment.household.household_number}")
    c.drawString(30 * mm, height - 74 * mm, f"Địa chỉ: {payment.household.address}")
    c.drawString(30 * mm, height - 80 * mm, f"Email: {payment.household.email}")

    # --- Fee info ---
    c.setFont("DejaVu", 12)
    c.drawString(30 * mm, height - 96 * mm, "Thông tin khoản phí")

    c.setFont("DejaVu", 11)
    c.drawString(30 * mm, height - 104 * mm, f"Tên phí: {payment.fee.title}")
    c.drawString(30 * mm, height - 110 * mm, f"Loại phí: {payment.fee.type}")
    c.drawString(30 * mm, height - 116 * mm, f"Hạn đóng: {payment.fee.due_date.strftime('%d/%m/%Y')}")

    # --- Amount ---
    c.setFont("DejaVu", 14)
    c.drawString(30 * mm, height - 135 * mm, f"Số tiền thanh toán: {payment.fee.amount:,.2f} USD")

    # --- Footer ---
    c.setFont("DejaVu", 9)
    c.drawString(
        30 * mm,
        30 * mm,
        "Hóa đơn được tạo tự động từ hệ thống quản lý chung cư."
    )

    c.showPage()
    c.save()

    pdf = buffer.getvalue()
    buffer.close()
    return pdf


# =========================
# EMAIL SENDER
# =========================
def send_invoice_email(payment_id: str):
    try:
        payment = Payment.objects.select_related('fee', 'household').get(id=payment_id)
    except Payment.DoesNotExist:
        return

    household = payment.household
    if not household.email:
        return

    # --- Email subject ---
    subject = f"Hóa đơn thanh toán phí - Mã {payment.id}"

    # --- Email body (HTML-like text) ---
    body = f"""
Kính gửi hộ gia đình {household.household_number},

Chúng tôi xác nhận Quý hộ đã thanh toán thành công khoản phí sau:

-----------------------------------------
MÃ HÓA ĐƠN: {payment.id}
Khoản phí : {payment.fee.title}
Số tiền   : {payment.fee.amount:,.2f} USD
Hình thức : Thanh toán thẻ (Stripe)
Thời gian : {payment.paid_at.strftime('%d/%m/%Y %H:%M')}
-----------------------------------------

Hóa đơn chi tiết được đính kèm trong email này (file PDF).

Xin cảm ơn Quý cư dân đã thực hiện nghĩa vụ tài chính đúng hạn.

Mãi yêu Quý cư dân,
Ban Quản Lý Chung Cư
"""

    email = EmailMessage(
        subject=subject,
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[household.email],
    )

    # --- Attach PDF ---
    pdf_content = generate_invoice_pdf(payment)
    email.attach(
        filename=f"hoa_don_{payment.id}.pdf",
        content=pdf_content,
        mimetype="application/pdf"
    )

    email.send(fail_silently=False)
