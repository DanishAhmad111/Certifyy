import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime

class EmailService:
    def __init__(self, mail_server, mail_port, mail_username, mail_password, use_tls=True):
        self.mail_server = mail_server
        self.mail_port = mail_port
        self.mail_username = mail_username
        self.mail_password = mail_password
        self.use_tls = use_tls
    
    def send_certificate_email(self, recipient_email, recipient_name, event_name, certificate_path, certificate_id):
        """Send certificate via email with PDF attachment"""
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.mail_username
            msg['To'] = recipient_email
            msg['Subject'] = f"Your Certificate for {event_name}"
            
            # Email body
            body = f"""
Dear {recipient_name},

Congratulations! Your certificate for the event "{event_name}" is ready.

Please find your certificate attached to this email. You can also verify your certificate online using the Certificate ID: {certificate_id}

Certificate Details:
- Event: {event_name}
- Participant: {recipient_name}
- Certificate ID: {certificate_id}
- Issue Date: {datetime.now().strftime('%B %d, %Y')}

To verify your certificate online, visit our verification portal and enter your Certificate ID.

Best regards,
CertifyHub Team
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach certificate PDF
            if os.path.exists(certificate_path):
                with open(certificate_path, "rb") as attachment:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment.read())
                
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= certificate_{certificate_id}.pdf'
                )
                msg.attach(part)
            
            # Connect to server and send email
            server = smtplib.SMTP(self.mail_server, self.mail_port)
            if self.use_tls:
                server.starttls()
            server.login(self.mail_username, self.mail_password)
            text = msg.as_string()
            server.sendmail(self.mail_username, recipient_email, text)
            server.quit()
            
            return True, "Email sent successfully"
            
        except Exception as e:
            return False, f"Failed to send email: {str(e)}"
    
    def send_bulk_certificates(self, certificates_data):
        """Send certificates to multiple recipients"""
        results = []
        
        for cert_data in certificates_data:
            success, message = self.send_certificate_email(
                cert_data['email'],
                cert_data['name'],
                cert_data['event_name'],
                cert_data['certificate_path'],
                cert_data['certificate_id']
            )
            
            results.append({
                'email': cert_data['email'],
                'name': cert_data['name'],
                'success': success,
                'message': message
            })
        
        return results
