#!/usr/bin/env python3
"""
Database migration script for Restaurace Břežanka
Migrates existing database to support food database functionality
"""

import os
import sqlite3
from flask import Flask
from models import db

def create_app():
    """Create Flask app for database operations"""
    app = Flask(__name__)
    
    # Database configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "restaurant.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    return app

def migrate_database():
    """Migrate existing database to new schema"""
    db_path = os.path.join(os.path.dirname(__file__), "restaurant.db")
    
    if not os.path.exists(db_path):
        print("❌ Database file not found. Run seed_database.py first.")
        return False
    
    print("🔄 Migrating database to support food database...")
    
    try:
        # Connect directly to SQLite to add columns
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if food_item table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='food_item'")
        if not cursor.fetchone():
            print("Creating food_item table...")
            cursor.execute('''
                CREATE TABLE food_item (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name VARCHAR(200) NOT NULL,
                    base_price INTEGER NOT NULL,
                    description TEXT,
                    category VARCHAR(50),
                    ingredients TEXT,
                    prep_time INTEGER,
                    is_active BOOLEAN DEFAULT 1,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
        
        # Check if food_item_id column exists in menu_item table
        cursor.execute("PRAGMA table_info(menu_item)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'food_item_id' not in columns:
            print("Adding food_item_id column to menu_item table...")
            cursor.execute('ALTER TABLE menu_item ADD COLUMN food_item_id INTEGER')
        
        # Check if menu_plan table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='menu_plan'")
        if not cursor.fetchone():
            print("Creating menu_plan table...")
            cursor.execute('''
                CREATE TABLE menu_plan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    name VARCHAR(200),
                    menu_type VARCHAR(20) NOT NULL DEFAULT 'daily',
                    is_active BOOLEAN DEFAULT 1,
                    is_published BOOLEAN DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
        
        # Check if menu_plan_item table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='menu_plan_item'")
        if not cursor.fetchone():
            print("Creating menu_plan_item table...")
            cursor.execute('''
                CREATE TABLE menu_plan_item (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    menu_plan_id INTEGER NOT NULL,
                    food_item_id INTEGER NOT NULL,
                    name VARCHAR(200) NOT NULL,
                    price INTEGER NOT NULL,
                    description TEXT,
                    order_index INTEGER DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (menu_plan_id) REFERENCES menu_plan (id),
                    FOREIGN KEY (food_item_id) REFERENCES food_item (id)
                )
            ''')
        
        # Check if restaurant_settings table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='restaurant_settings'")
        if not cursor.fetchone():
            print("Creating restaurant_settings table...")
            cursor.execute('''
                CREATE TABLE restaurant_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    setting_key VARCHAR(100) UNIQUE NOT NULL,
                    setting_value TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
        
        # Add new columns to menu_plan table if they don't exist
        cursor.execute("PRAGMA table_info(menu_plan)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'scheduled_time' not in columns:
            print("Adding scheduled_time column to menu_plan table...")
            cursor.execute('ALTER TABLE menu_plan ADD COLUMN scheduled_time TIME')
        
        if 'auto_publish' not in columns:
            print("Adding auto_publish column to menu_plan table...")
            cursor.execute('ALTER TABLE menu_plan ADD COLUMN auto_publish BOOLEAN DEFAULT 0')
        
        conn.commit()
        conn.close()
        
        print("✅ Database migration completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False

def main():
    """Main migration function"""
    print("🔄 Restaurace Břežanka - Database Migration")
    print("=" * 50)
    
    if migrate_database():
        print("\n" + "=" * 50)
        print("🎉 Migration completed!")
        print("\nYou can now:")
        print("1. Run 'python seed_database.py' to add food database items")
        print("2. Start the server: python app.py")
        print("3. Use the new food database features!")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Migration cancelled by user.")
    except Exception as e:
        print(f"\n❌ Error during migration: {e}")