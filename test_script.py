#!/usr/bin/env python3
"""
Quick test to verify the script can run and check basic functionality
"""

import sys
from datetime import datetime, timedelta

# Test imports
try:
    import requests
    print("✓ requests module imported successfully")
except ImportError as e:
    print(f"✗ Failed to import requests: {e}")
    sys.exit(1)

try:
    from dotenv import load_dotenv
    print("✓ python-dotenv module imported successfully")
except ImportError as e:
    print(f"✗ Failed to import python-dotenv: {e}")
    sys.exit(1)

# Test main script can be imported
try:
    import clockify_auto_log
    print("✓ clockify_auto_log module imported successfully")
except ImportError as e:
    print(f"✗ Failed to import clockify_auto_log: {e}")
    sys.exit(1)

# Test date calculations
print("\n--- Testing Date Calculations ---")
logger = clockify_auto_log.ClockifyLogger("test_key", "test@example.com")
week_dates = logger.get_current_week_dates()

print(f"Current week dates:")
for date in week_dates:
    day_name = date.strftime("%A")
    date_str = date.strftime("%Y-%m-%d")
    is_weekend = " (weekend)" if date.weekday() >= 5 else ""
    print(f"  {day_name:10} {date_str}{is_weekend}")

print(f"\nTotal days in week: {len(week_dates)}")
weekdays = [d for d in week_dates if d.weekday() < 5]
print(f"Weekdays: {len(weekdays)}")
print(f"Total hours to log: {len(weekdays) * 8} hours")

print("\n✓ All tests passed!")
print("\n--- Ready to Use ---")
print("To run the actual script, execute:")
print("  python clockify_auto_log.py")
print("\nMake sure to:")
print("1. Get your API key from: https://app.clockify.me/user/settings")
print("2. Create the project: 'Your Project Name'")
print("3. Set CLOCKIFY_API_KEY environment variable or enter it when prompted")
