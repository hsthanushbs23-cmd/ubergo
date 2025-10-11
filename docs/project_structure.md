# 📁 Project Structure Documentation

## Directory Overview

### `/ride_request_app/` - Main Application
The core FastAPI application with all business logic.

**`/server/`** - Backend Logic
- `main.py` - FastAPI app with all routes and endpoints
- `models.py` - SQLAlchemy database models (User, Driver, RideRequest)  
- `schemas.py` - Pydantic models for API validation
- `crud.py` - Database CRUD operations
- `database.py` - Database connection configuration

**`/templates/`** - Frontend HTML Templates
- `base.html` - Common layout and styling
- `admin.html` - Admin control panel with real-time monitoring
- `user_dashboard.html` - Smart user interface (booking form OR ride status)
- `driver.html` - Driver dashboard for ride acceptance

### `/scripts/` - Utility Scripts
- `clear_ride_data.py` - Clears all ride data, resets driver status

### Root Files
- `setup_multi_user_db.py` - **ESSENTIAL**: Creates database with 5 users + 3 drivers
- `README.md` - Complete project documentation
- `requirements.txt` - Python dependencies

## File Purposes

### Essential Files (Never Delete)
1. **`setup_multi_user_db.py`** - Database initialization (run this first!)
2. **`ride_request_app/server/main.py`** - The entire FastAPI application
3. **All template files** - Frontend user interface
4. **All model/schema files** - Database structure

### Utility Files (Safe to modify)
1. **`scripts/clear_ride_data.py`** - For testing/cleanup
2. **`README.md`** - Documentation (update as needed)

## Running the Project

```bash
# 1. Setup database (first time only)
python setup_multi_user_db.py

# 2. Start server
python -m uvicorn ride_request_app.server.main:app --reload --host 127.0.0.1 --port 8000

# 3. Access at http://127.0.0.1:8000/
```

## Key Features Explained

- **Multi-user System**: 5 real users with names and emails
- **Driver Management**: 3 drivers with availability tracking  
- **Business Logic**: Prevents multiple rides, manages driver status
- **Admin Interface**: Professional monitoring panel
- **Real-time Updates**: 15-second auto-refresh on all pages