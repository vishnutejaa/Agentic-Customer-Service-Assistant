from vapi_python import Vapi
from vapi import Vapi

# client = Client(api_key='your-vapi-api-key-here')
client = Vapi(token="your-vapi-api-key-here")  # Replace with your actual API key



def purchase_phone_number():
    try:
        # Purchase a phone number
        phone_number = client.phone_numbers.create(
            fallback_destination={
                "type": "number",
                "number": "+1234567890",  # Your fallback number
            }
        )
        
        print(f"Phone number created: {phone_number.number}")
        return phone_number
    except Exception as error:
        print(f"Error creating phone number: {error}")
        raise error

def configure_inbound_calls(phone_number_id: str, assistant_id: str):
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
    try:
        call = client.calls.create(
            assistant_id=assistant_id,
            phone_number_id="your-vapi-phone-number-id",  # Your Vapi phone number ID
            customer={
                "number": phone_number,  # Target phone number
            },
        )
        
        print(f"Outbound call initiated: {call.id}")
        return call
    except Exception as error:
        print(f"Error making outbound call: {error}")
        raise error

# Make a call to your own number for testing
make_outbound_call("your-assistant-id-here", "+1234567890")


