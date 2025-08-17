# Agentic Customer Assistant

A comprehensive Python toolkit for automated voice-based customer interactions, featuring multiple voice agent implementations for different use cases. This system enables businesses to make outbound calls, extract contact information from conversations, and automatically follow up with customers via SMS and email.

## 🎯 Project Overview

This repository contains three distinct voice agent implementations, each designed for specific scenarios:

### 📞 Voice Agent Files

#### 1. `voice_agent.py` - **Production Voice Agent** (595 lines)
**Primary Use Case**: Full-featured production environment
- **Environment-driven configuration** using `.env` files
- **Comprehensive error handling** and fallback mechanisms
- **Complete workflow automation** from call to follow-up
- **Advanced email extraction** using OpenAI GPT-4
- **Multi-channel notifications** (SMS + Email)
- **Setup validation** with detailed troubleshooting guides
- **Production-ready logging** and status reporting
- **Webhook integration** for external system connectivity

#### 2. `voice_agent_con.py` - **Configurable Voice Agent** (580 lines)
**Primary Use Case**: Development and testing environment
- **Hybrid configuration** (environment variables with fallbacks)
- **Simplified setup** for quick testing
- **Manual configuration options** in the main execution block
- **Development-friendly** with hardcoded fallback values
- **Same core functionality** as production version
- **Ideal for prototyping** and feature development

#### 3. `voice_agent_simple.py` - **Basic Voice Agent** (58 lines)
**Primary Use Case**: Learning, demos, and minimal implementations
- **Hardcoded configuration** for quick setup
- **Basic Vapi operations only** (no email extraction or notifications)
- **Minimal dependencies** and simple structure
- **Educational purposes** and proof-of-concept demos
- **Quick testing** of Vapi API functionality
- **Foundation for custom implementations**

## ✨ Core Features

- **🔊 Voice Calls**: Make outbound calls using Vapi's advanced voice API
- **🤖 AI-Powered Extraction**: Extract email addresses from call transcripts using OpenAI GPT-4
- **📱 SMS Notifications**: Send SMS summaries with extracted emails using Twilio
- **📧 Email Follow-ups**: Automatically send professional follow-up emails to extracted addresses
- **🔗 Webhook Integration**: Connect with external systems for advanced automation
- **⚙️ Flexible Configuration**: Environment-based setup for different deployment scenarios
- **🛡️ Error Handling**: Comprehensive error handling with graceful fallbacks
- **📊 Call Scheduling**: Advanced scheduling system for automated outbound campaigns

## Prerequisites

- Python 3.7+
- Vapi account and API key
- OpenAI API key
- Twilio account (for SMS functionality)
- Email account with SMTP access (for email functionality)

## 🚀 Quick Start

### Choose Your Voice Agent

**For Production Use**: Use `voice_agent.py`
**For Development/Testing**: Use `voice_agent_con.py`  
**For Learning/Demos**: Use `voice_agent_simple.py`

### Installation

1. **Clone this repository**
   ```bash
   git clone <repository-url>
   cd Agentic_Customer_Assistant
   ```

2. **Install dependencies**
   ```bash
   pip install vapi openai python-dotenv twilio
   ```
   
   Or using the requirements file:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   
   Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
   
   Then edit `.env` with your actual credentials:

```
# Vapi Configuration
VAPI_API_KEY=your-vapi-api-key-here
VAPI_ASSISTANT_ID=your-vapi-assistant-id-here
VAPI_PHONE_NUMBER_ID=your-vapi-phone-number-id-here
FALLBACK_PHONE_NUMBER=+1234567890

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here

# Target Phone Number for Outbound Calls
TARGET_PHONE_NUMBER=+1234567890

# Twilio Configuration for SMS
TWILIO_ACCOUNT_SID=your-twilio-account-sid-here
TWILIO_AUTH_TOKEN=your-twilio-auth-token-here
TWILIO_PHONE_NUMBER=+1234567890

# Email Configuration
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-app-password-here
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
COMPANY_NAME=Your Company
SENDER_NAME=Your Name

# Optional Webhook URL
WEBHOOK_URL=https://your-webhook-url.com/endpoint
```

## 📋 Usage Guide

### Production Environment (`voice_agent.py`)
**Best for**: Live customer interactions, automated campaigns

```bash
python voice_agent.py
```

**What it does**:
1. ✅ Validates all service configurations (Vapi, OpenAI, Twilio, SMTP)
2. 📞 Makes outbound call using environment-configured settings
3. ⏳ Monitors call completion with intelligent polling
4. 🤖 Extracts emails using OpenAI GPT-4 with regex fallback
5. 📱 Sends SMS summary to the called number
6. 📧 Sends professional follow-up emails to extracted addresses
7. 🔗 Posts results to webhook (if configured)
8. 📊 Provides detailed success/failure reporting

### Development Environment (`voice_agent_con.py`)
**Best for**: Testing, development, feature prototyping

```bash
python voice_agent_con.py
```

**Key differences**:
- Uses hardcoded fallback values for quick testing
- Simplified configuration in the main execution block
- Same core functionality as production version
- Ideal for development iterations

### Simple Demo (`voice_agent_simple.py`)
**Best for**: Learning Vapi API, quick demos, minimal implementations

```bash
python voice_agent_simple.py
```

**Features**:
- Basic Vapi operations only
- No email extraction or notifications
- Minimal setup required
- Perfect for understanding core concepts

## 📅 Call Scheduling System

This project includes an advanced call scheduling system for automated outbound campaigns:

- **`call_scheduler.py`**: Main scheduling engine with timezone support
- **`scheduler.py`**: System-level scheduler integration
- **`call_schedule_example.json`**: Template for scheduling multiple calls
- **`SCHEDULER_SETUP.md`**: Detailed setup instructions for automated scheduling

### Schedule Multiple Calls
```bash
python call_scheduler.py
```

## 🔧 Core Functions

### Phone Management
- `purchase_phone_number()`: Purchase a new phone number from Vapi
- `configure_inbound_calls(phone_number_id, assistant_id)`: Set up inbound call handling

### Call Operations
- `make_outbound_call(assistant_id, phone_number)`: Initiate outbound calls
- `get_call_details(call_id)`: Retrieve detailed call information
- `wait_for_call_completion(call_id)`: Monitor call status with intelligent polling

### AI-Powered Processing
- `extract_emails_with_openai(transcript)`: Extract emails using GPT-4 with fallback
- `extract_emails_with_regex(text)`: Regex-based email extraction fallback
- `extract_transcript_from_call(call)`: Parse call transcripts from Vapi response

### Notification System
- `send_sms_with_emails(emails, recipient_phone)`: Send SMS summaries via Twilio
- `send_email_to_extracted_addresses(emails)`: Send professional follow-up emails
- `send_emails_to_webhook(emails, call_id, webhook_url)`: Webhook integration

### Setup Validation
- `test_sms_setup()`: Validate Twilio configuration
- `test_email_setup()`: Validate SMTP configuration

### Complete Workflows
- `make_call_and_extract_emails()`: End-to-end call processing
- `process_call_for_emails(call_id)`: Complete email extraction workflow

## 📁 Project Structure

```
Agentic_Customer_Assistant/
├── 📞 Voice Agents
│   ├── voice_agent.py              # Production voice agent (full features)
│   ├── voice_agent_con.py          # Development voice agent (configurable)
│   └── voice_agent_simple.py       # Basic voice agent (minimal demo)
│
├── 📅 Scheduling System
│   ├── call_scheduler.py           # Advanced call scheduling engine
│   ├── scheduler.py                # System scheduler integration
│   ├── call_schedule_example.json  # Call schedule template
│   └── SCHEDULER_SETUP.md          # Scheduling setup guide
│
├── ⚙️ Configuration
│   ├── .env.example               # Environment variables template
│   ├── requirements.txt           # Python dependencies
│   ├── pyproject.toml             # Project configuration
│   └── .gitignore                 # Git ignore rules
│
├── 📚 Documentation
│   └── README.md                  # This comprehensive guide
│
└── 🔧 Utilities
    └── main.py                    # Main application entry point
```

## 🛠️ Troubleshooting

### Gmail Setup Issues
If using Gmail for email functionality:
1. ✅ Enable 2-factor authentication on your Google account
2. 🔑 Generate an App Password (not your regular password)
3. 📝 Use the 16-character App Password in your `.env` file
4. 🌐 Ensure SMTP settings: `smtp.gmail.com:587`

### Common Issues
- **Vapi API Errors**: Verify your API key and assistant ID
- **Twilio SMS Failures**: Check account balance and phone number verification
- **OpenAI Errors**: Ensure sufficient API credits and correct model access
- **Call Timeouts**: Adjust `max_wait_time` parameter for longer conversations

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## 📄 License

MIT License - see the LICENSE file for details.

## 🆘 Support

If you encounter any issues or have questions:
1. Check the troubleshooting section above
2. Review the setup guides in `SCHEDULER_SETUP.md`
3. Ensure all environment variables are properly configured
4. Verify API credentials and account balances

---

**Built with ❤️ for automated customer engagement**
