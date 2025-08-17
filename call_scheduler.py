import schedule
import time
import threading
from datetime import datetime, timedelta
import json
from typing import List, Dict, Optional
from voice_agent_con import make_call_and_extract_emails, test_sms_setup, test_email_setup
import os
from dotenv import load_dotenv
import pytz

# Load environment variables
load_dotenv()

class CallScheduler:
    def __init__(self, timezone: str = "US/Pacific"):
        self.assistant_id = os.getenv("ASSISTANT_ID")  # Default assistant ID
        self.scheduled_calls = []
        self.running = False
        
        # Set timezone (default to Pacific Time)
        try:
            self.timezone = pytz.timezone(timezone)
            print(f"🌍 Timezone set to: {timezone}")
        except pytz.exceptions.UnknownTimeZoneError:
            print(f"❌ Unknown timezone: {timezone}. Using US/Pacific as default.")
            self.timezone = pytz.timezone("US/Pacific")
        
        # Test setup status once at initialization
        print("🔧 Initializing Call Scheduler...")
        self.sms_ready = test_sms_setup()
        self.email_ready = test_email_setup()
        
        if not self.sms_ready:
            print("⚠️ SMS functionality not available - calls will proceed without SMS")
        if not self.email_ready:
            print("⚠️ Email functionality not available - calls will proceed without email")
    
    def schedule_call(self, phone_number: str, scheduled_time: str, call_name: str = None):
        """
        Schedule a single call
        
        Args:
            phone_number: Target phone number (e.g., "+1234567890")
            scheduled_time: Time in format "HH:MM" (24-hour format) or "YYYY-MM-DD HH:MM" (Pacific Time)
            call_name: Optional name/description for the call
        """
        try:
            # Get current time in Pacific timezone
            now_pt = datetime.now(self.timezone)
            
            # Parse the scheduled time
            if len(scheduled_time) == 5:  # Format: "HH:MM" (today in PT)
                target_time = datetime.strptime(scheduled_time, "%H:%M").time()
                schedule.every().day.at(scheduled_time).do(
                    self._execute_call, phone_number, call_name or f"Call to {phone_number}"
                ).tag(phone_number)
                print(f"🕐 Scheduled daily call to {phone_number} at {scheduled_time} PT")
            else:  # Format: "YYYY-MM-DD HH:MM" (specific date in PT)
                # Parse as naive datetime, then localize to Pacific timezone
                naive_datetime = datetime.strptime(scheduled_time, "%Y-%m-%d %H:%M")
                target_datetime_pt = self.timezone.localize(naive_datetime)
                
                # Calculate delay until target time
                delay_seconds = (target_datetime_pt - now_pt).total_seconds()
                
                if delay_seconds > 0:
                    # Schedule using threading timer for specific date/time
                    timer = threading.Timer(delay_seconds, self._execute_call, 
                                          args=[phone_number, call_name or f"Call to {phone_number}"])
                    timer.start()
                    print(f"📅 Scheduled call to {phone_number} for {scheduled_time} PT")
                else:
                    print(f"❌ Cannot schedule call for past time: {scheduled_time} PT")
                    return False
            
            # Track scheduled call
            call_info = {
                "phone_number": phone_number,
                "scheduled_time": scheduled_time,
                "call_name": call_name or f"Call to {phone_number}",
                "status": "scheduled"
            }
            self.scheduled_calls.append(call_info)
            
            print(f"✅ Call scheduled: {call_info['call_name']} at {scheduled_time}")
            return True
            
        except ValueError as e:
            print(f"❌ Invalid time format: {e}")
            print("💡 Use 'HH:MM' for today or 'YYYY-MM-DD HH:MM' for specific date (Pacific Time)")
            return False
    
    def schedule_multiple_calls(self, calls_config: List[Dict]):
        """
        Schedule multiple calls from a configuration list
        
        Args:
            calls_config: List of dictionaries with keys:
                - phone_number: str
                - scheduled_time: str
                - call_name: str (optional)
        """
        successful_schedules = 0
        
        for call_config in calls_config:
            if self.schedule_call(
                phone_number=call_config.get("phone_number"),
                scheduled_time=call_config.get("scheduled_time"),
                call_name=call_config.get("call_name")
            ):
                successful_schedules += 1
        
        print(f"📋 Scheduled {successful_schedules}/{len(calls_config)} calls successfully")
        return successful_schedules
    
    def schedule_from_json(self, json_file_path: str):
        """Load call schedule from JSON file"""
        try:
            with open(json_file_path, 'r') as file:
                calls_config = json.load(file)
            
            if isinstance(calls_config, dict) and "calls" in calls_config:
                calls_config = calls_config["calls"]
            
            return self.schedule_multiple_calls(calls_config)
            
        except FileNotFoundError:
            print(f"❌ JSON file not found: {json_file_path}")
            return False
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON format: {e}")
            return False
    
    def _execute_call(self, phone_number: str, call_name: str):
        """Execute the scheduled call"""
        try:
            # Get current time in Pacific timezone for logging
            current_time_pt = datetime.now(self.timezone)
            print(f"📞 Executing scheduled call: {call_name}")
            print(f"🎯 Calling {phone_number} at {current_time_pt.strftime('%Y-%m-%d %H:%M:%S %Z')}")
            
            # Make the call using voice_agent_con functionality
            extracted_emails = make_call_and_extract_emails(
                assistant_id=self.assistant_id,
                phone_number=phone_number,
                webhook_url=None,
                send_sms=self.sms_ready,
                send_email=self.email_ready
            )
            
            # Update call status
            for call_info in self.scheduled_calls:
                if call_info["phone_number"] == phone_number:
                    call_info["status"] = "completed"
                    call_info["completed_at"] = datetime.now(self.timezone).isoformat()
                    call_info["extracted_emails"] = extracted_emails
                    break
            
            print(f"✅ Call completed: {call_name}")
            print(f"📧 Extracted {len(extracted_emails)} email addresses: {extracted_emails}")
            
        except Exception as error:
            print(f"❌ Error executing call {call_name}: {error}")
            
            # Update call status to failed
            for call_info in self.scheduled_calls:
                if call_info["phone_number"] == phone_number:
                    call_info["status"] = "failed"
                    call_info["error"] = str(error)
                    break
    
    def list_scheduled_calls(self):
        """Display all scheduled calls"""
        if not self.scheduled_calls:
            print("📋 No calls scheduled")
            return
        
        print("\n📋 Scheduled Calls:")
        print("=" * 60)
        for i, call in enumerate(self.scheduled_calls, 1):
            status_emoji = {
                "scheduled": "⏰",
                "completed": "✅", 
                "failed": "❌"
            }.get(call["status"], "❓")
            
            print(f"{i}. {status_emoji} {call['call_name']}")
            print(f"   📞 {call['phone_number']}")
            print(f"   🕐 {call['scheduled_time']}")
            print(f"   📊 Status: {call['status']}")
            
            if call["status"] == "completed" and "extracted_emails" in call:
                print(f"   📧 Emails: {call['extracted_emails']}")
            elif call["status"] == "failed" and "error" in call:
                print(f"   ❌ Error: {call['error']}")
            print()
    
    def cancel_scheduled_calls(self, phone_number: Optional[str] = None):
        """Cancel scheduled calls"""
        if phone_number:
            # Cancel specific phone number
            schedule.clear(phone_number)
            self.scheduled_calls = [call for call in self.scheduled_calls 
                                  if call["phone_number"] != phone_number]
            print(f"❌ Cancelled calls for {phone_number}")
        else:
            # Cancel all calls
            schedule.clear()
            self.scheduled_calls = []
            print("❌ Cancelled all scheduled calls")
    
    def start_scheduler(self):
        """Start the scheduler in a separate thread"""
        if self.running:
            print("⚠️ Scheduler is already running")
            return
        
        self.running = True
        print("🚀 Call scheduler started...")
        print("💡 Press Ctrl+C to stop the scheduler")
        
        def run_scheduler():
            while self.running:
                schedule.run_pending()
                time.sleep(1)
        
        scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        scheduler_thread.start()
        
        try:
            # Keep the main thread alive
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Scheduler stopped by user")
            self.stop_scheduler()
    
    def stop_scheduler(self):
        """Stop the scheduler"""
        self.running = False
        schedule.clear()
        print("🛑 Call scheduler stopped")
    
    def create_sample_config(self, filename: str = "call_schedule.json"):
        """Create a sample JSON configuration file"""
        sample_config = {
            "calls": [
              {
      "phone_number": "+1234567890",
      "scheduled_time": "2025-07-07 09:57",
      "call_name": "Morning Call - Customer Follow-up"
    },
    {
      "phone_number": "+1234567890",
      "scheduled_time": "2025-07-07 09:58",
      "call_name": "Afternoon Call - Sales Outreach"
    },
    {
      "phone_number": "+1234567890",
      "scheduled_time": "2025-07-07 09:58",
      "call_name": "New Year's Eve Call"
    }
            ]
        }
        
        with open(filename, 'w') as file:
            json.dump(sample_config, file, indent=2)
        
        print(f"📄 Sample configuration created: {filename}")
        print("💡 Edit this file with your actual phone numbers and times")

# Example usage and CLI interface
if __name__ == "__main__":
    scheduler = CallScheduler()
    
    print("📞 Voice Agent Call Scheduler")
    print("=" * 40)
    
    while True:
        print("\nChoose an option:")
        print("1. Schedule a single call")
        print("2. Schedule multiple calls from JSON")
        print("3. Create sample JSON configuration")
        print("4. List scheduled calls")
        print("5. Cancel scheduled calls")
        print("6. Start scheduler")
        print("7. Exit")
        
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == "1":
            phone = input("Enter phone number (e.g., +1234567890): ").strip()
            time_str = input("Enter time (HH:MM or YYYY-MM-DD HH:MM): ").strip()
            name = input("Enter call name (optional): ").strip() or None
            
            scheduler.schedule_call(phone, time_str, name)
        
        elif choice == "2":
            json_file = input("Enter JSON file path (default: call_schedule.json): ").strip()
            if not json_file:
                json_file = "call_schedule.json"
            
            scheduler.schedule_from_json(json_file)
        
        elif choice == "3":
            filename = input("Enter filename (default: call_schedule.json): ").strip()
            if not filename:
                filename = "call_schedule.json"
            
            scheduler.create_sample_config(filename)
        
        elif choice == "4":
            scheduler.list_scheduled_calls()
        
        elif choice == "5":
            phone = input("Enter phone number to cancel (or press Enter for all): ").strip()
            scheduler.cancel_scheduled_calls(phone if phone else None)
        
        elif choice == "6":
            if not scheduler.scheduled_calls:
                print("⚠️ No calls scheduled. Please schedule some calls first.")
            else:
                scheduler.start_scheduler()
        
        elif choice == "7":
            scheduler.stop_scheduler()
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")