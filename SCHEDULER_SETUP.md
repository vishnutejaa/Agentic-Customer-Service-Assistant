# Voice Agent Scheduler Setup Guide

This guide provides two methods to automatically run `voice_agent_con.py` at **12:30 PM PT** daily.

## 📁 Files Created

- `scheduler.py` - Python-based scheduler (runs continuously)
- `run_voice_agent.sh` - Shell script for cron usage
- `scheduler_requirements.txt` - Python dependencies for scheduler
- `SCHEDULER_SETUP.md` - This setup guide

## 🔧 Method 1: Python Scheduler (Recommended for Development)

The Python scheduler runs continuously and executes your script at the scheduled time.

### Setup Steps:

1. **Install dependencies:**
   ```bash
   pip install -r scheduler_requirements.txt
   ```

2. **Make the scheduler executable:**
   ```bash
   chmod +x scheduler.py
   ```

3. **Run the scheduler:**
   ```bash
   python3 scheduler.py
   ```

### Features:
- ✅ Runs continuously in the background
- ✅ Handles Pacific Time automatically
- ✅ Detailed logging with timestamps
- ✅ Error handling and timeout protection
- ✅ Easy to test and debug

### Testing:
To test immediately, edit `scheduler.py` and uncomment this line:
```python
# schedule.every().minute.do(run_voice_agent)
```

## 🕐 Method 2: Cron Scheduler (Recommended for Production)

Uses macOS's built-in cron service for system-level scheduling.

### Setup Steps:

1. **Make the shell script executable:**
   ```bash
   chmod +x run_voice_agent.sh
   ```

2. **Open cron editor:**
   ```bash
   crontab -e
   ```

3. **Add this line to schedule at 12:30 PM PT:**
   ```bash
   # Run voice agent daily at 12:30 PM PT
   30 12 * * * /path/to/your/project/run_voice_agent.sh
   ```
   
   **Note:** Replace `/path/to/your/project/` with your actual project path.

4. **Save and exit the cron editor**

### Cron Time Zones:
- Cron uses the system's local timezone
- If your system is set to PT, use `30 12 * * *`
- If your system uses a different timezone, adjust accordingly

### View/Edit Cron Jobs:
```bash
# View current cron jobs
crontab -l

# Edit cron jobs
crontab -e

# Remove all cron jobs (be careful!)
crontab -r
```

## 📊 Monitoring and Logs

### Python Scheduler:
- Logs appear in the terminal while running
- Press `Ctrl+C` to stop

### Cron Scheduler:
- Logs are written to `voice_agent_scheduler.log`
- View logs: `tail -f voice_agent_scheduler.log`

## 🎯 Choosing the Right Method

### Use Python Scheduler if:
- You're developing/testing
- You want to see real-time output
- You need easy debugging
- You're running on a development machine

### Use Cron if:
- You want production-level reliability
- You need the script to run even when not logged in
- You want system-level scheduling
- You're running on a server

## 🚀 Quick Start Commands

### For Python Scheduler:
```bash
pip install -r scheduler_requirements.txt
python3 scheduler.py
```

### For Cron:
```bash
chmod +x run_voice_agent.sh
crontab -e
# Add: 30 12 * * * /full/path/to/run_voice_agent.sh
```

## 🛠 Troubleshooting

### Common Issues:

1. **"Command not found" errors:**
   - Ensure Python is in your PATH
   - Use full path to python: `/usr/bin/python3`

2. **Permission denied:**
   - Make scripts executable: `chmod +x filename`

3. **Wrong timezone:**
   - Check system timezone: `date`
   - Adjust cron time accordingly

4. **Script not found:**
   - Verify `voice_agent_con.py` is in the same directory
   - Use absolute paths in cron

### Verification:
```bash
# Check if cron service is running
sudo launchctl list | grep cron

# Test the shell script manually
./run_voice_agent.sh
```

## 📝 Notes

- The scheduler assumes `voice_agent_con.py` is in the same directory
- Both methods include 1-hour timeout protection
- Logs include timestamps and execution status
- All scripts handle errors gracefully

---

**Need help?** Check the log files or run scripts manually to debug issues.