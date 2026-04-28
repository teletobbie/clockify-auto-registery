#!/usr/bin/env python3
"""
List all tasks for a specific project
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def list_tasks():
    """List all tasks for the I10 project"""
    api_key = os.environ.get("CLOCKIFY_API_KEY")
    
    if not api_key:
        print("✗ No API key found")
        return
    
    base_url = "https://api.clockify.me/api/v1"
    headers = {
        "X-Api-Key": api_key,
        "Content-Type": "application/json"
    }
    
    # Get user and workspace
    user_response = requests.get(f"{base_url}/user", headers=headers)
    user_data = user_response.json()
    workspace_id = user_data['defaultWorkspace']
    
    # Get the I10 project
    project_id = "YOUR_PROJECT_ID_HERE"  # Replace with your actual project ID
    
    # Get tasks for this project
    print(f"Fetching tasks for your project...\n")
    tasks_response = requests.get(
        f"{base_url}/workspaces/{workspace_id}/projects/{project_id}/tasks",
        headers=headers
    )
    
    if tasks_response.status_code != 200:
        print(f"✗ Failed to get tasks: {tasks_response.status_code}")
        print(f"  Response: {tasks_response.text}")
        return
    
    tasks = tasks_response.json()
    
    if not tasks:
        print("No tasks found for this project.")
        print("\nYou need to create a task manually:")
        print("1. Go to: https://app.clockify.me/projects")
        print("2. Click on your project name")
        print("3. Add a task (e.g., 'Development' or 'Work')")
    else:
        print(f"Found {len(tasks)} task(s):\n")
        print("="*70)
        for i, task in enumerate(tasks, 1):
            status = "✓ ACTIVE" if task.get('status') == 'ACTIVE' else "✗ DONE"
            print(f"{i}. {task['name']}")
            print(f"   Status: {status}")
            print(f"   ID: {task['id']}")
            if task.get('estimate'):
                print(f"   Estimate: {task['estimate']}")
            print()
    
    return tasks

if __name__ == "__main__":
    print("\n" + "="*70)
    print("TASKS FOR YOUR PROJECT")
    print("="*70 + "\n")
    
    list_tasks()
