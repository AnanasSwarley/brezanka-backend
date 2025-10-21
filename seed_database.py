#!/usr/bin/env python3
"""
Database seeding script for Restaurace Břežanka
This script will populate the database with sample menu items and create an admin user.
"""

import os
import sys
from getpass import getpass
from flask import Flask
from models import db, User, MenuItem, FoodItem

def create_app():
    """Create Flask app for database operations"""
    app = Flask(__name__)
    
    # Database configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "restaurant.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    return app

def create_admin_user(app):
    """Create admin user with custom credentials"""
    with app.app_context():
        print("\n=== Admin User Setup ===")
        
        # Check if admin already exists
        existing_admin = User.query.filter_by(username='admin').first()
        if existing_admin:
            print("⚠️  Admin user already exists!")
            choice = input("Do you want to update the admin password? (y/N): ").lower().strip()
            if choice != 'y':
                print("Skipping admin user creation.")
                return
            else:
                # Update existing admin
                while True:
                    new_password = getpass("Enter new admin password: ")
                    confirm_password = getpass("Confirm new admin password: ")
                    
                    if new_password == confirm_password:
                        existing_admin.set_password(new_password)
                        db.session.commit()
                        print("✅ Admin password updated successfully!")
                        return
                    else:
                        print("❌ Passwords don't match. Please try again.")
        
        # Create new admin user
        print("Creating new admin user...")
        
        # Get username
        while True:
            username = input("Enter admin username (default: admin): ").strip()
            if not username:
                username = 'admin'
            
            # Check if username already exists
            if User.query.filter_by(username=username).first():
                print(f"❌ Username '{username}' already exists. Please choose another.")
                continue
            break
        
        # Get password
        while True:
            password = getpass("Enter admin password: ")
            if len(password) < 6:
                print("❌ Password must be at least 6 characters long.")
                continue
            
            confirm_password = getpass("Confirm admin password: ")
            if password == confirm_password:
                break
            else:
                print("❌ Passwords don't match. Please try again.")
        
        # Create admin user
        admin = User(username=username)
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        
        print(f"✅ Admin user '{username}' created successfully!")

def seed_food_database(app):
    """Populate food database with sample food items"""
    with app.app_context():
        print("\n=== Food Database ===")
        
        # Check if food items already exist
        existing_food = FoodItem.query.filter_by(is_active=True).count()
        if existing_food > 0:
            print(f"⚠️  Found {existing_food} existing food items.")
            choice = input("Do you want to add sample food items anyway? (y/N): ").lower().strip()
            if choice != 'y':
                print("Skipping food database creation.")
                return
        
        # Sample food database items
        food_items = [
            # Soups
            {
                'name': 'Česneková polévka',
                'base_price': 55,
                'description': 'Tradiční česneková polévka se sýrem a krutony',
                'category': 'polévka',
                'ingredients': 'česnek, sýr, krutony, smetana',
                'prep_time': 15
            },
            {
                'name': 'Zelňačka s klobásou',
                'base_price': 65,
                'description': 'Kysané zelí s uzenou klobásou',
                'category': 'polévka',
                'ingredients': 'kysané zelí, uzená klobása, brambory',
                'prep_time': 20
            },
            {
                'name': 'Gulášová polévka',
                'base_price': 70,
                'description': 'Hustá polévka s hovězím masem',
                'category': 'polévka',
                'ingredients': 'hovězí maso, cibule, paprika, kmín',
                'prep_time': 25
            },
            
            # Main dishes
            {
                'name': 'Svíčková na smetaně',
                'base_price': 180,
                'description': 'Tradiční česká svíčková s houskovými knedlíky a brusinkami',
                'category': 'hlavní jídlo',
                'ingredients': 'hovězí svíčková, smetana, housky, brusinky',
                'prep_time': 45
            },
            {
                'name': 'Guláš s knedlíky',
                'base_price': 160,
                'description': 'Hovězí guláš s chlebovými knedlíky',
                'category': 'hlavní jídlo',
                'ingredients': 'hovězí maso, cibule, paprika, chléb',
                'prep_time': 40
            },
            {
                'name': 'Smažený řízek',
                'base_price': 150,
                'description': 'Vepřový řízek s bramborovou kaší a okurkou',
                'category': 'hlavní jídlo',
                'ingredients': 'vepřové maso, strouhanka, brambory, okurka',
                'prep_time': 25
            },
            {
                'name': 'Kuřecí steak',
                'base_price': 140,
                'description': 'Grilovaná kuřecí prsa s rýží a zeleninou',
                'category': 'hlavní jídlo',
                'ingredients': 'kuřecí prsa, rýže, mrkev, hrášek',
                'prep_time': 30
            },
            {
                'name': 'Bramboráky',
                'base_price': 120,
                'description': 'Tradiční bramboráky s kysaným zelím',
                'category': 'hlavní jídlo',
                'ingredients': 'brambory, vejce, mouka, kysané zelí',
                'prep_time': 20
            },
            
            # Beverages
            {
                'name': 'Pivo Pilsner Urquell',
                'base_price': 45,
                'description': '0.5l čepované pivo',
                'category': 'nápoj',
                'prep_time': 2
            },
            {
                'name': 'Víno Ryzlink rýnský',
                'base_price': 35,
                'description': '0.2l bílé víno',
                'category': 'nápoj',
                'prep_time': 1
            },
            {
                'name': 'Kofola',
                'base_price': 30,
                'description': '0.3l tradiční česká kola',
                'category': 'nápoj',
                'prep_time': 1
            },
            
            # Desserts
            {
                'name': 'Palačinky s džemem',
                'base_price': 80,
                'description': 'Domácí palačinky s marmeládou',
                'category': 'dezert',
                'ingredients': 'mouka, vejce, mléko, džem',
                'prep_time': 15
            },
            {
                'name': 'Zmrzlinový pohár',
                'base_price': 90,
                'description': 'Tři druhy zmrzliny se šlehačkou',
                'category': 'dezert',
                'ingredients': 'vanilková zmrzlina, čokoládová zmrzlina, jahody',
                'prep_time': 5
            }
        ]
        
        print("Adding sample food items to database...")
        for item_data in food_items:
            food_item = FoodItem(
                name=item_data['name'],
                base_price=item_data['base_price'],
                description=item_data['description'],
                category=item_data['category'],
                ingredients=item_data.get('ingredients', ''),
                prep_time=item_data.get('prep_time')
            )
            db.session.add(food_item)
        
        db.session.commit()
        print(f"✅ Added {len(food_items)} food items to database!")

def seed_sample_menu(app):
    """Populate database with sample menu items"""
    with app.app_context():
        print("\n=== Sample Menu Data ===")
        
        # Check if menu items already exist
        existing_items = MenuItem.query.filter_by(is_active=True).count()
        if existing_items > 0:
            print(f"⚠️  Found {existing_items} existing menu items.")
            choice = input("Do you want to add sample menu items anyway? (y/N): ").lower().strip()
            if choice != 'y':
                print("Skipping sample menu creation.")
                return
        
        # Sample daily menu items
        daily_menu_items = [
            {
                'name': 'Svíčková na smetaně',
                'price': 180,
                'description': 'Tradiční česká svíčková s houskovými knedlíky a brusinkami'
            },
            {
                'name': 'Guláš s knedlíky',
                'price': 160,
                'description': 'Hovězí guláš s chlebovými knedlíky'
            },
            {
                'name': 'Smažený řízek',
                'price': 150,
                'description': 'Vepřový řízek s bramborovou kaší a okurkou'
            },
            {
                'name': 'Polévka dne',
                'price': 45,
                'description': 'Dnes: Zelňačka s klobásou'
            }
        ]
        
        # Sample static menu items
        static_menu_items = [
            {
                'name': 'Hovězí steak',
                'price': 320,
                'description': 'Grilovaný hovězí steak s pepřovou omáčkou a hranolky'
            },
            {
                'name': 'Kuřecí prsa na grilu',
                'price': 220,
                'description': 'Grilovaná kuřecí prsa s bylinkami a grilovanou zeleninou'
            },
            {
                'name': 'Smažený sýr',
                'price': 140,
                'description': 'Smažený hermelín s hranolky a tatarskou omáčkou'
            },
            {
                'name': 'Česneková polévka',
                'price': 55,
                'description': 'Tradiční česneková polévka se sýrem a krutony'
            },
            {
                'name': 'Bramboráky',
                'price': 120,
                'description': 'Tradiční bramboráky s kysaným zelím'
            },
            {
                'name': 'Pivo Pilsner Urquell',
                'price': 45,
                'description': '0.5l čepované pivo'
            },
            {
                'name': 'Víno Ryzlink rýnský',
                'price': 35,
                'description': '0.2l bílé víno'
            },
            {
                'name': 'Kofola',
                'price': 30,
                'description': '0.3l tradiční česká kola'
            }
        ]
        
        print("Adding sample daily menu items...")
        for item_data in daily_menu_items:
            item = MenuItem(
                name=item_data['name'],
                price=item_data['price'],
                description=item_data['description'],
                menu_type='daily'
            )
            db.session.add(item)
        
        print("Adding sample static menu items...")
        for item_data in static_menu_items:
            item = MenuItem(
                name=item_data['name'],
                price=item_data['price'],
                description=item_data['description'],
                menu_type='static'
            )
            db.session.add(item)
        
        db.session.commit()
        print(f"✅ Added {len(daily_menu_items)} daily menu items and {len(static_menu_items)} static menu items!")

def main():
    """Main seeding function"""
    print("🍽️  Restaurace Břežanka - Database Seeding Script")
    print("=" * 50)
    
    # Create Flask app
    app = create_app()
    
    # Create database tables
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("✅ Database tables created!")
    
    # Create admin user
    create_admin_user(app)
    
    # Seed food database
    seed_food_database(app)
    
    # Seed sample menu
    seed_sample_menu(app)
    
    print("\n" + "=" * 50)
    print("🎉 Database seeding completed!")
    print("\nYou can now:")
    print("1. Start the backend server: python app.py")
    print("2. Start the frontend: cd ../frontend && npm start")
    print("3. Access the admin panel at: http://localhost:3000/admin")
    print("\nEnjoy your restaurant website! 🍽️")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Seeding cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error during seeding: {e}")
        sys.exit(1)