#!/usr/bin/env python3
"""
List all existing projects in your Clockify workspace
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def list_projects():
    """List all projects in the workspace"""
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
    user_response = requests.get(f"{base_url}/user", headers=headers)
    
    if user_response.status_code != 200:
        print(f"✗ Failed to get user info: {user_response.status_code}")
        return
    
    user_data = user_response.json()
    workspace_id = user_data['defaultWorkspace']
    
    # Get all projects
    print(f"Fetching projects from workspace: {workspace_id}\n")
    projects_response = requests.get(
        f"{base_url}/workspaces/{workspace_id}/projects",
        headers=headers,
        params={"archived": False}
    )
    
    if projects_response.status_code != 200:
        print(f"✗ Failed to get projects: {projects_response.status_code}")
        print(f"  Response: {projects_response.text}")
        return
    
    projects = projects_response.json()
    
    if not projects:
        print("No projects found in your workspace.")
        print("\nYou need to create the project manually:")
        print("1. Go to: https://app.clockify.me/projects")
        print("2. Click 'Create Project'")
        print("3. Name: Your Project Name")
        print("4. Toggle 'Billable' to ON")
        print("5. Click 'Create'")
    else:
        print(f"Found {len(projects)} project(s):\n")
        print("="*70)
        for i, project in enumerate(projects, 1):
            billable = "💰 Billable" if project.get('billable', False) else "   Not billable"
            archived = " [ARCHIVED]" if project.get('archived', False) else ""
            print(f"{i}. {project['name']}{archived}")
            print(f"   {billable}")
            print(f"   ID: {project['id']}")
            if project.get('clientName'):
                print(f"   Client: {project['clientName']}")
            print()
    
    return projects

if __name__ == "__main__":
    print("\n" + "="*70)
    print("EXISTING CLOCKIFY PROJECTS")
    print("="*70 + "\n")
    
    list_projects()
