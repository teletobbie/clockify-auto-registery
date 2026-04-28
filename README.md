# Clockify Auto Logger

Automatically log 8 hours per day for the current week to your Clockify account.

## Features

- ✅ Automatically logs 8 hours (09:00-17:00) for each weekday
- ✅ Skips weekends by default
- ✅ Checks for existing entries to avoid duplicates
- ✅ Logs to a specific project and task of your choice
- ✅ Provides detailed summary of logged time
- 📧 **NEW**: Email notifications with summary
- ⏰ **NEW**: Automatic scheduling (runs every Friday at 3 PM)

## Prerequisites

- Python 3.7 or higher
- A Clockify account at https://app.clockify.me/
- A Clockify API key

## Setup

### 1. Get Your Clockify API Key

1. Log in to Clockify: https://app.clockify.me/
2. Go to Settings: https://app.clockify.me/user/settings
3. Scroll down to the "API" section
4. Copy your API key

### 2. Create the Project in Clockify

Before running the script, you need to update the project and task names in the script to match your Clockify workspace:

1. Open `clockify_auto_log.py` and update `project_name` and `task_name` variables
2. Make sure the project exists in your Clockify workspace at https://app.clockify.me/projects

### 3. Install Dependencies

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate the virtual environment
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Windows CMD:
# .\venv\Scripts\activate.bat
# On Linux/Mac:
# source venv/bin/activate

# Install required Python packages
pip install -r requirements.txt
```

### 4. Configure API Key

**Option A: Using Environment Variable (Recommended)**

Copy the example environment file and add your API key:

```bash
cp .env.example .env
```

Then edit `.env` and add your API key:

```
CLOCKIFY_API_KEY=your_actual_api_key_here
```

**Option B: Enter API Key When Prompted**

If you don't set the environment variable, the script will prompt you to enter your API key when you run it.

## Usage

### Manual Run (One-Time)

```bash
python clockify_auto_log.py
```

### Automated Run with Email Notifications

For automated weekly runs with email notifications:

```bash
python clockify_auto_log_notify.py
```

See **[AUTOMATION.md](AUTOMATION.md)** for complete setup instructions.

### Quick Start: Set Up Automation

1. **Configure email** in `.env`:
   ```env
   SMTP_USERNAME=your.email@gmail.com
   SMTP_PASSWORD=your_app_password
   ```

2. **Run the scheduler setup**:
   ```powershell
   .\setup_scheduler.ps1
   ```

Done! The script will now run every Friday at 3 PM and email you a summary.

**📖 Full automation guide**: See [AUTOMATION.md](AUTOMATION.md)

### What It Does

The script will:

1. Authenticate with the Clockify API using your API key
2. Find your workspace and the specified project
3. Calculate the current week (Monday to Sunday)
4. For each weekday:
   - Check if time is already logged
   - If not, create a time entry from 09:00 to 17:00 (8 hours)
   - Mark it as billable
5. Display a summary of logged hours

### Example Output

```
============================================================
CLOCKIFY AUTO LOGGER
============================================================

[Step 1] Getting user information...
✓ Logged in as: John Doe (user@example.com)
✓ Workspace ID: 64a687e29ae1f428e7ebe303
Files in This Project

- `clockify_auto_log.py` - Basic script (manual run, no notifications)
- `clockify_auto_log_notify.py` - Enhanced script with email notifications
- `setup_scheduler.ps1` - Automated setup for Windows Task Scheduler
- `AUTOMATION.md` - Complete automation guide
- `QUICKSTART.md` - Quick start guide
- `requirements.txt` - Python dependencies
- `.env` - Configuration file (create from `.env.example`)

## Customization

You can modify the script to customize:

- **Working hours**: Change the `start_time` and `end_time` in the `log_week()` method
- **Project name**: Update the `project_name` variable in `main()`
- **Task name**: Update the `task_name` variable in `main()`
- **Skip weekends**: Set `skip_weekends=False` in the `log_week()` call
- **Description**: Modify the `description` parameter in `create_time_entry()`
- **Notification email**: Update `NOTIFICATION_EMAIL` in `.env`
- **Schedule**: Modify trigger in `setup_scheduler.ps1` or Task Scheduler

✓ Monday 2026-04-13: Logged 8 hours (09:00-17:00)
✓ Tuesday 2026-04-14: Logged 8 hours (09:00-17:00)
✓ Wednesday 2026-04-15: Logged 8 hours (09:00-17:00)
✓ Thursday 2026-04-16: Logged 8 hours (09:00-17:00)
⊗ Friday 2026-04-17: Already has time entries, skipping
⊘ Skipping Saturday 2026-04-18 (weekend)
⊘ Skipping Sunday 2026-04-19 (weekend)

============================================================
SUMMARY
============================================================
✓ Successfully logged: 4 days
⊗ Skipped (already logged): 1 days
✗ Failed: 0 days

Total hours logged: 32 hours
```

## Customization

You can modify the script to customize:

- **Working hours**: Change the `start_time` and `end_time` in the `log_week()` method
- **Project name**: Update the `project_name` variable in `main()`
- **Skip weekends**: Set `skip_weekends=False` in the `log_week()` call
- **Description**: Modify the `description` parameter in `create_time_entry()`

## Troubleshooting

### "Project not found" Error

Make sure the project exists in your Clockify workspace with the exact name:
Make sure the project exists in your Clockify workspace with the name you configured.

You can also check the list of available projects that the script displays.

### Authentication Error

- Double-check your API key
- Make sure your API key has the necessary permissions
- Try generating a new API key from Clockify settings

### "Already has time entries" Message

The script detects existing time entries to avoid duplicates. If you want to log time anyway, you can:
1. Delete the existing entries in Clockify
2. Modify the script to skip the check (not recommended)

## API Documentation

For more information about the Clockify API:
- Documentation: https://docs.clockify.me/
- API Reference: https://clockify.me/developers-api

## License

MIT License - Feel free to use and modify as needed!

## Author

MIT License
