#!/usr/bin/env python3
"""
Clockify Auto Logger with Notifications
Automatically logs 8 hours per day for the current week to Clockify
and sends a summary notification via email
"""

import os
import requests
from datetime import datetime, timedelta
import json
from dotenv import load_dotenv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Load environment variables from .env file
load_dotenv()


class ClockifyLogger:
    def __init__(self, api_key, email):
        self.api_key = api_key
        self.email = email
        self.base_url = "https://api.clockify.me/api/v1"
        self.headers = {
            "X-Api-Key": api_key,
            "Content-Type": "application/json"
        }
        self.workspace_id = None
        self.user_id = None
        self.project_id = None
        self.task_id = None
        
    def get_current_user(self):
        """Get information about the currently logged-in user"""
        url = f"{self.base_url}/user"
        response = requests.get(url, headers=self.headers)
        
        if response.status_code == 200:
            data = response.json()
            self.user_id = data['id']
            self.workspace_id = data['defaultWorkspace']
            print(f"✓ Logged in as: {data['name']} ({data['email']})")
            print(f"✓ Workspace ID: {self.workspace_id}")
            return data
        else:
            print(f"✗ Error getting user info: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
    
    def find_project_by_name(self, project_name):
        """Find a project by name in the workspace"""
        url = f"{self.base_url}/workspaces/{self.workspace_id}/projects"
        params = {
            "name": project_name,
            "archived": False
        }
        
        response = requests.get(url, headers=self.headers, params=params)
        
        if response.status_code == 200:
            projects = response.json()
            # Look for exact match or partial match
            for project in projects:
                if project_name.lower() in project['name'].lower():
                    self.project_id = project['id']
                    print(f"✓ Found project: {project['name']} (ID: {self.project_id})")
                    return project
            
            print(f"✗ Project '{project_name}' not found")
            if projects:
                print("  Available projects:")
                for p in projects[:10]:  # Show first 10
                    print(f"    - {p['name']}")
            return None
        else:
            print(f"✗ Error searching for project: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
    
    def find_task_by_name(self, task_name):
        """Find a task by name in the project"""
        url = f"{self.base_url}/workspaces/{self.workspace_id}/projects/{self.project_id}/tasks"
        
        response = requests.get(url, headers=self.headers)
        
        if response.status_code == 200:
            tasks = response.json()
            # Look for exact match or partial match
            for task in tasks:
                if task_name.lower() in task['name'].lower():
                    self.task_id = task['id']
                    print(f"✓ Found task: {task['name']} (ID: {self.task_id})")
                    return task
            
            print(f"✗ Task '{task_name}' not found")
            if tasks:
                print("  Available tasks:")
                for t in tasks[:10]:  # Show first 10
                    print(f"    - {t['name']}")
            return None
        else:
            print(f"✗ Error searching for task: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
    
    def get_current_week_dates(self):
        """Get all dates for the current week (Monday to Sunday)"""
        today = datetime.now()
        # Find Monday of current week
        monday = today - timedelta(days=today.weekday())
        
        # Get all 7 days of the week
        week_dates = []
        for i in range(7):
            date = monday + timedelta(days=i)
            week_dates.append(date)
        
        return week_dates
    
    def check_existing_entries(self, date):
        """Check if time entries already exist for a given date"""
        start = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        url = f"{self.base_url}/workspaces/{self.workspace_id}/user/{self.user_id}/time-entries"
        params = {
            "start": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "end": end.strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        
        response = requests.get(url, headers=self.headers, params=params)
        
        if response.status_code == 200:
            entries = response.json()
            # Filter entries for our specific project
            project_entries = [e for e in entries if e.get('projectId') == self.project_id]
            return len(project_entries) > 0, entries
        
        return False, []
    
    def create_time_entry(self, start_time, end_time, description="", task_id=None):
        """Create a time entry in Clockify"""
        url = f"{self.base_url}/workspaces/{self.workspace_id}/time-entries"
        
        payload = {
            "start": start_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "end": end_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "billable": True,
            "description": description,
            "projectId": self.project_id
        }
        
        if task_id:
            payload["taskId"] = task_id
        
        response = requests.post(url, headers=self.headers, json=payload)
        
        if response.status_code == 201:
            data = response.json()
            return True, data
        else:
            return False, response.text
    
    def log_week(self, skip_weekends=True):
        """Log 8 hours for each day of the current week"""
        week_dates = self.get_current_week_dates()
        
        print(f"\n{'='*60}")
        print(f"Logging time for week starting: {week_dates[0].strftime('%Y-%m-%d')}")
        print(f"{'='*60}\n")
        
        results = []
        
        for date in week_dates:
            day_name = date.strftime("%A")
            date_str = date.strftime("%Y-%m-%d")
            
            # Skip weekends if requested
            if skip_weekends and date.weekday() >= 5:
                print(f"⊘ Skipping {day_name} {date_str} (weekend)")
                continue
            
            # Check if entries already exist
            has_entries, existing = self.check_existing_entries(date)
            
            if has_entries:
                print(f"⊗ {day_name} {date_str}: Already has time entries, skipping")
                results.append({
                    "date": date_str,
                    "day": day_name,
                    "status": "skipped",
                    "reason": "already_logged"
                })
                continue
            
            # Create time entry: 09:00 to 17:00 (8 hours)
            start_time = date.replace(hour=9, minute=0, second=0, microsecond=0)
            end_time = date.replace(hour=17, minute=0, second=0, microsecond=0)
            
            description = f"Work on {date_str}"
            
            success, response = self.create_time_entry(start_time, end_time, description, self.task_id)
            
            if success:
                print(f"✓ {day_name} {date_str}: Logged 8 hours (09:00-17:00)")
                results.append({
                    "date": date_str,
                    "day": day_name,
                    "status": "success",
                    "hours": 8
                })
            else:
                print(f"✗ {day_name} {date_str}: Failed to log time")
                print(f"  Error: {response}")
                results.append({
                    "date": date_str,
                    "day": day_name,
                    "status": "error",
                    "error": response
                })
        
        return results


def send_email_notification(results, project_name, task_name):
    """Send email notification with summary of logged hours"""
    
    # Get email configuration from environment
    smtp_server = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_username = os.environ.get("SMTP_USERNAME")
    smtp_password = os.environ.get("SMTP_PASSWORD")
    recipient_email = os.environ.get("NOTIFICATION_EMAIL", "user@example.com")
    
    if not smtp_username or not smtp_password:
        print("\n⚠ Email credentials not configured. Skipping email notification.")
        print("  Set SMTP_USERNAME and SMTP_PASSWORD in .env to enable email notifications.")
        return False
    
    # Calculate summary
    success_count = sum(1 for r in results if r['status'] == 'success')
    skipped_count = sum(1 for r in results if r['status'] == 'skipped')
    error_count = sum(1 for r in results if r['status'] == 'error')
    total_hours = success_count * 8
    
    # Build email content
    subject = f"Clockify Auto-Log Summary - {datetime.now().strftime('%Y-%m-%d')}"
    
    # HTML email body
    html_body = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .header {{ background-color: #03A9F4; color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .summary {{ background-color: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0; }}
            .success {{ color: #4CAF50; }}
            .skipped {{ color: #FF9800; }}
            .error {{ color: #F44336; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
            th {{ background-color: #03A9F4; color: white; }}
            .footer {{ font-size: 12px; color: #666; margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>⏰ Clockify Auto-Log Summary</h1>
        </div>
        <div class="content">
            <div class="summary">
                <h2>Summary for Week of {results[0]['date'] if results else 'N/A'}</h2>
                <p><strong>Project:</strong> {project_name}</p>
                <p><strong>Task:</strong> {task_name}</p>
                <p><strong>Date:</strong> {datetime.now().strftime('%A, %B %d, %Y at %H:%M')}</p>
            </div>
            
            <h3>Results:</h3>
            <ul>
                <li class="success">✓ Successfully logged: <strong>{success_count} days</strong> ({total_hours} hours)</li>
                <li class="skipped">⊗ Skipped (already logged): <strong>{skipped_count} days</strong></li>
                <li class="error">✗ Failed: <strong>{error_count} days</strong></li>
            </ul>
            
            <h3>Details:</h3>
            <table>
                <tr>
                    <th>Day</th>
                    <th>Date</th>
                    <th>Status</th>
                    <th>Hours</th>
                </tr>
    """
    
    for result in results:
        status_icon = {"success": "✓", "skipped": "⊗", "error": "✗"}.get(result['status'], "?")
        status_class = result['status']
        hours = result.get('hours', 0)
        
        html_body += f"""
                <tr>
                    <td>{result['day']}</td>
                    <td>{result['date']}</td>
                    <td class="{status_class}">{status_icon} {result['status'].title()}</td>
                    <td>{hours} hours</td>
                </tr>
        """
    
    html_body += f"""
            </table>
            
            <div class="footer">
                <p>This is an automated message from Clockify Auto-Logger.</p>
                <p>View your time entries: <a href="https://app.clockify.me/calendar">Clockify Calendar</a></p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Plain text version
    text_body = f"""
CLOCKIFY AUTO-LOG SUMMARY
{'='*60}

Week of {results[0]['date'] if results else 'N/A'}
Project: {project_name}
Task: {task_name}
Date: {datetime.now().strftime('%A, %B %d, %Y at %H:%M')}

RESULTS:
✓ Successfully logged: {success_count} days ({total_hours} hours)
⊗ Skipped (already logged): {skipped_count} days
✗ Failed: {error_count} days

DETAILS:
"""
    
    for result in results:
        status_icon = {"success": "✓", "skipped": "⊗", "error": "✗"}.get(result['status'], "?")
        hours = result.get('hours', 0)
        text_body += f"{status_icon} {result['day']} {result['date']}: {result['status'].title()} ({hours} hours)\n"
    
    text_body += f"""
{'='*60}
This is an automated message from Clockify Auto-Logger.
View your time entries: https://app.clockify.me/calendar
"""
    
    # Create email message
    message = MIMEMultipart('alternative')
    message['Subject'] = subject
    message['From'] = smtp_username
    message['To'] = recipient_email
    
    # Attach both plain text and HTML versions
    part1 = MIMEText(text_body, 'plain')
    part2 = MIMEText(html_body, 'html')
    message.attach(part1)
    message.attach(part2)
    
    # Send email
    try:
        print(f"\n📧 Sending notification email to {recipient_email}...")
        
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_username, smtp_password)
        server.send_message(message)
        server.quit()
        
        print(f"✓ Email notification sent successfully!")
        return True
        
    except Exception as e:
        print(f"✗ Failed to send email notification: {str(e)}")
        return False


def main():
    """Main function to run the Clockify auto logger"""
    print("\n" + "="*60)
    print("CLOCKIFY AUTO LOGGER WITH NOTIFICATIONS")
    print("="*60 + "\n")
    
    # Get API key from environment or prompt user
    api_key = os.environ.get("CLOCKIFY_API_KEY")
    
    if not api_key:
        print("API Key not found in environment variables.")
        print("You can:")
        print("1. Set CLOCKIFY_API_KEY environment variable")
        print("2. Get your API key from: https://app.clockify.me/user/settings")
        print()
        api_key = input("Enter your Clockify API key: ").strip()
    
    if not api_key:
        print("✗ No API key provided. Exiting.")
        return
    
    # Initialize logger
    email = "user@example.com"
    logger = ClockifyLogger(api_key, email)
    
    # Step 1: Get current user and workspace
    print("\n[Step 1] Getting user information...")
    user = logger.get_current_user()
    if not user:
        print("✗ Failed to get user information. Please check your API key.")
        return
    
    # Step 2: Find the project
    print("\n[Step 2] Finding project...")
    project_name = os.environ.get("CLOCKIFY_PROJECT_NAME", "Acme Corp Project")
    project = logger.find_project_by_name(project_name)
    
    if not project:
        print(f"\n✗ Could not find project '{project_name}'")
        print("  Please create this project in Clockify first, or update the script")
        print("  with the correct project name.")
        return
    
    # Step 3: Find the task
    print("\n[Step 3] Finding task...")
    task_name = os.environ.get("CLOCKIFY_TASK_NAME", "Development")
    task = logger.find_task_by_name(task_name)
    
    if not task:
        print(f"\n✗ Could not find task '{task_name}'")
        print("  Please create this task in the project, or update the script")
        print("  with the correct task name.")
        return
    
    # Step 4: Log time for the week
    print("\n[Step 4] Logging time for the current week...")
    results = logger.log_week(skip_weekends=True)
    
    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    
    success_count = sum(1 for r in results if r['status'] == 'success')
    skipped_count = sum(1 for r in results if r['status'] == 'skipped')
    error_count = sum(1 for r in results if r['status'] == 'error')
    
    print(f"✓ Successfully logged: {success_count} days")
    print(f"⊗ Skipped (already logged): {skipped_count} days")
    print(f"✗ Failed: {error_count} days")
    print(f"\nTotal hours logged: {success_count * 8} hours")
    
    # Step 5: Send notification
    print(f"\n[Step 5] Sending notification...")
    send_email_notification(results, project_name, task_name)
    
    print()


if __name__ == "__main__":
    main()
