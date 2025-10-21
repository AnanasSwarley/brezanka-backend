# Restaurace Břežanka - Backend

Python Flask backend with SQLite database for the restaurant website.

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Database Setup

#### Option A: Quick Setup with Sample Data
Run the seeding script to create admin user and populate with sample menu items:
```bash
python seed_database.py
```

This will:
- Create database tables
- Prompt you to create an admin user (username/password)
- Add sample Czech menu items (daily and static menus)

#### Option B: Empty Database
If you want to start with an empty database:
```bash
python app.py
```
Then create your admin user and menu items through the web interface.

### 3. Start the Server
```bash
python app.py
```

The API will be available at `http://localhost:5000`

## Database Management

### Reset Database
To completely reset the database (delete all data):
```bash
python reset_database.py
```

### Re-seed Database
To add sample data again:
```bash
python seed_database.py
```

## API Endpoints

### Authentication
- `POST /api/login` - Admin login

### Daily Menu
- `GET /api/daily-menu` - Get all daily menu items
- `POST /api/daily-menu` - Add new daily menu item
- `DELETE /api/daily-menu/<id>` - Remove daily menu item

### Static Menu
- `GET /api/static-menu` - Get all static menu items
- `POST /api/static-menu` - Add new static menu item
- `DELETE /api/static-menu/<id>` - Remove static menu item

## Database Schema

### Users Table
- `id` - Primary key
- `username` - Unique username
- `password_hash` - Hashed password
- `created_at` - Creation timestamp

### MenuItems Table
- `id` - Primary key
- `name` - Item name
- `price` - Price in CZK
- `description` - Item description
- `menu_type` - 'daily' or 'static'
- `is_active` - Boolean (soft delete)
- `created_at` - Creation timestamp
- `updated_at` - Last update timestamp

## Security Features

- JWT token authentication
- Password hashing with Werkzeug
- Protected admin routes
- CORS configuration for frontend

## Sample Data

The seeding script includes authentic Czech menu items:

**Daily Menu:**
- Svíčková na smetaně
- Guláš s knedlíky
- Smažený řízek
- Polévka dne

**Static Menu:**
- Various main dishes
- Traditional Czech foods
- Beverages (beer, wine, soft drinks)

## Development

The server runs in debug mode by default. For production:
1. Change `JWT_SECRET_KEY` to a secure random string
2. Set `debug=False`
3. Use a production WSGI server like Gunicorn
4. Consider using PostgreSQL instead of SQLite