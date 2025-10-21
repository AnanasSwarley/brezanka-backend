#!/usr/bin/env python3
"""
Cron job script for automatic menu publishing
Run this script every minute via cron to check for scheduled menu plans

Add to crontab:
* * * * * /path/to/python /path/to/auto_publish_cron.py

Or run every 5 minutes:
*/5 * * * * /path/to/python /path/to/auto_publish_cron.py
"""

import os
import sys
import requests
from datetime import datetime

# Configuration
API_BASE_URL = 'http://localhost:5000'
LOG_FILE = 'auto_publish.log'

def log_message(message):
    """Log message with timestamp"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] {message}\n"
    
    # Print to console
    print(log_entry.strip())
    
    # Write to log file
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry)
    except Exception as e:
        print(f"Error writing to log file: {e}")

def check_and_publish():
    """Check for scheduled plans and publish them"""
    try:
        # Call the API endpoint
        response = requests.get(f'{API_BASE_URL}/api/menu-plans/check-scheduled', timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            activated_plans = data.get('activated', [])
            
            if activated_plans:
                for plan in activated_plans:
                    log_message(f"✅ Activated plan: {plan['name']} (ID: {plan['id']}) at {plan['scheduled_time']} with {plan['items_count']} items")
            else:
                log_message("ℹ️  No plans to activate at this time")
        else:
            log_message(f"❌ API error: {response.status_code} - {response.text}")
            
    except requests.exceptions.ConnectionError:
        log_message("❌ Connection error: Could not connect to the restaurant API server")
    except requests.exceptions.Timeout:
        log_message("❌ Timeout error: API request took too long")
    except Exception as e:
        log_message(f"❌ Unexpected error: {e}")

def main():
    """Main function"""
    log_message("🔄 Starting auto-publish check...")
    check_and_publish()
    log_message("✅ Auto-publish check completed")

if __name__ == '__main__':
    main()