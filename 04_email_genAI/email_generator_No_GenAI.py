import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime


def generate_email():
    """Generate an email based on user inputs."""
    
    print("=== Email Generator ===\n")
    
    # Get purpose and tone
    purpose = input("What is the email's purpose? (e.g., notification, meeting invite)\n> ")
    tone = input("What tone should the email have? (e.g., formal, friendly, urgent)\n> ").lower()
    
    # Generate greeting based on tone
    if "formal" in tone:
        greeting = "Dear [Name],"
    elif "friendly" in tone or "casual" in tone:
        greeting = "Hi there!"
    else:  # urgent
        greeting = "Hello,"
    
    print("\n--- Email Details ---")
    from_email = input("Your email address (from): \n> ")
    to_email = input("Recipient's email address (to): \n> ")
    subject = input("Email Subject: \n> ")
    
    body_template = f"""{greeting}

{purpose.upper()}

---

This is an automated message about your {purpose.lower()}. Please review the details below.

- Time: Today at 3:00 PM
- Duration: 1 hour (2)

Thank you for your time and cooperation.

Best regards,
[Your Company Name]"""
    
    body = f"{body_template}\n\nPlease let us know if you have any questions."
    
    print("\n--- Preview ---")
    print(body)
    
    return {
        'from_email': from_email,
        'to_email': to_email,
        'subject': subject,
        'body': body
    }


def send_email(email_data):
    """Send the generated email."""
    from_email = email_data['from_email']
    to_email = email_data['to_email']
    subject = email_data['subject']
    body = email_data['body']
    
    try:
        print(f"Sending email from {from_email} to {to_email}")
        
        # Simulate sending (no actual SMTP server provided)
        print("Email would be sent with:")
        print(f"  To: {to_email}")
        print(f"  Subject: {subject}")
        print(f"  Body length: {len(body)} characters")
        
        return True
        
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def main():
    """Main function to run the email generator."""
    
    print("Welcome to the Email Generator!\n")
    
    # Generate email details
    email_details = generate_email()
    
    # Display confirmation
    print("\n" + "="*50)
    print("Email Details Confirmed:")
    print(f"  From: {email_details['from_email']}")
    print(f"  To: {email_details['to_email']}")
    print(f"  Subject: {email_details['subject']}")
    
    # Send the email (simulated)
    success = send_email(email_details)
    
    if success:
        print("\n✓ Email generation complete!")
    else:
        print("\n✗ Failed to generate email.")


if __name__ == "__main__":
    main()