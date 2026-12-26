import secrets
import urllib.request
import urllib.parse
from django.conf import settings
from django.core.mail import send_mail


def generate_otp():
    return f"{secrets.randbelow(900000) + 100000}"


def send_email_otp(email, otp, purpose="Verification"):
    subject = f"UTHAN {purpose} Code: {otp}"
    message = (
        f"Assalamu Alaikum,\n\n"
        f"Your UTHAN Marketplace {purpose.lower()} code is: {otp}\n"
        f"This code will expire in 5 minutes.\n\n"
        f"If you did not request this, please ignore this message."
    )
    if settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD:
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            return True, "Verification code sent to your Gmail."
        except Exception as e:
            print(f"[Email Error] {e}", flush=True)
            return False, "Failed to send email. Check SMTP credentials."
    else:
        print(f"[DEV MODE - EMAIL OTP to {email}]: {otp}", flush=True)
        return True, f"Demo Mode: OTP ({otp}) generated for {email}"


def send_phone_otp(phone, otp, purpose="Verification"):
    clean_phone = phone.strip()
    if clean_phone.startswith("01"):
        clean_phone = "88" + clean_phone

    sms_text = f"UTHAN {purpose} OTP: {otp}. Valid for 5 minutes."

    if settings.SMS_API_KEY and settings.SMS_SENDER_ID:
        try:
            params = urllib.parse.urlencode({
                "api_key": settings.SMS_API_KEY,
                "type": "text",
                "number": clean_phone,
                "senderid": settings.SMS_SENDER_ID,
                "message": sms_text,
            })
            url = f"https://bulksmsbd.net/api/smsapi?{params}"
            urllib.request.urlopen(url, timeout=10)
            return True, "Verification code sent to your phone."
        except Exception as e:
            print(f"[SMS Error] {e}", flush=True)
            return False, "Failed to send SMS."
    else:
        print(f"[DEV MODE - SMS OTP to {clean_phone}]: {otp}", flush=True)
        return True, f"Demo Mode: SMS OTP ({otp}) generated for {phone}"