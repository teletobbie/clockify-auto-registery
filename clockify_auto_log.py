#!/usr/bin/env python3
"""
Clockify Auto Logger
Automatically logs 8 hours per day for the current week to Clockify
"""

import os
import requests
from datetime import datetime, timedelta
import json
from dotenv import load_dotenv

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
                    "status": "success",
                    "hours": 8
                })
            else:
                print(f"✗ {day_name} {date_str}: Failed to log time")
                print(f"  Error: {response}")
                results.append({
                    "date": date_str,
                    "status": "error",
                    "error": response
                })
        
        return results


def main():
    """Main function to run the Clockify auto logger"""
    print("\n" + "="*60)
    print("CLOCKIFY AUTO LOGGER")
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
    print()


if __name__ == "__main__":
    main()
