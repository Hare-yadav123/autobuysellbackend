import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings

def send_email(to_email,subject:str,body:str):

    sender_email = settings.EMAIL_ID
    sender_password = settings.EMAIL_PASSWORD

    msg = MIMEMultipart()

    msg["From"] = settings.EMAIL_FORM
    msg["To"] = to_email
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    server = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT)

    server.starttls()

    server.login(sender_email, sender_password)
    server.sendmail(
        sender_email,
        to_email,
        msg.as_string(),
    )
    server.quit()