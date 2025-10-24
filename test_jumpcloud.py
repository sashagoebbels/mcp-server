#!/usr/bin/env python3
"""
Test JumpCloud integration
"""

import os
import sys

# Check if API key is set
api_key = os.environ.get("JUMPCLOUD_API_KEY", "")

if not api_key:
    print("❌ JUMPCLOUD_API_KEY environment variable not set")
    print("\nTo set it:")
    print("  export JUMPCLOUD_API_KEY='your_api_key_here'")
    sys.exit(1)

print("✅ JUMPCLOUD_API_KEY is set")

# Test the integration
import requests

headers = {
    "x-api-key": api_key,
    "Content-Type": "application/json",
    "Accept": "application/json"
}

print("\nTesting JumpCloud API connection...")

try:
    response = requests.get(
        "https://console.jumpcloud.com/api/systemusers",
        headers=headers,
        timeout=10
    )
    response.raise_for_status()
    
    users = response.json()
    print(f"✅ Successfully connected to JumpCloud API")
    print(f"Found {len(users) if isinstance(users, list) else users.get('totalCount', 0)} users")
    
    # Search for Sasha
    print("\nSearching for 'Sasha'...")
    response = requests.get(
        "https://console.jumpcloud.com/api/systemusers",
        headers=headers,
        params={"search": "Sasha"},
        timeout=10
    )
    response.raise_for_status()
    
    results = response.json()
    if isinstance(results, list):
        sasha_users = results
    else:
        sasha_users = results.get("results", [])
    
    if sasha_users:
        print(f"Found {len(sasha_users)} user(s) matching 'Sasha':")
        for user in sasha_users:
            print(f"  - {user.get('username', 'N/A')} ({user.get('email', 'N/A')}) - ID: {user.get('_id', 'N/A')}")
    else:
        print("No users found matching 'Sasha'")
    
except requests.exceptions.HTTPError as e:
    print(f"❌ HTTP Error: {e}")
    print(f"Response: {e.response.text if e.response else 'No response'}")
except requests.exceptions.RequestException as e:
    print(f"❌ Connection Error: {e}")
except Exception as e:
    print(f"❌ Error: {e}")
