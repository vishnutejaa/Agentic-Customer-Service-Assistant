#!/usr/bin/env python3
"""
Voice Agent - A tool for making outbound calls, extracting emails, and sending notifications.

This script uses Vapi for voice calls, OpenAI for transcript analysis, 
Twilio for SMS, and SMTP for email notifications.
"""

from vapi import Vapi
import openai
import time
import re
import json
from typing import List, Optional
from dotenv import load_dotenv
import os
# Add Twilio import for SMS functionality
from twilio.rest import Client as TwilioClient
# Add email functionality imports
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Load environment variables
load_dotenv()

# Initialize clients with environment variables
client = Vapi(token=os.getenv("VAPI_API_KEY"))

# Initialize OpenAI client
openai_client = openai.OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# Twilio client will be initialized when needed to handle missing credentials gracefully
twilio_client = None

def purchase_phone_number():
    """Purchase a new phone number from Vapi"""
    try:
        # Purchase a phone number
        phone_number = client.phone_numbers.create(
            fallback_destination={
                "type": "number",
                "number": os.getenv("FALLBACK_PHONE_NUMBER", "+1234567890"),
            }
        )
        
        print(f"Phone number created: {phone_number.number}")
        return phone_number
    except Exception as error:
        print(f"Error creating phone number: {error}")
        raise error

def configure_inbound_calls(phone_number_id: str, assistant_id: str):
    """Configure a phone number for inbound calls with a specific assistant"""
    try:
        # Update phone number with assistant configuration
        updated_number = client.phone_numbers.update(
            phone_number_id,
            assistant_id=assistant_id,
        )
        
        print("Phone number configured for inbound calls")
        return updated_number
    except Exception as error:
        print(f"Error configuring phone number: {error}")
        raise error

def make_outbound_call(assistant_id: str, phone_number: str):
    """Make an outbound call using the specified assistant to the target phone number"""
    try:
        call = client.calls.create(
            assistant_id=assistant_id,
            phone_number_id=os.getenv("VAPI_PHONE_NUMBER_ID"),  # Your Vapi phone number ID
            customer={
                "number": phone_number,  # Target phone number
            },
        )
        
        print(f"Outbound call initiated: {call.id}")
        return call
    except Exception as error:
        print(f"Error making outbound call: {error}")
        raise error

def get_call_details(call_id: str):
    """Retrieve detailed call information including messages/transcript"""
    try:
        # Get call details from Vapi API
        call = client.calls.get(call_id)
        print(f"Retrieved call details for call ID: {call_id}")
        return call
    except Exception as error:
        print(f"Error retrieving call details: {error}")
        raise error

def wait_for_call_completion(call_id: str, max_wait_time: int = 300, check_interval: int = 10):
    """Poll the call status until it's completed"""
    print(f"Monitoring call {call_id} for completion...")
    
    start_time = time.time()
    while time.time() - start_time < max_wait_time:
        try:
            call = client.calls.get(call_id)
            status = call.status
            
            print(f"Call status: {status}")
            
            # Check if call is in a completed state
            if status in ['ended', 'completed', 'failed', 'canceled']:
                print(f"Call completed with status: {status}")
                return call
                
            # Wait before checking again
            time.sleep(check_interval)
            
        except Exception as error:
            print(f"Error checking call status: {error}")
            break
    
    print(f"Call monitoring timed out after {max_wait_time} seconds")
    return None

def extract_transcript_from_call(call):
    """Extract the full transcript from call messages"""
    transcript_parts = []
    
    if hasattr(call, 'messages') and call.messages:
        for message in call.messages:
            if hasattr(message, 'message') and message.message:
                # Add role indicator (user/assistant) for context
                role = getattr(message, 'role', 'unknown')
                transcript_parts.append(f"[{role.upper()}]: {message.message}")
    
    full_transcript = "\n".join(transcript_parts)
    print(f"Extracted transcript:\n{full_transcript}")
    return full_transcript

def extract_emails_with_openai(transcript: str) -> List[str]:
    """Use OpenAI to extract email addresses from the transcript"""
    try:
        prompt = """
        Please analyze the following phone call transcript and extract any email addresses that were mentioned.
        
        Rules:
        1. Look for any email addresses shared during the conversation
        2. Include partial emails if the person was spelling it out (e.g., "john at company dot com")
        3. Include general email addresses like "info@company.com" or "events@venue.com"
        4. Return only valid email addresses
        5. If no emails are found, return an empty list
        
        Respond with ONLY a JSON array of email addresses, nothing else.
        
        Transcript:
        {transcript}
        
        Email addresses found:
        """.format(transcript=transcript)
        
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are an expert at extracting email addresses from phone call transcripts. Only respond with valid JSON arrays."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=500
        )
        
        content = response.choices[0].message.content.strip()
        print(f"OpenAI response: {content}")
        
        # Check if response is empty or None
        if not content:
            print("OpenAI returned empty response, falling back to regex extraction")
            return extract_emails_with_regex(transcript)
        
        # Parse the JSON response
        try:
            emails = json.loads(content)
            if isinstance(emails, list):
                # Filter and validate email addresses
                valid_emails = []
                email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                
                for email in emails:
                    if isinstance(email, str) and re.match(email_pattern, email):
                        valid_emails.append(email)
                
                return valid_emails
            else:
                print("OpenAI response is not a list, falling back to regex extraction")
                return extract_emails_with_regex(content)
                
        except json.JSONDecodeError as e:
            print(f"Failed to parse OpenAI response as JSON: {e}")
            print("Falling back to regex extraction of both transcript and response")
            # Try both the original transcript and the response content
            transcript_emails = extract_emails_with_regex(transcript)
            response_emails = extract_emails_with_regex(content)
            return list(set(transcript_emails + response_emails))
            
    except Exception as error:
        print(f"Error calling OpenAI API: {error}")
        # Fallback to regex extraction
        return extract_emails_with_regex(transcript)

def extract_emails_with_regex(text: str) -> List[str]:
    """Fallback method to extract emails using regex"""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    return list(set(emails))  # Remove duplicates

def test_sms_setup() -> bool:
    """Test SMS setup with Twilio credentials"""
    print("🔧 Testing SMS setup...")
    
    # Check if Twilio credentials are configured
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    phone_number = os.getenv("TWILIO_PHONE_NUMBER")
    
    if not account_sid or account_sid == "your-twilio-account-sid":
        print(" TWILIO_ACCOUNT_SID not configured")
        return False
    
    if not auth_token or auth_token == "your-twilio-auth-token":
        print(" TWILIO_AUTH_TOKEN not configured")
        return False
        
    if not phone_number or phone_number == "+1234567890":
        print(" TWILIO_PHONE_NUMBER not configured")
        return False
    
    try:
        # Test Twilio client initialization
        twilio_client = TwilioClient(account_sid, auth_token)
        
        # Test account access (this will fail if credentials are wrong)
        account = twilio_client.api.accounts(account_sid).fetch()
        print(f" Twilio account connected: {account.friendly_name}")
        print(f" Using phone number: {phone_number}")
        print(" SMS setup is ready!")
        return True
        
    except Exception as error:
        print(f" Twilio setup failed: {error}")
        return False

def send_sms_with_emails(emails: List[str], recipient_phone: str, sender_phone: Optional[str] = None) -> bool:
    """Send SMS message to recipient with extracted email addresses"""
    try:
        # Check if Twilio credentials are configured
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        
        if not account_sid or not auth_token or account_sid == "your-twilio-account-sid" or auth_token == "your-twilio-auth-token":
            print(" Twilio credentials not configured. Please set up your Twilio credentials in .env file:")
            print("   TWILIO_ACCOUNT_SID=your-actual-account-sid")
            print("   TWILIO_AUTH_TOKEN=your-actual-auth-token") 
            print("   TWILIO_PHONE_NUMBER=your-actual-phone-number")
            print("   You can get these from https://console.twilio.com/")
            return False
        
        # Initialize Twilio client with validated credentials
        twilio_client = TwilioClient(account_sid, auth_token)
        
        # Use environment variable for sender phone or default
        if not sender_phone:
            sender_phone = os.getenv("TWILIO_PHONE_NUMBER", "+1234567890")  # Set this in .env file
            
        if sender_phone == "+1234567890":
            print(" Twilio phone number not configured. Please set TWILIO_PHONE_NUMBER in .env file")
            return False
        
        # Format the email addresses for SMS
        if emails:
            email_list = "\n".join([f"• {email}" for email in emails])
            message_body = f" Email addresses from our call:\n\n{email_list}\n\nThank you for speaking with us!"
        else:
            message_body = "Thank you for speaking with us! No email addresses were shared during our call."
        
        # Send SMS using Twilio
        message = twilio_client.messages.create(
            body=message_body,
            from_=sender_phone,
            to=recipient_phone
        )
        
        print(f" SMS sent successfully to {recipient_phone}. Message SID: {message.sid}")
        return True
        
    except Exception as error:
        print(f" Error sending SMS: {error}")
        print(" Common issues:")
        print("   - Check your Twilio credentials in .env file")
        print("   - Ensure your Twilio phone number is verified")
        print("   - Verify the recipient phone number format (+1234567890)")
        return False

def test_email_setup() -> bool:
    """Test email setup with SMTP credentials"""
    print("🔧 Testing Email setup...")
    
    # Check if email credentials are configured
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = os.getenv("SMTP_PORT", "587")
    email_address = os.getenv("EMAIL_ADDRESS")
    email_password = os.getenv("EMAIL_PASSWORD")
    
    if not smtp_server or smtp_server == "smtp.gmail.com":
        print(" SMTP_SERVER not configured (using default: smtp.gmail.com)")
        smtp_server = "smtp.gmail.com"  # Default to Gmail
    
    if not email_address or email_address == "your-email@gmail.com":
        print(" EMAIL_ADDRESS not configured")
        return False
        
    if not email_password or email_password == "your-app-password":
        print(" EMAIL_PASSWORD not configured")
        return False
    
    try:
        # Test SMTP connection
        server = smtplib.SMTP(smtp_server, int(smtp_port))
        server.starttls()
        server.login(email_address, email_password)
        server.quit()
        
        print(f" Email server connected: {smtp_server}")
        print(f"Using email address: {email_address}")
        print("Email setup is ready!")
        return True
        
    except Exception as error:
        print(f"Email setup failed: {error}")
        print(" Common issues:")
        print("   - For Gmail: Use App Password, not regular password")
        print("   - Enable 2-factor authentication and generate App Password")
        print("   - Check SMTP server and port settings")
        return False

def send_email_to_extracted_addresses(emails: List[str], call_details: dict = None) -> bool:
    """Send email to all extracted email addresses"""
    if not emails:
        print(" No email addresses to send to")
        return True
    
    try:
        # Check if email credentials are configured
        smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        sender_email = os.getenv("EMAIL_ADDRESS")
        sender_password = os.getenv("EMAIL_PASSWORD")
        company_name = os.getenv("COMPANY_NAME", "Bizly")
        sender_name = os.getenv("SENDER_NAME", "Support Team")
        
        if not sender_email or sender_email == "your-email@gmail.com":
            print(" Email credentials not configured. Please set up your email credentials in .env file:")
            print("   EMAIL_ADDRESS=your-email@gmail.com")
            print("   EMAIL_PASSWORD=your-app-password")
            print("   SMTP_SERVER=smtp.gmail.com")
            print("   SMTP_PORT=587")
            return False
        
        # Create email content
        subject = "Thank you for our call - Contact Information"
        
        # Create email body
        email_body = f"""
        <html>
        <body>
        <h2>Thank you for speaking with us!</h2>
        
        <p>Hi there,</p>
        
        <p>Thank you for taking the time to speak with us today. As discussed during our call, we wanted to follow up with this email to confirm your contact information.</p>
        
        <p><strong>Email address confirmed during our call:</strong></p>
        <ul>
        {"".join([f"<li>{email}</li>" for email in emails])}
        </ul>
        
        <p>We'll be in touch soon with the information we discussed. If you have any questions or need to update your contact details, please don't hesitate to reach out.</p>
        
        <p>Best regards,<br>
        <strong>{sender_name}</strong><br>
        <em>{company_name} Team</em></p>
        
        <hr>
        </body>
        </html>
        """
        
        # Send email to each extracted address
        successful_sends = 0
        
        for email_addr in emails:
            try:
                # Create message
                msg = MIMEMultipart('alternative')
                msg['Subject'] = subject
                msg['From'] = sender_email
                msg['To'] = email_addr
                
                # Add HTML content
                html_part = MIMEText(email_body, 'html')
                msg.attach(html_part)
                
                # Send email
                server = smtplib.SMTP(smtp_server, smtp_port)
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(msg)
                server.quit()
                
                print(f" Email sent successfully to {email_addr}")
                successful_sends += 1
                
            except Exception as error:
                print(f" Failed to send email to {email_addr}: {error}")
        
        if successful_sends == len(emails):
            print(f" All emails sent successfully ({successful_sends}/{len(emails)})")
            return True
        else:
            print(f" Partial success: {successful_sends}/{len(emails)} emails sent")
            return False
        
    except Exception as error:
        print(f" Error in email sending process: {error}")
        print(" Common issues:")
        print("   - Check your email credentials in .env file")
        print("   - For Gmail: Use App Password, not regular password")
        print("   - Ensure SMTP server and port are correct")
        return False

def process_call_for_emails(call_id: str) -> List[str]:
    """Complete workflow to process a call and extract emails"""
    print(f"Starting email extraction process for call: {call_id}")
    
    # Wait for call to complete
    completed_call = wait_for_call_completion(call_id)
    if not completed_call:
        print("Call did not complete within timeout period")
        return []
    
    # Extract transcript
    transcript = extract_transcript_from_call(completed_call)
    if not transcript:
        print("No transcript found in call")
        return []
    
    # Extract emails using OpenAI
    emails = extract_emails_with_openai(transcript)
    
    print(f"Extracted {len(emails)} email addresses: {emails}")
    return emails

def send_emails_to_webhook(emails: List[str], call_id: str, webhook_url: Optional[str] = None):
    """Send extracted emails to a webhook endpoint (optional)"""
    if not webhook_url:
        print("No webhook URL provided, skipping webhook notification")
        return
    
    try:
        import requests
        
        payload = {
            "call_id": call_id,
            "emails": emails,
            "timestamp": time.time(),
            "status": "success" if emails else "no_emails_found"
        }
        
        response = requests.post(webhook_url, json=payload)
        print(f"Webhook notification sent: {response.status_code}")
        
    except Exception as error:
        print(f"Error sending webhook notification: {error}")

def make_call_and_extract_emails(assistant_id: str, phone_number: str, webhook_url: Optional[str] = None, send_sms: bool = True, send_email: bool = True) -> List[str]:
    """Complete workflow: make call, wait for completion, extract emails, send SMS, and send emails"""
    try:
        # Make the outbound call
        call = make_outbound_call(assistant_id, phone_number)
        call_id = call.id
        
        # Process the call for email extraction
        emails = process_call_for_emails(call_id)
        
        # Send SMS with extracted emails to the recipient
        if send_sms:
            sms_success = send_sms_with_emails(emails, phone_number)
            if sms_success:
                print(f"SMS notification sent to {phone_number} with {len(emails)} email addresses")
            else:
                print(f"Failed to send SMS notification to {phone_number}")
        
        # Send email to extracted email addresses
        if send_email and emails:
            email_success = send_email_to_extracted_addresses(emails)
            if email_success:
                print(f"Email notifications sent to {len(emails)} extracted email addresses")
            else:
                print(f"Failed to send email notifications to extracted addresses")
        elif send_email and not emails:
            print("No email addresses found to send emails to")
        
        # Optionally send to webhook
        if webhook_url:
            send_emails_to_webhook(emails, call_id, webhook_url)
        
        return emails
        
    except Exception as error:
        print(f"Error in complete workflow: {error}")
        return []

# Example usage
if __name__ == "__main__":
    # Get configuration from environment variables
    assistant_id = os.getenv("VAPI_ASSISTANT_ID")
    target_number = os.getenv("TARGET_PHONE_NUMBER")
    
    if not assistant_id:
        print("Error: VAPI_ASSISTANT_ID environment variable not set")
        exit(1)
        
    if not target_number:
        print("Error: TARGET_PHONE_NUMBER environment variable not set")
        exit(1)
    
    # Test SMS setup first (recommended)
    print("=" * 50)
    print(" Testing SMS Setup...")
    print("=" * 50)
    sms_ready = test_sms_setup()
    
    if not sms_ready:
        print("\n To set up SMS functionality:")
        print("1. Create a Twilio account at https://console.twilio.com/")
        print("2. Get your Account SID and Auth Token")
        print("3. Purchase a phone number")
        print("4. Add these to your .env file:")
        print("   TWILIO_ACCOUNT_SID=your-actual-account-sid")
        print("   TWILIO_AUTH_TOKEN=your-actual-auth-token")
        print("   TWILIO_PHONE_NUMBER=your-actual-phone-number")
        print("\n Proceeding with call (SMS will be skipped)...")
    
    # Test Email setup
    print("\n" + "=" * 50)
    print("🔍 Testing Email Setup...")
    print("=" * 50)
    email_ready = test_email_setup()
    
    if not email_ready:
        print("\n To set up Email functionality:")
        print("1. Use Gmail or another SMTP provider")
        print("2. For Gmail: Enable 2-factor authentication")
        print("3. Generate an App Password (not your regular password)")
        print("4. Add these to your .env file:")
        print("   EMAIL_ADDRESS=your-email@gmail.com")
        print("   EMAIL_PASSWORD=your-16-digit-app-password")
        print("   SMTP_SERVER=smtp.gmail.com")
        print("   SMTP_PORT=587")
        print("\n Proceeding with call (Email will be skipped)...")
    
    print("\n" + "=" * 50)
    print("📞 Starting Call Process...")
    print("=" * 50)
    
    extracted_emails = make_call_and_extract_emails(
        assistant_id=assistant_id,
        phone_number=target_number,
        webhook_url=os.getenv("WEBHOOK_URL"), 
        send_sms=sms_ready,  
        send_email=email_ready  
    )
    
    print(f"\n Final result - Extracted emails: {extracted_emails}")
    
    # Show setup reminders if features were skipped
    if extracted_emails:
        if not sms_ready:
            print("\n SMS was skipped due to missing Twilio configuration.")
            print("   Set up Twilio credentials to enable SMS notifications.")
        
        if not email_ready:
            print("\n Email was skipped due to missing email configuration.")
            print("   Set up SMTP credentials to enable email notifications.")
        
        if sms_ready and email_ready:
            print("\n Both SMS and Email notifications were sent successfully!") 