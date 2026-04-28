# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Get Your Clockify API Key
1. Go to https://app.clockify.me/user/settings
2. Scroll to "API" section
3. Copy your API key

### Step 2: Create the Project in Clockify
1. Go to https://app.clockify.me/projects
2. Click "Create Project"
3. Name it: **Your Project Name** (e.g., "Acme Corp Project")
4. Make it billable (toggle the switch)
5. Click "Create"

### Step 3: Run the Script

**Option A: Double-click to run**
- Double-click `run.bat` (Windows)
- Or right-click `run.ps1` → "Run with PowerShell"

**Option B: Command line**
```bash
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the script
python clockify_auto_log.py
```

When prompted, enter your API key (or set it in a .env file).

## 📋 What Gets Logged?

The script logs **8 hours per weekday** for the current week:
- **Time:** 09:00 - 17:00
- **Days:** Monday to Friday (weekends skipped)
- **Project:** Your Project Name
- **Task:** Development (or any task name you prefer)
- **Billable:** Yes

For this week (April 13-19, 2026), it will log:
- Monday, April 13
- Tuesday, April 14
- Wednesday, April 15
- Thursday, April 16
- Friday, April 17

**Total: 40 hours**

## ❓ Troubleshooting

### "Project not found"
→ Make sure the project exists in Clockify with the exact name

### "Invalid API key"
→ Double-check your API key from Clockify settings

### "Already has time entries"
→ The script detected existing entries and skipped that day (this is normal!)

## 📧 Support

Email: user@example.com

---

**Pro Tip:** Run this script every Monday morning to log your entire week!
