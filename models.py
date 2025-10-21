from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

class FoodItem(db.Model):
    """Master food database - all dishes the restaurant can make"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    base_price = db.Column(db.Integer, nullable=False)  # Base price in CZK
    description = db.Column(db.Text)
    category = db.Column(db.String(50))  # e.g., 'soup', 'main', 'dessert', 'beverage'
    ingredients = db.Column(db.Text)  # Optional ingredients list
    prep_time = db.Column(db.Integer)  # Preparation time in minutes
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'base_price': self.base_price,
            'description': self.description,
            'category': self.category,
            'ingredients': self.ingredients,
            'prep_time': self.prep_time,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<FoodItem {self.name} - {self.base_price} CZK>'

class MenuItem(db.Model):
    """Active menu items - references to food items with current pricing"""
    id = db.Column(db.Integer, primary_key=True)
    food_item_id = db.Column(db.Integer, db.ForeignKey('food_item.id'), nullable=True)  # Reference to food database
    name = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Integer, nullable=False)  # Current price in CZK
    description = db.Column(db.Text)
    menu_type = db.Column(db.String(20), nullable=False)  # 'daily' or 'static'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to food item
    food_item = db.relationship('FoodItem', backref='menu_instances')

    def to_dict(self):
        return {
            'id': self.id,
            'food_item_id': self.food_item_id,
            'name': self.name,
            'price': self.price,
            'description': self.description,
            'menu_type': self.menu_type,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'food_item': self.food_item.to_dict() if self.food_item else None
        }

    def __repr__(self):
        return f'<MenuItem {self.name} - {self.price} CZK>'

class MenuPlan(db.Model):
    """Planned menus for specific dates"""
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    name = db.Column(db.String(200))  # Optional name like "Pondělní speciál"
    menu_type = db.Column(db.String(20), nullable=False, default='daily')  # 'daily' or 'static'
    is_active = db.Column(db.Boolean, default=True)
    is_published = db.Column(db.Boolean, default=False)  # Whether this plan is currently live
    scheduled_time = db.Column(db.Time)  # Time when this plan should be auto-published
    auto_publish = db.Column(db.Boolean, default=False)  # Whether this plan should be auto-published
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat() if self.date else None,
            'name': self.name,
            'menu_type': self.menu_type,
            'is_active': self.is_active,
            'is_published': self.is_published,
            'scheduled_time': self.scheduled_time.strftime('%H:%M') if self.scheduled_time else None,
            'auto_publish': self.auto_publish,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<MenuPlan {self.date} - {self.name or "Unnamed"}>'

class MenuPlanItem(db.Model):
    """Items in a planned menu"""
    id = db.Column(db.Integer, primary_key=True)
    menu_plan_id = db.Column(db.Integer, db.ForeignKey('menu_plan.id'), nullable=False)
    food_item_id = db.Column(db.Integer, db.ForeignKey('food_item.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)  # Snapshot of name at time of planning
    price = db.Column(db.Integer, nullable=False)  # Planned price
    description = db.Column(db.Text)  # Snapshot of description
    order_index = db.Column(db.Integer, default=0)  # Order in the menu
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    menu_plan = db.relationship('MenuPlan', backref='items')
    food_item = db.relationship('FoodItem', backref='planned_items')

    def to_dict(self):
        return {
            'id': self.id,
            'menu_plan_id': self.menu_plan_id,
            'food_item_id': self.food_item_id,
            'name': self.name,
            'price': self.price,
            'description': self.description,
            'order_index': self.order_index,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'food_item': self.food_item.to_dict() if self.food_item else None
        }

    def __repr__(self):
        return f'<MenuPlanItem {self.name} - {self.price} CZK>'

class RestaurantSettings(db.Model):
    """Restaurant-wide settings"""
    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(100), unique=True, nullable=False)
    setting_value = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'setting_key': self.setting_key,
            'setting_value': self.setting_value,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<RestaurantSettings {self.setting_key}: {self.setting_value}>'