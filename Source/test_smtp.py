import os
import smtplib
import ssl
from dotenv import load_dotenv
from email.message import EmailMessage

load_dotenv(override=True)

server_address = os.getenv("SMTP_SERVER", "smtp.gmail.com")
port = int(os.getenv("SMTP_PORT", 465))
username = os.getenv("SMTP_USERNAME")
password = os.getenv("SMTP_PASSWORD")
recipient = os.getenv("ALERT_RECIPIENT_EMAIL")

print("SMTP Server:", server_address)
print("SMTP Port:", port)
print("Username configured:", bool(username))
print("Password configured:", bool(password))

try:
    print("\nConnecting to Gmail...")

    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        server_address,
        port,
        context=context,
        timeout=30
    ) as server:

        print("Connection successful!")

        server.ehlo()
        print("TLS connection established!")

        server.login(username, password)
        print("Gmail authentication successful!")

        msg = EmailMessage()
        msg["Subject"] = "SMTP Test - Personal Finance Tracker"
        msg["From"] = username
        msg["To"] = recipient
        msg.set_content("SMTP email testing successful!")

        server.send_message(msg)

        print("TEST EMAIL SENT SUCCESSFULLY!")

except Exception as e:
    print("\nSMTP TEST FAILED")
    print("Error type:", type(e).__name__)
    print("Error details:", str(e))