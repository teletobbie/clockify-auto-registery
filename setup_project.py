#!/usr/bin/env python3
"""
Setup script to create the required Clockify project
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_project():
    """Create your project in Clockify"""
    api_key = os.environ.get("CLOCKIFY_API_KEY")
    
    if not api_key:
        print("✗ No API key found. Please set CLOCKIFY_API_KEY in .env file")
        return
    
    base_url = "https://api.clockify.me/api/v1"
    headers = {
        "X-Api-Key": api_key,
        "Content-Type": "application/json"
    }
    
    # Get current user to find workspace
    print("Getting workspace information...")
    user_response = requests.get(f"{base_url}/user", headers=headers)
    
    if user_response.status_code != 200:
        print(f"✗ Failed to get user info: {user_response.status_code}")
        return
    
    user_data = user_response.json()
    workspace_id = user_data['defaultWorkspace']
    print(f"✓ Using workspace: {workspace_id}\n")
    
    # Create the project
    project_name = os.environ.get("CLOCKIFY_PROJECT_NAME", "Your Project Name")
    project_data = {
        "name": project_name,
        "billable": True,
        "color": "#FF6B6B",
        "isPublic": False
    }
    
    print(f"Creating project: '{project_name}'...")
    create_response = requests.post(
        f"{base_url}/workspaces/{workspace_id}/projects",
        headers=headers,
        json=project_data
    )
    
    if create_response.status_code == 201:
        project = create_response.json()
        print(f"✓ Project created successfully!")
        print(f"  Name: {project['name']}")
        print(f"  ID: {project['id']}")
        print(f"  Billable: {project['billable']}")
        print(f"\n✓ You can now run the auto logger script!")
        return project
    else:
        print(f"✗ Failed to create project: {create_response.status_code}")
        print(f"  Response: {create_response.text}")
        
        # Check if project already exists
        if "already exists" in create_response.text.lower():
            print("\n  The project might already exist. Checking...")
            list_response = requests.get(
                f"{base_url}/workspaces/{workspace_id}/projects",
                headers=headers
            )
            if list_response.status_code == 200:
                projects = list_response.json()
                for p in projects:
                    if project_name.lower() in p['name'].lower():
                        print(f"  ✓ Found existing project: {p['name']}")
                        print(f"    ID: {p['id']}")
                        return p
        return None

if __name__ == "__main__":
    print("\n" + "="*60)
    print("CLOCKIFY PROJECT SETUP")
    print("="*60 + "\n")
    
    create_project()
    print()
