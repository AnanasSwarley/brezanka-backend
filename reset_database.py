#!/usr/bin/env python3
"""
Database reset script for Restaurace Břežanka
This script will clear all data from the database.
"""

import os
import sys
from flask import Flask
from models import db, User, MenuItem

def create_app():
    """Create Flask app for database operations"""
    app = Flask(__name__)
    
    # Database configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "restaurant.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    return app

def reset_database(app):
    """Reset the database by dropping and recreating all tables"""
    with app.app_context():
        print("⚠️  This will delete ALL data from the database!")
        print("This includes:")
        print("- All menu items (daily and static)")
        print("- All user accounts")
        print("- All other data")
        
        confirm = input("\nAre you sure you want to continue? Type 'YES' to confirm: ")
        
        if confirm != 'YES':
            print("❌ Database reset cancelled.")
            return False
        
        print("\nDropping all database tables...")
        db.drop_all()
        
        print("Creating fresh database tables...")
        db.create_all()
        
        print("✅ Database has been reset successfully!")
        print("\nThe database is now empty. You can:")
        print("1. Run 'python seed_database.py' to populate with sample data")
        print("2. Start fresh and add your own data through the admin panel")
        
        return True

def main():
    """Main reset function"""
    print("🗑️  Restaurace Břežanka - Database Reset Script")
    print("=" * 50)
    
    # Check if database file exists
    db_path = os.path.join(os.path.dirname(__file__), "restaurant.db")
    if not os.path.exists(db_path):
        print("❌ Database file not found. Nothing to reset.")
        return
    
    # Create Flask app
    app = create_app()
    
    # Reset database
    if reset_database(app):
        print("\n" + "=" * 50)
        print("🎉 Database reset completed!")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Reset cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error during reset: {e}")
        sys.exit(1)