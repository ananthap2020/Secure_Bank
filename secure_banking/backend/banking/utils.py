import logging
from django.core.mail import send_mail
from django.conf import settings

# Set up logging
logger = logging.getLogger(__name__)

def send_otp_email(user, otp):
    """
    Send OTP code to user's email for two-factor authentication
    """
    subject = 'Your Secure Banking OTP Code'
    message = f'Your OTP code for Secure Banking login is: {otp.otp_code}\n\nThis code will expire in 10 minutes.'
    from_email = settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@securebanking.com'
    recipient_list = [user.email]
    
    # Log email details for debugging
    logger.info(f"Sending OTP email to {user.email} with code {otp.otp_code}")
    
    try:
        # Force email to be sent immediately
        send_mail(
            subject,
            message,
            from_email,
            recipient_list,
            fail_silently=False,
        )
        
        # Print to console for development
        print(f"OTP EMAIL SENT: To: {user.email}, Code: {otp.otp_code}")
        
        return True
    except Exception as e:
        logger.error(f"Failed to send OTP email: {str(e)}")
        print(f"ERROR SENDING OTP EMAIL: {str(e)}")
        return False