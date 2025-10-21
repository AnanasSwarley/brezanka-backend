#!/usr/bin/env python3
"""
Setup script for automatic menu publishing cron job
This script helps restaurant owners set up automatic menu publishing
"""

import os
import sys
import subprocess
from pathlib import Path

def get_python_path():
    """Get the current Python executable path"""
    return sys.executable

def get_script_path():
    """Get the absolute path to the auto_publish_cron.py script"""
    script_dir = Path(__file__).parent.absolute()
    return script_dir / 'auto_publish_cron.py'

def create_cron_entry():
    """Create the cron job entry"""
    python_path = get_python_path()
    script_path = get_script_path()
    
    # Run every minute (you can change this)
    cron_entry = f"* * * * * {python_path} {script_path}"
    
    return cron_entry

def show_instructions():
    """Show setup instructions to the user"""
    cron_entry = create_cron_entry()
    
    print("🍽️  Restaurace Břežanka - Automatic Menu Publishing Setup")
    print("=" * 60)
    print()
    print("To enable automatic menu publishing, you need to set up a cron job.")
    print("This will check every minute for scheduled menu plans and activate them automatically.")
    print()
    print("📋 SETUP INSTRUCTIONS:")
    print()
    print("1. Open your terminal/command prompt")
    print("2. Run the following command to edit your crontab:")
    print("   crontab -e")
    print()
    print("3. Add this line to the end of the file:")
    print(f"   {cron_entry}")
    print()
    print("4. Save and exit the editor")
    print()
    print("📝 ALTERNATIVE SCHEDULES:")
    print()
    print("Every 5 minutes:")
    print(f"   */5 * * * * {get_python_path()} {get_script_path()}")
    print()
    print("Every 15 minutes:")
    print(f"   */15 * * * * {get_python_path()} {get_script_path()}")
    print()
    print("Only during business hours (8 AM - 10 PM, every 5 minutes):")
    print(f"   */5 8-22 * * * {get_python_path()} {get_script_path()}")
    print()
    print("🔍 TESTING:")
    print()
    print("To test the script manually, run:")
    print(f"   {get_python_path()} {get_script_path()}")
    print()
    print("📊 MONITORING:")
    print()
    print("Check the log file for activity:")
    print(f"   tail -f {Path(__file__).parent.absolute() / 'auto_publish.log'}")
    print()
    print("⚠️  IMPORTANT NOTES:")
    print()
    print("- Make sure your restaurant server is running on http://localhost:5000")
    print("- The cron job will only work when the server is accessible")
    print("- Check the auto_publish.log file for any errors")
    print("- You can disable auto-publishing in the restaurant admin settings")
    print()

def test_connection():
    """Test connection to the restaurant API"""
    try:
        import requests
        response = requests.get('http://localhost:5000/api/menu-plans/check-scheduled', timeout=5)
        if response.status_code == 200:
            print("✅ Connection to restaurant API successful!")
            return True
        else:
            print(f"❌ API returned status code: {response.status_code}")
            return False
    except ImportError:
        print("❌ 'requests' library not installed. Install it with: pip install requests")
        return False
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("Make sure your restaurant server is running on http://localhost:5000")
        return False

def main():
    """Main setup function"""
    print("🔧 Testing connection to restaurant API...")
    
    if test_connection():
        print()
        show_instructions()
    else:
        print()
        print("Please start your restaurant server first, then run this setup again.")
        print("Start the server with: python app.py")

if __name__ == '__main__':
    main()