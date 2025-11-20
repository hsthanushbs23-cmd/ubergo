# 🚗 Multi-User Ride Booking System

A realistic ride-sharing application built with FastAPI and PostgreSQL, featuring multiple users, drivers, and an admin control panel.

## 📋 Project Overview

This system simulates a real ride-sharing platform like Uber with:
- **5 Users** who can book rides
- **3 Drivers** who can accept ride requests  
- **Admin Panel** for monitoring and management
- **Realistic Business Logic** (single ride per user, driver availability)

## 🏗️ Project Structure

```
Amazon_LI/
├── ride_request_app/           # Main Application
│   ├── server/                 # FastAPI Backend
│   │   ├── main.py            # Main FastAPI application
│   │   ├── models.py          # Database models
│   │   ├── schemas.py         # Pydantic schemas
│   │   ├── crud.py           # Database operations
│   │   ├── database.py       # Database configuration
│   │   └── templates/        # HTML templates
│   │       ├── admin.html    # Admin control panel
│   │       ├── user_dashboard.html  # User interface
│   │       ├── driver.html   # Driver interface
│   │       └── base.html     # Base template
│   └── requirements.txt       # Python dependencies
├── scripts/                   # Utility Scripts
│   └── clear_ride_data.py    # Clear database ride data
├── setup_multi_user_db.py    # Database initialization
└── README.md                 # This file
```

## 🚀 Quick Start

### 1. Initial Setup
```powershell
# Initialize database with users and drivers
python setup_multi_user_db.py
```

### 2. Start the Server
```powershell
python -m uvicorn ride_request_app.server.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Access the Application
- **Admin Panel**: http://127.0.0.1:8000/
- **User Dashboards**: 
  - http://127.0.0.1:8000/user/1 (Arjun Kumar)
  - http://127.0.0.1:8000/user/2 (Priya Sharma)
  - http://127.0.0.1:8000/user/3 (Rahul Verma)
  - http://127.0.0.1:8000/user/4 (Anita Desai)
  - http://127.0.0.1:8000/user/5 (Vikram Singh)
- **Driver Dashboards**:
  - http://127.0.0.1:8000/driver/1 (Driver 1)
  - http://127.0.0.1:8000/driver/2 (Driver 2) 
  - http://127.0.0.1:8000/driver/3 (Driver 3)

## 🎯 Key Features

### Realistic Business Logic
- ✅ Each user can only have **one active ride** at a time
- ✅ Drivers can only see rides when **available** (not on another ride)
- ✅ Honest messaging: "Ride Requested" vs "Ride Booked"
- ✅ Automatic driver status management

### User Experience
- 🎨 **Smart UI**: Shows booking form OR current ride status
- 🔄 **Real-time Updates**: Auto-refresh every 15 seconds
- 📱 **Responsive Design**: Works on all devices
- 🎯 **Clean Interface**: Professional gradient design

### Admin Features
- 📊 **Live Statistics**: Total users, drivers, active rides
- 👥 **User Management**: View user details and ride history
- 🚗 **Driver Monitoring**: Track driver status and availability
- 🔍 **Real-time Data**: 15-second auto-refresh

## 🛠️ Maintenance Scripts

### Clear Ride Data
```powershell
# Clear all ride requests and reset driver availability
python scripts/clear_ride_data.py
```

### Reset Database
```powershell
# Recreate database with fresh data
python setup_multi_user_db.py
```

## 📊 Database Schema

### Users Table
- `id`: Primary key
- `name`: User full name
- `email`: User email address

### Drivers Table  
- `id`: Primary key
- `name`: Driver name (Driver 1, Driver 2, Driver 3)
- `status`: available/busy

### Ride Requests Table
- `id`: Primary key
- `user_id`: Foreign key to users
- `driver_id`: Foreign key to drivers (nullable)
- `source`: Pickup location
- `destination`: Drop location  
- `status`: requested/accepted/completed

## 🔧 Technical Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL 17.6
- **ORM**: SQLAlchemy
- **Templates**: Jinja2
- **Styling**: Bootstrap 5 + Custom CSS
- **Real-time**: Auto-refresh with JavaScript

## 📝 Usage Notes

1. **Database Setup**: Always run `setup_multi_user_db.py` first
2. **Server**: Use the uvicorn command to start the development server
3. **Testing**: Use different browser tabs to simulate multiple users
4. **Cleanup**: Use `scripts/clear_ride_data.py` to reset ride data
5. **Professional Demo**: Start with admin panel to show overview

## 🎯 Demonstration Flow

1. **Start at Admin Panel** - Show system overview
2. **Open User Dashboard** - Demonstrate ride booking
3. **Switch to Driver Dashboard** - Show ride acceptance
4. **Return to Admin Panel** - View real-time updates
5. **Show Business Logic** - Try booking multiple rides (blocked)

## 🤖 Booking Agent

### Automated Ride Booking

The system includes an intelligent **Booking Agent** that can automatically book rides on behalf of users.

### Features
- ✅ Automated ride booking via API or CLI
- ✅ Eligibility checking (user status, active rides)
- ✅ Driver availability monitoring
- ✅ Retry logic for failed bookings
- ✅ Booking history tracking
- ✅ Ride cancellation support

### Quick Start with Agent

#### Using the CLI
```bash
# Book a ride for user 1
python ride_request_app/agent_cli.py book \
    --user-id 1 \
    --source "Downtown Plaza" \
    --destination "Airport Terminal"

# Check agent status
python ride_request_app/agent_cli.py status --user-id 1

# List available drivers
python ride_request_app/agent_cli.py drivers --user-id 1
```

#### Using the API
```bash
# Start the server
python -m uvicorn ride_request_app.server.main:app --reload --port 8000

# Book a ride via API
curl -X POST "http://localhost:8000/api/agent/book_ride" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "source": "Downtown", "destination": "Airport", "auto_retry": true}'
```

#### Using Python
```python
from ride_request_app.server.database import SessionLocal
from ride_request_app.server.booking_agent import create_booking_agent

db = SessionLocal()
agent = create_booking_agent(user_id=1, db=db)

# Book a ride
success, ride, error = agent.book_ride(
    source="City Center",
    destination="Beach Resort"
)

if success:
    print(f"Ride booked! ID: {ride.id}")
else:
    print(f"Booking failed: {error}")

db.close()
```

### Agent API Endpoints

- `POST /api/agent/book_ride` - Book a ride automatically
- `GET /api/agent/status/{user_id}` - Get agent status
- `POST /api/agent/cancel_ride` - Cancel a pending ride
- `GET /api/agent/available_drivers` - List available drivers
- `GET /api/agent/active_ride/{user_id}` - Get user's active ride

### Documentation

For detailed documentation, see [Booking Agent Guide](docs/booking_agent_guide.md)

---

*This project demonstrates realistic ride-sharing business logic with a clean, professional interface suitable for presentations.*