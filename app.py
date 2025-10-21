from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
import os
from models import db, User, MenuItem, FoodItem, MenuPlan, MenuPlanItem, RestaurantSettings

app = Flask(__name__)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "restaurant.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'your-secret-key-change-this-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Initialize extensions
db.init_app(app)
jwt = JWTManager(app)
CORS(app)

def init_database():
    """Initialize database with tables"""
    with app.app_context():
        db.create_all()
        print("Database tables initialized. Run 'python seed_database.py' to populate with data.")

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'message': 'Username and password required'}), 400
    
    user = User.query.filter_by(username=username).first()
    
    if user and user.check_password(password):
        access_token = create_access_token(identity=username)
        return jsonify({'access_token': access_token})
    
    return jsonify({'message': 'Invalid credentials'}), 401

@app.route('/api/daily-menu', methods=['GET'])
def get_daily_menu():
    menu_items = MenuItem.query.filter_by(menu_type='daily', is_active=True).all()
    return jsonify([item.to_dict() for item in menu_items])

@app.route('/api/daily-menu', methods=['POST'])
@jwt_required()
def add_daily_menu_item():
    data = request.get_json()
    
    if not data.get('name') or not data.get('price'):
        return jsonify({'message': 'Name and price are required'}), 400
    
    try:
        menu_item = MenuItem(
            name=data['name'],
            price=int(data['price']),
            description=data.get('description', ''),
            menu_type='daily'
        )
        db.session.add(menu_item)
        db.session.commit()
        return jsonify({'message': 'Menu item added successfully', 'item': menu_item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error adding menu item'}), 500

@app.route('/api/daily-menu/<int:item_id>', methods=['DELETE'])
@jwt_required()
def delete_daily_menu_item(item_id):
    menu_item = MenuItem.query.filter_by(id=item_id, menu_type='daily').first()
    if not menu_item:
        return jsonify({'message': 'Menu item not found'}), 404
    
    try:
        menu_item.is_active = False
        db.session.commit()
        return jsonify({'message': 'Menu item deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error deleting menu item'}), 500

@app.route('/api/static-menu', methods=['GET'])
def get_static_menu():
    menu_items = MenuItem.query.filter_by(menu_type='static', is_active=True).all()
    return jsonify([item.to_dict() for item in menu_items])

@app.route('/api/static-menu', methods=['POST'])
@jwt_required()
def add_static_menu_item():
    data = request.get_json()
    
    if not data.get('name') or not data.get('price'):
        return jsonify({'message': 'Name and price are required'}), 400
    
    try:
        menu_item = MenuItem(
            name=data['name'],
            price=int(data['price']),
            description=data.get('description', ''),
            menu_type='static'
        )
        db.session.add(menu_item)
        db.session.commit()
        return jsonify({'message': 'Menu item added successfully', 'item': menu_item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error adding menu item'}), 500

@app.route('/api/static-menu/<int:item_id>', methods=['DELETE'])
@jwt_required()
def delete_static_menu_item(item_id):
    menu_item = MenuItem.query.filter_by(id=item_id, menu_type='static').first()
    if not menu_item:
        return jsonify({'message': 'Menu item not found'}), 404
    
    try:
        menu_item.is_active = False
        db.session.commit()
        return jsonify({'message': 'Menu item deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error deleting menu item'}), 500

# Update menu items
@app.route('/api/daily-menu/<int:item_id>', methods=['PUT'])
@jwt_required()
def update_daily_menu_item(item_id):
    menu_item = MenuItem.query.filter_by(id=item_id, menu_type='daily').first()
    if not menu_item:
        return jsonify({'message': 'Menu item not found'}), 404
    
    data = request.get_json()
    
    if not data.get('name') or not data.get('price'):
        return jsonify({'message': 'Name and price are required'}), 400
    
    try:
        menu_item.name = data['name']
        menu_item.price = int(data['price'])
        menu_item.description = data.get('description', '')
        menu_item.updated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': 'Menu item updated successfully', 'item': menu_item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error updating menu item'}), 500

@app.route('/api/static-menu/<int:item_id>', methods=['PUT'])
@jwt_required()
def update_static_menu_item(item_id):
    menu_item = MenuItem.query.filter_by(id=item_id, menu_type='static').first()
    if not menu_item:
        return jsonify({'message': 'Menu item not found'}), 404
    
    data = request.get_json()
    
    if not data.get('name') or not data.get('price'):
        return jsonify({'message': 'Name and price are required'}), 400
    
    try:
        menu_item.name = data['name']
        menu_item.price = int(data['price'])
        menu_item.description = data.get('description', '')
        menu_item.updated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': 'Menu item updated successfully', 'item': menu_item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error updating menu item'}), 500

# Bulk operations for backward compatibility
@app.route('/api/daily-menu/bulk', methods=['POST'])
@jwt_required()
def update_daily_menu_bulk():
    """Replace all daily menu items with new ones"""
    menu_data = request.get_json()
    
    try:
        # Deactivate all current daily menu items
        MenuItem.query.filter_by(menu_type='daily').update({'is_active': False})
        
        # Add new items
        for item_data in menu_data:
            menu_item = MenuItem(
                name=item_data['name'],
                price=int(item_data['price']),
                description=item_data.get('description', ''),
                menu_type='daily'
            )
            db.session.add(menu_item)
        
        db.session.commit()
        return jsonify({'message': 'Daily menu updated successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error updating daily menu'}), 500

@app.route('/api/static-menu/bulk', methods=['POST'])
@jwt_required()
def update_static_menu_bulk():
    """Replace all static menu items with new ones"""
    menu_data = request.get_json()
    
    try:
        # Deactivate all current static menu items
        MenuItem.query.filter_by(menu_type='static').update({'is_active': False})
        
        # Add new items
        for item_data in menu_data:
            menu_item = MenuItem(
                name=item_data['name'],
                price=int(item_data['price']),
                description=item_data.get('description', ''),
                menu_type='static'
            )
            db.session.add(menu_item)
        
        db.session.commit()
        return jsonify({'message': 'Static menu updated successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error updating static menu'}), 500

# Analytics endpoints
@app.route('/api/analytics/summary', methods=['GET'])
@jwt_required()
def get_analytics_summary():
    """Get summary analytics for the dashboard"""
    try:
        daily_items = MenuItem.query.filter_by(menu_type='daily', is_active=True).all()
        static_items = MenuItem.query.filter_by(menu_type='static', is_active=True).all()
        all_items = daily_items + static_items
        
        total_items = len(all_items)
        avg_price = sum(item.price for item in all_items) / total_items if total_items > 0 else 0
        
        # Price ranges
        price_ranges = {
            'budget': len([item for item in all_items if item.price < 100]),
            'medium': len([item for item in all_items if 100 <= item.price < 200]),
            'premium': len([item for item in all_items if item.price >= 200])
        }
        
        return jsonify({
            'total_items': total_items,
            'daily_items': len(daily_items),
            'static_items': len(static_items),
            'avg_price': round(avg_price, 2),
            'price_ranges': price_ranges,
            'last_updated': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({'message': 'Error fetching analytics'}), 500

# Batch operations
@app.route('/api/menu/clear/<menu_type>', methods=['DELETE'])
@jwt_required()
def clear_menu_type(menu_type):
    """Clear all items from a specific menu type"""
    if menu_type not in ['daily', 'static']:
        return jsonify({'message': 'Invalid menu type'}), 400
    
    try:
        MenuItem.query.filter_by(menu_type=menu_type).update({'is_active': False})
        db.session.commit()
        return jsonify({'message': f'{menu_type.title()} menu cleared successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error clearing {menu_type} menu'}), 500

# Food Database endpoints
@app.route('/api/food-database', methods=['GET'])
@jwt_required()
def get_food_database():
    """Get all food items from the master database"""
    food_items = FoodItem.query.filter_by(is_active=True).order_by(FoodItem.category, FoodItem.name).all()
    return jsonify([item.to_dict() for item in food_items])

@app.route('/api/food-database', methods=['POST'])
@jwt_required()
def add_food_item():
    """Add new food item to the master database"""
    data = request.get_json()
    
    if not data.get('name') or not data.get('base_price'):
        return jsonify({'message': 'Name and base price are required'}), 400
    
    try:
        food_item = FoodItem(
            name=data['name'],
            base_price=int(data['base_price']),
            description=data.get('description', ''),
            category=data.get('category', ''),
            ingredients=data.get('ingredients', ''),
            prep_time=int(data['prep_time']) if data.get('prep_time') else None
        )
        db.session.add(food_item)
        db.session.commit()
        return jsonify({'message': 'Food item added successfully', 'item': food_item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error adding food item'}), 500

@app.route('/api/food-database/<int:item_id>', methods=['PUT'])
@jwt_required()
def update_food_item(item_id):
    """Update food item in the master database"""
    food_item = FoodItem.query.filter_by(id=item_id).first()
    if not food_item:
        return jsonify({'message': 'Food item not found'}), 404
    
    data = request.get_json()
    
    if not data.get('name') or not data.get('base_price'):
        return jsonify({'message': 'Name and base price are required'}), 400
    
    try:
        food_item.name = data['name']
        food_item.base_price = int(data['base_price'])
        food_item.description = data.get('description', '')
        food_item.category = data.get('category', '')
        food_item.ingredients = data.get('ingredients', '')
        food_item.prep_time = int(data['prep_time']) if data.get('prep_time') else None
        food_item.updated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': 'Food item updated successfully', 'item': food_item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error updating food item'}), 500

@app.route('/api/food-database/<int:item_id>', methods=['DELETE'])
@jwt_required()
def delete_food_item(item_id):
    """Delete food item from the master database"""
    food_item = FoodItem.query.filter_by(id=item_id).first()
    if not food_item:
        return jsonify({'message': 'Food item not found'}), 404
    
    try:
        food_item.is_active = False
        db.session.commit()
        return jsonify({'message': 'Food item deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error deleting food item'}), 500

@app.route('/api/food-database/<int:food_id>/add-to-menu', methods=['POST'])
@jwt_required()
def add_food_to_menu(food_id):
    """Add food item from database to a specific menu"""
    food_item = FoodItem.query.filter_by(id=food_id).first()
    if not food_item:
        return jsonify({'message': 'Food item not found'}), 404
    
    data = request.get_json()
    menu_type = data.get('menu_type')
    custom_price = data.get('price')
    
    if menu_type not in ['daily', 'static']:
        return jsonify({'message': 'Invalid menu type'}), 400
    
    # Check if item is already in the menu
    existing = MenuItem.query.filter_by(
        food_item_id=food_id, 
        menu_type=menu_type, 
        is_active=True
    ).first()
    
    if existing:
        return jsonify({'message': 'Item already exists in this menu'}), 400
    
    try:
        menu_item = MenuItem(
            food_item_id=food_id,
            name=food_item.name,
            price=custom_price if custom_price else food_item.base_price,
            description=food_item.description,
            menu_type=menu_type
        )
        db.session.add(menu_item)
        db.session.commit()
        return jsonify({'message': 'Food item added to menu successfully', 'item': menu_item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error adding food item to menu'}), 500

@app.route('/api/food-database/categories', methods=['GET'])
@jwt_required()
def get_food_categories():
    """Get all unique food categories"""
    categories = db.session.query(FoodItem.category).filter(
        FoodItem.is_active == True,
        FoodItem.category != None,
        FoodItem.category != ''
    ).distinct().all()
    
    category_list = [cat[0] for cat in categories if cat[0]]
    return jsonify(category_list)

# Menu Planning endpoints
@app.route('/api/menu-plans', methods=['GET'])
@jwt_required()
def get_menu_plans():
    """Get all menu plans"""
    try:
        # Get date range from query params
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        query = MenuPlan.query.filter_by(is_active=True)
        
        if start_date:
            from datetime import datetime as dt
            start = dt.fromisoformat(start_date).date()
            query = query.filter(MenuPlan.date >= start)
        
        if end_date:
            from datetime import datetime as dt
            end = dt.fromisoformat(end_date).date()
            query = query.filter(MenuPlan.date <= end)
        
        plans = query.order_by(MenuPlan.date.desc()).all()
        
        # Include items for each plan
        result = []
        for plan in plans:
            plan_dict = plan.to_dict()
            plan_dict['items'] = [item.to_dict() for item in plan.items]
            result.append(plan_dict)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'message': 'Error fetching menu plans'}), 500

@app.route('/api/menu-plans', methods=['POST'])
@jwt_required()
def create_menu_plan():
    """Create a new menu plan"""
    data = request.get_json()
    
    if not data.get('date'):
        return jsonify({'message': 'Date is required'}), 400
    
    try:
        from datetime import datetime as dt
        plan_date = dt.fromisoformat(data['date']).date()
        
        # Check if plan already exists for this date
        existing = MenuPlan.query.filter_by(date=plan_date, menu_type=data.get('menu_type', 'daily')).first()
        if existing:
            return jsonify({'message': 'Menu plan already exists for this date'}), 400
        
        from datetime import time as dt_time
        
        # Parse scheduled time if provided
        scheduled_time = None
        if data.get('scheduled_time'):
            time_str = data['scheduled_time']
            hour, minute = map(int, time_str.split(':'))
            scheduled_time = dt_time(hour, minute)
        
        menu_plan = MenuPlan(
            date=plan_date,
            name=data.get('name', ''),
            menu_type=data.get('menu_type', 'daily'),
            scheduled_time=scheduled_time,
            auto_publish=data.get('auto_publish', False)
        )
        db.session.add(menu_plan)
        db.session.flush()  # Get the ID
        
        # Add items if provided
        items = data.get('items', [])
        for i, item_data in enumerate(items):
            plan_item = MenuPlanItem(
                menu_plan_id=menu_plan.id,
                food_item_id=item_data['food_item_id'],
                name=item_data['name'],
                price=item_data['price'],
                description=item_data.get('description', ''),
                order_index=i
            )
            db.session.add(plan_item)
        
        db.session.commit()
        
        # Return the created plan with items
        plan_dict = menu_plan.to_dict()
        plan_dict['items'] = [item.to_dict() for item in menu_plan.items]
        
        return jsonify({'message': 'Menu plan created successfully', 'plan': plan_dict})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error creating menu plan'}), 500

@app.route('/api/menu-plans/<int:plan_id>/publish', methods=['POST'])
@jwt_required()
def publish_menu_plan(plan_id):
    """Publish a menu plan (make it the active daily menu)"""
    menu_plan = MenuPlan.query.filter_by(id=plan_id).first()
    if not menu_plan:
        return jsonify({'message': 'Menu plan not found'}), 404
    
    try:
        # Deactivate current daily menu items
        MenuItem.query.filter_by(menu_type='daily').update({'is_active': False})
        
        # Create new menu items from the plan
        for plan_item in menu_plan.items:
            menu_item = MenuItem(
                food_item_id=plan_item.food_item_id,
                name=plan_item.name,
                price=plan_item.price,
                description=plan_item.description,
                menu_type='daily'
            )
            db.session.add(menu_item)
        
        # Mark this plan as published
        MenuPlan.query.filter_by(menu_type='daily').update({'is_published': False})
        menu_plan.is_published = True
        
        db.session.commit()
        return jsonify({'message': 'Menu plan published successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error publishing menu plan'}), 500

@app.route('/api/menu-plans/<int:plan_id>', methods=['DELETE'])
@jwt_required()
def delete_menu_plan(plan_id):
    """Delete a menu plan"""
    menu_plan = MenuPlan.query.filter_by(id=plan_id).first()
    if not menu_plan:
        return jsonify({'message': 'Menu plan not found'}), 404
    
    try:
        menu_plan.is_active = False
        db.session.commit()
        return jsonify({'message': 'Menu plan deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error deleting menu plan'}), 500

@app.route('/api/menu-plans/<int:plan_id>/duplicate', methods=['POST'])
@jwt_required()
def duplicate_menu_plan(plan_id):
    """Duplicate a menu plan for a new date"""
    original_plan = MenuPlan.query.filter_by(id=plan_id).first()
    if not original_plan:
        return jsonify({'message': 'Menu plan not found'}), 404
    
    data = request.get_json()
    if not data.get('date'):
        return jsonify({'message': 'New date is required'}), 400
    
    try:
        from datetime import datetime as dt
        new_date = dt.fromisoformat(data['date']).date()
        
        # Check if plan already exists for new date
        existing = MenuPlan.query.filter_by(date=new_date, menu_type=original_plan.menu_type).first()
        if existing:
            return jsonify({'message': 'Menu plan already exists for this date'}), 400
        
        # Create new plan
        new_plan = MenuPlan(
            date=new_date,
            name=data.get('name', f"Kopie - {original_plan.name}"),
            menu_type=original_plan.menu_type
        )
        db.session.add(new_plan)
        db.session.flush()
        
        # Copy items
        for original_item in original_plan.items:
            new_item = MenuPlanItem(
                menu_plan_id=new_plan.id,
                food_item_id=original_item.food_item_id,
                name=original_item.name,
                price=original_item.price,
                description=original_item.description,
                order_index=original_item.order_index
            )
            db.session.add(new_item)
        
        db.session.commit()
        
        # Return the new plan with items
        plan_dict = new_plan.to_dict()
        plan_dict['items'] = [item.to_dict() for item in new_plan.items]
        
        return jsonify({'message': 'Menu plan duplicated successfully', 'plan': plan_dict})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error duplicating menu plan'}), 500

@app.route('/api/menu-plans/<int:plan_id>', methods=['PUT'])
@jwt_required()
def update_menu_plan(plan_id):
    """Update a menu plan"""
    menu_plan = MenuPlan.query.filter_by(id=plan_id).first()
    if not menu_plan:
        return jsonify({'message': 'Menu plan not found'}), 404
    
    data = request.get_json()
    
    try:
        from datetime import datetime as dt
        
        # Update plan details
        if data.get('date'):
            menu_plan.date = dt.fromisoformat(data['date']).date()
        if 'name' in data:
            menu_plan.name = data['name']
        if data.get('menu_type'):
            menu_plan.menu_type = data['menu_type']
        
        menu_plan.updated_at = datetime.utcnow()
        
        # Update items if provided
        if 'items' in data:
            # Remove existing items
            MenuPlanItem.query.filter_by(menu_plan_id=plan_id).delete()
            
            # Add new items
            for i, item_data in enumerate(data['items']):
                plan_item = MenuPlanItem(
                    menu_plan_id=plan_id,
                    food_item_id=item_data['food_item_id'],
                    name=item_data['name'],
                    price=item_data['price'],
                    description=item_data.get('description', ''),
                    order_index=i
                )
                db.session.add(plan_item)
        
        db.session.commit()
        
        # Return updated plan with items
        plan_dict = menu_plan.to_dict()
        plan_dict['items'] = [item.to_dict() for item in menu_plan.items]
        
        return jsonify({'message': 'Menu plan updated successfully', 'plan': plan_dict})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error updating menu plan'}), 500

@app.route('/api/menu-plans/auto-activate', methods=['POST'])
@jwt_required()
def auto_activate_menu_plans():
    """Automatically activate menu plans for today's date"""
    try:
        from datetime import date
        today = date.today()
        
        # Find today's daily menu plan that isn't published yet
        today_plan = MenuPlan.query.filter_by(
            date=today,
            menu_type='daily',
            is_active=True,
            is_published=False
        ).first()
        
        if not today_plan:
            return jsonify({'message': 'No plan found for today', 'activated': False})
        
        # Deactivate current daily menu items
        MenuItem.query.filter_by(menu_type='daily').update({'is_active': False})
        
        # Create new menu items from today's plan
        for plan_item in today_plan.items:
            menu_item = MenuItem(
                food_item_id=plan_item.food_item_id,
                name=plan_item.name,
                price=plan_item.price,
                description=plan_item.description,
                menu_type='daily'
            )
            db.session.add(menu_item)
        
        # Mark today's plan as published and all others as not published
        MenuPlan.query.filter_by(menu_type='daily').update({'is_published': False})
        today_plan.is_published = True
        
        db.session.commit()
        
        return jsonify({
            'message': f'Menu plan for {today.isoformat()} activated successfully',
            'activated': True,
            'plan_name': today_plan.name,
            'items_count': len(today_plan.items)
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error auto-activating menu plan'}), 500

@app.route('/api/menu-plans/check-auto-activation', methods=['GET'])
def check_auto_activation():
    """Check if there's a plan that should be auto-activated today (public endpoint for frontend polling)"""
    try:
        from datetime import date
        today = date.today()
        
        # Find today's daily menu plan that isn't published yet
        today_plan = MenuPlan.query.filter_by(
            date=today,
            menu_type='daily',
            is_active=True,
            is_published=False
        ).first()
        
        return jsonify({
            'has_plan_for_today': bool(today_plan),
            'plan_name': today_plan.name if today_plan else None,
            'items_count': len(today_plan.items) if today_plan else 0,
            'date': today.isoformat()
        })
        
    except Exception as e:
        return jsonify({'message': 'Error checking auto-activation'}), 500

# Restaurant Settings endpoints
@app.route('/api/settings', methods=['GET'])
@jwt_required()
def get_settings():
    """Get all restaurant settings"""
    try:
        settings = RestaurantSettings.query.all()
        settings_dict = {}
        for setting in settings:
            settings_dict[setting.setting_key] = setting.setting_value
        
        # Set defaults if not exists
        defaults = {
            'auto_publish_enabled': 'true',
            'default_publish_time': '08:00',
            'notification_enabled': 'true'
        }
        
        for key, default_value in defaults.items():
            if key not in settings_dict:
                settings_dict[key] = default_value
        
        return jsonify(settings_dict)
    except Exception as e:
        return jsonify({'message': 'Error fetching settings'}), 500

@app.route('/api/settings', methods=['POST'])
@jwt_required()
def update_settings():
    """Update restaurant settings"""
    data = request.get_json()
    
    try:
        for key, value in data.items():
            setting = RestaurantSettings.query.filter_by(setting_key=key).first()
            if setting:
                setting.setting_value = str(value)
                setting.updated_at = datetime.utcnow()
            else:
                setting = RestaurantSettings(
                    setting_key=key,
                    setting_value=str(value)
                )
                db.session.add(setting)
        
        db.session.commit()
        return jsonify({'message': 'Settings updated successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error updating settings'}), 500

@app.route('/api/menu-plans/check-scheduled', methods=['GET'])
def check_scheduled_plans():
    """Check for plans that should be auto-published now (public endpoint for cron/scheduler)"""
    try:
        from datetime import date, time, datetime as dt
        
        # Check if auto-publish is enabled
        auto_publish_setting = RestaurantSettings.query.filter_by(setting_key='auto_publish_enabled').first()
        if not auto_publish_setting or auto_publish_setting.setting_value.lower() != 'true':
            return jsonify({'message': 'Auto-publish is disabled', 'activated': []})
        
        now = dt.now()
        today = now.date()
        current_time = now.time()
        
        # Find plans scheduled for today that should be published now
        plans_to_publish = MenuPlan.query.filter(
            MenuPlan.date == today,
            MenuPlan.menu_type == 'daily',
            MenuPlan.is_active == True,
            MenuPlan.is_published == False,
            MenuPlan.auto_publish == True,
            MenuPlan.scheduled_time <= current_time
        ).all()
        
        activated_plans = []
        
        for plan in plans_to_publish:
            # Deactivate current daily menu items
            MenuItem.query.filter_by(menu_type='daily').update({'is_active': False})
            
            # Create new menu items from the plan
            for plan_item in plan.items:
                menu_item = MenuItem(
                    food_item_id=plan_item.food_item_id,
                    name=plan_item.name,
                    price=plan_item.price,
                    description=plan_item.description,
                    menu_type='daily'
                )
                db.session.add(menu_item)
            
            # Mark this plan as published
            MenuPlan.query.filter_by(menu_type='daily').update({'is_published': False})
            plan.is_published = True
            
            activated_plans.append({
                'id': plan.id,
                'name': plan.name,
                'scheduled_time': plan.scheduled_time.strftime('%H:%M'),
                'items_count': len(plan.items)
            })
        
        if activated_plans:
            db.session.commit()
        
        return jsonify({
            'message': f'Activated {len(activated_plans)} plans',
            'activated': activated_plans
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error checking scheduled plans: {str(e)}'}), 500

if __name__ == '__main__':
    init_database()
    app.run(debug=True, port=5000)