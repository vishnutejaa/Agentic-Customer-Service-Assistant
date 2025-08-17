#!/usr/bin/env python3
"""
Scheduler script to run voice_agent_con.py at 12:30 PM PT
"""

import schedule
import time
import subprocess
import os
import sys
from datetime import datetime
import pytz

# Set the working directory to where the script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
VOICE_AGENT_SCRIPT = os.path.join(SCRIPT_DIR, "voice_agent_con.py")

def run_voice_agent():
    """Execute the voice agent script"""
    try:
        # Get current time in PT
        pt_tz = pytz.timezone('America/Los_Angeles')
        current_time_pt = datetime.now(pt_tz)
        
        print(f"🕐 Scheduled execution started at {current_time_pt.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        print(f"🚀 Running voice agent script with 'uv run': {VOICE_AGENT_SCRIPT}")
        
        # Change to script directory
        os.chdir(SCRIPT_DIR)
        
        # Execute the voice agent script using uv run
        result = subprocess.run([
            "uv", "run", "voice_agent_con.py"
        ], capture_output=True, text=True, timeout=3600)  # 1 hour timeout
        
        # Log the results
        if result.returncode == 0:
            print("✅ Voice agent script completed successfully!")
            if result.stdout:
                print("📄 Output:")
                print(result.stdout)
        else:
            print(f"❌ Voice agent script failed with return code: {result.returncode}")
            if result.stderr:
                print("🚨 Error output:")
                print(result.stderr)
                
    except subprocess.TimeoutExpired:
        print("⏰ Voice agent script timed out after 1 hour")
    except FileNotFoundError:
        print(f"❌ Could not find voice agent script at: {VOICE_AGENT_SCRIPT}")
        print("Make sure voice_agent_con.py is in the same directory as this scheduler script")
    except Exception as e:
        print(f"💥 Unexpected error running voice agent script: {e}")
    
    print(f"🏁 Scheduled execution completed at {datetime.now(pt_tz).strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print("-" * 60)

def main():
    """Main scheduler function"""
    print("🤖 Voice Agent Scheduler Started")
    print(f"📍 Script location: {VOICE_AGENT_SCRIPT}")
    print("⏰ Scheduled to run daily at 12:30 PM PT")
    print("🔄 Press Ctrl+C to stop the scheduler")
    print("-" * 60)
    
    # Verify the voice agent script exists
    if not os.path.exists(VOICE_AGENT_SCRIPT):
        print(f"❌ Error: voice_agent_con.py not found at {VOICE_AGENT_SCRIPT}")
        print("Please make sure voice_agent_con.py is in the same directory as this scheduler script")
        sys.exit(1)
    
    # Schedule the job for 12:30 PM PT daily
    # Note: schedule library works in local time, so we need to convert PT to local time
    # For simplicity, we'll assume the system is running in PT or handle it manually
    schedule.every().day.at("12:30").do(run_voice_agent)
    
    # Optional: Add a test run option (uncomment the line below to run immediately for testing)
    # schedule.every().minute.do(run_voice_agent)
    
    try:
        while True:
            # Check if any scheduled jobs are pending
            schedule.run_pending()
            
            # Sleep for 30 seconds before checking again
            time.sleep(30)
            
    except KeyboardInterrupt:
        print("\n🛑 Scheduler stopped by user")
        print("👋 Goodbye!")

if __name__ == "__main__":
    main()