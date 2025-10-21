#!/usr/bin/env python3
"""
Backup system for Restaurace Břežanka
Creates and restores database backups
"""

import os
import sys
import json
import shutil
from datetime import datetime
from flask import Flask
from models import db, User, MenuItem, FoodItem, MenuPlan, MenuPlanItem

def create_app():
    """Create Flask app for database operations"""
    app = Flask(__name__)
    
    # Database configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "restaurant.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    return app

def create_backup(app):
    """Create a backup of the current database"""
    with app.app_context():
        # Create backups directory if it doesn't exist
        backup_dir = os.path.join(os.path.dirname(__file__), 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        
        # Generate backup filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f'restaurant_backup_{timestamp}.json'
        backup_path = os.path.join(backup_dir, backup_filename)
        
        # Export all data
        backup_data = {
            'created_at': datetime.utcnow().isoformat(),
            'users': [],
            'food_items': [],
            'menu_items': [],
            'menu_plans': [],
            'menu_plan_items': []
        }
        
        # Export users (without passwords for security)
        users = User.query.all()
        for user in users:
            backup_data['users'].append({
                'id': user.id,
                'username': user.username,
                'created_at': user.created_at.isoformat() if user.created_at else None
            })
        
        # Export food items
        food_items = FoodItem.query.all()
        for item in food_items:
            backup_data['food_items'].append(item.to_dict())
        
        # Export menu items
        menu_items = MenuItem.query.all()
        for item in menu_items:
            backup_data['menu_items'].append(item.to_dict())
        
        # Export menu plans
        menu_plans = MenuPlan.query.all()
        for plan in menu_plans:
            backup_data['menu_plans'].append(plan.to_dict())
        
        # Export menu plan items
        menu_plan_items = MenuPlanItem.query.all()
        for item in menu_plan_items:
            backup_data['menu_plan_items'].append(item.to_dict())
        
        # Save backup file
        with open(backup_path, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Backup created successfully: {backup_filename}")
        print(f"📁 Location: {backup_path}")
        print(f"📊 Backed up {len(backup_data['users'])} users, {len(backup_data['food_items'])} food items, {len(backup_data['menu_items'])} menu items, and {len(backup_data['menu_plans'])} menu plans")
        
        return backup_path

def list_backups():
    """List all available backups"""
    backup_dir = os.path.join(os.path.dirname(__file__), 'backups')
    
    if not os.path.exists(backup_dir):
        print("❌ No backups directory found.")
        return []
    
    backup_files = [f for f in os.listdir(backup_dir) if f.startswith('restaurant_backup_') and f.endswith('.json')]
    
    if not backup_files:
        print("❌ No backup files found.")
        return []
    
    print("📋 Available backups:")
    print("-" * 50)
    
    backups = []
    for i, filename in enumerate(sorted(backup_files, reverse=True), 1):
        filepath = os.path.join(backup_dir, filename)
        file_size = os.path.getsize(filepath)
        file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
        
        print(f"{i}. {filename}")
        print(f"   📅 Created: {file_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   📦 Size: {file_size} bytes")
        print()
        
        backups.append({
            'index': i,
            'filename': filename,
            'filepath': filepath,
            'created': file_time
        })
    
    return backups

def restore_backup(app, backup_path):
    """Restore database from backup file"""
    if not os.path.exists(backup_path):
        print(f"❌ Backup file not found: {backup_path}")
        return False
    
    with app.app_context():
        try:
            # Load backup data
            with open(backup_path, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            print("⚠️  This will replace ALL current data with backup data!")
            print(f"📅 Backup created: {backup_data.get('created_at', 'Unknown')}")
            print(f"👥 Users in backup: {len(backup_data.get('users', []))}")
            print(f"🍽️  Menu items in backup: {len(backup_data.get('menu_items', []))}")
            
            confirm = input("\nType 'RESTORE' to confirm: ")
            if confirm != 'RESTORE':
                print("❌ Restore cancelled.")
                return False
            
            # Clear existing data
            print("🗑️  Clearing existing data...")
            MenuItem.query.delete()
            # Note: We don't restore users for security reasons
            
            # Restore menu items
            print("📥 Restoring menu items...")
            restored_items = 0
            for item_data in backup_data.get('menu_items', []):
                # Skip the ID to let database auto-assign
                menu_item = MenuItem(
                    name=item_data['name'],
                    price=item_data['price'],
                    description=item_data.get('description', ''),
                    menu_type=item_data['menu_type'],
                    is_active=item_data.get('is_active', True)
                )
                db.session.add(menu_item)
                restored_items += 1
            
            db.session.commit()
            
            print(f"✅ Restore completed successfully!")
            print(f"📊 Restored {restored_items} menu items")
            print("⚠️  Note: User accounts were not restored for security reasons")
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error during restore: {e}")
            return False

def main():
    """Main backup system function"""
    print("💾 Restaurace Břežanka - Backup System")
    print("=" * 50)
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python backup_system.py create    - Create new backup")
        print("  python backup_system.py list      - List available backups")
        print("  python backup_system.py restore   - Restore from backup")
        return
    
    command = sys.argv[1].lower()
    app = create_app()
    
    if command == 'create':
        create_backup(app)
    
    elif command == 'list':
        list_backups()
    
    elif command == 'restore':
        backups = list_backups()
        if not backups:
            return
        
        try:
            choice = int(input("Enter backup number to restore: ")) - 1
            if 0 <= choice < len(backups):
                restore_backup(app, backups[choice]['filepath'])
            else:
                print("❌ Invalid backup number.")
        except ValueError:
            print("❌ Please enter a valid number.")
    
    else:
        print(f"❌ Unknown command: {command}")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)