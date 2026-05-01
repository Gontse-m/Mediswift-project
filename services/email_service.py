import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from config import SENDER_EMAIL, SENDER_PASSWORD

def send_email(recipient_email, patient_name, summary_text, audio_filename):
    # 1. CRITICAL: Prevent crash if email is missing or empty
    if not recipient_email or "@" not in recipient_email:
        print(f"⚠️ Email Cancelled: Invalid email address for {patient_name}")
        return False

    try:
        # 2. Setup Absolute Paths
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        static_dir = os.path.join(base_dir, 'static')

        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = f"Medical Summary: {patient_name}"

        # 3. HTML Body
        html_body = f"""
        <div style="font-family: Arial, sans-serif; color: #333;">
            <h2>Hello {patient_name},</h2>
            <p>Here is your consultation summary:</p>
            <div style="background: #f4f4f4; padding: 15px; border-left: 4px solid #0056b3;">
                {summary_text}
            </div>
            <br>
        """

        # 4. Attachment Logic
        if audio_filename:
            file_path = os.path.join(static_dir, audio_filename)
            
            if os.path.exists(file_path):
                print(f"📎 Attaching file: {file_path}")
                html_body += "<p><strong>🎧 Voice Note Attached</strong></p>"
                
                with open(file_path, "rb") as attachment:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment.read())
                
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f"attachment; filename={audio_filename}")
                msg.attach(part)
            else:
                print(f"⚠️ Attachment Missing: Could not find {file_path}")
                html_body += "<p><em>(Audio generated but file not found)</em></p>"

        html_body += "<p>Best Regards,<br>MediSwift Team</p></div>"
        msg.attach(MIMEText(html_body, 'html'))

        # 5. Send
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        server.quit()
        
        print(f"✅ Email Sent Successfully to {recipient_email}")
        return True

    except Exception as e:
        print(f"❌ Email Failed: {e}")
        return False