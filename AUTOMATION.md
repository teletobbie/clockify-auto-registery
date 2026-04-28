# Automation Setup Guide

This guide will help you set up the Clockify Auto-Logger to run automatically every Friday at 3 PM and send you a notification email with a summary.

## 📋 Prerequisites

- Windows PC
- Python 3.x with virtual environment set up
- Email account for sending notifications (Gmail recommended)

## ⚙️ Step 1: Configure Email Notifications

### Option A: Using Gmail (Recommended)

1. **Enable 2-Step Verification** on your Google account:
   - Go to https://myaccount.google.com/security
   - Enable 2-Step Verification if not already enabled

2. **Create an App Password**:
   - Go to https://myaccount.google.com/apppasswords
   - Select app: "Mail"
   - Select device: "Windows Computer"
   - Click "Generate"
   - Copy the 16-character password (example: `abcd efgh ijkl mnop`)

3. **Update your `.env` file**:
   ```env
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your.email@gmail.com
   SMTP_PASSWORD=abcdefghijklmnop
   NOTIFICATION_EMAIL=your.email@example.com
   ```

### Option B: Using Outlook/Hotmail

1. **Update your `.env` file**:
   ```env
   SMTP_SERVER=smtp-mail.outlook.com
   SMTP_PORT=587
   SMTP_USERNAME=your.email@outlook.com
   SMTP_PASSWORD=your_outlook_password
   NOTIFICATION_EMAIL=your.email@example.com
   ```

### Option C: Using Other Email Providers

Check your email provider's SMTP settings and update accordingly.

## 🕐 Step 2: Set Up Windows Task Scheduler

### Automated Setup (Recommended)

1. **Open PowerShell as Administrator**:
   - Press `Win + X`
   - Click "Windows PowerShell (Admin)" or "Terminal (Admin)"

2. **Navigate to the project directory**:
   ```powershell
   cd "C:\path\to\your\clockify-auto-registery"
   ```

3. **Run the scheduler setup script**:
   ```powershell
   .\setup_scheduler.ps1
   ```

4. **Follow the prompts**:
   - The script will create a scheduled task
   - It will ask if you want to test it immediately
   - Press `Y` to test now, or `N` to skip

### Manual Setup (Alternative)

If the automated setup doesn't work, you can set it up manually:

1. **Open Task Scheduler**:
   - Press `Win + R`
   - Type `taskschd.msc` and press Enter

2. **Create a new task**:
   - Click "Create Task" (not "Create Basic Task")
   
3. **General Tab**:
   - Name: `Clockify Auto Logger`
   - Description: `Automatically logs hours to Clockify every Friday at 3 PM`
   - Select "Run whether user is logged on or not"
   - Check "Run with highest privileges"

4. **Triggers Tab**:
   - Click "New..."
   - Begin the task: "On a schedule"
   - Settings: Weekly
   - Days: Check "Friday"
   - Start time: 3:00 PM (15:00)
   - Click "OK"

5. **Actions Tab**:
   - Click "New..."
   - Action: "Start a program"
   - Program/script: `C:\path\to\your\clockify-auto-registery\venv\Scripts\python.exe`
   - Add arguments: `"C:\path\to\your\clockify-auto-registery\clockify_auto_log_notify.py"`
   - Start in: `C:\path\to\your\clockify-auto-registery`
   - Click "OK"

6. **Conditions Tab**:
   - Check "Start only if the following network connection is available: Any connection"
   - Uncheck "Start the task only if the computer is on AC power"

7. **Settings Tab**:
   - Check "Allow task to be run on demand"
   - Check "Run task as soon as possible after a scheduled start is missed"
   - If task fails, restart every: 10 minutes (attempt 3 times)

8. **Click "OK"** to save the task

## ✅ Step 3: Test the Setup

### Test Email Notifications

Run the script manually to verify email works:

```powershell
python clockify_auto_log_notify.py
```

You should receive an email at your configured notification email with a summary.

### Test Scheduled Task

Run the scheduled task manually:

1. Open Task Scheduler (`taskschd.msc`)
2. Find "Clockify Auto Logger" in the task list
3. Right-click → "Run"
4. Check your email for the notification

Or use PowerShell:

```powershell
Start-ScheduledTask -TaskName "Clockify Auto Logger"
```

## 📱 SMS/WhatsApp Notifications (Advanced)

Email is free and reliable. For SMS or WhatsApp, you'll need a paid service:

### SMS Option: Twilio

1. Sign up at https://www.twilio.com
2. Get your Account SID, Auth Token, and phone number
3. Install Twilio: `pip install twilio`
4. Add to `.env`:
   ```env
   TWILIO_ACCOUNT_SID=your_account_sid
   TWILIO_AUTH_TOKEN=your_auth_token
   TWILIO_FROM_NUMBER=+1234567890
   TWILIO_TO_NUMBER=+1234567890
   ```

### WhatsApp Option: Twilio WhatsApp

1. Same Twilio account as above
2. Enable WhatsApp sandbox
3. Use Twilio's WhatsApp API
4. Cost: ~$0.005 per message

**Note**: Email is recommended as it's free, reliable, and doesn't require additional setup.

## 🔧 Troubleshooting

### Email not sending?

1. **Check credentials**: Make sure SMTP_USERNAME and SMTP_PASSWORD are correct
2. **Gmail App Password**: Don't use your regular Gmail password - create an App Password
3. **Firewall**: Ensure port 587 is not blocked
4. **Test connection**:
   ```powershell
   python -c "import smtplib; smtplib.SMTP('smtp.gmail.com', 587).starttls()"
   ```

### Task not running?

1. **Check Task Scheduler**: Open `taskschd.msc` and look for errors in task history
2. **Enable task history**: Task Scheduler → Action → Enable All Tasks History
3. **Check logs**: Look at the "History" tab of your task
4. **Verify paths**: Make sure all file paths in the task are correct

### Script errors?

1. **Check API key**: Ensure CLOCKIFY_API_KEY in `.env` is valid
2. **Check internet**: Script requires internet connection
3. **Check dependencies**: Run `pip install -r requirements.txt`

## 📊 What You'll Get

Every Friday at 3 PM, the script will:

1. ✅ Log 8 hours for each weekday of the current week (Monday-Friday)
2. ⏭️ Skip weekends automatically
3. 🔄 Skip days that already have entries
4. 📧 Send you an email with:
   - Summary of what was logged
   - Total hours logged
   - Details for each day
   - Link to Clockify calendar

## 🎯 Example Email Notification

```
Subject: Clockify Auto-Log Summary - 2026-04-17

CLOCKIFY AUTO-LOG SUMMARY
============================================================

Week of 2026-04-13
Project: Acme Corp Project
Task: Development
Date: Friday, April 17, 2026 at 15:00

RESULTS:
✓ Successfully logged: 4 days (32 hours)
⊗ Skipped (already logged): 1 days
✗ Failed: 0 days

DETAILS:
⊗ Monday 2026-04-13: Skipped (0 hours)
✓ Tuesday 2026-04-14: Success (8 hours)
✓ Wednesday 2026-04-15: Success (8 hours)
✓ Thursday 2026-04-16: Success (8 hours)
✓ Friday 2026-04-17: Success (8 hours)
```

## 🛑 Disable/Remove Automation

### Disable the task:
```powershell
Disable-ScheduledTask -TaskName "Clockify Auto Logger"
```

### Enable it again:
```powershell
Enable-ScheduledTask -TaskName "Clockify Auto Logger"
```

### Remove completely:
```powershell
Unregister-ScheduledTask -TaskName "Clockify Auto Logger" -Confirm:$false
```

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review the `.env` configuration
3. Test the script manually first
4. Check Task Scheduler history for errors
