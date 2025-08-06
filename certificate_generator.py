import os
import qrcode
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfutils
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import io

class CertificateGenerator:
    def __init__(self, certificates_folder='certificates'):
        self.certificates_folder = certificates_folder
        os.makedirs(certificates_folder, exist_ok=True)
        os.makedirs(os.path.join(certificates_folder, 'qr_codes'), exist_ok=True)
    
    def generate_qr_code(self, certificate_id, verification_url):
        """Generate QR code for certificate verification"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(verification_url)
        qr.make(fit=True)
        
        qr_img = qr.make_image(fill_color="black", back_color="white")
        qr_path = os.path.join(self.certificates_folder, 'qr_codes', f'{certificate_id}.png')
        qr_img.save(qr_path)
        return qr_path
    
    def generate_certificate_pdf(self, participant_name, event_name, event_date, certificate_id, verification_url):
        """Generate a professional certificate PDF"""
        pdf_path = os.path.join(self.certificates_folder, f'{certificate_id}.pdf')
        
        # Create canvas
        c = canvas.Canvas(pdf_path, pagesize=A4)
        width, height = A4
        
        # Colors
        primary_color = HexColor('#2E86AB')
        secondary_color = HexColor('#A23B72')
        text_color = HexColor('#333333')
        
        # Draw border
        c.setStrokeColor(primary_color)
        c.setLineWidth(3)
        c.rect(50, 50, width-100, height-100)
        
        # Inner decorative border
        c.setStrokeColor(secondary_color)
        c.setLineWidth(1)
        c.rect(70, 70, width-140, height-140)
        
        # Title
        c.setFillColor(primary_color)
        c.setFont("Helvetica-Bold", 36)
        title_text = "CERTIFICATE OF ACHIEVEMENT"
        title_width = c.stringWidth(title_text, "Helvetica-Bold", 36)
        c.drawString((width - title_width) / 2, height - 150, title_text)
        
        # Subtitle
        c.setFillColor(text_color)
        c.setFont("Helvetica", 16)
        subtitle_text = "This is to certify that"
        subtitle_width = c.stringWidth(subtitle_text, "Helvetica", 16)
        c.drawString((width - subtitle_width) / 2, height - 220, subtitle_text)
        
        # Participant name
        c.setFillColor(secondary_color)
        c.setFont("Helvetica-Bold", 28)
        name_width = c.stringWidth(participant_name, "Helvetica-Bold", 28)
        c.drawString((width - name_width) / 2, height - 280, participant_name)
        
        # Achievement text
        c.setFillColor(text_color)
        c.setFont("Helvetica", 16)
        achievement_text = f"has successfully participated in"
        achievement_width = c.stringWidth(achievement_text, "Helvetica", 16)
        c.drawString((width - achievement_width) / 2, height - 330, achievement_text)
        
        # Event name
        c.setFillColor(primary_color)
        c.setFont("Helvetica-Bold", 22)
        event_width = c.stringWidth(event_name, "Helvetica-Bold", 22)
        c.drawString((width - event_width) / 2, height - 380, event_name)
        
        # Date
        c.setFillColor(text_color)
        c.setFont("Helvetica", 14)
        date_text = f"Date: {event_date.strftime('%B %d, %Y')}"
        date_width = c.stringWidth(date_text, "Helvetica", 14)
        c.drawString((width - date_width) / 2, height - 430, date_text)
        
        # Generate and embed QR code
        qr_path = self.generate_qr_code(certificate_id, verification_url)
        c.drawImage(qr_path, width - 150, 80, width=80, height=80)
        
        # QR code label
        c.setFont("Helvetica", 10)
        c.drawString(width - 150, 60, "Scan to verify")
        
        # Certificate ID
        c.setFont("Helvetica", 10)
        cert_id_text = f"Certificate ID: {certificate_id}"
        c.drawString(70, 60, cert_id_text)
        
        # Issue date
        issue_date = datetime.now().strftime('%B %d, %Y')
        issue_text = f"Issued on: {issue_date}"
        c.drawString(70, 45, issue_text)
        
        # Signature line
        c.setStrokeColor(text_color)
        c.line(100, 150, 300, 150)
        c.setFont("Helvetica", 12)
        c.drawString(100, 130, "Authorized Signature")
        
        # Save PDF
        c.save()
        return pdf_path
    
    def generate_certificate(self, participant_name, event_name, event_date, certificate_id, verification_url):
        """Generate both PDF certificate and QR code"""
        pdf_path = self.generate_certificate_pdf(
            participant_name, event_name, event_date, certificate_id, verification_url
        )
        qr_path = self.generate_qr_code(certificate_id, verification_url)
        
        return {
            'pdf_path': pdf_path,
            'qr_path': qr_path
        }
